# Editor de videos de TikTok

Herramientas con las que se editan los videos (subtítulos grandes palabra por palabra, títulos arriba, HDR del iPhone a SDR).

- `editar.py`: piezas comunes (estilos de subtítulos, alineación de palabras, tiempos).
- `editar_tk.py`: video de Ecotuerca / Tuerkit. `python3 editar_tk.py <asis|au4|au5|au6|anuncio>` arma cada versión del gancho.
  Necesita los clips crudos de Dropbox (carpeta "Video Tuerkit") en `tuerkit-crudo/`, los audios en `tkwav/`
  (las transcripciones de `transcripciones/` van ahí también) y la fuente Poppins en `fuentes/`.
- `transcribir.py`: transcripción palabra por palabra con faster-whisper.
- `partir.py`: parte un video en pedazos de menos de 20 MB sin recomprimir.
- `subtitulos/`: los .ass de las 5 versiones de Ecotuerca.

Para subir a TikTok, mira la sección "Subir videos a TikTok" de CLAUDE.md.
