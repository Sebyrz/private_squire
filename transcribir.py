#!/usr/bin/env python3
"""Transcribe audios y videos en tu Mac. Nada sale del computador.

Uso:
  transcribir audio.opus                  # deja audio.txt al lado
  transcribir ~/Downloads/*.m4a --srt     # también subtítulos .srt
  transcribir reunion.mp4 --idioma en     # fuerza el idioma (por defecto lo detecta)
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

MODELO = os.environ.get("SQUIRE_MODELO", "mlx-community/whisper-large-v3-turbo")
EXTENSIONES = {".opus", ".ogg", ".m4a", ".mp3", ".wav", ".aac", ".flac", ".amr",
               ".mp4", ".mov", ".m4v", ".mkv", ".webm", ".caf", ".aiff"}


def modelo_descargado() -> bool:
    cache = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
    return (cache / ("models--" + MODELO.replace("/", "--"))).exists()


def duracion(ruta: Path) -> float:
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(ruta)],
            capture_output=True, text=True, check=True).stdout.strip()
        return float(out)
    except Exception:
        return 0.0


def reloj(seg: float, coma: bool = False) -> str:
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    ms = int(round((s - int(s)) * 1000))
    sep = "," if coma else "."
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{ms:03d}"


def juntar(rutas):
    for r in rutas:
        p = Path(r).expanduser()
        if p.is_dir():
            yield from sorted(x for x in p.iterdir() if x.suffix.lower() in EXTENSIONES)
        elif p.exists():
            yield p
        else:
            print(f"No existe: {p}", file=sys.stderr)


def main() -> int:
    ap = argparse.ArgumentParser(description="Transcribe audios y videos sin internet.")
    ap.add_argument("archivos", nargs="+", help="archivos o carpetas")
    ap.add_argument("--idioma", default=None, help="es, en, pt... (por defecto lo detecta)")
    ap.add_argument("--srt", action="store_true", help="también escribe subtítulos .srt")
    ap.add_argument("--tiempos", action="store_true", help="marca de tiempo en cada línea del .txt")
    ap.add_argument("--rehacer", action="store_true", help="vuelve a transcribir aunque exista el .txt")
    args = ap.parse_args()

    if modelo_descargado():
        os.environ["HF_HUB_OFFLINE"] = "1"  # desde aquí no se conecta a nada
    else:
        print("Primera vez: descargando el modelo (~1,6 GB). Después funciona sin internet.")

    import mlx_whisper  # se importa tarde para que el aviso salga primero

    archivos = list(juntar(args.archivos))
    if not archivos:
        print("No encontré audios.", file=sys.stderr)
        return 1

    for ruta in archivos:
        txt = ruta.with_suffix(".txt")
        if txt.exists() and not args.rehacer:
            print(f"Ya estaba: {txt.name} (usa --rehacer)")
            continue
        dur = duracion(ruta)
        t0 = time.time()
        print(f"Transcribiendo {ruta.name}" + (f" ({reloj(dur)[:8]})" if dur else "") + " ...", flush=True)
        res = mlx_whisper.transcribe(str(ruta), path_or_hf_repo=MODELO,
                                     language=args.idioma, verbose=None)
        segs = res.get("segments", [])
        if args.tiempos:
            cuerpo = "\n".join(f"[{reloj(s['start'])[:8]}] {s['text'].strip()}" for s in segs)
        else:
            cuerpo = "\n".join(s["text"].strip() for s in segs) or res.get("text", "").strip()
        txt.write_text(cuerpo + "\n", encoding="utf-8")
        if args.srt:
            bloques = [f"{i}\n{reloj(s['start'], True)} --> {reloj(s['end'], True)}\n{s['text'].strip()}\n"
                       for i, s in enumerate(segs, 1)]
            ruta.with_suffix(".srt").write_text("\n".join(bloques), encoding="utf-8")
        seg = time.time() - t0
        extra = f", {dur / seg:.0f}x más rápido que escucharlo" if dur and seg else ""
        print(f"  listo en {seg:.0f} s{extra} → {txt.name} [idioma: {res.get('language', '?')}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
