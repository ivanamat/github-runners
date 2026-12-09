# Runners autoalojados con autoescalado

## Por qué
Los minutos de GitHub Actions del plan Free están casi agotados. El usuario pidió el 9 de diciembre de
2026 un stack `github-runner` en su Portainer con runners que se escalen solos y una imagen propia.

## Qué cambia
- Imagen `github-runner` con las herramientas de los CI privados.
- Imagen `github-runner-autoscaler` y stack de Swarm con socket proxy.
- CI, release a GHCR con SemVer y análisis de seguridad.

## Fuera de alcance
- Imagen para macOS (R-01).
- Usar estos runners en repos públicos (R-02).

## Impacto
Specs nuevas `runner-image` y `runner-autoscaling`. Los repos privados cambiarán sus jobs de Linux a
`runs-on: [self-hosted, amat]` en cambios propios.
