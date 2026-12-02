FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir uv

WORKDIR /app
COPY pyproject.toml .
RUN uv pip install --system -r pyproject.toml

ARG WHISPER_MODEL=small
ENV WHISPER_MODEL=$WHISPER_MODEL WHISPER_LANGUAGE=es HF_HOME=/models
# El modelo se descarga una sola vez, al construir
RUN python -c "import os; from faster_whisper import download_model; download_model(os.environ['WHISPER_MODEL'])"
# En ejecución no se consulta internet
ENV HF_HUB_OFFLINE=1

CMD ["sleep", "infinity"]

COPY src/ /app/src/
RUN printf '#!/bin/sh\nexec python /app/src/transcribir.py "$@"\n' > /usr/local/bin/transcribir \
    && chmod +x /usr/local/bin/transcribir

RUN chmod -R a+rwX /models