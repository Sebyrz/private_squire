# private_squire

Tu escudero privado: transcribe audios y videos en tu Mac. Sin internet, sin cuenta y sin suscripción. El audio no sale de tu computador.

Abres **Private Squire**, arrastras o pegas tus grabaciones (audios de WhatsApp, notas de voz, reuniones, videos) y tu escudero las escribe. Después buscas cualquier palabra en todas tus transcripciones. Solo guarda el texto con sus minutos: el audio se borra apenas se transcribe.

En un MacBook Air M5, un audio de 3 minutos queda transcrito en 40 segundos.

<img src="grafica/is-listening.png" width="560" alt="private_squire is listening">

<sub>El meme es una parodia sobre una viñeta de Chainsaw Man (Tatsuki Fujimoto). La viñeta no es nuestra y no entra en la licencia MIT; el búho sí.</sub>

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

**La interfaz:** abre `Private Squire` en `~/Applications` (o escribe `squire` en la terminal). Se abre en tu navegador, en `127.0.0.1:8765`: una página servida por tu propio Mac, que no está en internet.

- Arrastra los audios, elígelos o pégalos con ⌘V (cópialos en el Finder con ⌘C). También puedes pegar la ruta de un archivo.
- **Buscar:** escribe una palabra y te muestra cada grabación y cada frase donde aparece, sin importar los tildes.
- Cada frase trae su minuto. Puedes copiar el texto o descargarlo en .txt, con los minutos.
- La biblioteca vive en `~/.private_squire/biblioteca`, fuera de iCloud, y guarda solo texto. Si quieres conservar el audio para volver a escucharlo, abre la app con `SQUIRE_GUARDAR_AUDIO=1 squire`.

**Activar escucha (en vivo):** aprieta **● ACTIVAR ESCUCHA**. Escucha tu micrófono y, si dejas marcada la opción, el audio de una pestaña de Chrome (Meet, YouTube, una llamada): Chrome te pide elegir la pestaña y hay que activar *Compartir audio*. Mientras escucha, el búho se despierta con un punto rojo, el marco se pone rojo y la pestaña dice "● Escuchando". Cada 10 segundos guarda un trozo en tu Mac y las palabras van apareciendo en un visor en vivo. Si escribes una palabra en el buscador mientras escucha, la marca y te avisa apenas alguien la dice. Al detener, el búho vuelve a dormir y queda la transcripción completa con sus minutos.

**Arrastrar al ícono:** suelta un audio encima de `Private Squire` y queda un `.txt` al lado del archivo.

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

- El audio de todo el computador (no de una pestaña) depende de tu versión de Chrome y macOS. Lo seguro es compartir la pestaña de Meet.
- Si escuchas con parlantes, el micrófono también capta lo que suena: mejor con audífonos.
- No separa quién habla.
- La interfaz queda corriendo en segundo plano. Para apagarla: `pkill -f squire_app.py`.
- La primera transcripción después de abrirla tarda unos 30 s más mientras carga el modelo.

---

**English:** private, offline speech-to-text for Apple Silicon Macs. Drop or paste recordings into a local web UI, search every word across them and click a line to jump to that moment in the audio. Nothing leaves your machine. Install with `./instalar.sh`, then `transcribir file.m4a`.

MIT · [Sebastián Romero](https://www.linkedin.com/in/sebromerocc/)
