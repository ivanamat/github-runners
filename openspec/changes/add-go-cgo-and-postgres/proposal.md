## Why

SpecLab (Go, con detector de carreras y PostgreSQL opcional) no puede compilar ni probarse completo en los runners:
`go test -race` exige CGO y la imagen no trae Go, ni compilador de C, ni PostgreSQL para tests. Hoy hay que descargar Go en cada
job y no se prueba el soporte de PostgreSQL.

## What Changes

- La imagen `github-runner` incluye Go (copiado de la imagen oficial ya fijada por digest), el toolchain de C/C++ para CGO
  (`build-essential`, `pkg-config`) y PostgreSQL 17 del repositorio oficial PGDG, con la clave verificada por su huella.
- Nuevo `start-postgres`, análogo a `start-mariadb`: arranca PostgreSQL como `runner` en 127.0.0.1:5432 con datos en `$RUNNER_TEMP`.
- La prueba de humo del CI comprueba Go, CGO con `-race` y PostgreSQL.
- `devbox` (stack `dev-tools`) usa la misma imagen y gana las mismas herramientas.

## Capabilities

### New Capabilities

(ninguna)

### Modified Capabilities

- `runner-image`: añade los requisitos de Go con CGO y de PostgreSQL para tests.

## Impact

- Imagen más grande (compilador y servidor PostgreSQL); sin cambios en privilegios: sigue sin `sudo`.
- Publica una versión MINOR (0.6.0) y actualiza los stacks `github-runner` y `dev-tools`.
- Exclusiones: el servicio PostgreSQL de Portainer (vive fuera de este repo, en el stack de SpecLab) y cualquier ruta de red
  desde los runners hacia otros stacks.
