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
