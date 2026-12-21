# gitleaks compilado desde su código con un Go actual: el binario oficial 8.30.1 usa Go 1.24.11, que
# tiene una vulnerabilidad crítica en crypto/tls (CVE-2025-68121). La base de datos de sumas de Go
# (sum.golang.org) verifica el código descargado.
FROM golang:1.27.5-trixie@sha256:9e90ede802d84ae4c908cea5ebd9751386bd5c925d94e51c45b38844341e4e50 AS gitleaks
ARG GITLEAKS_VERSION=8.30.1
RUN CGO_ENABLED=0 GOTOOLCHAIN=local go install -trimpath \
      -ldflags "-s -w -X=github.com/zricethezav/gitleaks/v8/version.Version=v${GITLEAKS_VERSION}" \
      "github.com/zricethezav/gitleaks/v8@v${GITLEAKS_VERSION}"

# Imagen del runner efímero de GitHub Actions (R-03, R-04).
# Base: imagen oficial de GitHub (Ubuntu 24.04, usuario «runner»), fijada por digest.
# Herramientas preinstaladas para no instalar nada durante los jobs (y sin sudo: R-05).
FROM ghcr.io/actions/actions-runner:2.339.1@sha256:c42d2486c3e48af611257202bf1616cceaa916d5b56d5a1c84a5a138d206e84f

ARG NODE_VERSION=26.15.0
ARG COMPOSER_VERSION=2.11.4
ARG TRIVY_VERSION=0.77.0
ARG SEMGREP_VERSION=1.188.0
# Versiones de Playwright que usan los repos, de menor a mayor: cada una necesita su Chromium (R-20, R-21).
ARG PLAYWRIGHT_VERSIONS="1.66.1"
ARG GH_VERSION=2.106.1
ARG POSTGRES_MAJOR=17
# Huella de la clave del repositorio PGDG (apt.postgresql.org) según postgresql.org (R-23).
ARG PGDG_FINGERPRINT=B97B0AFCAA1A47F044F244A07FCC7D46ACCC4CF8
ARG ACTIONLINT_VERSION=1.7.12
# Huella de la clave del PPA ondrej/php según Launchpad (R-17).
ARG ONDREJ_PHP_FINGERPRINT=B8DC7E53946656EFBCE4C1DD71DAEAAB4AD4CAB6

USER root
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
ENV DEBIAN_FRONTEND=noninteractive \
    PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright

# Paquetes de Ubuntu: MariaDB, utilidades y ShellCheck.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl git jq unzip zip rsync xz-utils gnupg libatomic1 python3 python3-venv \
      mariadb-server mariadb-client shellcheck minisign build-essential pkg-config \
 && rm -rf /var/lib/apt/lists/*

# PostgreSQL del repositorio oficial PGDG (Ubuntu 24.04 solo trae la 16). La clave se comprueba por su huella y
# solo vale para ese repositorio (signed-by). Sin clúster por defecto: start-postgres hace initdb en cada job (R-23).
RUN curl -fsSL https://www.postgresql.org/media/keys/ACCC4CF8.asc -o /tmp/pgdg.asc \
 && gpg --batch --show-keys --with-colons /tmp/pgdg.asc | awk -F: '$1=="fpr"{print $10; exit}' | grep -qx "$PGDG_FINGERPRINT" \
 && gpg --batch --dearmor -o /usr/share/keyrings/pgdg.gpg /tmp/pgdg.asc && rm /tmp/pgdg.asc \
 && echo "deb [signed-by=/usr/share/keyrings/pgdg.gpg] https://apt.postgresql.org/pub/repos/apt noble-pgdg main" \
      > /etc/apt/sources.list.d/pgdg.list \
 && apt-get update \
 && mkdir -p /etc/postgresql-common && echo "create_main_cluster = false" > /etc/postgresql-common/createcluster.conf \
 && apt-get install -y --no-install-recommends "postgresql-${POSTGRES_MAJOR}" "postgresql-client-${POSTGRES_MAJOR}" \
 && rm -rf /var/lib/apt/lists/* \
 && "/usr/lib/postgresql/${POSTGRES_MAJOR}/bin/postgres" --version | grep -q " ${POSTGRES_MAJOR}\\."

# PHP 8.4 con las extensiones de Laravel, del PPA ondrej/php (Ubuntu 24.04 solo trae 8.3). La clave
# se comprueba por su huella y solo vale para ese repositorio (signed-by), R-17.
RUN curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x${ONDREJ_PHP_FINGERPRINT}" -o /tmp/ondrej.asc \
 && gpg --batch --show-keys --with-colons /tmp/ondrej.asc | awk -F: '$1=="fpr"{print $10; exit}' | grep -qx "$ONDREJ_PHP_FINGERPRINT" \
 && gpg --batch --dearmor -o /usr/share/keyrings/ondrej-php.gpg /tmp/ondrej.asc && rm /tmp/ondrej.asc \
 && echo "deb [signed-by=/usr/share/keyrings/ondrej-php.gpg] https://ppa.launchpadcontent.net/ondrej/php/ubuntu noble main" \
      > /etc/apt/sources.list.d/ondrej-php.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      php8.4-cli php8.4-mbstring php8.4-intl php8.4-mysql php8.4-sqlite3 php8.4-gd php8.4-zip \
      php8.4-xml php8.4-curl php8.4-bcmath \
 && rm -rf /var/lib/apt/lists/* \
 && php -v | grep -q '^PHP 8\.4\.'

# Node.js (tarball oficial verificado con SHASUMS256.txt).
WORKDIR /tmp
RUN file="node-v${NODE_VERSION}-linux-x64.tar.xz" \
 && curl -fsSLO "https://nodejs.org/dist/v${NODE_VERSION}/${file}" \
 && curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/SHASUMS256.txt" | grep " ${file}\$" | sha256sum -c - \
 && tar -xJf "$file" -C /usr/local --strip-components=1 --no-same-owner \
 && rm "$file" && node --version

# Composer (phar oficial verificado con su .sha256sum).
RUN curl -fsSL "https://getcomposer.org/download/${COMPOSER_VERSION}/composer.phar" -o /usr/local/bin/composer \
 && echo "$(curl -fsSL "https://getcomposer.org/download/${COMPOSER_VERSION}/composer.phar.sha256sum" | cut -d' ' -f1)  /usr/local/bin/composer" | sha256sum -c - \
 && chmod 755 /usr/local/bin/composer && composer --version

# GitHub CLI (releases, artefactos y API desde los jobs), verificado con su checksum.
RUN f="gh_${GH_VERSION}_linux_amd64.tar.gz" \
 && curl -fsSLO "https://github.com/cli/cli/releases/download/v${GH_VERSION}/${f}" \
 && curl -fsSL "https://github.com/cli/cli/releases/download/v${GH_VERSION}/gh_${GH_VERSION}_checksums.txt" | grep " ${f}$" | sha256sum -c - \
 && tar -xzf "$f" --strip-components=2 -C /usr/local/bin "gh_${GH_VERSION}_linux_amd64/bin/gh" && rm "$f"

# Trivy (binario oficial verificado con su checksum) y gitleaks (compilado arriba).
RUN f="trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" \
 && curl -fsSLO "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/${f}" \
 && curl -fsSL "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_checksums.txt" | grep " ${f}\$" | sha256sum -c - \
 && tar -xzf "$f" -C /usr/local/bin trivy && rm "$f"
COPY --from=gitleaks /go/bin/gitleaks /usr/local/bin/gitleaks

# actionlint (binario oficial verificado con su checksum), R-18.
RUN f="actionlint_${ACTIONLINT_VERSION}_linux_amd64.tar.gz" \
 && curl -fsSLO "https://github.com/rhysd/actionlint/releases/download/v${ACTIONLINT_VERSION}/${f}" \
 && curl -fsSL "https://github.com/rhysd/actionlint/releases/download/v${ACTIONLINT_VERSION}/actionlint_${ACTIONLINT_VERSION}_checksums.txt" | grep " ${f}\$" | sha256sum -c - \
 && tar -xzf "$f" -C /usr/local/bin actionlint && rm "$f"

# El Node 20 interno del runner solo se usa para ejecutar acciones; su npm, nunca. Se elimina porque
# arrastra dependencias vulnerables (cross-spawn, tar).
RUN rm -rf /home/runner/externals/node*/lib/node_modules/npm /home/runner/externals/node*/lib/node_modules/corepack \
      /home/runner/externals/node*/bin/npm /home/runner/externals/node*/bin/npx /home/runner/externals/node*/bin/corepack

# Semgrep en su propio entorno virtual, con versión fija.
RUN python3 -m venv /opt/semgrep \
 && /opt/semgrep/bin/pip install --no-cache-dir "semgrep==${SEMGREP_VERSION}" \
 && ln -s /opt/semgrep/bin/semgrep /usr/local/bin/semgrep

# Chromium de Playwright y sus dependencias (pruebas de navegador, axe-core y Lighthouse CI).
# /usr/local/bin/chrome enlaza al binario real del más reciente para CHROME_PATH (R-18, R-20).
# PLAYWRIGHT_SKIP_BROWSER_GC: al instalar una versión, Playwright no borra los navegadores de las demás.
RUN export PLAYWRIGHT_SKIP_BROWSER_GC=1 \
 && for version in $PLAYWRIGHT_VERSIONS; do \
      npx --yes "playwright@${version}" install --with-deps chromium || exit 1; \
    done \
 && rm -rf /var/lib/apt/lists/* /root/.npm \
 && chmod -R a+rX "$PLAYWRIGHT_BROWSERS_PATH" \
 && test "$(ls -d "$PLAYWRIGHT_BROWSERS_PATH"/chromium-*/chrome-linux64/chrome | wc -l)" -eq "$(wc -w <<< "$PLAYWRIGHT_VERSIONS")" \
 && test "$(ls -d "$PLAYWRIGHT_BROWSERS_PATH"/chromium_headless_shell-* | wc -l)" -eq "$(wc -w <<< "$PLAYWRIGHT_VERSIONS")" \
 && bin=$(ls -d "$PLAYWRIGHT_BROWSERS_PATH"/chromium-*/chrome-linux64/chrome | sort -V | tail -1) \
 && ln -s "$bin" /usr/local/bin/chrome && /usr/local/bin/chrome --version

# Sin sudo: los jobs no pueden ser root dentro del contenedor (R-05).
# SUDO_FORCE_REMOVE: el script de desinstalación de sudo se niega si root no tiene contraseña.
RUN rm -f /etc/sudoers.d/* \
 && SUDO_FORCE_REMOVE=yes apt-get purge -y sudo \
 && apt-get autoremove -y \
 && rm -rf /var/lib/apt/lists/* \
 && if command -v sudo; then echo "sudo sigue instalado" >&2; exit 1; fi

# Go (de la etapa de gitleaks, la misma imagen oficial fijada por digest). GOTOOLCHAIN=local: ningún job descarga toolchains (R-22).
COPY --from=gitleaks /usr/local/go /usr/local/go

COPY start-mariadb /usr/local/bin/start-mariadb
COPY start-postgres /usr/local/bin/start-postgres
RUN chmod 755 /usr/local/bin/start-mariadb /usr/local/bin/start-postgres

ENV CHROME_PATH=/usr/local/bin/chrome \
    NODE_OPTIONS=--max-old-space-size=4096 \
    GOTOOLCHAIN=local \
    PATH=/usr/local/go/bin:/usr/lib/postgresql/${POSTGRES_MAJOR}/bin:${PATH}
USER runner
WORKDIR /home/runner
LABEL org.opencontainers.image.source="https://github.com/ivanamat/github-runners" \
      org.opencontainers.image.description="Ephemeral GitHub Actions runner with PHP 8.4, Node, MariaDB, Chromium and security scanners" \
      org.opencontainers.image.licenses="NOASSERTION"
