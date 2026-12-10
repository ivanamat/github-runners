# Diseño

### R-15: Limpieza de imágenes antiguas
- **Qué se borra:** imágenes cuyas referencias son todas de `ghcr.io/ivanamat/github-runner` (el
  repositorio de `RUNNER_IMAGE`) o de `PRUNE_EXTRA_REPOS` (por defecto, el del autoescalador), salvo
  la imagen configurada en `RUNNER_IMAGE`.
- **Qué no se toca nunca:** imágenes sin nombre o con alguna referencia de otro repositorio, como las
  de los demás stacks del servidor.
- **Historial de Swarm:** Swarm guarda detenidos los contenedores de las versiones anteriores de cada
  servicio, y Docker no borra una imagen que use un contenedor, aunque esté parado. Antes de borrar
  las imágenes se quitan los contenedores **detenidos** que usan exactamente esas imágenes antiguas.
  Swarm solo pierde esas entradas de su historial; nunca se toca un contenedor en marcha ni el de
  otra imagen.
- **Sin forzar:** ni los contenedores ni las imágenes se borran con `force`, así que Docker rechaza
  (409) lo que siga en uso; eso se salta y se reintenta en la siguiente limpieza.
- **Frecuencia:** al arrancar y cada `PRUNE_HOURS` horas (6); `PRUNE_HOURS=0` lo desactiva.
- **Volver a una versión anterior** sigue siendo posible: Swarm o el autoescalador la descargan de
  GHCR de nuevo.
