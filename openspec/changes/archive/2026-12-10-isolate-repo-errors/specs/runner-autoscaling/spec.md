## ADDED Requirements

### Requirement: Fallos aislados por repo
Un error de la API de GitHub en un repo de `REPOS` (sin permisos, inexistente o caído) NO DEBE (MUST NOT) impedir que el autoescalador cree runners para los demás repos en el mismo ciclo. El error DEBE (MUST) registrarse con el nombre del repo.

#### Scenario: Repo sin acceso
- **GIVEN** el token no tiene acceso a uno de los repos de `REPOS` y otro repo tiene un job en cola
- **WHEN** se ejecuta un ciclo
- **THEN** se crea el runner del otro repo y el registro nombra el repo con error
