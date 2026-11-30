#!/bin/bash
# Instala private_squire: la interfaz (squire), el comando transcribir y la app Private Squire.
set -euo pipefail

[ "$(uname -s)" = "Darwin" ] && [ "$(uname -m)" = "arm64" ] || {
  echo "Esto corre solo en Mac con chip Apple (M1 o más nuevo)."; exit 1; }

if ! command -v brew >/dev/null; then
  echo "Falta Homebrew. Instálalo desde https://brew.sh y vuelve a correr esto."; exit 1
fi
for p in ffmpeg uv; do command -v "$p" >/dev/null || brew install "$p"; done

AQUI="$(cd "$(dirname "$0")" && pwd)"
CASA="$HOME/.private_squire"
BIN="$HOME/.local/bin"
mkdir -p "$CASA" "$BIN" "$HOME/Applications"

echo "Instalando Whisper para Apple (mlx-whisper)..."
[ -x "$CASA/venv/bin/python" ] || uv venv --quiet --python 3.12 "$CASA/venv"
uv pip install --quiet --python "$CASA/venv/bin/python" mlx-whisper
cp "$AQUI/transcribir.py" "$AQUI/squire_app.py" "$CASA/"
rm -rf "$CASA/ui" && cp -R "$AQUI/ui" "$CASA/ui"

FFMPEG_DIR="$(dirname "$(command -v ffmpeg)")"
cat > "$BIN/transcribir" <<WRAP
#!/bin/bash
export PATH="$FFMPEG_DIR:\$PATH"
exec "$CASA/venv/bin/python" "$CASA/transcribir.py" "\$@"
WRAP
chmod +x "$BIN/transcribir"
cat > "$BIN/squire" <<WRAP
#!/bin/bash
export PATH="$FFMPEG_DIR:\$PATH"
exec "$CASA/venv/bin/python" "$CASA/squire_app.py" "\$@"
WRAP
chmod +x "$BIN/squire"

# App de arrastrar y soltar
rm -rf "$HOME/Applications/Transcribir.app" "$HOME/Applications/Private Squire.app"
osacompile -o "$HOME/Applications/Private Squire.app" "$AQUI/PrivateSquire.applescript" >/dev/null

echo "Descargando el modelo una sola vez (~1,6 GB)..."
"$CASA/venv/bin/python" -c "from huggingface_hub import snapshot_download as d; d('mlx-community/whisper-large-v3-turbo')" >/dev/null

case ":$PATH:" in *":$BIN:"*) ;; *)
  echo "export PATH=\"$BIN:\$PATH\"" >> "$HOME/.zshrc"
  echo "(Agregué $BIN a tu PATH en ~/.zshrc; abre una terminal nueva.)";;
esac

echo
echo "Listo. Desde ahora no necesita internet."
echo "  · Abre Private Squire (en ~/Applications): se abre en tu navegador"
echo "  · O arrastra un audio encima del ícono"
echo "  · O en la terminal: squire  ·  transcribir audio.opus"
