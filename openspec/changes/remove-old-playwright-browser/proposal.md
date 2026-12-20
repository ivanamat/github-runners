# Retirar el Chromium de Playwright 1.65.2

## Por qué
La imagen `0.4.0` lleva dos Chromium para que cada repo cambiara de Playwright cuando le conviniera (R-20). La transición ha
terminado: `main` y las pull requests abiertas de tech.ivanamat.es y `brand` usan 1.66.1. El navegador antiguo ocupa unos 700 MB
sin comprimir que se descargan en cada actualización.

## Qué cambia
- `PLAYWRIGHT_VERSIONS` queda en `1.66.1`. El mecanismo para convivir con varias versiones se mantiene para la próxima transición.
- El CI comprueba que la imagen solo trae ese Chromium.
- La spec precisa cuándo se puede retirar un navegador.

La versión incluye además lo que ya está en `main` sin publicar: runner de GitHub 2.339.1 y la base actualizada de Go.

## Impacto
Delta en `runner-image`. Versión `0.5.0` de las imágenes y actualización de los stacks `dev-tools` y `github-runner`.

Las versiones ya publicadas de tech (hasta la `0.5.1`) llevan Playwright 1.65.2: volver a desplegar una de ellas en pruebas
necesitaría la imagen `0.4.0` (ver el diseño). La web en producción no se ve afectada.
