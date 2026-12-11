"""Tests de devbox sin red: tar con dueño «runner», historial, demultiplexado y extracción segura."""
import importlib.machinery, importlib.util, io, os, shutil, subprocess, tarfile, tempfile, unittest
from unittest import mock

path = os.path.join(os.path.dirname(__file__), "..", "devbox")
loader = importlib.machinery.SourceFileLoader("devbox", path)
spec = importlib.util.spec_from_loader("devbox", loader)
devbox = importlib.util.module_from_spec(spec); loader.exec_module(devbox)


class TarTest(unittest.TestCase):
    def test_tar_has_runner_owned_dirs_and_files(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(f"{d}/a/b"); open(f"{d}/a/b/c.txt", "w").write("x")
            data = devbox.build_tar(d, ["a/b/c.txt"], "proj")
        self.assertEqual(data[:2], b"\x1f\x8b")  # gzip
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            names = [m.name for m in tar.getmembers()]
            self.assertEqual(names, ["proj", "proj/a", "proj/a/b", "proj/a/b/c.txt"])
            self.assertTrue(all(m.uid == 1001 for m in tar.getmembers()))

    def test_tracked_files_skip_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            open(f"{d}/.gitignore", "w").write("secret.env\n")
            open(f"{d}/secret.env", "w").write("x"); open(f"{d}/ok.txt", "w").write("x")
            self.assertEqual(sorted(devbox.tracked_files(d)), [".gitignore", "ok.txt"])


class HistoryTest(unittest.TestCase):
    """devbox push --with-git (R-19): bundle y reconstrucción, con los mismos comandos que el contenedor."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = self.tmp.name
        (open(f"{base}/gitconfig", "w")).write("[user]\n\tname = Test\n\temail = t@example.com\n")
        env = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": f"{base}/gitconfig", "GIT_CONFIG_NOSYSTEM": "1"})
        env.start(); self.addCleanup(env.stop)
        self.src = f"{base}/src"
        self.git(self.src, "init", "-q", "-b", "main", self.src, cwd=base)
        self.git(self.src, "config", "core.hooksPath", ".husky/_")
        open(f"{self.src}/.git/hooks/pre-commit", "w").write("#!/bin/sh\nexit 0\n")
        self.commit("a.txt", "uno", "chore: one")
        self.main = self.git(self.src, "rev-parse", "HEAD").strip()
        self.git(self.src, "update-ref", "refs/remotes/origin/main", self.main)
        self.git(self.src, "switch", "-q", "-c", "feature")
        self.commit("b.txt", "dos", "feat: two")
        self.git(self.src, "tag", "v0.1.0")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, repo, *args, cwd=None):
        return subprocess.run(["git", *args] if cwd else ["git", "-C", repo, *args], cwd=cwd,
                              check=True, capture_output=True, text=True).stdout

    def commit(self, name, content, message):
        open(f"{self.src}/{name}", "w").write(content)
        self.git(self.src, "add", name)
        self.git(self.src, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", message)

    def restore(self):
        """Copia el árbol de trabajo y el bundle como devbox push y ejecuta la reconstrucción."""
        bundle, head = devbox.git_history(self.src)
        dst = f"{self.tmp.name}/dst"
        os.makedirs(f"{dst}/.devbox")
        for rel in devbox.tracked_files(self.src):
            os.makedirs(os.path.dirname(f"{dst}/{rel}"), exist_ok=True)
            shutil.copy(f"{self.src}/{rel}", f"{dst}/{rel}")
        open(f"{dst}/{devbox.BUNDLE}", "wb").write(bundle)
        subprocess.run(["bash", "-c", devbox.restore_script(head)], cwd=dst, check=True, capture_output=True)
        return dst

    def test_bundle_only_with_option(self):
        with tempfile.TemporaryDirectory() as d:
            open(f"{d}/x", "w").write("x")
            plain = devbox.build_tar(d, ["x"], "p")
            withgit = devbox.build_tar(d, ["x"], "p", {devbox.BUNDLE: b"bundle"})
        names = lambda data: tarfile.open(fileobj=io.BytesIO(data)).getnames()
        self.assertNotIn("p/.devbox/history.bundle", names(plain))
        self.assertIn("p/.devbox/history.bundle", names(withgit))
        with tarfile.open(fileobj=io.BytesIO(withgit)) as tar:
            self.assertEqual(tar.getmember("p/.devbox").uid, 1001)

    def test_bundle_has_branches_tags_and_remotes(self):
        bundle, head = devbox.git_history(self.src)
        self.assertEqual(head, "refs/heads/feature")
        path = f"{self.tmp.name}/h.bundle"; open(path, "wb").write(bundle)
        heads = self.git(self.src, "bundle", "list-heads", path)
        for ref in ("refs/heads/main", "refs/heads/feature", "refs/remotes/origin/main", "refs/tags/v0.1.0"):
            self.assertIn(ref, heads)

    def test_restore_matches_branch_head_and_range(self):
        dst = self.restore()
        self.assertEqual(self.git(dst, "symbolic-ref", "--short", "HEAD").strip(), "feature")
        self.assertEqual(self.git(dst, "rev-parse", "HEAD"), self.git(self.src, "rev-parse", "HEAD"))
        self.assertEqual(self.git(dst, "rev-list", "origin/main..HEAD"),
                         self.git(self.src, "rev-list", "origin/main..HEAD"))
        self.assertEqual(self.git(dst, "status", "--porcelain"), "")
        self.assertFalse(os.path.exists(f"{dst}/.devbox"))

    def test_uncommitted_changes_stay_modified(self):
        open(f"{self.src}/a.txt", "w").write("cambiado")
        dst = self.restore()
        self.assertEqual(self.git(dst, "status", "--porcelain").strip(), "M a.txt")

    def test_no_hooks_or_local_config(self):
        dst = self.restore()
        cfg = subprocess.run(["git", "-C", dst, "config", "--local", "core.hooksPath"], capture_output=True)
        self.assertNotEqual(cfg.returncode, 0)
        self.assertFalse(os.path.exists(f"{dst}/.git/hooks/pre-commit"))

    def test_detached_head(self):
        self.git(self.src, "switch", "-q", "--detach", self.main)
        dst = self.restore()
        self.assertEqual(self.git(dst, "rev-parse", "HEAD").strip(), self.main)
        self.assertNotEqual(subprocess.run(["git", "-C", dst, "symbolic-ref", "-q", "HEAD"]).returncode, 0)

    def test_repo_without_commits(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            with self.assertRaises(SystemExit):
                devbox.git_history(d)


class HttpErrorTest(unittest.TestCase):
    def test_413_explains_proxy_limit(self):
        msg = devbox.http_error(413, "/containers/x/archive", 30 * 1024 * 1024, "<html>413</html>")
        self.assertIn("30720 KB", msg)
        self.assertIn("límite del proxy de Portainer", msg)
        self.assertIn("client_max_body_size", msg)

    def test_other_errors_keep_detail(self):
        self.assertIn("HTTP 500 en /x: fallo", devbox.http_error(500, "/x", 0, "fallo"))


class StreamTest(unittest.TestCase):
    def test_demux_splits_stdout_and_stderr(self):
        frame = lambda kind, b: bytes([kind, 0, 0, 0]) + len(b).to_bytes(4, "big") + b
        out, err = io.BytesIO(), io.BytesIO()
        devbox.demux(io.BytesIO(frame(1, b"hola\n") + frame(2, b"error\n")), out, err)
        self.assertEqual((out.getvalue(), err.getvalue()), (b"hola\n", b"error\n"))


class ExtractTest(unittest.TestCase):
    def tar(self, name, kind=tarfile.REGTYPE):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as t:
            info = tarfile.TarInfo(name); info.type = kind
            if kind == tarfile.SYMTYPE:
                info.linkname = "/etc/passwd"
            t.addfile(info, io.BytesIO(b""))
        return buf.getvalue()

    def test_extracts_normal_files(self):
        with tempfile.TemporaryDirectory() as d:
            devbox.safe_extract(self.tar("composer.lock"), d)
            self.assertTrue(os.path.exists(f"{d}/composer.lock"))

    def test_rejects_traversal_and_links(self):
        for data in (self.tar("../fuera"), self.tar("/abs"), self.tar("enlace", tarfile.SYMTYPE)):
            with tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit):
                devbox.safe_extract(data, d)


if __name__ == "__main__":
    unittest.main()
