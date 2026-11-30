---
name: transcribir
description: Use when the user asks to transcribe an audio or video file (WhatsApp .opus, voice notes, meeting recordings, .m4a, .mp3, .mp4) on their Mac. Runs Whisper locally; nothing leaves the computer.
---

# Transcribir audios en local

1. Comprueba que existe `~/.local/bin/transcribir`. Si no, dile al usuario que corra `./instalar.sh` del repo no_escucho_audios.
2. Corre `~/.local/bin/transcribir "<ruta>"` (agrega `--srt` si pide subtítulos, `--tiempos` si pide marcas de tiempo, `--idioma xx` si el idioma es raro).
3. Lee el `.txt` que queda al lado del audio y entrega lo que pidió: el texto, un resumen o los pendientes.

Nunca subas el audio ni el texto a un servicio externo para transcribirlo.
