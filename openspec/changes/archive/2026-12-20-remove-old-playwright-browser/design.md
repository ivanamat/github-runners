# Diseño

### R-21: Retirada de un navegador al acabar la transición
- Un Chromium se retira cuando ni `main` ni una pull request abierta de un repo privado usan su versión de Playwright.
- Las ramas antiguas ya fusionadas y las etiquetas no cuentan: conservar un navegador por cada versión publicada haría crecer la
  imagen sin límite.
- Alternativa descartada: esperar a la próxima versión de tech. Solo serviría para repetir en pruebas versiones antiguas, y para eso
  basta con poner la imagen `0.4.0` en el stack mientras dure.

### Orden de despliegue
1. Publicar la imagen y actualizar solo `dev-tools`. Probar ahí tech y los catálogos de brand con su `main`.
2. Actualizar `github-runner`, sin jobs en marcha, y repetir el CI de `main` de tech y de brand.

Vuelta atrás: `0.4.0` en el stack.

### Riesgos
- **Volver a desplegar en pruebas una etiqueta de tech hasta la `0.5.1`:** las pruebas de navegador no encontrarían el Chromium, y el
  workflow pediría la vuelta atrás y abriría una incidencia. Antes hay que poner la `0.4.0` en el stack. El rollback de
  producción no ejecuta pruebas de navegador y no se ve afectado.
- **Runner de GitHub 2.339.1:** retira Node 20; las acciones que lo pidan se ejecutan con Node 24.
