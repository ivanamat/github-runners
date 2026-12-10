## Why

El 10 de diciembre de 2026, al añadir `ivanamat/brand` a `REPOS` sin que el token de GitHub tuviera
acceso a ese repo, la API devolvió 404 y falló el ciclo entero del autoescalador: ningún repo recibió
runners hasta que se quitó `brand` de la lista. Un repo mal configurado no debe dejar sin runners a
los demás.

## What Changes

- El autoescalador consulta y crea runners repo a repo: un error en uno se registra con el nombre del
  repo y no impide atender a los demás en ese mismo ciclo.
- Versión 0.1.8 del autoescalador.

## Capabilities

### New Capabilities
<!-- Ninguna. -->

### Modified Capabilities
- `runner-autoscaling`: nuevo requisito de fallos aislados por repo.

## Impact

- `autoscaler/autoscaler.py` (`Autoscaler.tick`) y sus tests.
- Stack `github-runner`: `AUTOSCALER_VERSION` 0.1.8.
