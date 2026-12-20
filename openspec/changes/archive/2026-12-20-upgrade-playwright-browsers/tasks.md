# Tareas

## 1. Imagen (tras la aprobación)
- [x] 1.1 Dockerfile: `PLAYWRIGHT_VERSIONS` y enlace de `CHROME_PATH` (R-20); README si procede y `CHANGELOG.md`.
- [x] 1.2 Prueba de humo del CI: existen las dos compilaciones y `"$CHROME_PATH" --version` es la más reciente.
- [x] 1.3 CI en verde, incluido Trivy.

## 2. Publicación (con la confirmación de Iván Amat)
- [x] 2.1 `scripts/release.sh` (MINOR) y stack `dev-tools` actualizado en Portainer.
- [x] 2.2 En `devbox`: pruebas de navegador de tech y brand con 1.65.2 y 1.66.1, y comparación de Lighthouse en tech.
      Correctas las dos. De brand, solo los catálogos, el paso que usa el navegador. Con 12 pares por página, el bloqueo (TBT) baja
      de 119 a 54 ms en `/zh` y de 156 a 66 ms en la publicación que rozaba el límite.
- [x] 2.3 Stack `github-runner` actualizado; un job real de tech y otro de brand pasan. Hecho el 20 de diciembre de 2026, de la `0.2.0` a la `0.4.0`.

## 3. Después
- [x] 3.1 Playwright 1.66.1 en tech (PR 5) y en brand (PR 15), cada uno en su repo, con commits propios que las sustituyen.
- [x] 3.2 La siguiente versión de la imagen retirará el Chromium de 1.65.2: tech y brand ya usan 1.66.1.
