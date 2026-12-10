## MODIFIED Requirements

### Requirement: Herramientas preinstaladas y verificadas
La imagen `github-runner` DEBE (MUST) partir de la imagen oficial del runner fijada por digest e incluir PHP 8.4, Composer, Node.js, MariaDB, Chromium (con `CHROME_PATH` apuntando a su binario), Trivy, gitleaks, Semgrep, ShellCheck y actionlint, cada uno verificado con su suma o su firma.

#### Scenario: Herramientas disponibles
- **WHEN** un job ejecuta `php -v`, `composer --version`, `node --version`, `trivy --version`, `gitleaks version` y `actionlint --version`
- **THEN** todos responden sin instalar nada y `php -v` indica la versión 8.4

#### Scenario: Chromium para Lighthouse
- **WHEN** un job ejecuta `"$CHROME_PATH" --version`
- **THEN** responde la versión de Chromium que instaló Playwright
