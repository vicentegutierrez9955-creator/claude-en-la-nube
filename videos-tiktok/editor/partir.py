"""Parte un video en pedazos MP4 de menos de 19 MiB, cortando en fotogramas clave y sin recomprimir.
Uniéndolos con el concat de ffmpeg (-c copy) vuelve a quedar el mismo video, con la misma calidad.
Uso: python3 partir.py <video.mp4> <carpeta de salida>"""
import json, subprocess, sys
from pathlib import Path

LIMITE = 18.5 * 1048576
f, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
pk = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'packet=pts_time,size,flags,stream_index', '-of', 'json', str(f)]))['packets']
# tamaño acumulado (video y audio) en el momento de cada fotograma clave del video
total, claves = 0, []
for p in sorted(pk, key=lambda p: float(p.get('pts_time', 0))):
    if p['stream_index'] == 0 and 'K' in p['flags']:
        claves.append((float(p['pts_time']), total))
    total += int(p['size'])
cortes, inicio_bytes, previo = [], 0, None
for t, b in claves[1:]:
    if b - inicio_bytes > LIMITE:
        if previo is None:
            sys.exit('un tramo entre fotogramas clave pesa más que el límite')
        cortes.append(previo[0]); inicio_bytes = previo[1]
    previo = (t, b)
if total - inicio_bytes > LIMITE:
    cortes.append(previo[0])
base = f.stem
subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', str(f), '-map', '0', '-c', 'copy', '-f', 'segment',
                '-segment_times', ','.join(f'{c:.3f}' for c in cortes), '-segment_format', 'mp4',
                '-segment_format_options', 'movflags=+faststart', str(out / f'{base}.parte%02d.mp4')], check=True)
for p in sorted(out.glob(f'{base}.parte*.mp4')):
    print(p.name, p.stat().st_size, round(p.stat().st_size / 1048576, 2), 'MiB')
