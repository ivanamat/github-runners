# PHP 8.4, actionlint y CHROME_PATH en la imagen del runner

## Por qué
El usuario pidió el 10 de diciembre de 2026 subir los runners a PHP 8.4: tech.ivanamat.es va a usar
spatie/laravel-activitylog 5, que lo exige, y el servidor ya ejecuta PHP 8.6, así que el CI en 8.3 se
había quedado atrás. De paso se corrigen dos carencias que aparecieron en tech: `CHROME_PATH` apunta
a una ruta que no existe y actionlint se descargaba a mano en cada uso.

## Qué cambia
- PHP 8.4 (con las mismas extensiones) en lugar de 8.3, desde el PPA de Ondřej Surý con su clave
  verificada por huella.
- actionlint fijado y verificado con su suma.
- `CHROME_PATH` apunta al Chromium de Playwright que trae la imagen.

## Impacto
Delta en `runner-image`. Nueva versión de las imágenes y actualización de los stacks `github-runner`
y `dev-tools` en Portainer. Los repos que usan los runners (tech, File Transfer, Sitemap Generator)
solo ejecutan PHP en tech, que sube su `config.platform` a 8.4 en su propio cambio.
