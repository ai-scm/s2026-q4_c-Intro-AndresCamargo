# Justificación del backend y modelo de Whisper

## Entorno de las pruebas

CPU de 16 hilos, 13 GiB de RAM, sin GPU NVIDIA. Todo se ejecuta en CPU dentro de Docker.

## Backend: faster-whisper

Se evaluaron tres implementaciones: `openai/whisper`, `whisper.cpp` y `faster-whisper`.
Se eligió `faster-whisper` (reimplementación de Whisper sobre CTranslate2) porque:

- **CPU con cuantización int8:** reduce memoria y acelera sin GPU.
- **Salida incremental:** `transcribe()` devuelve un generador de segmentos, que se
  escriben al disco uno a uno.
- **Instalación simple:** `pip`/`uv`, sin compilar ni instalar ffmpeg aparte
  (la imagen sí incluye `ffmpeg` para extraer los bloques).
- **Flexible:** acepta cualquier tamaño de modelo y permite cambiar idioma y parámetros.

Referencia del README del proyecto (13 min de audio, modelo `small`, CPU i7-12700K con 8 hilos):

| Implementación | Precisión | Tiempo | RAM |
|---|---|---|---|
| openai/whisper | fp32 | 6m58s | 2335 MB |
| whisper.cpp | fp32 | 2m05s | 1049 MB |
| faster-whisper | fp32 | 2m37s | 2257 MB |
| faster-whisper | int8 | 1m42s | 1477 MB |

`whisper.cpp` es competitivo en memoria. Se prefirió `faster-whisper` por su API de
Python con segmentos incrementales y por la facilidad de empaquetarlo con `uv`.

## Modelo: small, int8

- **Calidad en español:** aceptable para voz clara; errores en jerga y habla informal
  (ver `docs/pruebas.md`).
- **Memoria:** pico de 1276 MB con 5 min de audio y de 1691 MB con 20 min (4 veces más duración, 1,3 veces más memoria). La prueba de 60 min no tiene medición de memoria.- 
- **Velocidad:** unas 2,6 veces más rápido que el tiempo real en la prueba de 5 min,
  y 1,7 veces en la de 60 min.
- **Estabilidad:** el enunciado pide priorizar estabilidad sobre el modelo más grande.
  `medium` o `large` mejorarían la calidad a costa de más RAM y tiempo; no se probaron,
  pero se pueden usar con `--build-arg WHISPER_MODEL=medium`.
- **CPU/GPU:** `faster-whisper` también soporta GPU NVIDIA, pero esta imagen se
  entrega para CPU.

## Archivos largos

`faster-whisper` recibe una ruta y decodifica el audio por su cuenta. Hay reportes
públicos en su repositorio sobre picos de memoria con archivos muy largos, así que no
se confía en ese mecanismo: la herramienta corta el audio por bloques con `ffmpeg`
antes de llamar al modelo. Ver la sección "Control de memoria" del README.