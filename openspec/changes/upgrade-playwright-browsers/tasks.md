# Tareas

## 1. Imagen (tras la aprobación)
- [x] 1.1 Dockerfile: `PLAYWRIGHT_VERSIONS` y enlace de `CHROME_PATH` (R-20); README si procede y `CHANGELOG.md`.
- [x] 1.2 Prueba de humo del CI: existen las dos compilaciones y `"$CHROME_PATH" --version` es la más reciente.
- [ ] 1.3 CI en verde, incluido Trivy.

## 2. Publicación (con la confirmación de Iván Amat)
- [ ] 2.1 `scripts/release.sh` (MINOR) y stack `dev-tools` actualizado en Portainer.
- [ ] 2.2 En `devbox`: pruebas de navegador de tech y brand con 1.65.2 y 1.66.1, y comparación de Lighthouse en tech.
- [ ] 2.3 Stack `github-runner` actualizado; un job real de tech y otro de brand pasan.

## 3. Después
- [ ] 3.1 Playwright 1.66.1 en tech (PR 5) y en brand (PR 15), cada uno en su repo.
- [ ] 3.2 Anotar la retirada del Chromium de 1.65.2 para la siguiente versión de la imagen.
