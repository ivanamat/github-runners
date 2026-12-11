# Tareas

## 1. devbox push --with-git

- [x] 1.1 Añadir `--with-git` a `devbox push`: crear el bundle con `git bundle create` (todas las
  referencias y `HEAD`), meterlo en el `tar.gz` como `.devbox/history.bundle` y, tras el envío,
  reconstruir el repo con los pasos de R-19; comprobar con `devbox push --with-git` en `brand` que
  `git log -1 --format=%G?` da `G` con su `allowed_signers` y que `git rev-list origin/main..HEAD`
  coincide con el Mac.
- [x] 1.2 Tests en `scripts/tests/test_devbox.py` (sin red): el bundle entra en el tar solo con la
  opción, contiene `refs/remotes/origin/main` y la rama actual, y la reconstrucción local (los mismos
  comandos que en el contenedor, sobre una carpeta temporal) deja `HEAD`, el índice y los cambios sin
  confirmar como en el original, sin hooks ni `core.hooksPath`; comprobar con
  `python3 -m unittest discover scripts/tests`.
- [x] 1.3 Mensaje claro si la API responde 413 («la petición supera el límite del proxy de
  Portainer»); comprobar con un test que simula la respuesta.
- [x] 1.4 Documentar la opción en el docstring de `scripts/devbox`, en `README.md` y en
  `CHANGELOG.md` (`## [Unreleased]`); comprobar que `devbox --help` y `devbox push --help` la muestran.

## Workflow follow-up

- CI en verde, archivar el cambio y publicar `0.3.0` con `scripts/release.sh 0.3.0`.
- En `brand`, documentar `devbox push --with-git` para ejecutar `scripts/check` completo.
