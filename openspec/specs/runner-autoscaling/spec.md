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
