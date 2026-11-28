# Estado del proyecto (29-10-2026, mañana; al día 28-11-2026)

## 28-11-2026 — cierre: terapia, navegación simple, blog de 7.700 artículos y video
Plan y detalle: `docs/plan-fases-2026-11.md`.
- **Terapia con familiares** = sala de estar privada (nota de voz de la propietaria del 14-11): `blender/amueblado.py`,
  `acabados.py` (sin espejo), `vistas_interiores.py` y `panoramas.py` (cámaras nuevas). Render y 360° nuevos, GLB
  reexportados (`residencia.glb`, `residencia-exterior.glb`), textos. Se borró `fotos-despues/terapia.jpg` (aparatos).
- **/recorrido**: migas (Vista general › edificio › planta › espacio), etiquetas "Casa amarilla · entrar" /
  "Edificio gris · entrar", barra de abajo con "Recorrido guiado", paradas, Espacios y Planos; sin el bloque de
  modos, sin panel de niveles ni botones de nombres/pantalla completa; "Salir de caminar"; giro lento en la vista
  general; pivote limitado al terreno. Bruma marfil alrededor de la propiedad (`BRUMA` en `visor/realismo.ts`).
  `?video` en la portada: captura cuadro a cuadro sin vaivén ni AO (lo usa `docs/video/capturar.py`).
- **Blog**: `web/scripts/importar_blog.py` (re-ejecutable) → `src/content/blog/<idioma>/<slug>.md`; rutas
  `src/pages/blog/[...ruta].astro` y `src/pages/[lang]/blog/[...ruta].astro`; componentes `BlogLista.astro` y
  `BlogPost.astro`; textos de interfaz en 7 idiomas en `src/data/blog.ts`; imágenes en `public/blog-img/`.
- **Sitio**: títulos en Fraunces (serif), Blog en el menú, pie con el blog por idioma, formulario con la opción
  "Recibir novedades" y `?motivo=videollamada|lista|visita`.
- **Video**: `docs/video/` (scripts y texto para YouTube); el mp4 va en `build/video/` (no se sube a git).
- `build/bloqueo/bloqueo.blend` regenerado con bpy 5.2.5 (mismo modelo, con la terapia nueva).


## 09-11-2026 — navegación nueva y dominio
- **Dominio:** `realstatepanama.com` (apex) y `www` (redirige al apex) agregados al proyecto `residencia-altos`
  en Vercel. DNS en Hostinger: `A @ 216.150.1.1` y `CNAME www 75bf0d292af08fe7.vercel-dns-017.com` (valores que da
  Vercel). `site` de `web/astro.config.mjs` ya es `https://realstatepanama.com`. `residencia-altos.vercel.app` sigue
  funcionando.
- **`/recorrido` rehecho con el patrón de los recorridos virtuales** (Matterport, iGUIDE, Ricoh, Kuula; fuentes en
  `docs/referencias-navegacion.md`): una barra abajo con los modos con texto (Maqueta · Caminar · Planos), la tira
  de paradas con miniaturas y ▶ (recorrido guiado de 13 paradas con barra de progreso y CTA al final) y el índice
  "Todos los espacios"; niveles en una pila a la derecha; ficha del lugar (render, texto, 360°, hoy/así quedará,
  "Caminar aquí"); planos en un modal con pestañas; comparador grande en modal.
  - Caminar: arrastrar para mirar y tocar/clic en el piso para avanzar (anillo en el piso, no atraviesa muros);
    W A S D siguen. Se quitaron el joystick y el bloqueo del mouse.
  - Vuelos entre vistas en arco (sube y entra por arriba con el techo abierto) en vez de atravesar muros.
  - Celular: barra de pestañas abajo, tira de paradas plegable, niveles en un botón, índice como hoja.
  - Datos de las paradas y miniaturas: `web/src/data/paradas.ts`, `web/public/mini/`. Código: `web/src/visor/visor.ts`
    (parte de UI), `web/src/pages/recorrido.astro`, `web/src/styles/visor.css`.
- **Sitio:** menú único (`web/src/data/sitio.ts`) con botón de menú en celular (antes en el celular no había menú),
  pie con enlaces, `/avances` pasa a `/interiores` ("Interiores y planos", redirección puesta), las tarjetas de la
  portada abren ese espacio en el recorrido 3D, bloque de inversionistas nuevo, favicon y Open Graph.
- **Contacto:** `CONTACTO` en `web/src/data/sitio.ts` (WhatsApp y correo). Vacío = los botones "Solicitar
  información" llevan a la sección de inversionistas.


## 01-11-2026 (noche)
- **Parqueo de grava de la casa** al costado noroeste (el que da a la calle de tierra), junto a la caseta del
  carro, con el portón nuevo en la cerca; antes estaba detrás de la casa. Frente a la casa la cerca de la calle
  de tierra va sobre la línea blanca del mapa (eje anterior) y la calle se corrió ~2,5 m al oeste.
  Código: `sitio.py` (OESTE, CORTE_OESTE_GRIS), `exteriores.parqueo_casa()`, `bloqueo.cercas()`; marcador
  "Parqueo de grava de la casa" en `/recorrido` con la foto actual. La casa no se movió ni cambió de medidas.

## 01-11-2026 (tarde)
- **Edificio gris** con la distribución que describió Ernesto (ver `docs/contexto-proyecto.md`, sección del
  gris): entrada única por la puerta café, vestíbulo en L, salones 4 + 4 abajo, encamados al frente arriba,
  galería en L con verjas como área recreativa. Código: `blender/interiores.py` (GRIS), `amueblado.py`,
  `acabados.py`, `fachadas.py`, `vistas_interiores.py`. Prueba de recorrido de los dos edificios: 0 problemas.
- **Hiperrealismo:** lo de calidad foto son renders previos, no el 3D en vivo.
  - Vistas 360°: `blender/panoramas.py` → `web/public/pano/` + `web/src/data/panoramas.json`; visor
    `web/src/visor/pano360.ts`; página `/360` y botón "Ver en 360°" por espacio en `/recorrido`.
  - Sobrevuelo v2 con el modelo amueblado: `blender/cine_render.py --modelo bloqueo` →
    `clips/sobrevuelo-v2.mp4` (la portada lo usa apenas existe). Calidad final en la RTX 3080 (`PLAN-GPU.md` §6).
- `/avances` solo muestra las vistas que ya tienen render en `web/public/avances/`.


## Dirección actual
La portada (`/`) es un **sobrevuelo cinematográfico renderizado con Cycles (GPU)** que la web reproduce
controlado por el scroll: fluido en cualquier celular porque es video, no 3D en vivo. El 3D en vivo queda
como respaldo (`/?3d`) y para `/recorrido`. La ruta de cámara y las 7 paradas viven en `web/src/data/cine.ts`
y las comparten el render (Blender) y la web.

## Rutas del sitio
- `/` — video `clips/sobrevuelo.mp4` (escritorio) o `sobrevuelo-m.mp4` (9:16 móvil) por scroll + póster `clips/poster.jpg`; luego datos, comparadores, espacios, inversionistas.
- `/fotos` — recorrido en fotos tipo scroll-world (fotos reales → "después"; usa clips de video si existen en `/clips/<id>.mp4`).
- `/recorrido` — maqueta 3D libre (orbitar, caminar, pisos, etiquetas).
  Desde el 31-10-2026 tiene diseño propio para celular: pantalla completa sin el menú del sitio, pestañas abajo
  (Guiado · Maqueta · Caminar · Espacios), riel de niveles a la derecha (Nombres · Todo · Casa PB/PA · Gris PB/PA,
  cada uno vuela a la planta sin techo), lista de espacios como hoja inferior que se cierra al elegir, etiquetas que
  no se enciman ni quedan cortadas (máx. 9 en celular, primero las que tienen foto), lente más abierto en pantalla
  vertical y sin bloom ni sombras suaves en celular. Código: `web/src/pages/recorrido.astro`, `web/src/visor/visor.ts`
  y la sección "visor 3D" de `web/src/styles/global.css`.

## Hecho en esta sesión (Claude Code, PC con RTX 3080)
- **Pipeline de render** `blender/cine_render.py` (Blender 5.2, OptiX): luz de hora dorada (cielo Nishita, sol al
  este-sureste a 14°), texturas PBR reales de ambientCG (`assets/pbr/`, proyección en caja por posición mundial),
  follaje translúcido con variación de tono por árbol, bruma por pase Mist + bloom en el compositor de Blender 5,
  `--solo` para cuadros sueltos, `--video` para rearmar el mp4 sin re-renderizar, reanudación automática.
- **Modelo** (`blender/build.py`): techo de lámina roja en la casa amarilla (como en las fotos), canaletas y bajantes,
  aires acondicionados, rejas en todas las ventanas, remates en los pilares de la cerca, ventanas y puertas en las
  casas vecinas, techo del edificio gris cubriendo la terraza, entrada de baldosa. Hojas regeneradas con sombreado
  (`blender/gen_leaves.py`). Árboles y palmas reubicados fuera de la ruta de cámara (`blender/programa.py`).
- **Ruta de cámara** afinada tras revisar los 60 cuadros de preview: llegada centrada, paso sobre la cerca (no por el
  portón, que tiene pilares con remate), porche en 3/4, jardín sin palmas tapando, terraza desde la calle.
- **Web**: póster inmediato mientras baja el video; manifiesto de archivos opcionales generado en build
  (`web/src/data/existentes.ts`) para que `/fotos` y `/` no sondeen archivos inexistentes (cero 404 en consola).
- **Verificación** (Playwright + Lighthouse, con `astro preview`): portada en 1400×800 y 390×844 reproduce el video por
  scroll, las 7 paradas muestran su texto, las 5 fotos cargan, el seek coincide con `u` en todas; `/fotos` y
  `/recorrido` sin errores de consola; Lighthouse móvil performance 97 (FCP 1,6 s, TBT 0 ms, CLS 0).
- **GLB** reexportados: `escena.glb` 4,0 MB, `exterior.glb` 2,1 MB.
- **Deploy**: push a `EMPmercadeo/realstate` → Vercel `residencia-altos` despliega solo (Ready en ~10 s).
  `https://residencia-altos.vercel.app` responde 200 sin muro de "Vercel Authentication".

## Render final
- Comando: `& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P blender\cine_render.py -- --w 1920 --samples 128 --frames 720`
  (≈ 7,6 s/cuadro en la 3080 → ≈ 1 h 30 min). Cuadros en `build/cine/`, log en `build/render_final.log`.
- Salida: `web/public/clips/sobrevuelo.mp4` (1080p, x264 crf 20, GOP 6 para scrub instantáneo), `sobrevuelo-m.mp4`
  (recorte central 9:16 a 720 px), `poster.jpg`. Pesos: ver sección "Resultado" al final.

## Pendiente
- Imágenes Antigravity que faltan: 13 fachada, 14 edificio-gris, 15 jardin-central, 16 porche → `web/public/fotos-despues/`
  (8 terapia, 9 cuarto-vip, 11 gazebo y 12 terapia-acuatica ya llegaron).
- Opcional: HDRI con nubes (`assets/hdri/` ya tiene tres de Poly Haven; `--hdri kloppenheim_06_puresky` los usa con
  un sol propio) si se quiere cielo con nubes en vez del procedural.
- Opcional: subir la calidad del follaje (más cartas por árbol o modelos de árbol reales) y añadir la torre/balcón
  octogonal del segundo piso de la casa amarilla tal como en `fotos-reales/fachada-frontal.jpg`.
- Dominio y contacto de la clienta; `site` en `web/astro.config.mjs` sigue siendo de ejemplo.
- Blog: no tocar hasta recibir prompt y buyer persona.

## Cómo regenerar
```
# 1. modelo (solo si cambia build.py / programa.py)
& $b -b -P blender\build.py
# 2. prueba rápida de 6 cuadros a 1280 px
& $b -b -P blender\cine_render.py -- --solo 0,12,24,36,48,59 --frames 60 --w 1280 --samples 48 --out build\cine_t
# 3. render final (reanudable) y video
& $b -b -P blender\cine_render.py -- --w 1920 --samples 128 --frames 720
& $b -b -P blender\cine_render.py -- --video --crf 22      # solo rearmar el mp4 (p. ej. si pesa > 25 MB)
# 4. web
cd web; npm run build; npx astro preview
# 5. 3D ligero para /recorrido y el respaldo de la portada
& $b -b -P blender\export.py
```
`$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"`. ffmpeg: `winget install Gyan.FFmpeg`.

## Resultado (29-10-2026 06:10)
- Render final: 720 cuadros 1920×1080, 128 muestras, OptiX + denoise, 8,4 s/cuadro → 1 h 41 min en la RTX 3080.
- `sobrevuelo.mp4` 23,3 MB (x264 crf 26, GOP 16, 30 s a 24 fps) · `sobrevuelo-m.mp4` 7,4 MB (720×1278) · `poster.jpg` 0,3 MB.
  Detección de cortes de ffmpeg (`select=gt(scene,0.25)`): 0 saltos en ambos.
- Verificación local con `astro preview` (Playwright): escritorio 1400×800 y móvil 390×844 cargan el video (30 s),
  7/7 paradas con texto, 5/5 fotos, 7/7 seeks exactos, 0 errores de consola en `/`, `/fotos` y `/recorrido`.
  Lighthouse móvil: performance 97 (FCP 1,6 s · LCP 1,6 s · TBT 0 ms · CLS 0 · SI 4,2 s).
- Deploy verificado (commit 2b9ffd8 → Vercel Production Ready en 12 s): `https://residencia-altos.vercel.app`
  responde 200 sin "Vercel Authentication"; `/clips/sobrevuelo.mp4` 23,3 MB y `/clips/sobrevuelo-m.mp4` 7,4 MB
  se sirven como video/mp4. Playwright contra producción: escritorio y móvil 7/7 paradas, 5/5 fotos, 7/7 seeks,
  0 errores de consola en `/`, `/fotos` y `/recorrido`.

## Revisión de UI/UX para producción (09-11-2026, noche)
- **Tipografía:** Outfit servida desde el propio sitio (`@fontsource-variable/outfit`, con preload); ya no depende de Google Fonts.
- **Fotos:** `fotos-reales`, `fotos-antes` y `fotos-despues` recomprimidas a 1600 px (22 MB → 12 MB).
- **Portada:** el video del sobrevuelo se detecta con el manifiesto de build (sin 404 en consola); en celular el aviso
  "Desliza para sobrevolar" ya no se monta sobre las etiquetas; comparador "Hoy / Así quedará" con manija visible.
- **/recorrido:** al pasar a Caminar desde la vista aérea la ficha y el título dicen "Entrada principal" (antes "Vista general");
  el botón del celular dice "Contacto" en vez de "Info".
- **/fotos:** el velo oscuro volvió a quedar sobre la foto (el texto no se leía); "Solicitar expediente" lleva a `/contacto`.
- **Blog:** los artículos con `borrador: true` no se publican (`src/data/blog.ts`); sin artículos, el índice muestra un aviso,
  va con noindex, sale del sitemap y el enlace "Blog" se oculta del menú y del pie. Fechas en formato largo.
- **Sitio:** pie en tres columnas con contacto, página 404, enlace "Saltar al contenido", texto gris con más contraste (AA),
  datos estructurados (RealEstateListing), `web/vercel.json` con caché larga para `/_astro` y cabeceras de seguridad.
- **Verificación:** Lighthouse móvil 100/100/100/100 en `/interiores` y `/contacto`; 0 errores de consola en todas las páginas
  (escritorio 1440 y celular 390). En la portada y `/recorrido` no se pudo medir Lighthouse (3D por software en el entorno de prueba).
- **WhatsApp:** +507 6317-6183 en `CONTACTO.whatsapp` (botón del formulario y pie).
- **Formulario:** envía directo al correo con FormSubmit (`CONTACTO.envio`); si falla o no está activado, abre el correo
  del visitante. La primera solicitud dispara un correo de activación a `CONTACTO.correo` que hay que aceptar una vez.
- **Planos** (`blender/planos.py`, no necesita Blender): los cuartos donde no cabe el nombre llevan un número y la lista
  va bajo el plano; rótulos con halo. Regenerar: `python3 blender/planos.py` y copiar `build/bloqueo/plano_*.png` a
  `web/public/avances/`.
- **DNS:** `realstatepanama.com` y `www` ya apuntan a Vercel (verificado el 09-11: el dominio sirve este sitio).
- "Seguridad certificada" pasó a "Seguridad" en la portada (no hay certificado en el expediente).
