"""
Importa al sitio los artículos TXT de la fábrica del blog (Documents/residencia-blog/salida).

Uso (PowerShell, desde la carpeta realstate):
    python web/scripts/importar_blog.py "C:\\Users\\ermom\\Documents\\residencia-blog\\salida"

Se puede correr las veces que haga falta: borra web/src/content/blog/ y lo vuelve a escribir completo,
así que los artículos nuevos o corregidos (por ejemplo, los que termine Antigravity) entran solos.

Qué hace con cada salida/<idioma>/<categoria>/<slug>.txt:
  - el encabezado (TITULO, META_DESCRIPCION, ...) pasa a los metadatos del artículo;
  - [[slug|texto]] pasa a un enlace real (si el slug no existe, queda el texto sin enlace);
  - {{CTA:...}} pasa a un recuadro con botón en el idioma del artículo;
  - la imagen destacada sale de las imágenes del proyecto según la categoría (el blog aún no tiene
    imágenes propias; IMAGEN_PROMPT queda guardado para generarlas después).
Salida: web/src/content/blog/<idioma>/<slug>.md y web/public/blog-img/ (imágenes en 2 tamaños).
"""
import hashlib, json, os, re, shutil, sys
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
DEST = WEB / 'src' / 'content' / 'blog'
IMG = WEB / 'public' / 'blog-img'
IDIOMAS = ['es', 'en', 'de', 'fr', 'it', 'pt', 'zh']


def url_articulo(idioma, slug):
    return f'/blog/{slug}/' if idioma == 'es' else f'/{idioma}/blog/{slug}/'


# imágenes del proyecto por categoría (nunca la foto vieja de la terapia con aparatos)
POOL = {
    'proyecto': ['fotos-despues/comedor', 'fotos-despues/cuarto-vip', 'fotos-despues/gazebo', 'fotos-despues/refrigerios',
                 'fotos-despues/recepcion', 'fotos-despues/salon-2', 'fotos-despues/terraza', 'fotos-despues/terapia-acuatica',
                 'fotos-despues/hospitalizacion-c', 'fotos-reales/fachada-frontal', 'avances/int_gris_refrigerios',
                 'avances/int_casa_comedor', 'avances/int_gris_hosp', 'avances/int_casa_terapia'],
    'inversion': ['fotos-reales/fachada-frontal', 'fotos-reales/edificio-gris', 'fotos-reales/porche-arcos',
                  'fotos-despues/gazebo', 'fotos-despues/refrigerios-b', 'fotos-despues/comedor', 'avances/int_gris_hosp2',
                  'avances/int_casa_recepcion', 'fotos-reales/porton'],
    'retiro': ['fotos-despues/gazebo', 'fotos-despues/terraza', 'fotos-despues/terapia-acuatica',
               'fotos-despues/refrigerios-b', 'fotos-despues/comedor', 'fotos-reales/casa-amarilla-patio',
               'avances/int_gris_biblioteca', 'avances/int_casa_talleres'],
    'cuidado': ['fotos-despues/hospitalizacion-c', 'fotos-despues/salon-2-b', 'fotos-despues/bano-accesible',
                'fotos-despues/recepcion', 'fotos-despues/hospitalizacion-b', 'fotos-despues/salon-2', 'avances/int_gris_salon2',
                'avances/int_gris_bano_acc', 'avances/int_casa_consultorio', 'avances/int_gris_salonA'],
    'comparativas': ['fotos-despues/comedor', 'fotos-despues/cuarto-vip', 'fotos-despues/salon-2',
                     'fotos-despues/refrigerios', 'fotos-despues/recepcion', 'avances/int_casa_vip', 'avances/int_casa_semipriv',
                     'avances/int_gris_hosp', 'fotos-despues/gazebo'],
    'estancias': ['fotos-despues/cuarto-vip', 'avances/int_casa_suite', 'avances/int_casa_recamara',
                  'fotos-despues/terraza', 'fotos-despues/comedor', 'avances/int_casa_vip', 'avances/int_casa_semipriv'],
    'prevencion': ['fotos-despues/terraza', 'fotos-despues/gazebo', 'fotos-despues/terapia-acuatica', 'fotos-despues/refrigerios'],
    'chiriqui': ['fotos-reales/calle-frente', 'fotos-reales/fachada-reloj', 'fotos-reales/casa-amarilla-patio', 'fotos-despues/gazebo'],
}

CTA = {
    'videollamada': {
        'href': '/contacto?motivo=videollamada',
        'es': ('¿Quiere ver la propiedad con nosotros?', 'Agende una videollamada: le mostramos el recorrido 3D, los planos y el expediente para inversionistas.', 'Agendar una videollamada'),
        'en': ('Would you like a guided look at the property?', 'Book a video call and we will walk you through the 3D tour, the floor plans and the investor file.', 'Book a video call'),
        'de': ('Möchten Sie das Objekt mit uns ansehen?', 'Vereinbaren Sie ein Videogespräch: Wir zeigen Ihnen den 3D-Rundgang, die Grundrisse und das Investorenexposé.', 'Videogespräch vereinbaren'),
        'fr': ('Vous souhaitez découvrir la propriété avec nous ?', 'Réservez un appel vidéo : nous vous présentons la visite 3D, les plans et le dossier investisseur.', 'Réserver un appel vidéo'),
        'it': ('Vuole vedere la proprietà con noi?', 'Prenoti una videochiamata: le mostriamo il tour 3D, le planimetrie e il dossier per investitori.', 'Prenota una videochiamata'),
        'pt': ('Quer conhecer a propriedade connosco?', 'Agende uma videochamada: mostramos o tour 3D, as plantas e o dossiê para investidores.', 'Agendar videochamada'),
        'zh': ('想和我们一起看看这处物业吗？', '预约视频通话，我们将为您展示3D导览、平面图和投资人资料。', '预约视频通话'),
    },
    'recorrido-3d': {
        'href': '/recorrido',
        'es': ('Recorra la propiedad en 3D', 'Los dos edificios, el jardín y cada espacio ya adecuado como residencia, desde su pantalla.', 'Abrir el recorrido 3D'),
        'en': ('Tour the property in 3D', 'Both buildings, the garden and every space laid out as a senior residence, from your screen.', 'Open the 3D tour'),
        'de': ('Das Objekt in 3D erkunden', 'Beide Gebäude, der Garten und jeder Raum als Seniorenresidenz eingerichtet, direkt auf Ihrem Bildschirm.', '3D-Rundgang öffnen'),
        'fr': ('Visitez la propriété en 3D', 'Les deux bâtiments, le jardin et chaque espace aménagé en résidence, depuis votre écran.', 'Ouvrir la visite 3D'),
        'it': ('Visiti la proprietà in 3D', 'I due edifici, il giardino e ogni spazio già pensato come residenza, dal suo schermo.', 'Apri il tour 3D'),
        'pt': ('Percorra a propriedade em 3D', 'Os dois edifícios, o jardim e cada espaço já pensado como residência, no seu ecrã.', 'Abrir o tour 3D'),
        'zh': ('3D浏览这处物业', '两栋建筑、花园以及按养老院规划的每个空间，在屏幕上一览无余。', '打开3D导览'),
    },
    'lista-de-interes': {
        'href': '/contacto?motivo=lista',
        'es': ('Reciba novedades de la Residencia Altos', 'Déjenos sus datos y le avisamos de avances, precio y visitas. Sin compromiso.', 'Quiero recibir novedades'),
        'en': ('Get updates on Residencia Altos', 'Leave your details and we will let you know about progress, price and visits. No commitment.', 'Keep me informed'),
        'de': ('Neuigkeiten zur Residencia Altos erhalten', 'Hinterlassen Sie Ihre Daten, und wir informieren Sie über Fortschritte, Preis und Besichtigungen. Unverbindlich.', 'Informiert bleiben'),
        'fr': ('Recevez les nouvelles de la Residencia Altos', 'Laissez vos coordonnées : nous vous informons de l’avancement, du prix et des visites. Sans engagement.', 'Rester informé'),
        'it': ('Riceva aggiornamenti sulla Residencia Altos', 'Ci lasci i suoi dati: la avviseremo su avanzamenti, prezzo e visite. Senza impegno.', 'Voglio essere aggiornato'),
        'pt': ('Receba novidades da Residencia Altos', 'Deixe os seus dados e avisamos sobre avanços, preço e visitas. Sem compromisso.', 'Quero receber novidades'),
        'zh': ('获取 Residencia Altos 的最新消息', '留下您的联系方式，我们会告知进展、价格和参观安排。无任何义务。', '订阅最新消息'),
    },
}

ENC = re.compile(r'^([A-Z_]+):\s?(.*)$')
LINK = re.compile(r'\[\[([^\]|]+)\|([^\]]+)\]\]')
CTA_RE = re.compile(r'^\s*\{\{CTA:([a-z0-9-]+)\}\}\s*$', re.M)


def leer(ruta):
    t = ruta.read_text(encoding='utf-8').replace('\r\n', '\n')
    cab, sep, cuerpo = t.partition('\n---\n')
    if not sep:
        return None
    h = {}
    for l in cab.splitlines():
        m = ENC.match(l.strip())
        if m:
            h[m.group(1)] = m.group(2).strip()
    return h, cuerpo


def elegir_imagen(cat, slug):
    pool = POOL.get(cat) or POOL['proyecto']
    k = int(hashlib.md5(slug.encode()).hexdigest(), 16) % len(pool)
    return pool[k]


def minutos(texto, idioma):
    if idioma == 'zh':
        return max(2, round(len(re.sub(r'\s', '', texto)) / 450))
    return max(2, round(len(texto.split()) / 220))


def preparar_imagenes(usadas):
    from PIL import Image
    IMG.mkdir(parents=True, exist_ok=True)
    for ruta in sorted(usadas):
        src = WEB / 'public' / (ruta + '.jpg')
        nombre = ruta.replace('/', '--')
        for ancho, suf in ((1600, ''), (720, '-m')):
            out = IMG / f'{nombre}{suf}.jpg'
            if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
                continue
            im = Image.open(src).convert('RGB')
            if im.width > ancho:
                im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
            im.save(out, quality=82 if suf else 84, optimize=True, progressive=True)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    origen = Path(sys.argv[1])
    archivos = sorted(origen.glob('*/*/*.txt'))
    arts = []
    for f in archivos:
        r = leer(f)
        if not r:
            print('sin encabezado:', f)
            continue
        h, cuerpo = r
        idioma = h.get('IDIOMA') or f.parts[-3]
        if idioma not in IDIOMAS:
            continue
        arts.append((h, cuerpo, idioma, h.get('CATEGORIA') or f.parts[-2], h.get('SLUG') or f.stem))
    slugs = {a[4]: a[2] for a in arts}

    def enlazar(m):
        s, texto = m.group(1).strip(), m.group(2).strip()
        return f'[{texto}]({url_articulo(slugs[s], s)})' if s in slugs else texto

    if DEST.exists():
        shutil.rmtree(DEST)
    usadas, n = set(), 0
    for h, cuerpo, idioma, cat, slug in arts:
        cuerpo = cuerpo.strip('\n')
        # el título va en la cabecera de la página: se quita el H1 del cuerpo
        cuerpo = re.sub(r'^#\s+.*\n+', '', cuerpo, count=1)
        cuerpo = LINK.sub(enlazar, cuerpo)

        def cta(m):
            tipo = m.group(1)
            c = CTA.get(tipo)
            if not c:
                return ''
            t, d, b = c.get(idioma, c['es'])
            return (f'\n<aside class="cta-blog" data-cta="{tipo}"><p class="cta-t">{t}</p><p>{d}</p>'
                    f'<a class="btn" href="{c["href"]}">{b}</a></aside>\n')
        cuerpo = CTA_RE.sub(cta, cuerpo)
        img = elegir_imagen(cat, slug)
        usadas.add(img)
        fm = {
            'titulo': h.get('TITULO', slug),
            'resumen': h.get('META_DESCRIPCION', ''),
            'fecha': h.get('FECHA', '2026-11-01'),
            'idioma': idioma,
            'categoria': cat,
            'frase_clave': h.get('FRASE_CLAVE', ''),
            'pilar': h.get('PILAR', ''),
            'intencion': h.get('INTENCION', ''),
            'cta': h.get('CTA', ''),
            'enlaces': [s.strip() for s in h.get('ENLACES_INTERNOS', '').split('|') if s.strip() in slugs],
            'fuentes': [s.strip() for s in h.get('FUENTES', '').split('|') if s.strip().startswith('http')],
            'grupo': h.get('GRUPO_TRADUCCION', ''),
            'imagen': '/blog-img/' + img.replace('/', '--'),
            'imagen_prompt': h.get('IMAGEN_PROMPT', ''),
            'minutos': minutos(cuerpo, idioma),
        }
        lineas = ['---'] + [f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in fm.items()] + ['---', '']
        out = DEST / idioma / f'{slug}.md'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text('\n'.join(lineas) + cuerpo + '\n', encoding='utf-8')
        n += 1
    preparar_imagenes(usadas)
    por = {}
    for a in arts:
        por[a[2]] = por.get(a[2], 0) + 1
    print(f'{n} artículos importados en {DEST}: {por}')


if __name__ == '__main__':
    main()
