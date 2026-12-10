# Diseño

### R-15: Limpieza de imágenes antiguas
- **Qué se borra:** imágenes cuyas referencias son todas de `ghcr.io/ivanamat/github-runner` (el
  repositorio de `RUNNER_IMAGE`) o de `PRUNE_EXTRA_REPOS` (por defecto, el del autoescalador), salvo
  la imagen configurada en `RUNNER_IMAGE`.
- **Qué no se toca nunca:** imágenes sin nombre o con alguna referencia de otro repositorio, como las
  de los demás stacks del servidor.
- **Sin forzar:** el borrado no usa `force`, así que Docker rechaza (409) las imágenes que usa algún
  contenedor, incluidos los detenidos que Swarm guarda como historial; esas se saltan.
- **Frecuencia:** al arrancar y cada `PRUNE_HOURS` horas (6); `PRUNE_HOURS=0` lo desactiva.
- **Volver a una versión anterior** sigue siendo posible: Swarm o el autoescalador la descargan de
  GHCR de nuevo.
