# Plan por fases — cierre del sitio, blog y video (28-11-2026)

Pedido de Ernesto (27-11, noche): última comparación con las fotos, terminar detalles, mejorar el sitio y la
navegación 3D libre ("es como enredada"), que se vea premium, subir los ~7.000 blogs tal como están
(Antigravity termina el resto), hacer un video bien editado y subirlo a YouTube. Más la nota de voz de la
propietaria del 14-11 (`transcripcion-nota-de-voz-2026-11-14.txt`).

## Fase 1 · Última comparación con las fotos y detalles — hecha
- **Terapia con familiares** (pedido de la propietaria): ya no es sala de ejercicios. Ahora es una sala de estar
  privada: sofá, dos sillones, mesa de centro, mesita, lámpara de pie y planta (`blender/amueblado.py`); sin
  camilla, barras paralelas, bicicleta ni espejo (`acabados.py`). Render nuevo (`avances/int_casa_terapia.jpg`
  y su miniatura), 360° nuevo (`pano/terapia-amarilla.jpg`), textos de `/recorrido` e `/interiores`.
  Se quitó del sitio la foto "así quedará" con aparatos (`fotos-despues/terapia.jpg`): en esa parada queda la
  foto real y el render nuevo.
- Comparación de las 20 fotos y 6 videos del 31-10 contra el modelo: lo exterior ya estaba ajustado en las
  rondas 1 a 5 (`fase-mapa.md`). Lo que sigue pendiente depende de medidas en sitio o de la propietaria (ver
  "Pendientes que no se pueden cerrar desde aquí").

## Fase 2 · Navegación 3D más simple y sitio premium — hecha
- **/recorrido**: se quitaron los controles que enredaban (bloque Maqueta/Caminar, panel de niveles a la
  derecha, botones de nombres y de pantalla completa). Ahora la navegación es por niveles, como un tour:
  Vista general → edificio → planta → espacio, con unas **migas** arriba (Vista general › Edificio gris ›
  Planta baja | Planta alta › Personas encamadas) y etiquetas grandes "Casa amarilla · entrar" y
  "Edificio gris · entrar" en la vista general. Abajo: "Recorrido guiado" con texto, la tira de paradas,
  Espacios y Planos. Caminar queda como "Caminar aquí" en la ficha, con un botón "Salir de caminar".
- La maqueta gira sola, despacio, en la vista general cuando nadie la toca; el pivote no sale del terreno y no
  se puede alejar tanto (ya no se pierde la maqueta).
- El césped ya no llega al horizonte: la propiedad queda en un claro que se funde con una bruma marfil
  (`BRUMA` en `visor/realismo.ts`), también en la portada.
- Títulos con serif editorial (Fraunces, servida desde el sitio) en todo el sitio.

## Fase 3 · Blog — hecha
- `web/scripts/importar_blog.py` convierte `Documents/residencia-blog/salida/<idioma>/<categoría>/<slug>.txt`
  en páginas: encabezado → metadatos, `[[slug|texto]]` → enlace real, `{{CTA:...}}` → recuadro con botón en el
  idioma del artículo, imagen destacada del proyecto según la categoría.
- 7.700 artículos publicados: es 2.810 · en 2.800 · de 560 · it 471 · fr 417 · pt 381 · zh 261.
- Rutas: `/blog/<slug>/` (español) y `/<idioma>/blog/<slug>/` (en, de, fr, it, pt, zh); índice por idioma con
  "Guías esenciales" (los 6 pilares), temas y páginas de 24; `hreflang` entre traducciones cuando el artículo
  tiene `GRUPO_TRADUCCION`; datos estructurados `BlogPosting`; todo en el sitemap.
- **Cuando Antigravity termine el resto** (PowerShell, en la carpeta `realstate`):
  ```
  python web/scripts/importar_blog.py "C:\Users\ermom\Documents\residencia-blog\salida"
  git add -A; git commit -m "Blog: artículos nuevos"; git push
  ```
  Vercel publica solo. El script reescribe todo el blog cada vez, así que también entran las correcciones.

## Fase 4 · Video — hecho
- Video de ~1 min 15 s en 1920×1080 (`build/video/residencia-altos.mp4`, fuera de git; los scripts están en
  `docs/video/`): llegada en 3D, la propiedad hoy, datos, seis "hoy → así quedará", interiores (con la sala de
  terapia nueva), jardín, el sitio web y cierre con realstatepanama.com y WhatsApp. Música original
  sintetizada para el video (sin derechos de terceros). Sin nombres de personas.

## Fase 5 · Publicar
- GitHub `EMPmercadeo/realstate` → Vercel `residencia-altos` → https://realstatepanama.com.
- YouTube: el video con título, descripción y enlace al sitio.

## Pendientes que no se pueden cerrar desde aquí
- Preguntas a la propietaria (gerente, 10 u 8 encamadas, cuarto de las puertas de vidrio, área real del lote,
  desnivel del jardín): siguen en `pendientes-prioridad.md` y en el proyecto de Claude.
- Render del sobrevuelo nuevo en la RTX 3080 (`PLAN-GPU.md` §6): con él la portada usa video en vez del 3D en
  vivo y el video de YouTube puede tener tomas aéreas con calidad de render.
- Revisión nativa de los artículos en alemán, francés, italiano, portugués y chino, y revisión legal de los dos
  puntos de "Decisiones normativas" (`residencia-blog/PARA-PUBLICAR.md`).
- Search Console: dar de alta realstatepanama.com y enviar `sitemap-index.xml`.
