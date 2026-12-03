"""Herramientas comunes para editar los videos de STPyme (reconstruido el 2 dic a partir del editor anterior).
Subtítulos grandes palabra por palabra (la palabra que se dice en lima), títulos arriba, HDR del iPhone a SDR."""
import difflib, json, re, subprocess, unicodedata
from pathlib import Path

D = Path(__file__).parent
SALIDA = D / 'listos'
SALIDA.mkdir(exist_ok=True)
LIMA, OSCURO, BLANCO = '&H003BF3C5', '&H00121A0F', '&H00FFFFFF'
TAM_SUB, MAX_LETRAS = 100, 16
COLOR = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"

CABECERA = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Poppins ExtraBold,{TAM_SUB},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,7,3,2,70,70,540,1
Style: Titulo,Poppins Black,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,8,3,8,60,60,210,1

"""

def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    w = ''.join(c for c in w if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', w)

def duracion(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]).decode())

def alinear(clip, texto):
    """Da a cada palabra del texto corregido el tiempo de la palabra que se dijo (de la transcripción)."""
    datos = json.load(open(D / f'{clip}.json'))
    orig = [(norm(w['w']), w['s'], w['e']) for seg in datos for w in seg['words'] if norm(w['w'])]
    corr = texto.split()
    t = [None] * len(corr)
    sm = difflib.SequenceMatcher(a=[o[0] for o in orig], b=[norm(c) for c in corr], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                t[j1 + k] = (orig[i1 + k][1], orig[i1 + k][2])
        elif tag == 'replace':
            s, e, n = orig[i1][1], orig[i2 - 1][2], j2 - j1
            for k in range(n):
                t[j1 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
    i = 0
    while i < len(t):  # palabras agregadas: se reparten entre la anterior y la siguiente
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None:
                j += 1
            p = t[i - 1][1] if i > 0 else 0.0
            q = t[j][0] if j < len(t) else p + 0.4 * (j - i)
            if q - p < 0.15 * (j - i):
                q = p + 0.25 * (j - i)
            for k in range(i, j):
                a = p + (q - p) * (k - i) / (j - i)
                t[k] = (a, a + (q - p) / (j - i))
            i = j
        i += 1
    return list(zip(corr, t))

def bloques(palabras):
    """Frases cortas (hasta 3 palabras y 16 letras) para que la letra grande quepa en una línea; corta en comas y puntos."""
    out, cur = [], []
    for w, tt in palabras:
        largo = len(' '.join(x[0] for x in cur + [(w, tt)]))
        if cur and (len(cur) >= 3 or largo > MAX_LETRAS):
            out.append(cur); cur = []
        cur.append((w, tt))
        if w[-1] in '.,:;?!':
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out

def ts(x):
    x = max(0, x)
    return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}'

def limpia(w):
    return re.sub(r'[.,:;]$', '', w).replace('{', '').replace('}', '')
