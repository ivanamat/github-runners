# Historial de Git en devbox

## Por qué
`devbox push` solo copia los archivos de trabajo, nunca `.git`. Las comprobaciones que leen el
historial no pueden ejecutarse en `devbox`: commitlint por rango, verificación de firmas y autoría de
los commits, y gitleaks sobre commits. El 11 de diciembre de 2026 el repo `ivanamat/brand` lo
necesitó para ejecutar su `scripts/check` completo, igual que en el CI, sin instalar nada en el Mac.
El límite de 1 MB del proxy de Portainer, que impedía subir repos grandes (413), ya se ha subido en
el nginx de `outatime` y no forma parte de este cambio.

## Qué cambia
- `devbox push --with-git`: además de los archivos, envía el historial del repo local como un
  `git bundle` y lo reconstruye en el contenedor, en la misma rama y con el índice al día. Los
  cambios sin confirmar del Mac se conservan como cambios del árbol de trabajo.
- Sin la opción, `devbox push` funciona exactamente igual que ahora.

## Fuera de alcance
- Copiar `.git` tal cual (hooks, configuración local, credenciales).
- Credenciales de GitHub en el contenedor: no hay `fetch` ni `push` desde `devbox`.
- Cambios en el proxy de Portainer o en la imagen del runner.

## Impacto
- Spec `dev-environment`: requisito nuevo de historial opcional.
- `scripts/devbox` y `scripts/tests/test_devbox.py`. Versión menor (0.3.0), sin cambios incompatibles.
