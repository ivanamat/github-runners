## MODIFIED Requirements

### Requirement: Navegadores de las versiones de Playwright en uso
La imagen `github-runner` DEBE (MUST) incluir el Chromium de cada versión de Playwright declarada en el Dockerfile, y `CHROME_PATH` DEBE (MUST) apuntar al de la más reciente. Una versión NO DEBE (MUST NOT) retirarse mientras la use `main` o una pull request abierta de un repo privado.

#### Scenario: Repo sin actualizar
- **GIVEN** un repo con la versión anterior de Playwright en `main`
- **WHEN** su CI ejecuta las pruebas de navegador con la imagen nueva
- **THEN** encuentra su Chromium sin instalar nada

#### Scenario: Repo actualizado
- **GIVEN** un repo con la versión más reciente declarada
- **WHEN** su CI ejecuta las pruebas de navegador
- **THEN** encuentra su Chromium sin instalar nada

#### Scenario: Transición terminada
- **GIVEN** que ni `main` ni las pull requests abiertas de los repos privados usan una versión
- **WHEN** se publica la siguiente imagen sin esa versión en el Dockerfile
- **THEN** la imagen solo contiene los Chromium de las versiones declaradas
