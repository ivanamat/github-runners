# Autoescalador de runners (R-07). Solo la biblioteca estándar de Python, sin dependencias.
FROM python:3.14.9-slim-trixie@sha256:35caba83af2fe6da9a5d922f9b0156f21d1246a48278c58a08bd253303ba42e8
RUN useradd --system --uid 10001 --no-create-home autoscaler
WORKDIR /app
COPY --chmod=0444 autoscaler.py ./autoscaler.py
USER 10001
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python3", "/app/autoscaler.py"]
LABEL org.opencontainers.image.source="https://github.com/ivanamat/github-runners" \
      org.opencontainers.image.description="Autoscaler for ephemeral self-hosted GitHub Actions runners on Docker"
