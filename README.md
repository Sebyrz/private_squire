# private_squire

Tu escudero privado: transcribe audios y videos en tu Mac. Sin internet, sin cuenta y sin suscripción. El audio no sale de tu computador.

Arrastras un audio de WhatsApp, una nota de voz o la grabación de una reunión al ícono **Transcribir** y te abre el texto.

En un MacBook Air M5, un audio de 3 minutos queda transcrito en 40 segundos.

<img src="grafica/post.png" width="420" alt="private_squire">

## Qué necesitas

- Mac con chip Apple (M1 o más nuevo). En Intel no corre.
- [Homebrew](https://brew.sh).
- 2 GB libres para el modelo (Whisper large-v3-turbo). Se descarga una sola vez.

## Instalar

```bash
git clone https://github.com/Sebyrz/private_squire
cd private_squire
./instalar.sh
```

## Usar

**Sin terminal:** arrastra uno o varios archivos a `~/Applications/Transcribir.app`. Queda un `.txt` al lado de cada audio y se abre solo.

**Con terminal:**

```bash
transcribir nota.opus
transcribir ~/Downloads/*.m4a --srt        # subtítulos además del texto
transcribir reunion.mp4 --tiempos          # marca de tiempo por línea
transcribir audio.mp3 --idioma en          # si la detección de idioma falla
```

Lee .opus, .ogg, .m4a, .mp3, .wav, .mp4, .mov y todo lo que ffmpeg entienda. Detecta el idioma solo.

**Con Claude Code:** copia `skill/` a `~/.claude/skills/transcribir/` y pídele "transcribe este audio y sácame los pendientes".

## Cómo funciona

[mlx-whisper](https://github.com/ml-explore/mlx-examples/tree/main/whisper) corre el modelo Whisper en el chip del Mac. Cuando el modelo ya está descargado, el script pone `HF_HUB_OFFLINE=1` y no se conecta a nada.

## Lo que no hace (todavía)

- No graba reuniones en vivo: transcribe archivos. Si grabas la reunión, después la transcribe.
- No separa quién habla.

---

**English:** private, offline speech-to-text for Apple Silicon Macs. Drag an audio or video onto the app and get a `.txt` next to it. Nothing leaves your machine. Install with `./instalar.sh`, then `transcribir file.m4a`.

MIT · [Sebastián Romero](https://www.linkedin.com/in/sebromerocc/)
