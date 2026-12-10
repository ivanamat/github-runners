# Proyecto: github-runners

Runners autoalojados y efímeros de GitHub Actions, con autoescalado, para los repositorios privados
(tech.ivanamat.es, File Transfer, Sitemap Generator y brand), desplegados como stack `github-runner` en el
Swarm de Portainer (`portainer.ivanamat.es`, nodo `outatime`).

**Motivo:** el plan GitHub Free incluye 2.000 minutos al mes para repos privados, y el 9 de diciembre
de 2026 ya se habían gastado unos 1.800. Los jobs de Linux pasan a estos runners; los de macOS siguen
en GitHub, porque no se pueden ejecutar en contenedores Linux.

## Convenciones
- Commits: Conventional Commits en inglés (commitlint). Versiones: SemVer (`vX.Y.Z`), etiquetas
  inmutables; las imágenes se publican con la etiqueta exacta, nunca `latest`.
- Dependencias fijadas: imágenes base por digest y herramientas por versión con su suma verificada.
- Comunicación con el usuario en español de España.
