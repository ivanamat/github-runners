"""Tests del autoescalador sin red: GitHub y Docker simulados (specs runner-autoscaling)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import autoscaler as a  # noqa: E402

LBL = a.LABEL


def cfg(**kw):
    base = dict(repos=["ivanamat/tech.ivanamat.es", "ivanamat/macos-sitemap-generator"], token="t",
                runner_image="ghcr.io/ivanamat/github-runner:0.1.0", max_runners=4)
    base.update(kw)
    return a.Config(**base)


class FakeGitHub:
    def __init__(self, queued=None, runners=None):
        self.queued = queued or {}
        self.registered = runners or {}
        self.jit_calls, self.deleted = [], []
        self.broken = set()

    def queued_jobs(self, repo, label):
        if repo in self.broken:
            raise a.HttpError(404, '{"message":"Not Found"}')
        return self.queued.get(repo, 0)

    def jit_config(self, repo, name, labels):
        self.jit_calls.append((repo, name, tuple(labels)))
        return "jit-" + name

    def runners(self, repo):
        return self.registered.get(repo, [])

    def delete_runner(self, repo, rid):
        self.deleted.append((repo, rid))


class FakeDocker:
    def __init__(self, containers=None):
        self.containers = containers or []
        self.started, self.removed = [], []

    def runner_containers(self):
        return list(self.containers)

    def run_runner(self, c, repo, name, jit):
        self.started.append((repo, name, jit))
        return "cid-" + name

    def remove(self, cid):
        self.removed.append(cid)


def container(repo, name, state="running", created=1000):
    return {"Id": "id-" + name, "State": state, "Created": created,
            "Labels": {LBL: "1", f"{LBL}.repo": repo, f"{LBL}.name": name}}


class PlanTest(unittest.TestCase):
    def test_creates_one_runner_per_queued_job(self):
        self.assertEqual(a.plan({"r1": 2}, {"r1": 0}, 0, 4), {"r1": 2})

    def test_counts_runners_already_starting(self):
        self.assertEqual(a.plan({"r1": 2}, {"r1": 2}, 2, 4), {})

    def test_respects_the_global_maximum(self):
        self.assertEqual(sum(a.plan({"r1": 10}, {}, 1, 4).values()), 3)

    def test_shares_capacity_between_repos(self):
        self.assertEqual(a.plan({"r1": 5, "r2": 5}, {}, 0, 4), {"r1": 2, "r2": 2})

    def test_nothing_when_no_jobs(self):
        self.assertEqual(a.plan({"r1": 0}, {}, 0, 4), {})


class TickTest(unittest.TestCase):
    def test_a_failing_repo_does_not_block_the_others(self):
        ok, bad = "ivanamat/tech.ivanamat.es", "ivanamat/brand"
        gh, dk = FakeGitHub(queued={ok: 1, bad: 3}), FakeDocker()
        gh.broken.add(bad)
        with self.assertLogs(a.LOG, "ERROR") as logs:
            a.Autoscaler(cfg(repos=[bad, ok]), gh, dk, clock=lambda: 2000).tick()
        self.assertEqual([r for r, _, _ in dk.started], [ok])
        self.assertIn("ivanamat/brand", logs.output[0])

    def test_scales_up_with_jit_and_labels(self):
        gh, dk = FakeGitHub(queued={"ivanamat/tech.ivanamat.es": 2}), FakeDocker()
        a.Autoscaler(cfg(), gh, dk, clock=lambda: 2000).tick()
        self.assertEqual(len(dk.started), 2)
        self.assertTrue(all(r == "ivanamat/tech.ivanamat.es" for r, _, _ in dk.started))
        self.assertIn("amat", gh.jit_calls[0][2])
        self.assertIn("self-hosted", gh.jit_calls[0][2])

    def test_does_not_scale_while_runner_is_starting(self):
        repo = "ivanamat/tech.ivanamat.es"
        gh = FakeGitHub(queued={repo: 1}, runners={repo: [{"id": 7, "name": "amat-x", "busy": False, "status": "online"}]})
        dk = FakeDocker([container(repo, "amat-x")])
        a.Autoscaler(cfg(), gh, dk, clock=lambda: 2000).tick()
        self.assertEqual(dk.started, [])

    def test_removes_containers_over_max_job_time(self):
        repo = "ivanamat/tech.ivanamat.es"
        dk = FakeDocker([container(repo, "amat-old", created=0)])
        a.Autoscaler(cfg(max_job_seconds=100), FakeGitHub(), dk, clock=lambda: 1000).tick()
        self.assertEqual(dk.removed, ["id-amat-old"])

    def test_deregisters_orphan_offline_runners_only(self):
        repo = "ivanamat/tech.ivanamat.es"
        gh = FakeGitHub(runners={repo: [
            {"id": 1, "name": "amat-orphan", "busy": False, "status": "offline"},
            {"id": 2, "name": "amat-live", "busy": True, "status": "online"},
            {"id": 3, "name": "someone-else", "busy": False, "status": "offline"},
        ]})
        dk = FakeDocker([container(repo, "amat-live")])
        a.Autoscaler(cfg(), gh, dk, clock=lambda: 2000).tick()
        self.assertEqual(gh.deleted, [(repo, 1)])


class ImageTest(unittest.TestCase):
    def test_split_tag(self):
        self.assertEqual(a.split_image("ghcr.io/ivanamat/github-runner:0.1.3"), ("ghcr.io/ivanamat/github-runner", "0.1.3"))

    def test_split_digest(self):
        self.assertEqual(a.split_image("ghcr.io/x/y:1.0.0@sha256:abc"), ("ghcr.io/x/y", "sha256:abc"))

    def test_split_registry_port(self):
        self.assertEqual(a.split_image("reg:5000/x/y"), ("reg:5000/x/y", "latest"))

    def test_pull_reads_progress_stream_and_reports_errors(self):
        d = a.Docker(cfg())
        d.call = lambda *args, **kw: b'{"status":"Pulling"}\n{"status":"Done"}\n'
        d.pull("ghcr.io/x/y:1.0.0")
        d.call = lambda *args, **kw: b'{"status":"Pulling"}\n{"error":"denied"}\n'
        with self.assertRaises(a.HttpError):
            d.pull("ghcr.io/x/y:1.0.0")


class PruneTest(unittest.TestCase):
    R = "ghcr.io/ivanamat/github-runner"
    A = "ghcr.io/ivanamat/github-runner-autoscaler"

    def images(self):
        return [
            {"Id": "cur", "RepoTags": [f"{self.R}:0.1.6"], "RepoDigests": [f"{self.R}@sha256:c"]},
            {"Id": "old", "RepoTags": [f"{self.R}:0.1.3"], "RepoDigests": [f"{self.R}@sha256:o"]},
            {"Id": "olddigest", "RepoTags": [], "RepoDigests": [f"{self.R}@sha256:d"]},
            {"Id": "auto", "RepoTags": [f"{self.A}:0.1.4"]},
            {"Id": "other", "RepoTags": ["mariadb:11.4"]},
            {"Id": "shared", "RepoTags": [f"{self.R}:0.1.2", "mi/otra:1.0.0"]},
            {"Id": "dangling", "RepoTags": ["<none>:<none>"], "RepoDigests": ["<none>@<none>"]},
        ]

    def test_selects_only_old_images_of_our_repos(self):
        ids = [i for i, _ in a.images_to_prune(self.images(), "cur", {self.R, self.A})]
        self.assertEqual(ids, ["old", "olddigest", "auto"])

    def test_only_stopped_containers_of_old_images(self):
        containers = [
            {"Id": "c1", "ImageID": "old", "State": "exited"},
            {"Id": "c2", "ImageID": "old", "State": "running"},
            {"Id": "c3", "ImageID": "cur", "State": "exited"},
            {"Id": "c4", "ImageID": "other", "State": "exited"},
            {"Id": "c5", "ImageID": "auto", "State": "dead"},
        ]
        self.assertEqual(a.stopped_containers_of(containers, {"old", "auto"}), ["c1", "c5"])

    def test_prune_skips_images_in_use(self):
        d = a.Docker(cfg())
        deleted = []

        def call(method, path, *args, **kw):
            if method == "GET" and path.endswith("/json") and path.startswith("/images/ghcr.io"):
                return {"Id": "cur"}
            if method == "GET" and path.startswith("/containers/json"):
                return [{"Id": "hist", "ImageID": "old", "State": "exited"},
                        {"Id": "live", "ImageID": "auto", "State": "running"}]
            if method == "GET":
                return self.images()
            if path == "/images/auto":
                raise a.HttpError(409, "image is being used by a stopped container")
            deleted.append(path)
        d.call = call
        removed = d.prune_images(f"{self.R}:0.1.6", {self.R, self.A})
        self.assertEqual(deleted, ["/containers/hist", "/images/old", "/images/olddigest"])
        self.assertIn(f"{self.R}:0.1.3", removed)


class ConfigTest(unittest.TestCase):
    def env(self, **kw):
        tok = tempfile.NamedTemporaryFile("w", delete=False)
        tok.write("secret\n"); tok.close()
        e = {"REPOS": "ivanamat/tech.ivanamat.es", "GITHUB_TOKEN_FILE": tok.name,
             "RUNNER_IMAGE": "ghcr.io/ivanamat/github-runner:0.1.0"}
        e.update(kw)
        return e

    def test_reads_token_from_file(self):
        self.assertEqual(a.Config.from_env(self.env()).token, "secret")

    def test_rejects_unpinned_image(self):
        with self.assertRaises(SystemExit):
            a.Config.from_env(self.env(RUNNER_IMAGE="ghcr.io/ivanamat/github-runner:latest"))

    def test_rejects_invalid_repos(self):
        with self.assertRaises(SystemExit):
            a.Config.from_env(self.env(REPOS="not a repo"))

    def test_runner_names_are_unique_and_safe(self):
        names = {a.runner_name("ivanamat/tech.ivanamat.es") for _ in range(50)}
        self.assertEqual(len(names), 50)
        self.assertTrue(all(n.startswith("amat-tech-ivanamat-es-") for n in names))


if __name__ == "__main__":
    unittest.main()
