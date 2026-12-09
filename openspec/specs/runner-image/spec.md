# runner-image Specification

## Purpose

Imagen del runner con las herramientas de los CI privados preinstaladas y verificadas, sin privilegios de root y con MariaDB local para los tests (R-03 a R-06).

## Requirements

### Requirement: Herramientas preinstaladas y verificadas
La imagen `github-runner` DEBE (MUST) partir de la imagen oficial del runner fijada por digest e incluir PHP 8.3, Composer, Node.js, MariaDB, Chromium, Trivy, gitleaks, Semgrep y ShellCheck, cada uno verificado con su suma o su firma.

#### Scenario: Herramientas disponibles
- **WHEN** un job ejecuta `php -v`, `composer --version`, `node --version`, `trivy --version` y `gitleaks version`
- **THEN** todos responden sin instalar nada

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
