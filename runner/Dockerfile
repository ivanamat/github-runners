# Imagen del runner efímero de GitHub Actions (R-03, R-04).
# Base: imagen oficial de GitHub (Ubuntu 24.04, usuario «runner»), fijada por digest.
# Herramientas preinstaladas para no instalar nada durante los jobs (y sin sudo: R-05).
FROM ghcr.io/actions/actions-runner:2.338.2@sha256:6d0b2d80d80f143f77dcb676e50920100bbb547e39e883454d57f45ab8c31300

ARG NODE_VERSION=26.15.0
ARG COMPOSER_VERSION=2.11.4
ARG GITLEAKS_VERSION=8.30.1
ARG TRIVY_VERSION=0.77.0
ARG SEMGREP_VERSION=1.188.0
ARG PLAYWRIGHT_VERSION=1.65.2

USER root
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
ENV DEBIAN_FRONTEND=noninteractive \
    PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright

# Paquetes de Ubuntu: PHP 8.3 con las extensiones de Laravel, MariaDB, utilidades y ShellCheck.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl git jq unzip zip rsync xz-utils gnupg libatomic1 python3 python3-venv \
      php8.3-cli php8.3-mbstring php8.3-intl php8.3-mysql php8.3-sqlite3 php8.3-gd php8.3-zip \
      php8.3-xml php8.3-curl php8.3-bcmath \
      mariadb-server mariadb-client shellcheck minisign \
 && rm -rf /var/lib/apt/lists/*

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

# gitleaks y Trivy (binarios oficiales verificados con sus checksums).
RUN f="gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz" \
 && curl -fsSLO "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/${f}" \
 && curl -fsSL "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_checksums.txt" | grep " ${f}\$" | sha256sum -c - \
 && tar -xzf "$f" -C /usr/local/bin gitleaks && rm "$f" \
 && f="trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" \
 && curl -fsSLO "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/${f}" \
 && curl -fsSL "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_checksums.txt" | grep " ${f}\$" | sha256sum -c - \
 && tar -xzf "$f" -C /usr/local/bin trivy && rm "$f"

# Semgrep en su propio entorno virtual, con versión fija.
RUN python3 -m venv /opt/semgrep \
 && /opt/semgrep/bin/pip install --no-cache-dir "semgrep==${SEMGREP_VERSION}" \
 && ln -s /opt/semgrep/bin/semgrep /usr/local/bin/semgrep

# Chromium de Playwright y sus dependencias (pruebas de navegador, axe-core y Lighthouse CI).
RUN npx --yes "playwright@${PLAYWRIGHT_VERSION}" install --with-deps chromium \
 && rm -rf /var/lib/apt/lists/* /root/.npm \
 && chmod -R a+rX "$PLAYWRIGHT_BROWSERS_PATH"

# Sin sudo: los jobs no pueden ser root dentro del contenedor (R-05).
# SUDO_FORCE_REMOVE: el script de desinstalación de sudo se niega si root no tiene contraseña.
RUN rm -f /etc/sudoers.d/* \
 && SUDO_FORCE_REMOVE=yes apt-get purge -y sudo \
 && apt-get autoremove -y \
 && rm -rf /var/lib/apt/lists/* \
 && if command -v sudo; then echo "sudo sigue instalado" >&2; exit 1; fi

COPY start-mariadb /usr/local/bin/start-mariadb
RUN chmod 755 /usr/local/bin/start-mariadb

ENV CHROME_PATH=/opt/ms-playwright/chromium \
    NODE_OPTIONS=--max-old-space-size=4096
USER runner
WORKDIR /home/runner
LABEL org.opencontainers.image.source="https://github.com/ivanamat/github-runners" \
      org.opencontainers.image.description="Ephemeral GitHub Actions runner with PHP 8.3, Node, MariaDB, Chromium and security scanners" \
      org.opencontainers.image.licenses="NOASSERTION"
