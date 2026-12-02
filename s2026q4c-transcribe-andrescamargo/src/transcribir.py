#!/usr/bin/env python3
"""transcribir: transcribe .mp3/.mp4 a .sub con faster-whisper, por bloques."""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

SUPPORTED = {".mp3", ".mp4"}
SAMPLE_RATE = 16000  # Whisper trabaja a 16 kHz mono

HEADER = """[INFORMATION]
[TITLE]{title}
[AUTHOR]
[SOURCE]
[PRG]
[FILEPATH]
[DELAY]0
[CD TRACK]0
[COMMENT]Generado con faster-whisper ({model}, {lang})
[END INFORMATION]
[SUBTITLE]
[COLF]&HFFFFFF,[STYLE]no,[SIZE]18,[FONT]Arial
"""


def parse_args():
    env = os.environ.get
    p = argparse.ArgumentParser(prog="transcribir",
                                description="Transcribe audio/video (.mp3, .mp4) a .sub")
    p.add_argument("archivo", help="ruta del archivo, p. ej. /media/pelicula.mp4")
    p.add_argument("-l", "--language", default=env("WHISPER_LANGUAGE", "es"))
    p.add_argument("-m", "--model", default=env("WHISPER_MODEL", "small"))
    p.add_argument("--device", default=env("WHISPER_DEVICE", "cpu"))
    p.add_argument("--compute-type", default=env("WHISPER_COMPUTE_TYPE", "int8"))
    p.add_argument("--beam-size", type=int, default=int(env("WHISPER_BEAM_SIZE", "5")))
    p.add_argument("--chunk-minutes", type=float,
                   default=float(env("WHISPER_CHUNK_MINUTES", "10")))
    p.add_argument("--threads", type=int, default=int(env("WHISPER_THREADS", "0")))
    p.add_argument("-f", "--force", action="store_true",
                   help="sobrescribir el .sub sin preguntar")
    return p.parse_args()


def get_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def read_chunk(path: Path, start: float, length: float) -> np.ndarray:
    """Decodifica SOLO [start, start+length) a float32 mono 16 kHz."""
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(length),
           "-i", str(path), "-vn", "-ac", "1", "-ar", str(SAMPLE_RATE),
           "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def fmt(t: float) -> str:
    cs = int(round(t * 100))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h:02d}:{m:02d}:{s:02d}.{cs:02d}"


def main() -> int:
    args = parse_args()
    src = Path(args.archivo)

    if not src.is_file():
        print(f"Error: no existe {src}", file=sys.stderr)
        return 1
    if src.suffix.lower() not in SUPPORTED:
        print(f"Error: formato no soportado ({src.suffix}). Usa .mp3 o .mp4",
              file=sys.stderr)
        return 1

    out = src.with_suffix(".sub")
    if out.exists() and not args.force:
        print(f"Aviso: {out} ya existe.", file=sys.stderr)
        if not sys.stdin.isatty():
            print("Sin terminal interactiva: usa --force o 'docker exec -it'.",
                  file=sys.stderr)
            return 1
        if input("¿Sobrescribir? [s/N]: ").strip().lower() not in ("s", "si", "sí", "y", "yes"):
            print("Cancelado.")
            return 1

    duration = get_duration(src)
    chunk = args.chunk_minutes * 60
    print(f"Archivo: {src} ({duration/60:.1f} min) | modelo={args.model} "
          f"idioma={args.language} bloques={args.chunk_minutes:g} min", flush=True)

    model = WhisperModel(args.model, device=args.device,
                         compute_type=args.compute_type, cpu_threads=args.threads)

    # Se escribe a un .part y solo al terminar bien se renombra: nunca queda un .sub a medias
    tmp = out.with_name(out.name + ".part")
    n_segments, last_end, start, t0 = 0, 0.0, 0.0, time.time()
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(HEADER.format(title=src.stem, model=args.model, lang=args.language))
            while start < duration:
                length = min(chunk, duration - start)
                audio = read_chunk(src, start, length)
                if audio.size:
                    segments, _ = model.transcribe(
                        audio, language=args.language,
                        beam_size=args.beam_size, vad_filter=True)
                    for seg in segments:  # generador: se escribe segmento a segmento
                        text = seg.text.strip()
                        if not text:
                            continue
                        s = max(start + seg.start, last_end)
                        e = max(start + seg.end, s + 0.01)
                        f.write(f"{fmt(s)},{fmt(e)}\n{text}\n\n")
                        f.flush()
                        last_end = e
                        n_segments += 1
                del audio  # liberar el bloque antes de pedir el siguiente
                start += chunk
                pct = min(start, duration) / duration * 100
                print(f"  {pct:5.1f}% | {n_segments} segmentos | "
                      f"{time.time()-t0:.0f}s", flush=True)
        if n_segments == 0:
            print("Error: la transcripción quedó vacía; no se escribió el .sub.",
                  file=sys.stderr)
            tmp.unlink(missing_ok=True)
            return 2
        os.replace(tmp, out)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise

    print(f"Listo: {out} ({n_segments} segmentos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())