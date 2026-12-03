"""Video Ecotuerca / Tuerkit (Dropbox: Video Tuerkit). Uso: python3 editar_tk.py <gancho>   (asis, au4, au5 o au6)
Estructura: gancho (audio del gancho sobre la premiación 01:03-01:07 sin sonido) -> voz en off de Pablo con el contexto
(sobre imágenes de la premiación) -> Vicente mostrando el ERP y la web -> cierre con el anuncio real del segundo lugar.
Nada se corta dentro de los clips. Cada trozo se procesa por separado (los videos 4K juntos no caben en memoria)."""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import editar as E

D = Path(__file__).parent
CRUDO, WAV = D / 'tuerkit-crudo', D / 'tkwav'
GANCHO = sys.argv[1] if len(sys.argv) > 1 else 'asis'

GANCHOS = {  # audio -> (texto dicho, título arriba, nombre del archivo)
    'asis': ("Así fue como sacamos el segundo lugar en una de las primeras hackathons de Chile.", ('', 'Segundo lugar', 'en la Hackathon'), 'gancho1-segundo-lugar'),
    'au4': ("Este proyecto nos dio el segundo lugar en la primera hackathon de la FAE USACH.", ('', 'Segundo lugar', 'FAE USACH'), 'gancho2-este-proyecto'),
    'au5': ("Así fue como nos premiaron por nuestro proyecto en la universidad.", ('', 'Así nos', 'premiaron'), 'gancho3-asi-nos-premiaron'),
    'anuncio': (None, ('', 'Segundo lugar en la', 'primera Hackathon'), 'gancho5-anuncio'),
    'au6': ("Dos semanas trabajando en este software para sacar solo un segundo lugar.", ('', '2 semanas para', 'un segundo lugar'), 'gancho4-dos-semanas'),
}
TEXTO_GANCHO, TITULO_GANCHO, SUFIJO = GANCHOS[GANCHO]
NOMBRE = f'video-ecotuerca-{SUFIJO}'

TEXTOS = {
    GANCHO: TEXTO_GANCHO,
    'p1335': "Demos un fuerte aplauso al segundo equipo ganador.",
    'au2': "Mientras les doy el contexto del proyecto, los dejo con algunos videos y fotos de lo que fue la premiación.",
    'au3': "Este proyecto partió en la hackathon de la FAE USACH, donde trabajamos con un taller mecánico de Puente Alto que se llama Ecotuerca. "
           "Este taller tenía los siguientes problemas. No tenía control de cuánto ganaban, ni cuántos autos entraban, ni cuántos salían. "
           "Y además de todo eso, hacían todo a mano en Excel, todos los presupuestos, y además tenían que estar siempre respondiendo a los clientes sobre el estado del auto.",
    'v1603': "Lo que nosotros le propusimos fue lo siguiente.",
    'v1607': "Un ERP web. Es una página web conectada al panel, donde cada paso del auto desde la entrada hasta la salida está controlado. "
             "Esto está conectado de tal manera que si nosotros ponemos un auto que está en el taller, como por ejemplo este, lo ponemos en la página web, sale el estado en el que está el auto. "
             "Aquí, como pueden ver, este auto, que es un Mazda 3, fue recibido recientemente. Obviamente este es un auto ficticio, porque no vamos a mostrar los autos que están en el taller. "
             "Además de esto, la página web cuenta con todos los servicios que ofrece el taller y la ubicación también, igualmente.",
    'v1612': "La página web sirve para ver en qué estado está tu auto y que no te tengan que estar preguntando todo el rato cómo va el auto. "
             "Como pueden ver, puede estar en reparación, esperando repuesto o listo para retirar. Por ejemplo, probemos el Chevrolet Spark. "
             "Ya lo busqué y está listo para retirar, y podrían ir a buscarlo al taller si es que así quisieran.",
    'v1615': "Este proyecto nos sirvió para quedar en segundo lugar en la hackathon. Y además de eso, con este proyecto nació nuestra empresa, con la que vamos a ayudar a pymes a tecnologizar todas sus operaciones.",
    'v1616': "Dejo un video con la ceremonia, si no me lo creen.",
    'p1314': "Y señoras y señores, el segundo lugar de la Hackathon FAE USACH 2026 es, para el equipo... ¡Artificialmente Inteligentes!",
}

# Bloques: (audio de voz en off o None, [(video, desde, duración, velocidad)], usa el sonido del clip)
BLOQUES = [
    (GANCHO, [('p1335', 63.0, 4.0, None)], False) if GANCHO != 'anuncio' else
    (None, [('p1314', 18.6, 13.9, 1.0)], True),                              # gancho 5: el anuncio real con su sonido
    ('au2', [('p1335', 33.0, None, 1.0)], False),                             # recibiendo el premio en el escenario
    ('au3', [('p1314', 1.0, 9.4, 1.0), ('p1335', 41.0, None, 1.0)], False),   # el equipo esperando + en el escenario con los diplomas
    (None, [('v1603', 0, None, 1.0)], True),
    (None, [('v1607', 0, None, 1.0)], True),
    (None, [('v1612', 0, None, 1.0)], True),
    (None, [('v1615', 0, None, 1.0)], True),
    (None, [('v1616', 0, None, 1.0)], True),
    (None, [('p1314', 17.8, 16.2, 1.0)], True) if GANCHO != 'anuncio' else
    (None, [('p1335', 29.6, 6.4, 1.0)], True),                               # gancho 5: cierra con el aplauso en el escenario
]
# Títulos: (bloque, (palabra que lo inicia, n.ª aparición), (número, línea 1, línea 2)); duran hasta el siguiente o el fin del bloque.
TITULOS = [
    ('au3', ('No', 1), ('1.', 'No sabían', 'cuánto ganaban')),
    ('au3', ('ni', 1), ('2.', 'Ni cuántos autos', 'entraban y salían')),
    ('au3', ('hacían', 1), ('3.', 'Todo a mano', 'en Excel')),
    ('au3', ('respondiendo', 1), ('4.', 'Respondiendo', 'a los clientes')),
    ('v1607', ('Un', 1), ('', 'ERP web', '+ página web')),
    ('v1612', ('La', 1), ('', 'El cliente ve', 'cómo va su auto')),
    ('v1615', ('Este', 1), ('', '2.º lugar', 'y nació la empresa')),
]

def titulo(ini, fin, n, l1, l2, entrada=120):
    num = f"{{\\c{E.LIMA}}}{n}{{\\c{E.BLANCO}}} " if n else ''
    return f"Dialogue: 1,{E.ts(ini)},{E.ts(fin)},Titulo,,0,0,0,,{{\\fad({entrada},200)\\t(0,180,\\fscx112\\fscy112)\\t(180,320,\\fscx100\\fscy100)}}{num}{l1}\\N{l2}"

def subs(pal, fin_bloque):
    ev, bs = [], E.bloques(pal)
    for bi, b in enumerate(bs):
        fin_b = min(b[-1][1][1] + 0.5, fin_bloque)
        if bi + 1 < len(bs):
            fin_b = min(fin_b, bs[bi + 1][0][1][0])
        for wi, (w, (s, e)) in enumerate(b):
            fin = b[wi + 1][1][0] if wi + 1 < len(b) else fin_b
            if fin <= s:
                continue
            txt = ' '.join((f"{{\\c{E.LIMA}}}{E.limpia(x)}{{\\c{E.BLANCO}}}" if k == wi else E.limpia(x)) for k, (x, _) in enumerate(b))
            ev.append(f"Dialogue: 0,{E.ts(s)},{E.ts(fin)},Sub,,0,0,0,,{txt}")
    return ev

def hdr(f):
    t = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', str(f)]).decode()
    return E.COLOR + ',' if ('arib-std-b67' in t or 'smpte2084' in t) else ''

def main():
    E.D = WAV
    plan, t = [], 0.0
    for audio, trozos, propio in BLOQUES:
        dur_audio = E.duracion(CRUDO / f'{audio}.m4a') if audio else None
        piezas, usado = [], 0.0
        for v, ini, dur, vel in trozos:
            total_v = E.duracion(CRUDO / f'{v}.mov')
            if vel is None:
                vel = dur / dur_audio
            if dur is None:
                dur = (dur_audio - usado) * vel if dur_audio else total_v - ini
            dur = min(dur, total_v - ini)
            piezas.append((v, ini, dur, vel))
            usado += dur / vel
        largo = dur_audio if dur_audio else usado
        plan.append((audio, piezas, propio, t, largo))
        t += largo
    total = t

    ev = [titulo(0, plan[0][4], *TITULO_GANCHO, entrada=150)]
    for audio, piezas, propio, base, largo in plan:
        clave = audio or piezas[0][0]
        if propio:
            v, ini, dur, _ = piezas[0]
            pal = [(w, (base + s - ini, base + e - ini)) for w, (s, e) in E.alinear(v, TEXTOS[v]) if ini - 0.05 <= s <= ini + dur]
        else:
            pal = [(w, (base + s, base + e)) for w, (s, e) in E.alinear(audio, TEXTOS[audio])]
        ev += subs(pal, base + largo)
        inicios = []
        for b, (palabra, k), tt in TITULOS:
            if b == clave:
                hits = [tm[0] for w, tm in pal if E.limpia(w) == palabra]
                inicios.append((hits[k - 1], tt))
        for i, (ini_t, tt) in enumerate(inicios):
            fin_t = inicios[i + 1][0] if i + 1 < len(inicios) else base + largo
            ev.append(titulo(ini_t, fin_t, *tt))
    sub = D / f'{NOMBRE}.ass'
    sub.write_text(E.CABECERA + '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n' + '\n'.join(ev) + '\n', encoding='utf-8')

    tmp = D / 'tk-trozos'; tmp.mkdir(exist_ok=True)
    lista, n = [], 0
    for bi, (audio, piezas, propio, base, largo) in enumerate(plan):
        vids = []
        for v, ini, dur, vel in piezas:
            f = CRUDO / f'{v}.mov'
            o = tmp / f'{v}-{ini:.2f}-{dur:.2f}-{vel:.4f}.mp4'
            if not o.exists():   # lo común se reutiliza entre versiones
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', f'{ini:.3f}', '-t', f'{dur:.3f}', '-i', str(f), '-an',
                                '-vf', f"setpts=(PTS-STARTPTS)/{vel:.5f},{hdr(f)}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30",
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', str(o)], check=True)
            vids.append(o); n += 1
        oa = tmp / (f'{piezas[0][0]}-{piezas[0][1]:.2f}-{piezas[0][2]:.2f}.wav' if propio else f'{audio}-{largo:.3f}.wav')
        if propio:
            v, ini, dur, _ = piezas[0]
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ini:.3f}', '-t', f'{dur:.3f}', '-i', str(CRUDO / f'{v}.mov'), '-vn',
                            '-af', f'aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.01,afade=t=out:st={max(0, dur - 0.015):.3f}:d=0.015',
                            '-ar', '48000', '-ac', '2', str(oa)], check=True)
        else:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(CRUDO / f'{audio}.m4a'), '-af', f'aresample=48000,apad,atrim=0:{largo:.3f}',
                            '-ar', '48000', '-ac', '2', str(oa)], check=True)
        lista.append((vids, oa))
    lv = tmp / f'{GANCHO}-videos.txt'; lv.write_text(''.join(f"file '{v}'\n" for vids, _ in lista for v in vids))
    la = tmp / f'{GANCHO}-audios.txt'; la.write_text(''.join(f"file '{a}'\n" for _, a in lista))
    out = E.SALIDA / f'{NOMBRE}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '3', '-f', 'concat', '-safe', '0', '-i', str(lv), '-f', 'concat', '-safe', '0', '-i', str(la),
                    '-filter_complex', f"[0:v]ass={sub}:fontsdir={D / 'fuentes'}[vout];[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]",
                    '-map', '[vout]', '-map', '[aout]',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                    '-g', '30',  # un fotograma clave por segundo: así el video se puede partir en pedazos de menos de 20 MB sin recomprimir
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', str(out)], check=True)
    for audio, piezas, propio, base, largo in plan:
        print(f'{base:6.2f}s +{largo:5.2f}s', audio or '(sonido del clip)', [(v, round(i, 2), round(d, 2), round(s, 3)) for v, i, d, s in piezas])
    print('listo', out, round(total, 2), 's')

if __name__ == '__main__':
    main()
