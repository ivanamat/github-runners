# Diseño

### R-01: Sin imagen para macOS
Xcode, SwiftUI y AppKit solo existen en macOS, y la licencia de Apple solo permite virtualizar macOS
en hardware de Apple. Los jobs de macOS siguen en GitHub, ejecutándose solo cuando cambia el código.

### R-02: Solo repos privados
En un repo público, una PR desde un fork puede ejecutar código en un runner autoalojado. Los repos
públicos tienen minutos ilimitados en GitHub, así que no lo necesitan.

### R-03: Imagen oficial como base
`ghcr.io/actions/actions-runner` fijada por digest: GitHub la mantiene y la actualiza; Dependabot
propone las nuevas versiones.

### R-04: Herramientas preinstaladas y verificadas
PHP 8.3 (Ubuntu 24.04), Composer, Node.js, MariaDB, Chromium de Playwright, Trivy, gitleaks, Semgrep,
ShellCheck y minisign, cada uno con su suma o firma comprobada. Los jobs no instalan nada.

### R-05: Sin sudo
Se elimina `sudo` de la imagen y el contenedor corre con `no-new-privileges` y sin capacidades. Lo que
haga falta se añade a la imagen con una versión nueva.

### R-06: MariaDB sin Docker
Los runners no tienen acceso a Docker, así que no hay `services:`. `start-mariadb` arranca MariaDB
como el usuario `runner` en 127.0.0.1:3306.

### R-07: Autoescalado con runners JIT
Cuenta personal: los runners se registran por repo. El autoescalador pide a GitHub una configuración
JIT por cada job en cola con la etiqueta `amat`. Esa configuración solo sirve para un runner y un
job, y el contenedor (`AutoRemove`) desaparece al acabar. Máximo `MAX_RUNNERS`, repartido por turnos
entre repos.

### R-08: Socket proxy
Solo `socket-proxy` monta el socket de Docker, en una red interna sin internet, y expone solo
contenedores, imágenes y redes. Riesgo aceptado: el autoescalador puede crear contenedores. Por eso
es código propio, sin dependencias, sin puertos expuestos y sin ejecutar nada de los jobs.

### R-09: Aislamiento de red
Los runners usan una red bridge propia sin comunicación entre contenedores ni acceso a las redes
overlay de otros stacks. **Pendiente:** el bridge permite llegar a los puertos publicados en el host;
bloquearlo exige reglas `DOCKER-USER` en el host, que se propondrán aparte.

### R-10: Límites
4 CPU, 8 GB de memoria y 4.096 procesos por runner, máximo 4 a la vez y 6 h por job (de 24 CPU y 118
GB del nodo).

### R-11: Limpieza
Se retiran los contenedores que superan el tiempo máximo y se dan de baja los runners `amat-*`
desconectados que ya no tienen contenedor.

### R-12: Convenciones
commitlint en el hook y en CI, Hadolint, ShellCheck, Trivy y tests del autoescalador sin red.

### R-13: Publicación
`scripts/release.sh X.Y.Z` crea la etiqueta. `release.yml` construye cada imagen, la analiza con
Trivy (falla con vulnerabilidades críticas que tengan corrección) y la publica en GHCR con la etiqueta
exacta, procedencia y SBOM.
