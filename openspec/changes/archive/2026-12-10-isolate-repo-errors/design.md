## Context

`Autoscaler.tick` recorría `REPOS` y llamaba a la API de GitHub sin capturar errores por repo; el bucle
de `main` capturaba la excepción y descartaba el ciclo completo.

## Decisions

### R-16: Errores aislados por repo
Las llamadas a GitHub de cada repo (jobs en cola, runners registrados, bajas y creación de runners) van
dentro de su propio `try`. Si fallan, se registra `ERROR` con el repo y se sigue con el siguiente; ese
repo no crea runners en ese ciclo y sus contenedores cuentan como «arrancando», para no repartir mal el
máximo. Los errores de Docker siguen abortando el ciclo, porque afectan a todos los repos por igual.

## Risks / Trade-offs

- Un repo mal configurado repite el error en cada ciclo (cada 15 s) → el mensaje nombra el repo y la
  causa, y se corrige en `REPOS` o en el token.
