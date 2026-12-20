# runner-image Specification

## Purpose

Imagen del runner con las herramientas de los CI privados preinstaladas y verificadas, sin privilegios de root y con MariaDB local para los tests (R-03 a R-06).

## Requirements

### Requirement: Herramientas preinstaladas y verificadas
La imagen `github-runner` DEBE (MUST) partir de la imagen oficial del runner fijada por digest e incluir PHP 8.4, Composer, Node.js, MariaDB, Chromium (con `CHROME_PATH` apuntando a su binario), Trivy, gitleaks, Semgrep, ShellCheck y actionlint, cada uno verificado con su suma o su firma.

#### Scenario: Herramientas disponibles
- **WHEN** un job ejecuta `php -v`, `composer --version`, `node --version`, `trivy --version`, `gitleaks version` y `actionlint --version`
- **THEN** todos responden sin instalar nada y `php -v` indica la versión 8.4

#### Scenario: Chromium para Lighthouse
- **WHEN** un job ejecuta `"$CHROME_PATH" --version`
- **THEN** responde la versión de Chromium que instaló Playwright

### Requirement: Sin privilegios
Los jobs NO DEBEN (MUST NOT) poder obtener root: la imagen no incluye `sudo` y el contenedor corre sin capacidades y con `no-new-privileges`.

#### Scenario: Intento de sudo
- **WHEN** un job ejecuta `sudo id`
- **THEN** el comando no existe y el job sigue siendo el usuario `runner`

### Requirement: MariaDB para tests
`start-mariadb` DEBE (MUST) arrancar MariaDB como el usuario `runner` en 127.0.0.1:3306 con la base de datos y el usuario de `DB_DATABASE`, `DB_USERNAME` y `DB_PASSWORD`.

#### Scenario: Tests con base de datos
- **WHEN** un job ejecuta `start-mariadb` y después los tests
- **THEN** los tests conectan a 127.0.0.1:3306 con esas credenciales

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
