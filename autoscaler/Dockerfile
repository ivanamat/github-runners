# Autoescalador de runners (R-07). Solo la biblioteca estándar de Python, sin dependencias.
FROM python:3.15.3-slim-trixie@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d
RUN useradd --system --uid 10001 --no-create-home autoscaler
WORKDIR /app
COPY --chmod=0444 autoscaler.py ./autoscaler.py
USER 10001
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python3", "/app/autoscaler.py"]
LABEL org.opencontainers.image.source="https://github.com/ivanamat/github-runners" \
      org.opencontainers.image.description="Autoscaler for ephemeral self-hosted GitHub Actions runners on Docker"
