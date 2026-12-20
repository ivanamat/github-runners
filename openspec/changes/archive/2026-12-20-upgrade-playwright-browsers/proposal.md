# Chromium de Playwright 1.66.1 en la imagen, junto al de 1.65.2

## Por qué
Playwright solo funciona con la compilación de Chromium de su propia versión. La imagen trae la de 1.65.2, así que la PR 5 de
tech.ivanamat.es (`@playwright/test` 1.66.0) falla porque no encuentra el navegador, y `brand` tiene la misma
actualización pendiente (PR 15). Cambiar sin más un navegador por otro rompería el CI de los dos repos hasta que ambos se
actualizaran.

## Qué cambia
- La imagen del runner instala los Chromium de Playwright 1.65.2 y 1.66.1. Cada repo se actualiza cuando le convenga.
- `CHROME_PATH` apunta al más reciente.
- El CI comprueba que están los dos.
- Cuando tech y brand usen 1.66.1, otra versión de la imagen retirará el de 1.65.2.

Se propone **1.66.1**, no 1.66.0: se publicó el 17 de diciembre de 2026 y usa otro Chromium (161 en vez de 160). Con
1.66.0 en la imagen, la próxima revisión de Dependabot volvería a dejar las PR bloqueadas.

## Impacto
Delta en `runner-image`. Nueva versión de las imágenes (MINOR) y actualización de los stacks `dev-tools` y `github-runner` en
Portainer. La imagen crece unos 700 MB sin comprimir mientras convivan los dos navegadores.

Fuera de este cambio: las PR 3, 4 y 5 de Dependabot en este repo (Go, OpenSpec y el runner de GitHub).
