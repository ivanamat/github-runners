"""Tests de devbox sin red: tar con dueño «runner», demultiplexado y extracción segura."""
import importlib.machinery, importlib.util, io, os, subprocess, tarfile, tempfile, unittest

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
