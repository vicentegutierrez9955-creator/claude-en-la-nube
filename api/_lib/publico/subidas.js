// Subidas del equipo a links públicos (página /subir): videos, fotos o PDF a calidad original, para pegarlos en
// Metricool, mandarlos por WhatsApp o usarlos en las webs. El navegador sube el archivo directo a Vercel Blob
// (almacenamiento público propio "subidas-publicas", en partes si es grande); este endpoint solo da el permiso
// y solo a quien entró al panel con la clave del equipo. Nada de lo que se sube toca el CRM.
//
//   GET                        → { sesion, listo, modo, archivos? } (archivos solo con sesión)
//   POST (eventos de @vercel/blob/client) → permiso para subir un archivo
//
// Quién puede subir: quien entró al panel con la clave del equipo, o Claude con la clave de API del panel
// (PANEL_API_TOKEN, en la cabecera x-panel-token), para subir los videos que edita y programarlos en Metricool.
//
// Credenciales del almacenamiento: SUBIDAS_READ_WRITE_TOKEN (clave fija) o, si no está, la identidad del proyecto
// (OIDC) con SUBIDAS_STORE_ID, que aparece al conectar el almacenamiento al proyecto con el prefijo SUBIDAS.
import { handleUpload, handleUploadPresigned } from '@vercel/blob/client';
import { issueSignedToken, list } from '@vercel/blob';
import { timingSafeEqual } from 'node:crypto';
import { json, sesion } from '../panel.js';

const CARPETA = 'subidas/';
const MAX_BYTES = 5 * 1024 * 1024 * 1024; // 5 GB por archivo
const TIPOS = ['video/*', 'image/*', 'audio/*', 'application/pdf', 'application/zip'];
const ALMACEN = 'store_FuXqbqKFnvVrCLWG'; // subidas-publicas (el id no es secreto: va en cada link)

const clave = () => process.env.SUBIDAS_READ_WRITE_TOKEN || '';
const almacen = () => process.env.SUBIDAS_STORE_ID || ALMACEN;
const modo = () => (clave() ? 'token' : 'oidc');
// La identidad OIDC se pasa explícita: si faltara, la librería usaría BLOB_READ_WRITE_TOKEN (el Blob privado del
// panel) y las subidas irían al lugar equivocado. Sin clave ni OIDC, simplemente no se puede subir.
const oidc = (request) => request.headers.get('x-vercel-oidc-token') || process.env.VERCEL_OIDC_TOKEN || '';
function credenciales(request) {
  if (clave()) return { token: clave() };
  const t = oidc(request);
  if (!t) throw new Error('Sin SUBIDAS_READ_WRITE_TOKEN ni identidad OIDC del proyecto');
  return { oidcToken: t, storeId: almacen() };
}

function claveDeApi(request) {
  const real = process.env.PANEL_API_TOKEN || '';
  const dada = request.headers.get('x-panel-token') || '';
  const a = Buffer.from(real), b = Buffer.from(dada);
  return real.length >= 16 && a.length === b.length && timingSafeEqual(a, b);
}
const quienSube = (request) => sesion(request) || (claveDeApi(request) ? { nombre: 'Claude' } : null);

// Nombre del archivo: subidas/AAAA-MM-DD/<nombre-limpio>.<ext> (Blob le agrega un sufijo para no pisar otro).
export function rutaValida(pathname) {
  return typeof pathname === 'string' && pathname.length <= 200 && pathname.startsWith(CARPETA) && !pathname.includes('..') && /^[a-z0-9/._-]+$/i.test(pathname);
}

async function archivos(request) {
  const r = await list({ prefix: CARPETA, limit: 100, ...credenciales(request) });
  return r.blobs
    .sort((a, b) => new Date(b.uploadedAt) - new Date(a.uploadedAt))
    .map((b) => ({ url: b.url, nombre: b.pathname.slice(CARPETA.length), bytes: b.size, fecha: b.uploadedAt }));
}

// Comprueba que hay credenciales que sirven (sin entregarlas).
async function listo(request) {
  try {
    if (clave()) return true;
    await issueSignedToken({ ...credenciales(request), pathname: `${CARPETA}_prueba`, operations: ['put'], validUntil: Date.now() + 60_000 });
    return true;
  } catch (e) {
    console.error('subidas: sin acceso al almacenamiento', e?.message || e);
    return false;
  }
}

export default {
  async fetch(request) {
    const quien = quienSube(request);
    if (request.method === 'GET') {
      const ok = await listo(request);
      const base = { sesion: Boolean(quien), nombre: quien?.nombre || null, listo: ok, modo: modo() };
      if (!quien || !ok) return json(base);
      try {
        return json({ ...base, archivos: await archivos(request) });
      } catch (e) {
        console.error('subidas: no se pudo listar', e?.message || e);
        return json({ ...base, archivos: [] });
      }
    }
    if (request.method !== 'POST') return json({ error: 'Método no permitido' }, 405);
    if (!quien) return json({ error: 'Entra al panel con la clave del equipo para subir archivos.' }, 401);

    let body;
    try { body = await request.json(); } catch { return json({ error: 'Datos inválidos' }, 400); }
    const pathname = body?.payload?.pathname;
    if ((body?.type === 'blob.generate-client-token' || body?.type === 'blob.generate-presigned-url') && !rutaValida(pathname)) {
      return json({ error: 'Nombre de archivo no válido' }, 400);
    }
    const permiso = { allowedContentTypes: TIPOS, maximumSizeInBytes: MAX_BYTES };
    const meta = JSON.stringify({ subidoPor: quien.nombre });
    try {
      if (modo() === 'token') {
        const r = await handleUpload({
          body,
          request,
          token: clave(),
          onBeforeGenerateToken: async () => ({ ...permiso, addRandomSuffix: true, tokenPayload: meta }),
        });
        return json(r);
      }
      const r = await handleUploadPresigned({
        body,
        request,
        // No se pide aviso al terminar (el navegador ya recibe el link), así que la clave de avisos no se usa.
        webhookPublicKey: process.env.SUBIDAS_WEBHOOK_PUBLIC_KEY || 'sin-avisos',
        getSignedToken: async (ruta) => ({
          token: await issueSignedToken({ ...credenciales(request), pathname: ruta, operations: ['put'], validUntil: Date.now() + 60 * 60 * 1000, ...permiso }),
          urlOptions: { ...permiso, addRandomSuffix: true },
        }),
      });
      return json(r);
    } catch (e) {
      console.error('subidas: no se pudo dar permiso', e?.message || e);
      return json({ error: 'No se pudo preparar la subida. Revisa que el almacenamiento esté conectado al proyecto.' }, 500);
    }
  },
};
