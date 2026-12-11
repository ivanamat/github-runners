## ADDED Requirements

### Requirement: Historial de Git opcional
Con `--with-git`, `devbox push` DEBE (MUST) reconstruir en el contenedor el historial del repo local
(ramas, etiquetas, ramas remotas y la rama actual) sin copiar hooks, configuración local ni
credenciales, y DEBE (MUST) conservar como cambios del árbol de trabajo lo que no esté confirmado.
Sin la opción, NO DEBE (MUST NOT) enviar historial.

#### Scenario: Comprobar firmas en devbox
- **GIVEN** un repo cuyos commits están firmados
- **WHEN** se ejecuta `devbox push --with-git` y después `devbox exec -- git log --format=%G? -1`
- **THEN** el contenedor tiene la misma rama, el mismo `HEAD` y los commits con su firma

#### Scenario: Rango contra la rama principal
- **GIVEN** el repo local tiene `origin/main`
- **WHEN** se ejecuta `devbox push --with-git`
- **THEN** `git rev-list origin/main..HEAD` da en el contenedor los mismos commits que en el Mac

#### Scenario: Cambios sin confirmar
- **GIVEN** un archivo modificado sin confirmar
- **WHEN** se ejecuta `devbox push --with-git`
- **THEN** en el contenedor `git status` lo muestra como modificado

#### Scenario: Sin historial por defecto
- **WHEN** se ejecuta `devbox push` sin `--with-git`
- **THEN** el contenedor no tiene `.git` en la copia del proyecto

#### Scenario: Sin hooks ni configuración local
- **GIVEN** el repo local tiene `core.hooksPath` y hooks en `.git/hooks`
- **WHEN** se ejecuta `devbox push --with-git`
- **THEN** la copia del contenedor no tiene esos hooks ni esa configuración
