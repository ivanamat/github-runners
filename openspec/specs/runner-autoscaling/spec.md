# runner-autoscaling Specification

## Purpose

Crear un runner efímero y aislado por cada job en cola de los repos privados configurados, sin pasar del máximo de runners, y limpiar los contenedores y registros que queden (R-07 a R-11).

## Requirements

### Requirement: Un runner efímero por job
Por cada job en cola que pida la etiqueta `amat` en un repo configurado, el autoescalador DEBE (MUST) crear un runner con configuración JIT de un solo uso, que se borra al terminar el job, sin superar `MAX_RUNNERS` en total.

#### Scenario: Dos jobs en cola
- **GIVEN** no hay runners activos y `MAX_RUNNERS` es 4
- **WHEN** hay dos jobs en cola con `runs-on: [self-hosted, amat]`
- **THEN** se crean dos runners y, al terminar sus jobs, sus contenedores desaparecen

#### Scenario: Límite alcanzado
- **WHEN** hay diez jobs en cola
- **THEN** nunca hay más de cuatro runners a la vez

### Requirement: Aislamiento
Los runners NO DEBEN (MUST NOT) tener acceso al socket de Docker ni a las redes de otros stacks, y DEBEN (MUST) tener límites de CPU, memoria y procesos.

#### Scenario: Inspección de un runner
- **WHEN** se inspecciona un contenedor runner
- **THEN** no monta `/var/run/docker.sock`, está en la red `github-runners-jobs`, tiene `CapDrop: ALL` y límites de recursos

### Requirement: Limpieza
El autoescalador DEBE (MUST) retirar los contenedores que superen el tiempo máximo de job y dar de baja los runners `amat-*` desconectados sin contenedor.

#### Scenario: Runner huérfano
- **WHEN** GitHub lista un runner `amat-*` desconectado sin contenedor
- **THEN** el autoescalador lo da de baja en el siguiente ciclo

### Requirement: Limpieza de imágenes antiguas
El autoescalador DEBE (MUST) borrar, al arrancar y cada `PRUNE_HOURS`, las imágenes de sus propios repositorios distintas de la configurada que no use ningún contenedor en marcha, quitando antes los contenedores detenidos que las usan, y NO DEBE (MUST NOT) borrar imágenes de otros repositorios ni imágenes sin nombre.

#### Scenario: Versión nueva desplegada
- **GIVEN** en el servidor están `github-runner:0.1.5` y `github-runner:0.1.6`, y `RUNNER_IMAGE` es la `0.1.6`
- **WHEN** arranca el autoescalador
- **THEN** borra la `0.1.5` y conserva la `0.1.6`

#### Scenario: Imagen de otro stack
- **WHEN** el servidor tiene `mariadb:11.4`
- **THEN** el autoescalador no la toca

#### Scenario: Imagen en uso
- **WHEN** un contenedor en marcha usa una imagen antigua
- **THEN** ni el contenedor ni la imagen se borran, y se vuelve a intentar en la siguiente limpieza

#### Scenario: Historial de Swarm
- **GIVEN** Swarm conserva detenido el contenedor de `dev-tools` con `github-runner:0.1.5`
- **WHEN** se ejecuta la limpieza con `RUNNER_IMAGE` en la `0.1.6`
- **THEN** se quita ese contenedor detenido y después se borra la imagen `0.1.5`

### Requirement: Fallos aislados por repo
Un error de la API de GitHub en un repo de `REPOS` (sin permisos, inexistente o caído) NO DEBE (MUST NOT) impedir que el autoescalador cree runners para los demás repos en el mismo ciclo. El error DEBE (MUST) registrarse con el nombre del repo.

#### Scenario: Repo sin acceso
- **GIVEN** el token no tiene acceso a uno de los repos de `REPOS` y otro repo tiene un job en cola
- **WHEN** se ejecuta un ciclo
- **THEN** se crea el runner del otro repo y el registro nombra el repo con error
