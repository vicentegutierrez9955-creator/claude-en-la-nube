"""Videos 9 (guion 78) y 10 (guion 76): cada uno con 3 ganchos y el mismo cuerpo. Clips completos (sin cortar nada),
subtítulos grandes palabra por palabra y un título arriba (puede cambiar dentro de un clip). Uso: python3 editar_versiones.py [v9|v10]"""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/tmp/claude-0/-home-user-claude-en-la-nube/0aad6c5e-f2c5-5802-93dc-0e0f5e29a4b5/scratchpad/videos')
import editar as E

AQUI = Path(__file__).parent
CLIPS = AQUI / 'clips'
FUENTES = Path('/tmp/claude-0/-home-user-claude-en-la-nube/0aad6c5e-f2c5-5802-93dc-0e0f5e29a4b5/scratchpad/videos/fuentes')
E.D = CLIPS

# Correcciones de la transcripción (lo que se escuchó mal), por clip.
ARREGLOS = {
    'v10_2325': [('pedirle a la idea', 'pedirle a la IA')],
    'v10_2349': [('reservadoras', 'reservas'), ('Después de eso se vienen', 'Después de eso, se vienen')],
    'v10_2350': [('Vercelab', 'vercel.app'), ('los datos de vuelvo.', 'los datos.')],
    'v10_2352': [('Comenten Prompt', 'Comenten PROMPT')],
}

def texto(c):
    t = ' '.join(s['text'].strip() for s in json.load(open(CLIPS / f'{c}.json')))
    for a, b in ARREGLOS.get(c, []):
        assert a in t, (c, a)
        t = t.replace(a, b)
    return t

# Títulos: una tupla (número, línea 1, línea 2) o una lista [(segundo dentro del clip, tupla), ...]
VIDEOS = {
    'v9': {
        'ganchos': [
            ('software-3-cosas-g1-una-tarde', 'v9_2300', ('', 'Que tu software', 'sirva: 3 cosas')),
            ('software-3-cosas-g2-antes-de-programar', 'v9_2301', ('', 'Haz estas 3', 'cosas antes')),
            ('software-3-cosas-g3-no-es-programar', 'v9_2303', ('', 'Lo que importa', 'no es programar')),
        ],
        'cuerpo': [
            ('v9_2308', ('1.', 'Planificar', 'los procesos')),
            ('v9_2311', ('2.', 'Conectarlo', 'fácil de usar')),
            ('v9_2312', ('3.', 'Verlo', 'funcionando')),
            ('v9_2313', [(0, ('', 'El código es', 'lo más barato')), (7.5, ('', '¿Qué proceso te', 'quita tiempo?'))]),
        ],
    },
    'v10': {
        'ganchos': [
            ('web-agenda-sola-g1-atiendes-con-hora', 'v10_2322a', ('', '¿Atiendes', 'con hora?')),
            ('web-agenda-sola-g2-te-enseno', 'v10_2322b', ('', 'Una web que', 'agenda sola')),
            ('web-agenda-sola-g3-en-este-video', 'v10_2323', ('', 'Web que agenda', 'sola + panel')),
        ],
        'cuerpo': [
            ('v10_2325', ('1.', 'Pídele tu web', 'a la IA')),
            ('v10_2348', ('1.', 'Pídele tu web', 'a la IA')),
            ('v10_2349', [(0, ('2.', 'Cuenta en', 'Vercel')), (11.4, ('3.', 'Conéctala', 'con Claude'))]),
            ('v10_2350', [(0, ('4.', 'Tu web', 'publicada')), (14.7, ('', 'Tu panel', 'de reservas')),
                          (38.2, ('', 'Reservo', 'como cliente')), (61.7, ('', 'Aparece sola', 'en tu panel'))]),
            ('v10_2352', ('', 'Comenta', 'PROMPT')),
        ],
    },
}

def linea_titulo(ini, fin, n, l1, l2):
    num = f"{{\\c{E.LIMA}}}{n}{{\\c{E.BLANCO}}} " if n else ''
    return f"Dialogue: 1,{E.ts(ini)},{E.ts(fin)},Titulo,,0,0,0,,{{\\fad(120,200)\\t(0,180,\\fscx112\\fscy112)\\t(180,320,\\fscx100\\fscy100)}}{num}{l1}\\N{l2}"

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

TROZOS = AQUI / 'trozos'; TROZOS.mkdir(exist_ok=True)
def trozo(c):
    f = CLIPS / f'{c}.mov'
    o, oa = TROZOS / f'{c}.mp4', TROZOS / f'{c}.wav'
    dur = E.duracion(f)
    if not o.exists():
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-threads', '3', '-i', str(f), '-an',
                        '-vf', f"{hdr(f)}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30",
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', str(o.with_suffix('.tmp.mp4'))], check=True)
        o.with_suffix('.tmp.mp4').rename(o)
    if not oa.exists():
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(f), '-vn',
                        '-af', f'aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{dur:.3f},afade=t=in:d=0.01,afade=t=out:st={max(0, dur - 0.015):.3f}:d=0.015',
                        '-ar', '48000', '-ac', '2', str(oa)], check=True)
    return o, oa, dur

def armar(nombre, clips):
    ev, base, tramos = [], 0.0, []   # tramos: (inicio, fin, título)
    lv, la = [], []
    for c, tt in clips:
        o, oa, largo = trozo(c)
        lv.append(o); la.append(oa)
        pal = [(w, (base + s, base + e)) for w, (s, e) in E.alinear(c, texto(c))]
        ev += subs(pal, base + largo)
        partes = tt if isinstance(tt, list) else [(0, tt)]
        for i, (t0, t) in enumerate(partes):
            t1 = partes[i + 1][0] if i + 1 < len(partes) else largo
            tramos.append([base + t0, base + t1, t])
        base += largo
    juntos = []   # tramos seguidos con el mismo título se juntan
    for tr in tramos:
        if juntos and juntos[-1][2] == tr[2] and abs(juntos[-1][1] - tr[0]) < 0.01:
            juntos[-1][1] = tr[1]
        else:
            juntos.append(tr)
    ev += [linea_titulo(a, b, *t) for a, b, t in juntos]
    sub = AQUI / f'{nombre}.ass'
    sub.write_text(E.CABECERA + '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n' + '\n'.join(ev) + '\n', encoding='utf-8')
    fv = TROZOS / f'{nombre}-v.txt'; fv.write_text(''.join(f"file '{x}'\n" for x in lv))
    fa = TROZOS / f'{nombre}-a.txt'; fa.write_text(''.join(f"file '{x}'\n" for x in la))
    out = AQUI / 'listos' / f'{nombre}.mp4'; out.parent.mkdir(exist_ok=True)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-threads', '3', '-f', 'concat', '-safe', '0', '-i', str(fv), '-f', 'concat', '-safe', '0', '-i', str(fa),
                    '-filter_complex', f"[0:v]ass={sub}:fontsdir={FUENTES}[vout];[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]",
                    '-map', '[vout]', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                    '-g', '30', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', str(out)], check=True)
    print('listo', out.name, round(E.duracion(out), 2), 's', round(out.stat().st_size / 1e6, 1), 'MB', flush=True)

for clave in (sys.argv[1:] or list(VIDEOS)):
    v = VIDEOS[clave]
    for nombre, gancho, tt in v['ganchos']:
        armar(nombre, [(gancho, tt)] + v['cuerpo'])
