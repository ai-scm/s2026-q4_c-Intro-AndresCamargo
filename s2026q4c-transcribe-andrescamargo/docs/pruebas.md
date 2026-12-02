# Pruebas

Entorno: CPU de 16 hilos, 13 GiB de RAM, sin GPU, Docker, modelo `small` con int8.
Los audios de 5, 20 y 60 minutos se generaron repitiendo el audio corto de 33 s con
`ffmpeg -stream_loop`, así que sirven para medir tiempo y memoria, no calidad.

## Resultados

| Prueba | Duración | Tiempo de proceso | Segmentos | Pico de memoria |
|---|---|---|---|---|
| Corta (`prueba.mp3`) | 33 s | 9 s | 6 | no medido |
| Varios minutos (`medio.mp3`) | 5,0 min | 116 s | 52 | 1276 MB |
| 20 min (`medio20.mp3`) | 20,4 min | 675 s | 266 | 1691 MB |
| Larga (`largo.mp3`) | 60,7 min | 2110 s (35 min) | 635 | no registrado* |
| Video (`prueba_video.mp4`) | 33 s | 6 s | 6 | no medido |

\* El contenedor se reinició antes de leer el contador, así que no se midió.

Entre la prueba de 5 y la de 20 min la duración se multiplicó por 4 y la memoria pasó de
1276 a 1691 MB (aprox. 1,3 veces): no creció de forma proporcional. Hipótesis: la prueba de
5 min usa un solo bloque corto y la de 20 min ya usa bloques completos de 10 min, por lo que
a partir de ahí la memoria debería estabilizarse. No se verificó con la prueba de 60 min.

Velocidad respecto al tiempo real: 2,6 veces en la de 5 min, 1,8 veces en la de 20 min y
1,7 veces en la de 60 min. La prueba larga se ejecutó con otros procesos abiertos en el equipo.

## Verificaciones

| Verificación | Resultado |
|---|---|
| Transcripción no vacía | Sí en todas las pruebas |
| Timestamps válidos y ordenados | `tests/validar_sub.py`: corto, medio, 20 min, `.mp4` y largo OK (largo: 635 segmentos, último fin 3642,6 s, 0 errores) |
| `.sub` en el directorio correcto | Sí, junto al archivo original (`media/`) |
| Memoria no proporcional a la duración | Parcial: 4 veces más duración, 1,3 veces más memoria (5 → 20 min) |
| Segunda ejecución detecta el `.sub` | Sí: sin `-it` avisa y se detiene; con `-it` pregunta; con `--force` sobrescribe |
| `.mp4` | Sí: `prueba_video.mp4` → `prueba_video.sub`, 6 segmentos, validación OK |
| Idioma configurable (`--language en`) | Sí: el log muestra `idioma=en` y la transcripción cambia (7 segmentos en lugar de 6) |

## Observaciones

- La transcripción del audio medio resultó más precisa que la del corto: el audio se
  repite, y Whisper usa el texto ya transcrito como contexto.
- Errores típicos de `small`: palabras técnicas o habla informal
  (ver `docs/ejemplo-prueba.sub`).
- La memoria de la prueba larga no se registró; las pruebas de 5 y 20 min se midieron con
  el contador del contenedor en cero.