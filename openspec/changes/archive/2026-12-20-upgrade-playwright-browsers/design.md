# Diseño

### R-20: Dos versiones de Chromium durante las transiciones
- `PLAYWRIGHT_VERSION` pasa a `PLAYWRIGHT_VERSIONS="1.65.2 1.66.1"`, de menor a mayor. El build instala el Chromium de cada una en
  `PLAYWRIGHT_BROWSERS_PATH`; Playwright los guarda por compilación (`chromium-1255` y `chromium-1260`) y no se pisan.
- `/usr/local/bin/chrome` enlaza al de la última versión de la lista, y el build falla si falta alguno.
- Alternativas descartadas: instalar el navegador en cada job (va contra el principio de no instalar nada durante los jobs)
  y actualizar tech, brand y la imagen a la vez (deja los dos CI en rojo si algo falla).

### Orden de despliegue
1. Publicar la imagen y actualizar solo `dev-tools`. Probar ahí tech y brand con 1.65.2 y con 1.66.1.
2. Actualizar `github-runner`, sin jobs en marcha.
3. Actualizar Playwright en tech (PR 5) y en brand (PR 15).

Vuelta atrás: la versión anterior de la imagen en el stack.

### Riesgos
- **Lighthouse de tech** usa `CHROME_PATH`, así que medirá con Chromium 161 desde el paso 2, antes de la PR 5. Una publicación ya
  roza el límite de bloqueo (202 ms con 200 de máximo, 20 de diciembre de 2026). En el paso 1 se comparan los dos
  navegadores con pasadas alternas y la máquina libre. Si empeora, `CHROME_PATH` se queda en el de 1.65.2.
- **Cambios incompatibles de Playwright 1.66:** `locator.waitForFunction`, instantáneas de ARIA y la ruta por defecto de las
  cookies creadas con `url`. Los repasa cada repo en su actualización.
