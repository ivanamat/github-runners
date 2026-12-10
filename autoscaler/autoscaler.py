#!/usr/bin/env python3
"""Autoescalador de runners efímeros de GitHub Actions sobre Docker (R-07 a R-11).

Cada POLL_SECONDS:
  1. Cuenta, por repositorio, los jobs en cola que piden la etiqueta RUNNER_LABEL.
  2. Si hay más jobs en cola que runners propios arrancando o libres, crea runners hasta MAX_RUNNERS:
     pide a GitHub una configuración JIT (un solo uso, un solo job) y arranca un contenedor efímero
     (AutoRemove) con límites de CPU, memoria y procesos, sin capacidades ni acceso a Docker.
  3. Limpia: contenedores que superan MAX_JOB_SECONDS y runners registrados que ya no tienen contenedor.

Solo usa la biblioteca estándar. Habla con Docker a través del socket proxy (DOCKER_HOST, sin TLS
dentro de la red interna del stack) y con GitHub con un token de grano fino leído de un secreto.
"""
from __future__ import annotations

import json
import logging
import os
import re
import secrets
import signal
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field

LOG = logging.getLogger("autoscaler")
LABEL = "es.ivanamat.github-runner"
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


# --- Configuración ----------------------------------------------------------------------------------

@dataclass
class Config:
    repos: list[str]
    token: str
    runner_image: str
    runner_label: str = "amat"
    max_runners: int = 4
    poll_seconds: int = 15
    runner_cpus: float = 4.0
    runner_memory: int = 8 * 2**30
    runner_pids: int = 4096
    max_job_seconds: int = 6 * 3600
    prune_seconds: int = 6 * 3600
    prune_repos: list[str] = field(default_factory=lambda: ["ghcr.io/ivanamat/github-runner-autoscaler"])
    network: str = "github-runners-jobs"
    docker_host: str = "http://socket-proxy:2375"
    github_api: str = "https://api.github.com"
    extra_labels: list[str] = field(default_factory=lambda: ["self-hosted", "linux", "x64"])

    @classmethod
    def from_env(cls, env=os.environ) -> "Config":
        repos = [r.strip() for r in env.get("REPOS", "").split(",") if r.strip()]
        if not repos or not all(REPO_RE.match(r) for r in repos):
            raise SystemExit("REPOS debe ser una lista de owner/repo separada por comas")
        token_file = env.get("GITHUB_TOKEN_FILE", "/run/secrets/github_runner_token")
        try:
            token = open(token_file, encoding="utf-8").read().strip()
        except OSError as exc:
            raise SystemExit(f"No se puede leer el token ({token_file}): {exc.strerror}") from None
        if not token:
            raise SystemExit("El token está vacío")
        image = env.get("RUNNER_IMAGE", "")
        if "@sha256:" not in image and not re.search(r":\d+\.\d+\.\d+$", image):
            raise SystemExit("RUNNER_IMAGE debe fijar una versión SemVer o un digest")
        return cls(
            repos=repos,
            token=token,
            runner_image=image,
            runner_label=env.get("RUNNER_LABEL", "amat"),
            max_runners=int(env.get("MAX_RUNNERS", "4")),
            poll_seconds=int(env.get("POLL_SECONDS", "15")),
            runner_cpus=float(env.get("RUNNER_CPUS", "4")),
            runner_memory=int(float(env.get("RUNNER_MEMORY_GB", "8")) * 2**30),
            runner_pids=int(env.get("RUNNER_PIDS", "4096")),
            max_job_seconds=int(env.get("MAX_JOB_HOURS", "6")) * 3600,
            prune_seconds=int(float(env.get("PRUNE_HOURS", "6")) * 3600),
            prune_repos=[r.strip() for r in env.get(
                "PRUNE_EXTRA_REPOS", "ghcr.io/ivanamat/github-runner-autoscaler").split(",") if r.strip()],
            network=env.get("RUNNER_NETWORK", "github-runners-jobs"),
            docker_host=env.get("DOCKER_HOST", "http://socket-proxy:2375").replace("tcp://", "http://"),
        )


# --- Clientes HTTP ------------------------------------------------------------------------------------

class HttpError(Exception):
    def __init__(self, status: int, body: str):
        super().__init__(f"HTTP {status}: {body[:300]}")
        self.status = status


# Errores de una llamada a la API de GitHub (HTTP, red o respuesta inesperada).
GITHUB_ERRORS = (HttpError, urllib.error.URLError, OSError, KeyError, ValueError)


def _request(method: str, url: str, headers: dict, body=None, timeout: int = 30, raw: bool = False):
    data = None if body is None else json.dumps(body).encode()
    if data is not None:
        headers = {**headers, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = resp.read()
            if raw:
                return payload
            return json.loads(payload) if payload.strip() else None
    except urllib.error.HTTPError as exc:
        raise HttpError(exc.code, exc.read().decode(errors="replace")) from None


class GitHub:
    def __init__(self, cfg: Config):
        self.base = cfg.github_api
        self.headers = {
            "Authorization": f"Bearer {cfg.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "amat-github-runner-autoscaler",
        }

    def call(self, method: str, path: str, body=None):
        return _request(method, self.base + path, self.headers, body)

    def queued_jobs(self, repo: str, label: str) -> int:
        """Jobs en cola de `repo` que piden `label` (en ejecuciones en cola o en curso)."""
        count = 0
        for status in ("queued", "in_progress"):
            runs = self.call("GET", f"/repos/{repo}/actions/runs?status={status}&per_page=50")["workflow_runs"]
            for run in runs:
                jobs = self.call("GET", f"/repos/{repo}/actions/runs/{run['id']}/jobs?filter=latest&per_page=100")["jobs"]
                count += sum(1 for j in jobs if j["status"] == "queued" and label in j.get("labels", []))
        return count

    def jit_config(self, repo: str, name: str, labels: list[str]) -> str:
        res = self.call("POST", f"/repos/{repo}/actions/runners/generate-jitconfig",
                        {"name": name, "runner_group_id": 1, "labels": labels, "work_folder": "_work"})
        return res["encoded_jit_config"]

    def runners(self, repo: str) -> list[dict]:
        return self.call("GET", f"/repos/{repo}/actions/runners?per_page=100")["runners"]

    def delete_runner(self, repo: str, runner_id: int) -> None:
        self.call("DELETE", f"/repos/{repo}/actions/runners/{runner_id}")


class Docker:
    def __init__(self, cfg: Config):
        self.base = cfg.docker_host.rstrip("/")

    def call(self, method: str, path: str, body=None, timeout: int = 60, raw: bool = False):
        return _request(method, self.base + path, {"User-Agent": "amat-autoscaler"}, body, timeout, raw)

    def runner_containers(self) -> list[dict]:
        flt = urllib.parse.quote(json.dumps({"label": [f"{LABEL}=1"]}))
        return self.call("GET", f"/containers/json?all=1&filters={flt}")

    def ensure_network(self, name: str) -> None:
        flt = urllib.parse.quote(json.dumps({"name": [name]}))
        if any(n["Name"] == name for n in self.call("GET", f"/networks?filters={flt}")):
            return
        # Red bridge propia: salida a internet, sin comunicación entre contenedores (R-09).
        self.call("POST", "/networks/create", {
            "Name": name, "Driver": "bridge", "Labels": {LABEL: "1"},
            "Options": {"com.docker.network.bridge.enable_icc": "false"},
        })
        LOG.info("Red %s creada", name)

    def pull(self, image: str) -> None:
        """Descarga la imagen. Docker responde con un flujo de líneas JSON de progreso; un error llega
        como una línea con «error» aunque el código HTTP sea 200."""
        ref, tag = split_image(image)
        query = urllib.parse.urlencode({"fromImage": ref, "tag": tag})
        stream = self.call("POST", f"/images/create?{query}", timeout=3600, raw=True)
        for line in stream.decode(errors="replace").splitlines():
            if line.strip() and "error" in (msg := json.loads(line)):
                raise HttpError(500, str(msg["error"]))

    def run_runner(self, cfg: Config, repo: str, name: str, jit: str) -> str:
        body = {
            "Image": cfg.runner_image,
            "Cmd": ["./run.sh", "--jitconfig", jit],
            "Labels": {LABEL: "1", f"{LABEL}.repo": repo, f"{LABEL}.name": name},
            "Env": ["RUNNER_ALLOW_RUNASROOT=0"],
            "HostConfig": {
                "AutoRemove": True,
                "NanoCpus": int(cfg.runner_cpus * 1e9),
                "Memory": cfg.runner_memory,
                "PidsLimit": cfg.runner_pids,
                "NetworkMode": cfg.network,
                "CapDrop": ["ALL"],
                "SecurityOpt": ["no-new-privileges:true"],
                "Privileged": False,
                "ShmSize": 2 * 2**30,
            },
        }
        cid = self.call("POST", f"/containers/create?name={urllib.parse.quote(name)}", body)["Id"]
        self.call("POST", f"/containers/{cid}/start")
        return cid

    def prune_images(self, keep: str, repos: set[str]) -> list[str]:
        """Borra las imágenes de `repos` que no son `keep` ni las usa ningún contenedor (R-15)."""
        keep_id = self.call("GET", f"/images/{urllib.parse.quote(keep, safe='/:@')}/json")["Id"]
        candidates = images_to_prune(self.call("GET", "/images/json"), keep_id, repos)
        # Swarm guarda como historial los contenedores detenidos de versiones anteriores y Docker no
        # borra una imagen que use un contenedor, aunque esté parado: se quitan esos contenedores.
        for cid in stopped_containers_of(self.call("GET", "/containers/json?all=1"), {i for i, _ in candidates}):
            try:
                self.call("DELETE", f"/containers/{cid}")  # sin force: solo si sigue detenido
            except HttpError as exc:
                if exc.status not in (404, 409):
                    raise
        removed = []
        for image_id, refs in candidates:
            try:
                self.call("DELETE", f"/images/{image_id}")  # sin force: Docker protege las imágenes en uso
            except HttpError as exc:
                if exc.status in (404, 409):
                    continue
                raise
            removed.extend(refs)
        return removed

    def remove(self, cid: str) -> None:
        try:
            self.call("DELETE", f"/containers/{cid}?force=1")
        except HttpError as exc:
            if exc.status != 404:
                raise


# --- Lógica ---------------------------------------------------------------------------------------------

def split_image(image: str) -> tuple[str, str]:
    """«repo:tag» o «repo@sha256:…» → (repo, tag o digest) para la API de Docker."""
    if "@" in image:
        ref, digest = image.split("@", 1)
        return ref.rsplit(":", 1)[0] if ":" in ref.rsplit("/", 1)[-1] else ref, digest
    ref, _, tag = image.rpartition(":")
    return (ref, tag) if ref and "/" not in tag else (image, "latest")


def images_to_prune(images: list[dict], keep_id: str, repos: set[str]) -> list[tuple[str, list[str]]]:
    """Imágenes cuyas referencias son todas de `repos` y que no son la imagen `keep_id`.
    Las imágenes sin nombre o con alguna referencia de otro repositorio no se tocan."""
    out = []
    for img in images:
        refs = [r for r in (img.get("RepoTags") or []) + (img.get("RepoDigests") or [])
                if not r.startswith("<none>")]
        if img["Id"] == keep_id or not refs:
            continue
        if all(split_image(r)[0] in repos for r in refs):
            out.append((img["Id"], refs))
    return out


def stopped_containers_of(containers: list[dict], image_ids: set[str]) -> list[str]:
    """Contenedores detenidos que usan alguna de `image_ids`; nunca uno en marcha."""
    return [c["Id"] for c in containers
            if c.get("ImageID") in image_ids and c.get("State") in ("exited", "dead", "created")]


def runner_name(repo: str) -> str:
    short = re.sub(r"[^a-z0-9-]", "-", repo.split("/")[1].lower())[:30].strip("-")
    return f"amat-{short}-{secrets.token_hex(4)}"


def plan(queued: dict[str, int], starting: dict[str, int], total: int, max_runners: int) -> dict[str, int]:
    """Cuántos runners nuevos crear por repo: los jobs en cola que no cubren los que ya arrancan,
    sin pasar de max_runners en total. Reparte por turnos para que ningún repo acapare la capacidad."""
    need = {r: max(0, queued.get(r, 0) - starting.get(r, 0)) for r in queued}
    free = max(0, max_runners - total)
    out = {r: 0 for r in need}
    while free > 0 and any(need[r] > out[r] for r in need):
        for r in sorted(need):
            if free and need[r] > out[r]:
                out[r] += 1
                free -= 1
    return {r: n for r, n in out.items() if n}


class Autoscaler:
    def __init__(self, cfg: Config, gh: GitHub, docker: Docker, clock=time.time):
        self.cfg, self.gh, self.docker, self.clock = cfg, gh, docker, clock
        self.labels = [*cfg.extra_labels, cfg.runner_label]

    def _repo_state(self, repo: str, mine: list[dict]) -> tuple[int, int]:
        """Jobs en cola y contenedores arrancando de un repo; da de baja sus runners huérfanos."""
        queued = self.gh.queued_jobs(repo, self.cfg.runner_label)
        registered = {r["name"]: r for r in self.gh.runners(repo) if r["name"].startswith("amat-")}
        # Un contenedor «arrancando» todavía no ha tomado un job: no está ocupado en GitHub.
        starting = sum(1 for c in mine if not registered.get(c["Labels"].get(f"{LABEL}.name"), {}).get("busy", False))
        # Runners registrados sin contenedor (p. ej., tras un reinicio): se dan de baja.
        names = {c["Labels"].get(f"{LABEL}.name") for c in mine}
        for name, r in registered.items():
            if name not in names and r.get("status") == "offline":
                LOG.info("Dando de baja el runner huérfano %s de %s", name, repo)
                self.gh.delete_runner(repo, r["id"])
        return queued, starting

    def tick(self) -> dict[str, int]:
        containers = self.docker.runner_containers()
        now = self.clock()
        live = []
        for c in containers:
            age = now - c.get("Created", now)
            if c.get("State") != "running" or age > self.cfg.max_job_seconds:
                LOG.warning("Retirando %s (estado %s, %d s)", c["Labels"].get(f"{LABEL}.name"), c.get("State"), age)
                self.docker.remove(c["Id"])
            else:
                live.append(c)

        queued, starting = {}, {}
        for repo in self.cfg.repos:
            mine = [c for c in live if c["Labels"].get(f"{LABEL}.repo") == repo]
            try:
                queued[repo], starting[repo] = self._repo_state(repo, mine)
            except GITHUB_ERRORS as exc:
                # R-16: un repo con error (sin acceso, inexistente…) no bloquea a los demás.
                LOG.error("Error de GitHub en %s; se omite en este ciclo: %s", repo, exc)
                queued[repo], starting[repo] = 0, len(mine)

        created = plan(queued, starting, len(live), self.cfg.max_runners)
        for repo, n in created.items():
            for _ in range(n):
                name = runner_name(repo)
                try:
                    jit = self.gh.jit_config(repo, name, self.labels)
                except GITHUB_ERRORS as exc:
                    LOG.error("No se pudo registrar un runner en %s: %s", repo, exc)
                    break
                self.docker.run_runner(self.cfg, repo, name, jit)
                LOG.info("Runner %s creado para %s", name, repo)
        if any(queued.values()) or created:
            LOG.info("En cola %s · arrancando %s · activos %d · nuevos %s", queued, starting, len(live), created)
        return created


def main() -> None:
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"), stream=sys.stdout,
                        format="%(asctime)s %(levelname)s %(message)s")
    cfg = Config.from_env()
    gh, docker = GitHub(cfg), Docker(cfg)
    docker.ensure_network(cfg.network)
    LOG.info("Descargando %s…", cfg.runner_image)
    docker.pull(cfg.runner_image)
    LOG.info("Imagen lista")
    scaler = Autoscaler(cfg, gh, docker)
    prune_repos = {split_image(cfg.runner_image)[0], *cfg.prune_repos}
    next_prune = 0.0

    def prune() -> None:
        removed = docker.prune_images(cfg.runner_image, prune_repos)
        if removed:
            LOG.info("Imágenes antiguas borradas: %s", ", ".join(sorted(removed)))
    stop = False

    def _stop(*_):
        nonlocal stop
        stop = True
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    LOG.info("Autoescalador activo: %s, máximo %d runners, etiqueta «%s»", ", ".join(cfg.repos),
             cfg.max_runners, cfg.runner_label)
    while not stop:
        try:
            if cfg.prune_seconds > 0 and time.time() >= next_prune:
                next_prune = time.time() + cfg.prune_seconds
                prune()
            scaler.tick()
        except (HttpError, urllib.error.URLError, OSError, KeyError, ValueError) as exc:
            LOG.error("Error en el ciclo: %s", exc)
        for _ in range(cfg.poll_seconds):
            if stop:
                break
            time.sleep(1)
    LOG.info("Detenido")


if __name__ == "__main__":
    main()
