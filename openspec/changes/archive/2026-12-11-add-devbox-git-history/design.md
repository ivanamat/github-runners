# Diseño

### R-19: Historial con git bundle
- **Bundle, no `.git`:** en el Mac, `git bundle create - --all` (más `HEAD`) empaqueta solo objetos y
  referencias. `.git/config`, los hooks, `info/` y cualquier credencial se quedan en el Mac.
- **Envío:** el bundle viaja en el mismo `tar.gz` que los archivos, como
  `<proyecto>/.devbox/history.bundle`, en una sola petición a la API de archivos de Docker.
- **Reconstrucción en el contenedor**, con `devbox exec`:
  1. `git init -q` en la copia;
  2. `git fetch -q .devbox/history.bundle 'refs/*:refs/*'`, que conserva `refs/heads`, `refs/tags` y
     `refs/remotes/origin/*` (necesarias para rangos como `origin/main..HEAD`);
  3. `HEAD` apunta a la rama actual del Mac (`git symbolic-ref`), o al commit si está desacoplado;
  4. `git reset -q` ajusta el índice a `HEAD` sin tocar los archivos: lo no confirmado queda como
     cambio del árbol de trabajo;
  5. se borra `.devbox/`.
- **Sin configuración heredada:** el repo del contenedor no tiene `user.*` ni `gpg.*`. Las
  comprobaciones de firma leen el archivo de firmantes del propio repo
  (`git -c gpg.ssh.allowedSignersFile=…`), que llega con los archivos.
- **Tamaño:** el bundle ocupa lo que el historial (unos 25 MB en `brand`). El proxy ya admite
  peticiones grandes; si vuelve a dar 413, devbox lo explica en el error.
- *Alternativa descartada:* copiar `.git` filtrando hooks y config. Es frágil (worktrees, `packed-refs`,
  `objects/info/alternates`) y cualquier archivo nuevo de Git podría colarse.
- *Alternativa descartada:* `git clone` desde GitHub en el contenedor. Necesitaría credenciales allí
  (R-14 lo evita) y no tendría los commits sin subir.
