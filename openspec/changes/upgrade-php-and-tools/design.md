# Diseño

### R-17: PHP 8.4 desde el PPA de Ondřej Surý
- Ubuntu 24.04 (base de la imagen oficial del runner) solo trae PHP 8.3. El PPA `ondrej/php` es la
  fuente habitual de versiones nuevas de PHP para Ubuntu y la mantiene el empaquetador de PHP en
  Debian.
- La clave se descarga de `keyserver.ubuntu.com` y el build falla si su huella no es
  `B8DC7E53946656EFBCE4C1DD71DAEAAB4AD4CAB6` (la que publica Launchpad para el PPA). El repositorio
  se declara con `signed-by`, así que esa clave solo vale para él.
- Se instala `php8.4-*` con las mismas extensiones que tenía `php8.3-*`; `php` apunta a 8.4.

### R-18: actionlint y CHROME_PATH
- actionlint (1.7.12) se descarga de su release y se verifica con `actionlint_<versión>_checksums.txt`,
  como Trivy y gh.
- `CHROME_PATH` apuntaba a `/opt/ms-playwright/chromium`, que no existe (Playwright instala en
  `chromium-<build>/chrome-linux64/chrome`). El build crea `/usr/local/bin/chrome` enlazado a ese
  binario, y `CHROME_PATH` apunta ahí.
