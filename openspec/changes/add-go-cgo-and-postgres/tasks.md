## 1. Imagen
- [ ] 1.1 Dockerfile: Go (de la etapa gitleaks), `build-essential`, `pkg-config` y PostgreSQL 17 de PGDG con la huella verificada (R-22, R-23).
- [ ] 1.2 `start-postgres` análogo a `start-mariadb`.
- [ ] 1.3 Prueba de humo del CI: `go version`, CGO con `-race` y `start-postgres` con una consulta.
- [ ] 1.4 README y `CHANGELOG.md` ([Unreleased]).
- [ ] 1.5 `openspec validate --all --strict` y CI en verde, incluido Trivy.

## 2. Publicación y despliegue
- [ ] 2.1 `scripts/release.sh 0.6.0` (MINOR).
- [ ] 2.2 Stacks `dev-tools` y `github-runner` en la 0.6.0 y runners en línea.
- [ ] 2.3 Verificación real: el CI de SpecLab con `-race` y PostgreSQL pasa en un runner.
