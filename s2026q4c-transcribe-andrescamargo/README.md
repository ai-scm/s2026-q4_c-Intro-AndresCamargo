# Transcriptor local de audio/video con Whisper + Docker

Herramienta local y dockerizada que transcribe archivos `.mp3` y `.mp4` a un archivo
`.sub` (SubViewer) con tiempo inicial y final por segmento, usando Whisper
(`faster-whisper`). Todo corre dentro del contenedor, sin APIs ni servicios externos.

```
/media/reunion.mp4  →  /media/reunion.sub   (mismo nombre y directorio)
```

## Requisitos

- Docker. No se instala Python, Whisper ni ffmpeg en el host.
- Internet solo al construir la imagen (se descarga el modelo). En ejecución no se usa.

## Construir y ejecutar

```bash
# 1. Construir la imagen (descarga el modelo una sola vez)
docker build -t transcriptor .

# 2. Levantar el contenedor con la carpeta de archivos montada como volumen
docker run -d --name transcriptor --user "$(id -u):$(id -g)" \
  -v "$PWD/media:/media" transcriptor

# 3. Transcribir
docker exec transcriptor transcribir /media/pelicula.mp4
```

El resultado queda en `media/pelicula.sub` del host.

### Si el `.sub` ya existe

- Sin terminal interactiva (`docker exec` normal): avisa y se detiene sin tocar el archivo.
- Con `-it` pregunta antes de sobrescribir:
  `docker exec -it transcriptor transcribir /media/pelicula.mp4`
- Para forzar la sobrescritura sin preguntar:
  `docker exec transcriptor transcribir /media/pelicula.mp4 --force`

## Opciones y configuración

Cada opción se puede dar por línea de comandos o por variable de entorno
(por ejemplo `docker run -e WHISPER_LANGUAGE=en ...`). La línea de comandos tiene prioridad.

| Variable / opción | Por defecto | Descripción |
|---|---|---|
| `WHISPER_MODEL` / `--model` | `small` | Modelo de Whisper (el modelo por defecto viene incluido en la imagen) |
| `WHISPER_LANGUAGE` / `--language` | `es` | Idioma del audio |
| `WHISPER_DEVICE` / `--device` | `cpu` | Dispositivo de cómputo |
| `WHISPER_COMPUTE_TYPE` / `--compute-type` | `int8` | Precisión numérica (int8 usa menos memoria) |
| `WHISPER_BEAM_SIZE` / `--beam-size` | `5` | Tamaño del beam search |
| `WHISPER_CHUNK_MINUTES` / `--chunk-minutes` | `10` | Duración de cada bloque de audio |
| `WHISPER_THREADS` / `--threads` | `0` | Hilos de CPU (0 = valor por defecto del motor) |
| `--force` | - | Sobrescribir el `.sub` sin preguntar |

Para usar otro modelo, construirlo dentro de la imagen:
`docker build --build-arg WHISPER_MODEL=medium -t transcriptor .`

## Formato de salida

Formato SubViewer: cada segmento tiene tiempo inicial y final (`hh:mm:ss.cc`) y su texto.
Ejemplo completo en `docs/ejemplo-prueba.sub`.

```
00:00:00.00,00:00:05.68
Hola, hola, hola. Podemos, esta base es la primera prueba para el transcriptor.

00:00:05.68,00:00:09.64
Entonces, hasta lo que se hizo, fue desplegar, pero no es pegarlo.
```

## Control de memoria

Nunca se decodifica el archivo completo. `ffmpeg` extrae un bloque de 10 minutos
(unos 38 MB en float32 mono a 16 kHz), se transcribe y se libera antes de pedir el
siguiente. Los segmentos se escriben al disco a medida que salen, y el `.sub` se
construye en un archivo temporal `.part` que solo reemplaza al definitivo si todo termina
bien. La memoria depende del tamaño del bloque, no de la duración total.

## Estructura del repositorio

```
.
├── Dockerfile
├── pyproject.toml
├── src/transcribir.py
├── tests/validar_sub.py
└── docs/
    ├── justificacion-modelo.md
    ├── pruebas.md
    └── ejemplo-prueba.sub
```

## Documentación adicional

- Justificación del modelo y backend: `docs/justificacion-modelo.md`
- Pruebas con archivos de distinta duración: `docs/pruebas.md`

## Limitaciones conocidas

- Solo `.mp3` y `.mp4`.
- Solo CPU; usar GPU requeriría librerías CUDA que la imagen no incluye.
- Una palabra que caiga justo en el corte entre bloques puede salir partida.
- El modelo `small` se equivoca con jerga técnica o habla informal.
- Sin `-it`, la confirmación de sobrescritura no es posible: se aborta y pide `--force`.