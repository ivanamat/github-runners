## ADDED Requirements

### Requirement: Go y CGO
La imagen `github-runner` DEBE (MUST) incluir Go con `GOTOOLCHAIN=local` y el toolchain de C/C++ necesario para CGO, de modo que `go test -race` funcione sin instalar nada durante el job.

#### Scenario: Prueba con detector de carreras
- **WHEN** un job ejecuta `go test -race ./...` en un módulo con código CGO
- **THEN** compila y se ejecuta sin descargar un toolchain ni instalar paquetes

#### Scenario: Versión de Go
- **WHEN** un job ejecuta `go version`
- **THEN** responde la versión de la imagen oficial de Go usada para compilar gitleaks

### Requirement: PostgreSQL para tests
`start-postgres` DEBE (MUST) arrancar PostgreSQL 17 como el usuario `runner` en 127.0.0.1:`PG_PORT` (por defecto 5432) con la base de datos y el usuario de `PG_DATABASE`, `PG_USERNAME` y `PG_PASSWORD`, con datos en `$RUNNER_TEMP` y autenticación por contraseña.

#### Scenario: Tests con PostgreSQL
- **WHEN** un job ejecuta `start-postgres` y después los tests
- **THEN** los tests conectan a 127.0.0.1:5432 con esas credenciales

#### Scenario: Puerto ocupado
- **GIVEN** un entorno en la red del host (devbox) donde el 5432 está en uso
- **WHEN** un job ejecuta `PG_PORT=5433 start-postgres`
- **THEN** PostgreSQL escucha en 127.0.0.1:5433 sin tocar el servicio existente

#### Scenario: Datos efímeros
- **WHEN** el job termina
- **THEN** los datos desaparecen con el contenedor
