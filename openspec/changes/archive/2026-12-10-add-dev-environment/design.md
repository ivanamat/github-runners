# Diseño

### R-14: Entorno de desarrollo en el stack dev-tools
- **Misma imagen que los runners:** lo que pasa en `devbox` pasa en el CI. Una herramienta nueva se
  añade a la imagen y se publica una versión.
- **Sin puertos ni Docker:** el contenedor solo se usa con `exec` a través de la API de Portainer,
  con la clave que ya usa el agente. Corre como `runner`, sin capacidades y sin `sudo`.
- **Código sin credenciales en el servidor:** `devbox push` envía con la API de archivos de Docker
  los archivos que Git no ignora (nunca `.env` ni secretos ignorados), con dueño `runner`. No hay
  claves de GitHub en el contenedor.
- **Efímero:** `/home/runner/work` se pierde al reiniciar el contenedor; el código de verdad siempre
  está en el Mac y en GitHub.
- **`devbox pull`** solo extrae archivos y carpetas normales dentro del destino (sin `..`, rutas
  absolutas ni enlaces).
- **Límites:** 4 CPU y 8 GB. Las aplicaciones de macOS no se pueden compilar aquí (R-01).
