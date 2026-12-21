## Context

Los runners son contenedores en la red bridge `github-runners-jobs`, sin acceso a Docker ni a las redes de otros stacks (R-09).
Para MariaDB ya se resolvió con un servidor local por job (`start-mariadb`, R-06).

## Decisions

### R-22: Go y CGO en la imagen
- Go se copia de la etapa `golang:1.27.5-trixie` (ya fijada por digest para compilar gitleaks), con `GOTOOLCHAIN=local` y sin
  descargas de toolchains durante los jobs. Así Go y el de gitleaks suben juntos.
- CGO con `build-essential` y `pkg-config` de Ubuntu 24.04 (`gcc`, `g++`, `make`, `libc6-dev`). `go test -race` funciona.
- Alternativa descartada: instalar Go con `actions/setup-go` en cada job. Sigue siendo posible, pero cada job lo descarga y los
  proyectos pierden un entorno idéntico al de `devbox`.

### R-23: PostgreSQL local por job, no un servicio de red
- PostgreSQL 17 (la versión de Post Generator y de producción) del repositorio PGDG; Ubuntu 24.04 solo trae la 16. La clave se
  descarga y se comprueba por su huella (B97B0AFC AA1A47F0 44F244A0 7FCC7D46 ACCC4CF8) y solo vale para ese repositorio.
- `create_main_cluster = false`: el paquete no crea ningún clúster; `start-postgres` hace `initdb` como `runner`, con
  autenticación `scram-sha-256` y datos en `$RUNNER_TEMP`.
- Alternativa descartada: conectar los runners al PostgreSQL de Portainer. Rompería el aislamiento de R-09 y los tests
  compartirían datos entre jobs y repos.

### Orden de despliegue
1. Publicar la imagen (0.6.0) y actualizar solo `dev-tools`; probar Go, CGO y PostgreSQL en `devbox`.
2. Actualizar `github-runner` sin jobs en marcha y repetir el CI de SpecLab con `-race` y PostgreSQL.

Vuelta atrás: la etiqueta `0.5.0` en ambos stacks.

### Riesgos
- Imagen mayor: se vigila el tiempo de arranque del runner.
- Trivy con críticas nuevas del compilador o PostgreSQL: el CI de la imagen lo detiene antes de publicar.
