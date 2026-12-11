# dev-environment Specification

## Purpose

Entorno de desarrollo remoto con la imagen del runner, para ejecutar builds y tests sin instalar herramientas en el Mac (R-14).

## Requirements

### Requirement: Ejecución remota
`devbox exec` DEBE (MUST) ejecutar la orden en el contenedor del stack `dev-tools` como el usuario `runner`, mostrar su salida en directo y terminar con el mismo código de salida.

#### Scenario: Tests que fallan
- **WHEN** se ejecuta `devbox exec -- false`
- **THEN** devbox termina con código 1

### Requirement: Copia del código sin secretos
`devbox push` DEBE (MUST) copiar solo los archivos que Git no ignora, con dueño `runner`, sustituyendo la copia anterior del proyecto.

#### Scenario: Archivo ignorado
- **GIVEN** `.env` está en `.gitignore`
- **WHEN** se ejecuta `devbox push`
- **THEN** `.env` no llega al servidor

### Requirement: Descarga segura
`devbox pull` NO DEBE (MUST NOT) escribir fuera del destino ni crear enlaces.

#### Scenario: Ruta con ..
- **WHEN** el archivo recibido contiene una entrada `../fuera`
- **THEN** devbox termina con error sin extraer nada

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
