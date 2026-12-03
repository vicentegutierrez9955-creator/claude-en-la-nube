// Sube videos a stpyme.cl (Vercel Blob público "subidas-publicas") y escribe sus links. Sin recomprimir.
// Uso: node scripts/subir-video.mjs <video.mp4> [...]   → imprime "archivo<TAB>url" por línea
// La clave de API del panel la pone el proxy del entorno en la cabecera x-panel-token (aquí va un valor falso).
import { readFile } from 'node:fs/promises';
import { basename } from 'node:path';
const { uploadPresigned, upload } = await import('@vercel/blob/client');
const API = 'https://stpyme.cl/api/publico/subidas';
const headers = { 'x-panel-token': process.env.PANEL_API_TOKEN || 'clave-la-pone-el-proxy' }; // o la variable PANEL_API_TOKEN
const estado = await (await fetch(API, { headers })).json();
if (!estado.sesion) { console.error('stpyme.cl no reconoció la clave de API del panel'); process.exit(2); }
if (!estado.listo) { console.error('el almacenamiento de subidas no está conectado al proyecto en Vercel'); process.exit(3); }
const subir = estado.modo === 'token' ? upload : uploadPresigned;
const dia = new Date().toLocaleDateString('sv-SE', { timeZone: 'America/Santiago' });
for (const f of process.argv.slice(2)) {
  const datos = await readFile(f);
  const nombre = basename(f).toLowerCase().replace(/[^a-z0-9._-]+/g, '-');
  let ultimo = -10;
  const r = await subir(`subidas/${dia}/${nombre}`, new Blob([datos], { type: 'video/mp4' }), {
    access: 'public', handleUploadUrl: API, headers, multipart: true, contentType: 'video/mp4',
    onUploadProgress: ({ percentage }) => { if (percentage - ultimo >= 25) { ultimo = percentage; console.error(`${nombre} ${Math.round(percentage)}%`); } },
  });
  const h = await fetch(r.url, { method: 'HEAD' });
  console.log(`${basename(f)}\t${r.url}\t${h.headers.get('content-length')}`);
}
