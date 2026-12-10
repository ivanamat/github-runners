# Borrar las imágenes antiguas

## Por qué
Cada versión nueva deja en el disco del servidor la imagen anterior del runner (varios GB) y la del
autoescalador. El usuario pidió el 10 de diciembre de 2026 que el autoescalador las borre.

## Qué cambia
El autoescalador borra, al arrancar y cada `PRUNE_HOURS` (6), las imágenes antiguas de sus propios
repositorios que ningún contenedor usa.

## Impacto
Delta en `runner-autoscaling`. Usa permisos que el socket proxy ya concede (`IMAGES` y `POST`).
