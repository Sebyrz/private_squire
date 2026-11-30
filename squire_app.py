#!/usr/bin/env python3
"""private_squire: interfaz local para transcribir y buscar tus grabaciones.

Abre http://127.0.0.1:8765 en tu navegador. El servidor solo escucha en tu Mac
y la biblioteca vive en ~/.private_squire/biblioteca (fuera de iCloud).
"""
import json
import mimetypes
import os
import queue
import re
import subprocess
import sys
import threading
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

PUERTO = int(os.environ.get("SQUIRE_PUERTO", "8765"))
MODELO = os.environ.get("SQUIRE_MODELO", "mlx-community/whisper-large-v3-turbo")
BIBLIO = Path(os.environ.get("SQUIRE_BIBLIO", Path.home() / ".private_squire" / "biblioteca"))
UI = Path(__file__).resolve().parent / "ui"
# Solo se guarda el texto con sus minutos: el audio se borra apenas se transcribe.
# SQUIRE_GUARDAR_AUDIO=1 lo conserva (para poder volver a escucharlo).
GUARDAR_AUDIO = os.environ.get("SQUIRE_GUARDAR_AUDIO") == "1"
ORIGEN = f"http://127.0.0.1:{PUERTO}"
EXTENSIONES = {".opus", ".ogg", ".m4a", ".mp3", ".wav", ".aac", ".flac", ".amr",
               ".mp4", ".mov", ".m4v", ".mkv", ".webm", ".caf", ".aiff", ".aif"}

cola: "queue.Queue[tuple]" = queue.Queue()
candado = threading.Lock()
TROZO_S = 10  # la escucha en vivo manda un trozo cada 10 s

# Frases que Whisper inventa cuando no hay nadie hablando
FANTASMAS = ("amara.org", "gracias por ver", "suscríbete", "subtítulos realizados",
             "subtitulado por", "thanks for watching", "thank you for watching")


def ficha(id_: str) -> Path:
    return BIBLIO / id_ / "ficha.json"


def leer(id_: str) -> dict:
    return json.loads(ficha(id_).read_text(encoding="utf-8"))


def guardar(id_: str, datos: dict) -> None:
    with candado:
        _escribir(id_, datos)


def _escribir(id_: str, datos: dict) -> None:
    tmp = ficha(id_).with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    tmp.replace(ficha(id_))


def actualizar(id_: str, cambio) -> dict:
    """Lee, cambia y guarda la ficha sin que otro hilo se cruce."""
    with candado:
        d = leer(id_)
        cambio(d)
        _escribir(id_, d)
        return d


def duracion(ruta: Path) -> float:
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "default=nw=1:nk=1", str(ruta)],
                             capture_output=True, text=True, check=True).stdout.strip()
        return float(out)
    except Exception:
        return 0.0


def limpiar(segmentos, desfase=0.0) -> list:
    out = []
    for s in segmentos:
        t = s["text"].strip()
        if not t or any(f in t.lower() for f in FANTASMAS):
            continue
        out.append({"ini": round(s["start"] + desfase, 2), "fin": round(s["end"] + desfase, 2), "texto": t})
    return out


def con_minutos(segmentos) -> str:
    def hms(t):
        t = int(t)
        return f"{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}"
    return "\n".join(f"[{hms(s['ini'])}] {s['texto']}" for s in segmentos)


def soltar_audio(ruta: Path) -> None:
    if not GUARDAR_AUDIO and ruta.is_file():
        ruta.unlink()


def trabajador() -> None:
    cache = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
    if (cache / ("models--" + MODELO.replace("/", "--"))).exists():
        os.environ["HF_HUB_OFFLINE"] = "1"
    import mlx_whisper

    def transcribir(ruta: Path) -> dict:
        return mlx_whisper.transcribe(str(ruta), path_or_hf_repo=MODELO, verbose=None,
                                      condition_on_previous_text=False)

    while True:
        tarea, id_, *extra = cola.get()
        try:
            if tarea == "todo":
                def empezar(d):
                    d["estado"] = "transcribiendo"
                    d["inicio"] = time.time()
                d = actualizar(id_, empezar)
                res = transcribir(BIBLIO / id_ / d["archivo"])

                def terminar(d):
                    d["segmentos"] = limpiar(res.get("segments", []))
                    d["texto"] = "\n".join(s["texto"] for s in d["segmentos"])
                    d["idioma"] = res.get("language", "")
                    d["segundos"] = round(time.time() - d["inicio"], 1)
                    d["estado"] = "listo"
                d = actualizar(id_, terminar)
                (BIBLIO / id_ / "transcripcion.txt").write_text(con_minutos(d["segmentos"]) + "\n", encoding="utf-8")
                if not GUARDAR_AUDIO:
                    soltar_audio(BIBLIO / id_ / d["archivo"])
                    actualizar(id_, lambda d: d.update(archivo=""))

            elif tarea == "trozo":  # un pedazo de la escucha en vivo
                nombre, inicio, silencio = extra
                segs = [] if silencio else limpiar(transcribir(BIBLIO / id_ / nombre).get("segments", []), inicio)
                soltar_audio(BIBLIO / id_ / nombre)

                def sumar(d):
                    d["segmentos"] = sorted(d.get("segmentos", []) + segs, key=lambda s: s["ini"])
                    d["texto"] = "\n".join(s["texto"] for s in d["segmentos"])
                    d["trozos_listos"] = d.get("trozos_listos", 0) + 1
                actualizar(id_, sumar)

            elif tarea == "fin":  # cierra la escucha; si se guarda audio, junta los trozos en uno
                carpeta = BIBLIO / id_
                partes = sorted(carpeta.glob("parte-*.webm"))
                if partes and GUARDAR_AUDIO:
                    # concat por filtro: pega los trozos uno tras otro aunque cada uno parta en 0
                    entradas = [x for p in partes for x in ("-i", str(p))]
                    filtro = "".join(f"[{i}:a]" for i in range(len(partes))) + f"concat=n={len(partes)}:v=0:a=1[a]"
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entradas, "-filter_complex", filtro,
                                    "-map", "[a]", "-c:a", "aac", "-b:a", "96k", str(carpeta / "audio.m4a")],
                                   check=True)
                for p in partes:
                    p.unlink()
                dur = extra[0] if extra else None

                def cerrar(d):
                    d["archivo"] = "audio.m4a" if (carpeta / "audio.m4a").exists() else ""
                    if dur:
                        d["duracion"] = round(dur, 1)
                    d["estado"] = "listo"
                d = actualizar(id_, cerrar)
                (carpeta / "transcripcion.txt").write_text(con_minutos(d.get("segmentos", [])) + "\n", encoding="utf-8")
        except Exception as e:  # el error queda en la ficha y se ve en la interfaz
            def fallar(d):
                d["estado"] = "error"
                d["error"] = str(e)[:300]
            try:
                actualizar(id_, fallar)
            except Exception:
                pass


def nuevo(nombre: str, cuerpo_a_disco) -> dict:
    nombre = Path(nombre).name or "grabacion"
    ext = Path(nombre).suffix.lower()
    if ext not in EXTENSIONES:
        raise ValueError(f"No reconozco el formato {ext or '(sin extensión)'}")
    id_ = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]
    carpeta = BIBLIO / id_
    carpeta.mkdir(parents=True)
    destino = carpeta / ("audio" + ext)
    cuerpo_a_disco(destino)
    d = {"id": id_, "nombre": nombre, "archivo": destino.name, "creado": time.time(),
         "duracion": round(duracion(destino), 1), "estado": "en cola"}
    ficha(id_).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    cola.put(("todo", id_))
    return d


def nueva_escucha() -> dict:
    id_ = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]
    (BIBLIO / id_).mkdir(parents=True)
    d = {"id": id_, "nombre": "Escucha " + time.strftime("%d-%m %H:%M"), "archivo": "", "creado": time.time(),
         "duracion": 0, "estado": "escuchando", "escucha": True, "segmentos": [], "texto": "",
         "trozos": 0, "trozos_listos": 0}
    ficha(id_).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return d


def todas() -> list:
    out = []
    for f in BIBLIO.glob("*/ficha.json"):
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except Exception:
            pass
    return sorted(out, key=lambda d: d.get("creado", 0), reverse=True)


class Manejador(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def responder(self, codigo, cuerpo=b"", tipo="application/json", extra=None):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(cuerpo)

    def json(self, codigo, datos):
        self.responder(codigo, json.dumps(datos, ensure_ascii=False).encode())

    def origen_ok(self) -> bool:
        # Otra página abierta en tu navegador no puede mandarle cosas a tu escudero.
        o = self.headers.get("Origin")
        return o in (None, ORIGEN, f"http://localhost:{PUERTO}")

    def do_GET(self):
        ruta = unquote(self.path.split("?")[0])
        if ruta == "/api/lista":
            return self.json(200, todas())
        m = re.fullmatch(r"/api/audio/([\w-]+)", ruta)
        if m and (BIBLIO / m[1] / "ficha.json").exists() and leer(m[1]).get("archivo"):
            return self.audio(BIBLIO / m[1] / leer(m[1])["archivo"])
        m = re.fullmatch(r"/api/txt/([\w-]+)", ruta)
        if m and (BIBLIO / m[1] / "ficha.json").exists():
            d = leer(m[1])
            nombre = Path(d["nombre"]).stem + ".txt"
            return self.responder(200, (con_minutos(d.get("segmentos", [])) + "\n").encode(), "text/plain; charset=utf-8",
                                  {"Content-Disposition": f"attachment; filename*=UTF-8''{nombre}"})
        archivo = (UI / ruta.lstrip("/")).resolve() if ruta != "/" else UI / "index.html"
        if UI in archivo.parents or archivo == UI / "index.html":
            if archivo.is_file():
                tipo = mimetypes.guess_type(archivo.name)[0] or "application/octet-stream"
                return self.responder(200, archivo.read_bytes(), tipo)
        self.responder(404, b"{}")

    def audio(self, ruta: Path):
        tam = ruta.stat().st_size
        tipo = mimetypes.guess_type(ruta.name)[0] or "audio/mpeg"
        rango = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        ini, fin = 0, tam - 1
        if rango:
            if rango[1]:
                ini = int(rango[1])
                fin = int(rango[2]) if rango[2] else tam - 1
            elif rango[2]:
                ini = tam - int(rango[2])
        fin = min(fin, tam - 1)
        largo = fin - ini + 1
        self.send_response(206 if rango else 200)
        self.send_header("Content-Type", tipo)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(largo))
        if rango:
            self.send_header("Content-Range", f"bytes {ini}-{fin}/{tam}")
        self.end_headers()
        with open(ruta, "rb") as f:
            f.seek(ini)
            restante = largo
            while restante > 0:
                trozo = f.read(min(1 << 16, restante))
                if not trozo:
                    break
                try:
                    self.wfile.write(trozo)
                except (BrokenPipeError, ConnectionResetError):
                    return
                restante -= len(trozo)

    def do_POST(self):
        if not self.origen_ok():
            return self.json(403, {"error": "origen no permitido"})
        ruta = self.path.split("?")[0]
        try:
            if ruta == "/api/subir":
                nombre = unquote(self.headers.get("X-Nombre", "grabacion"))
                largo = int(self.headers.get("Content-Length", "0"))

                def a_disco(destino: Path):
                    restante = largo
                    with open(destino, "wb") as f:
                        while restante > 0:
                            trozo = self.rfile.read(min(1 << 20, restante))
                            if not trozo:
                                break
                            f.write(trozo)
                            restante -= len(trozo)
                return self.json(200, nuevo(nombre, a_disco))
            if ruta == "/api/ruta":
                # Pegar una ruta de archivo (⌘⌥C en el Finder copia la ruta)
                datos = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))) or b"{}")
                hechos = []
                for linea in str(datos.get("ruta", "")).splitlines():
                    p = Path(linea.strip().strip("'\"")).expanduser()
                    if p.is_file():
                        hechos.append(nuevo(p.name, lambda d, p=p: d.write_bytes(p.read_bytes())))
                if not hechos:
                    return self.json(400, {"error": "No encontré un audio en esa ruta"})
                return self.json(200, hechos)
            if ruta == "/api/escucha":
                return self.json(200, nueva_escucha())
            m = re.fullmatch(r"/api/escucha/([\w-]+)/trozo", ruta)
            if m and ficha(m[1]).exists():
                inicio = float(self.headers.get("X-Inicio", "0"))
                silencio = self.headers.get("X-Silencio") == "1"
                largo = int(self.headers.get("Content-Length", "0"))
                datos = self.rfile.read(largo)
                d = actualizar(m[1], lambda d: d.update(trozos=d.get("trozos", 0) + 1,
                                                        duracion=round(inicio + TROZO_S, 1)))
                nombre = f"parte-{d['trozos']:05d}.webm"
                (BIBLIO / m[1] / nombre).write_bytes(datos)
                cola.put(("trozo", m[1], nombre, inicio, silencio))
                return self.json(200, {"ok": True})
            m = re.fullmatch(r"/api/escucha/([\w-]+)/fin", ruta)
            if m and ficha(m[1]).exists():
                actualizar(m[1], lambda d: d.update(estado="cerrando"))
                try:
                    dur = float(self.headers.get("X-Duracion", ""))
                except ValueError:
                    dur = None
                cola.put(("fin", m[1], dur))
                return self.json(200, {"ok": True})
            m = re.fullmatch(r"/api/borrar/([\w-]+)", ruta)
            if m and (BIBLIO / m[1]).is_dir():
                for f in (BIBLIO / m[1]).iterdir():
                    f.unlink()
                (BIBLIO / m[1]).rmdir()
                return self.json(200, {"ok": True})
            if ruta == "/api/carpeta":
                subprocess.run(["open", str(BIBLIO)])
                return self.json(200, {"ok": True})
        except ValueError as e:
            return self.json(400, {"error": str(e)})
        self.json(404, {"error": "no existe"})


def main() -> int:
    BIBLIO.mkdir(parents=True, exist_ok=True)
    for d in todas():  # lo que quedó a medias la vez anterior vuelve a la cola
        if d.get("estado") in ("en cola", "transcribiendo"):
            d["estado"] = "en cola"
            guardar(d["id"], d)
            cola.put(("todo", d["id"]))
        elif d.get("estado") in ("escuchando", "cerrando"):  # escucha cortada: se transcribe lo que alcanzó a llegar
            d["estado"] = "cerrando"
            guardar(d["id"], d)
            for i, p in enumerate(sorted((BIBLIO / d["id"]).glob("parte-*.webm"))):
                if i >= d.get("trozos_listos", 0):
                    cola.put(("trozo", d["id"], p.name, i * TROZO_S, False))
            cola.put(("fin", d["id"]))
    try:
        servidor = ThreadingHTTPServer(("127.0.0.1", PUERTO), Manejador)
    except OSError:
        print(f"Ya está abierto en {ORIGEN}")
        if "--sin-navegador" not in sys.argv:
            webbrowser.open(ORIGEN)
        return 0
    threading.Thread(target=trabajador, daemon=True).start()
    print(f"private_squire en {ORIGEN} · biblioteca: {BIBLIO}")
    print("Cierra esta ventana o aprieta Ctrl+C para apagarlo.")
    if "--sin-navegador" not in sys.argv:
        webbrowser.open(ORIGEN)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
