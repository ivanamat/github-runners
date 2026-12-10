# Entorno de desarrollo remoto

## Por qué
El usuario no quiere instalar herramientas de desarrollo en su Mac. El 10 de diciembre de 2026 aprobó
un entorno en su Portainer con la imagen del runner, en el que el agente ejecuta builds y tests.

## Qué cambia
- Stack `dev-tools` con un contenedor de la imagen `github-runner`.
- `scripts/devbox`: copia el repo local al contenedor, ejecuta órdenes y trae archivos de vuelta, a
  través de la API de Portainer.

## Impacto
Spec nueva `dev-environment`. Las herramientas instaladas en el Mac (PHP, Composer y ShellCheck) se
podrán retirar cuando el usuario lo pida.
