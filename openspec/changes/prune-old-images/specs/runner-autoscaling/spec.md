## ADDED Requirements

### Requirement: Limpieza de imágenes antiguas
El autoescalador DEBE (MUST) borrar, al arrancar y cada `PRUNE_HOURS`, las imágenes de sus propios repositorios distintas de la configurada que no use ningún contenedor, y NO DEBE (MUST NOT) borrar imágenes de otros repositorios ni imágenes sin nombre.

#### Scenario: Versión nueva desplegada
- **GIVEN** en el servidor están `github-runner:0.1.5` y `github-runner:0.1.6`, y `RUNNER_IMAGE` es la `0.1.6`
- **WHEN** arranca el autoescalador
- **THEN** borra la `0.1.5` y conserva la `0.1.6`

#### Scenario: Imagen de otro stack
- **WHEN** el servidor tiene `mariadb:11.4`
- **THEN** el autoescalador no la toca

#### Scenario: Imagen en uso
- **WHEN** un contenedor, aunque esté detenido, usa una imagen antigua
- **THEN** no se borra y se vuelve a intentar en la siguiente limpieza
