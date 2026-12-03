# Notas para Claude

**Responde siempre en español**, en todo lo que le escribas al usuario.

## Anotar cada trabajo en el panel de clientes

El equipo lleva sus clientes en el panel https://plantillas-omega.vercel.app/panel.
Al terminar cada trabajo (una maqueta, una página, un cambio para un cliente, una
planilla, etc.), anótalo en la pestaña "Trabajos" del panel:

1. Arma el link con `scripts/anotar-trabajo.py` (lee la clave de `PANEL_API_TOKEN`).
   Usa un `id` único y estable por trabajo (ej. `t-jc-pagina-renta`) para no duplicar.
2. Ábrelo con un GET; desde este entorno, con `web_fetch_vercel_url` del conector de
   Vercel (el dominio no es accesible con curl). Debe responder `{"ok":true}`.

Cuando hagas una maqueta o propuesta para un negocio que todavía no es cliente, agrégalo
también como prospecto (`scripts/anotar-trabajo.py --prospecto ...`) con el link de la
maqueta en `creado`, y anota el trabajo con su `prospectoId`. Aparece en la pestaña
Clientes, sección Prospectos.

Si `PANEL_API_TOKEN` no está en el entorno, pídele al usuario que la agregue como
variable de entorno del ambiente de Claude Code (nunca la escribas en el repositorio:
es público).

## Despliegue

El sitio vive en el proyecto `plantillas` de Vercel (team `team_OAurKsI9bj0RtUt4Sq6im9Ik`,
proyecto `prj_M4iuHIAX69tyxDOAeeGuP0s3E8to`) y se publica con el conector de Vercel
subiendo archivos, no desde Git.

## Subir videos a TikTok (link público + Metricool)

Cuando el usuario diga "súbelo" con un video que editamos:

1. Sube el archivo sin recomprimir con `node scripts/subir-video.mjs <video.mp4>` (necesita `npm ci`). Usa la página
   stpyme.cl/api/publico/subidas con la clave de API del panel, que el proxy del entorno pone en la cabecera
   `X-Panel-Token` (secreto de red para `stpyme.cl` en la configuración del entorno; nunca la escribas aquí).
   Imprime el link público del video.
2. Prográmalo en Metricool (solo TikTok) con ese link y su descripción.
3. Anótalo en el artefacto "Videos para TikTok" (https://claude.ai/artifact/ARZFCor1TDAV7hg7pB2seW, colección `videos`).

Renderiza los videos con `-g 30` (un fotograma clave por segundo).
