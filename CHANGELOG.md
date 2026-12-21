# Changelog

Cambios de las imágenes y del stack. Formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y versiones [SemVer](https://semver.org/lang/es/).

## [Unreleased]

### Fixed

- Aclaración de `start-postgres`: `devbox` no usa la red del host; `PG_PORT` sirve para cualquier entorno con el 5432 ocupado (la nota de la 0.6.1 decía lo contrario).

## [0.6.1] - 2026-12-21

### Fixed

- `start-postgres`: variable `PG_PORT` (devbox usa la red del host y el 5432 lo ocupa el PostgreSQL de Portainer; allí `PG_PORT=5433`).

## [0.6.0] - 2026-12-21

### Added

- Imagen del runner: Go (con `GOTOOLCHAIN=local`), toolchain de C/C++ para CGO (`go test -race`) y PostgreSQL 17 de PGDG con `start-postgres` para tests (cambio `add-go-cgo-and-postgres`, R-22 y R-23).

## [0.5.0] - 2026-12-20

### Changed

- Imagen del runner: GitHub Actions runner 2.339.1 (antes 2.338.2) y base de Go 1.27.5 actualizada para compilar gitleaks.

### Removed

- Chromium de Playwright 1.65.2: tech y brand ya usan 1.66.1 (cambio `remove-old-playwright-browser`, R-21).

## [0.4.0] - 2026-12-20

### Added

- La imagen del runner incluye el Chromium de Playwright 1.66.1 junto al de 1.65.2, para que cada repo se actualice por
  separado. `CHROME_PATH` apunta al más reciente (cambio `upgrade-playwright-browsers`, R-20).

## [0.3.0] - 2026-12-12

### Added

- `devbox push --with-git`: envía también el historial de Git como `git bundle` y reconstruye el
  repo en el contenedor (misma rama, `origin/*`, etiquetas y cambios sin confirmar), sin hooks,
  configuración local ni credenciales (cambio `add-devbox-git-history`, R-19).

### Changed

- La imagen del autoescalador pasa a Python 3.15.3 (`python:3.15.3-slim-trixie`), que corrige
  `certifi` (CVE-2026-144304, crítica). La 3.15.0 que propuso Dependabot hacía fallar el análisis de
  Trivy.
- Un 413 del proxy de Portainer muestra el tamaño enviado y cómo subir el límite
  (`client_max_body_size`), en lugar del HTML de nginx.

## [0.2.0] - 2026-12-10

### Changed

- La imagen del runner pasa a PHP 8.4 (PPA ondrej/php con la clave verificada por huella).

### Added

- actionlint 1.7.12 en la imagen del runner, verificado con su suma.

### Fixed

- `CHROME_PATH` apunta al Chromium de Playwright (`/usr/local/bin/chrome`); antes apuntaba a una
  ruta inexistente.

## [0.1.8] - 2026-12-10

### Fixed

- Un repo de `REPOS` con error en la API de GitHub (por ejemplo, sin acceso del token) hacía fallar
  el ciclo entero y dejaba sin runners a los demás. Ahora el error se aísla y se registra con el
  nombre del repo (cambio `isolate-repo-errors`, R-16).
- `devbox push` envía el tar comprimido con gzip: sin comprimir, un proyecto de más de 1 MB superaba
  el límite del proxy de Portainer (413).

## [0.1.7] - 2026-12-10

### Fixed

- La limpieza no borraba las imágenes que Swarm conserva en su historial de contenedores detenidos.
  Ahora quita antes esos contenedores detenidos (nunca uno en marcha).

## [0.1.6] - 2026-12-10

### Added

- El autoescalador borra las imágenes antiguas del runner y del autoescalador que no se usan, al
  arrancar y cada 6 horas (`PRUNE_HOURS`; cambio `prune-old-images`).

### Added

- Entorno de desarrollo remoto: stack `dev-tools` y `scripts/devbox` para copiar el código, ejecutar
  órdenes y traer archivos sin instalar herramientas en el Mac (cambio `add-dev-environment`).

## [0.1.5] - 2026-12-09

### Added

- Probado en producción: el stack `github-runner` ejecuta los jobs de `tech.ivanamat.es` y deja de
  consumir minutos de GitHub.

- GitHub CLI (`gh`) 2.106.1 en la imagen del runner, para los jobs que publican releases.

## [0.1.4] - 2026-12-09

### Fixed

- El autoescalador se detenía al descargar la imagen del runner: la respuesta de Docker es un flujo
  de líneas JSON. Ahora se lee línea a línea y los errores de descarga se detectan.

## [0.1.3] - 2026-12-09

### Fixed

- Vulnerabilidades críticas en la imagen del runner: gitleaks se compila con un Go actual y se
  elimina el `npm` interno del Node 20 del runner, que no se usa.

### Added

- El CI analiza las dos imágenes con Trivy antes de publicar ninguna versión.

### Notas

- Primera versión con la imagen `github-runner` publicada: en 0.1.0, 0.1.1 y 0.1.2 solo se
  publicó el autoescalador.

## [0.1.2] - 2026-12-09

### Fixed

- La imagen `github-runner` no se construía: la desinstalación de `sudo` necesita
  `SUDO_FORCE_REMOVE=yes`.
- La imagen `github-runner-autoscaler` 0.1.0 y 0.1.1 no arrancaba: `/app` quedaba sin permiso de
  acceso.

### Added

- El CI construye las dos imágenes y las prueba antes de publicar ninguna versión.

## [0.1.1] - 2026-12-09

### Fixed

- La imagen `github-runner` no se construía: faltaba `libatomic1`, que necesita Node.js 26.

## [0.1.0] - 2026-12-09

### Added

- Imagen `github-runner`: runner efímero oficial de GitHub con PHP 8.3, Composer, Node.js, MariaDB,
  Chromium, Trivy, gitleaks, Semgrep y ShellCheck, sin sudo (cambio `bootstrap-runners`).
- Imagen `github-runner-autoscaler`: crea un runner JIT por cada job en cola de los repos configurados,
  con límites de CPU, memoria y procesos, y limpia los runners huérfanos.
- Stack de Swarm `github-runner` para Portainer, con socket proxy restringido y redes aisladas.
