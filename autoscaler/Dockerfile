# Autoescalador de runners (R-07). Solo la biblioteca estándar de Python, sin dependencias.
FROM python:3.15.0-slim-trixie@sha256:f5b92f2a669a4c347044f29367f31983280b648250ca94dea66f98c53bc87e58
RUN useradd --system --uid 10001 --no-create-home autoscaler
WORKDIR /app
COPY --chmod=0444 autoscaler.py ./autoscaler.py
USER 10001
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python3", "/app/autoscaler.py"]
LABEL org.opencontainers.image.source="https://github.com/ivanamat/github-runners" \
      org.opencontainers.image.description="Autoscaler for ephemeral self-hosted GitHub Actions runners on Docker"
