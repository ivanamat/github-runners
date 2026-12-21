# github-runners

Runners autoalojados y **efímeros** de GitHub Actions para los repositorios privados de Iván Amat,
con **autoescalado** sobre Docker Swarm (Portainer).

- **`ghcr.io/ivanamat/github-runner`**: imagen oficial del runner de GitHub (Ubuntu 24.04) con PHP 8.4,
  Composer, Node.js, Go (con CGO y `-race`), MariaDB, PostgreSQL 17, Chromium (Playwright), Trivy, gitleaks, Semgrep,
  ShellCheck, minisign y GitHub CLI.
  Sin `sudo`: los jobs no pueden ser root.
- **`ghcr.io/ivanamat/github-runner-autoscaler`**: cada 15 s mira los jobs en cola que piden la
  etiqueta `amat` y crea un runner por job con un registro **JIT** de un solo uso. El contenedor se
  borra al terminar el job.
- **`stack/github-runner.yml`**: stack de Swarm para Portainer.

## Cómo funciona

```mermaid
flowchart LR
  gh[GitHub<br/>jobs en cola con «amat»] -- API --> as[autoscaler]
  as -- solo contenedores,<br/>imágenes y redes --> sp[socket-proxy]
  sp --> docker[(Docker)]
  docker --> r1[runner efímero<br/>1 job]
  docker --> r2[runner efímero<br/>1 job]
  r1 -- JIT --> gh
  r2 -- JIT --> gh
```

## Uso en un workflow

```yaml
jobs:
  test:
    runs-on: [self-hosted, amat]
    steps:
      - uses: actions/checkout@<sha>
      - run: start-mariadb   # MariaDB en 127.0.0.1:3306 (DB_DATABASE, DB_USERNAME, DB_PASSWORD)
      - run: start-postgres  # PostgreSQL en 127.0.0.1:5432 (PG_DATABASE, PG_USERNAME, PG_PASSWORD, PG_PORT)
      - run: composer install && vendor/bin/pest
```

## Entorno de desarrollo remoto (`devbox`)

El stack `dev-tools` (`stack/dev-tools.yml`) es un contenedor con la misma imagen que los runners, para
compilar y probar sin instalar nada en el Mac. Se usa con `scripts/devbox`, a través de la API de
Portainer (clave en `~/.config/portainer-token`):

```sh
devbox push                                    # copia el repo actual (lo que Git no ignora)
devbox push --with-git                         # y además su historial de Git (R-19)
devbox exec --cwd tech.ivanamat.es -- composer install
devbox exec --cwd tech.ivanamat.es -- vendor/bin/pest
devbox pull tech.ivanamat.es/src/composer.lock .
```

Sin puertos ni acceso a Docker; `~/work` se borra al reiniciar el contenedor.

`--with-git` hace falta para lo que lee el historial (commitlint por rango, firmas y autoría de los
commits, gitleaks sobre commits). Envía un `git bundle` con todas las referencias (ramas, etiquetas y
`origin/*`) y reconstruye el repo en la misma rama, con lo no confirmado como cambios del árbol de
trabajo. No viajan hooks, configuración local ni credenciales, así que en el contenedor no se puede
hacer `fetch` ni `push`. El proxy de Portainer admite peticiones grandes; si devolviera un 413,
devbox lo explica en el error.

## Seguridad

- **Solo repos privados.** Un repo público nunca debe usar estos runners: una PR desde un fork
  ejecutaría código en el servidor (R-02).
- **Runners efímeros, sin root, sin capacidades** (`CapDrop: ALL`, `no-new-privileges`), con límites de
  CPU, memoria y procesos, sin acceso a Docker y en una red bridge propia sin comunicación entre
  contenedores.
- **El socket de Docker** solo lo ve `socket-proxy`, en una red interna sin internet, y solo expone
  contenedores, imágenes y redes. Quien controle el autoescalador puede crear contenedores en el host:
  por eso el autoescalador no expone puertos ni ejecuta código de los jobs (R-08).
- **Token de GitHub** de grano fino, limitado a los repos de `REPOS`, con *Administration: read and
  write* y *Actions: read*, guardado como secreto de Swarm `github_runner_token`.

## Desplegar en Portainer

1. Crear el secreto de Swarm `github_runner_token` con el token.
2. Crear el stack `github-runner` con `stack/github-runner.yml`.
3. Variables opcionales: `REPOS`, `MAX_RUNNERS` (4), `RUNNER_CPUS` (4), `RUNNER_MEMORY_GB` (8),
   `RUNNER_VERSION` y `AUTOSCALER_VERSION`.

El autoescalador borra al arrancar y cada 6 horas las imágenes antiguas del runner y del
autoescalador que no usa ningún contenedor (`PRUNE_HOURS`, `0` para desactivarlo). No toca imágenes
de otros repositorios.

## Publicar una versión

`scripts/release.sh X.Y.Z` (SemVer, Conventional Commits comprobados). El workflow `release.yml`
construye las dos imágenes, las analiza con Trivy y las publica en GHCR con la etiqueta `X.Y.Z`.

## Limitaciones

- **macOS:** no hay imagen para compilar aplicaciones de macOS. Xcode y los frameworks de Apple solo
  funcionan en macOS, y la licencia de Apple solo permite virtualizarlo en hardware de Apple.
- **Cuenta personal:** GitHub registra los runners por repositorio; el autoescalador los crea en el
  repo de cada job.

---

© Iván Amat. Todos los derechos reservados.
