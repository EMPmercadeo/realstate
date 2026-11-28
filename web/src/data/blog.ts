// Blog multilingüe: artículos, rutas y textos de la interfaz en los 7 idiomas.
import { getCollection, type CollectionEntry } from 'astro:content';

export type Post = CollectionEntry<'blog'>;
export const IDIOMAS = ['es', 'en', 'de', 'fr', 'it', 'pt', 'zh'] as const;
export type Idioma = (typeof IDIOMAS)[number];
export const POR_PAGINA = 24;

let cache: Post[] | null = null;
export async function articulos(): Promise<Post[]> {
  if (cache) return cache;
  const todos = await getCollection('blog', (p) => import.meta.env.DEV || !p.data.borrador);
  cache = todos.sort((a, b) => b.data.fecha.valueOf() - a.data.fecha.valueOf() || a.data.titulo.localeCompare(b.data.titulo));
  return cache;
}

export const slugDe = (p: Post) => p.id.split('/').pop()!;
export const raizBlog = (l: string) => (l === 'es' ? '/blog/' : `/${l}/blog/`);
export const urlPost = (p: Post) => `${raizBlog(p.data.idioma)}${slugDe(p)}/`;
export const urlLista = (l: string, cat?: string, n = 1) =>
  `${raizBlog(l)}${cat ? `tema/${cat}/` : ''}${n > 1 ? `p/${n}/` : ''}`;
export const img = (p: Post, m = false) => `${p.data.imagen}${m ? '-m' : ''}.jpg`;

export const NOMBRE_IDIOMA: Record<Idioma, string> = {
  es: 'Español', en: 'English', de: 'Deutsch', fr: 'Français', it: 'Italiano', pt: 'Português', zh: '中文',
};
const LOCALE: Record<Idioma, string> = { es: 'es-PA', en: 'en-US', de: 'de-DE', fr: 'fr-FR', it: 'it-IT', pt: 'pt-PT', zh: 'zh-CN' };
export const fecha = (d: Date, l: Idioma = 'es') =>
  d.toLocaleDateString(LOCALE[l], { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
// compatibilidad con páginas anteriores
export const fechaLarga = (d: Date) => fecha(d, 'es');

export const CATEGORIAS: Record<string, Record<Idioma, string>> = {
  proyecto: { es: 'El proyecto', en: 'The property', de: 'Das Objekt', fr: 'Le projet', it: 'Il progetto', pt: 'O projeto', zh: '项目介绍' },
  inversion: { es: 'Inversión', en: 'Investment', de: 'Investition', fr: 'Investissement', it: 'Investimento', pt: 'Investimento', zh: '投资' },
  retiro: { es: 'Retiro en Panamá', en: 'Retiring in Panama', de: 'Ruhestand in Panama', fr: 'Retraite au Panama', it: 'Pensione a Panama', pt: 'Reforma no Panamá', zh: '巴拿马退休' },
  cuidado: { es: 'Cuidado de adultos mayores', en: 'Senior care', de: 'Seniorenpflege', fr: 'Soins aux aînés', it: 'Cura degli anziani', pt: 'Cuidado de idosos', zh: '长者照护' },
  comparativas: { es: 'Comparativas', en: 'Comparisons', de: 'Vergleiche', fr: 'Comparatifs', it: 'Confronti', pt: 'Comparativos', zh: '对比分析' },
  estancias: { es: 'Estancias temporales', en: 'Short stays', de: 'Kurzaufenthalte', fr: 'Séjours temporaires', it: 'Soggiorni temporanei', pt: 'Estadias temporárias', zh: '短期入住' },
  prevencion: { es: 'Prevención', en: 'Prevention', de: 'Vorsorge', fr: 'Prévention', it: 'Prevenzione', pt: 'Prevenção', zh: '预防' },
  chiriqui: { es: 'Chiriquí', en: 'Chiriquí', de: 'Chiriquí', fr: 'Chiriquí', it: 'Chiriquí', pt: 'Chiriquí', zh: '奇里基' },
};
export const nombreCat = (c: string, l: Idioma) => CATEGORIAS[c]?.[l] || c;

type Textos = {
  titulo: string; desc: string; todos: string; min: string; ant: string; sig: string; pag: string;
  relacionados: string; volver: string; imagen: string; leer: string; articulos: string; idioma: string;
  verProyecto: string; verProyectoTxt: string; abrir3d: string; contacto: string; aviso: string; inicio: string;
};
export const T: Record<Idioma, Textos> = {
  es: { titulo: 'Blog', desc: 'Guías para invertir en una residencia de retiro en Panamá, jubilarse en Chiriquí y entender el cuidado de adultos mayores.', todos: 'Todos', min: 'min de lectura', ant: 'Anterior', sig: 'Siguiente', pag: 'Página', relacionados: 'Sigue leyendo', volver: 'Volver al blog', imagen: 'Imagen del proyecto (propuesta de adecuación)', leer: 'Leer', articulos: 'artículos', idioma: 'Idioma', verProyecto: 'Residencia Altos de San Cristóbal', verProyectoTxt: 'Dos edificios, 26 camas y jardín en David, Chiriquí. En venta, lista para adecuar y operar.', abrir3d: 'Ver el recorrido 3D', contacto: 'Solicitar información', aviso: 'La residencia aún no opera: es un inmueble en venta presentado con su propuesta de adecuación.', inicio: 'Inicio' },
  en: { titulo: 'Blog', desc: 'Guides to investing in a senior residence in Panama, retiring in Chiriquí and understanding senior care.', todos: 'All', min: 'min read', ant: 'Previous', sig: 'Next', pag: 'Page', relacionados: 'Keep reading', volver: 'Back to the blog', imagen: 'Project image (proposed fit-out)', leer: 'Read', articulos: 'articles', idioma: 'Language', verProyecto: 'Residencia Altos de San Cristóbal', verProyectoTxt: 'Two buildings, 26 beds and a garden in David, Chiriquí, Panama. For sale, ready to fit out and operate.', abrir3d: 'Open the 3D tour', contacto: 'Request information', aviso: 'The residence is not operating yet: it is a property for sale, shown with its proposed fit-out.', inicio: 'Home' },
  de: { titulo: 'Blog', desc: 'Ratgeber zur Investition in eine Seniorenresidenz in Panama, zum Ruhestand in Chiriquí und zur Seniorenpflege.', todos: 'Alle', min: 'Min. Lesezeit', ant: 'Zurück', sig: 'Weiter', pag: 'Seite', relacionados: 'Weiterlesen', volver: 'Zurück zum Blog', imagen: 'Projektbild (geplanter Ausbau)', leer: 'Lesen', articulos: 'Artikel', idioma: 'Sprache', verProyecto: 'Residencia Altos de San Cristóbal', verProyectoTxt: 'Zwei Gebäude, 26 Betten und Garten in David, Chiriquí, Panama. Zu verkaufen, bereit für Ausbau und Betrieb.', abrir3d: '3D-Rundgang öffnen', contacto: 'Informationen anfordern', aviso: 'Die Residenz ist noch nicht in Betrieb: Es handelt sich um eine Immobilie zum Verkauf mit geplantem Ausbau.', inicio: 'Start' },
  fr: { titulo: 'Blog', desc: 'Guides pour investir dans une résidence seniors au Panama, prendre sa retraite à Chiriquí et comprendre les soins aux aînés.', todos: 'Tous', min: 'min de lecture', ant: 'Précédent', sig: 'Suivant', pag: 'Page', relacionados: 'À lire aussi', volver: 'Retour au blog', imagen: 'Image du projet (aménagement proposé)', leer: 'Lire', articulos: 'articles', idioma: 'Langue', verProyecto: 'Residencia Altos de San Cristóbal', verProyectoTxt: 'Deux bâtiments, 26 lits et un jardin à David, Chiriquí, Panama. À vendre, prête à aménager et à exploiter.', abrir3d: 'Ouvrir la visite 3D', contacto: 'Demander des informations', aviso: 'La résidence n’est pas encore en activité : c’est un bien à vendre, présenté avec son aménagement proposé.', inicio: 'Accueil' },
  it: { titulo: 'Blog', desc: 'Guide per investire in una residenza per anziani a Panama, andare in pensione a Chiriquí e capire la cura degli anziani.', todos: 'Tutti', min: 'min di lettura', ant: 'Precedente', sig: 'Successiva', pag: 'Pagina', relacionados: 'Continua a leggere', volver: 'Torna al blog', imagen: 'Immagine del progetto (adeguamento proposto)', leer: 'Leggi', articulos: 'articoli', idioma: 'Lingua', verProyecto: 'Residencia Altos de San Cristóbal', verProyectoTxt: 'Due edifici, 26 posti letto e giardino a David, Chiriquí, Panama. In vendita, pronta da adeguare e gestire.', abrir3d: 'Apri il tour 3D', contacto: 'Richiedi informazioni', aviso: 'La residenza non è ancora operativa: è un immobile in vendita presentato con il suo adeguamento proposto.', inicio: 'Home' },
  pt: { titulo: 'Blog', desc: 'Guias para investir numa residência sénior no Panamá, reformar-se em Chiriquí e entender o cuidado de idosos.', todos: 'Todos', min: 'min de leitura', ant: 'Anterior', sig: 'Seguinte', pag: 'Página', relacionados: 'Continue a ler', volver: 'Voltar ao blog', imagen: 'Imagem do projeto (adequação proposta)', leer: 'Ler', articulos: 'artigos', idioma: 'Idioma', verProyecto: 'Residencia Altos de San Cristóbal', verProyectoTxt: 'Dois edifícios, 26 camas e jardim em David, Chiriquí, Panamá. À venda, pronta para adequar e operar.', abrir3d: 'Abrir o tour 3D', contacto: 'Pedir informações', aviso: 'A residência ainda não opera: é um imóvel à venda apresentado com a sua adequação proposta.', inicio: 'Início' },
  zh: { titulo: '博客', desc: '关于在巴拿马投资养老院、在奇里基退休以及了解长者照护的指南。', todos: '全部', min: '分钟阅读', ant: '上一页', sig: '下一页', pag: '第', relacionados: '继续阅读', volver: '返回博客', imagen: '项目图片（拟议改造）', leer: '阅读', articulos: '篇文章', idioma: '语言', verProyecto: 'Residencia Altos de San Cristóbal', verProyectoTxt: '位于巴拿马奇里基省大卫市，两栋建筑、26张床位和花园。正在出售，可改造后运营。', abrir3d: '打开3D导览', contacto: '索取资料', aviso: '该养老院尚未运营：这是一处待售物业，展示的是拟议改造方案。', inicio: '首页' },
};

/** Rutas estáticas del blog de un idioma: índice paginado, temas paginados y artículos. */
export async function rutasBlog(l: Idioma) {
  const todos = (await articulos()).filter((p) => p.data.idioma === l);
  const rutas: { params: { ruta: string | undefined }; props: Record<string, unknown> }[] = [];
  const paginar = (lista: Post[], cat?: string) => {
    const total = Math.max(1, Math.ceil(lista.length / POR_PAGINA));
    for (let n = 1; n <= total; n++) {
      const ruta = `${cat ? `tema/${cat}` : ''}${n > 1 ? `${cat ? '/' : ''}p/${n}` : ''}`;
      rutas.push({ params: { ruta: ruta || undefined }, props: { tipo: 'lista', l, cat, n, total, posts: lista.slice((n - 1) * POR_PAGINA, n * POR_PAGINA), cuenta: lista.length } });
    }
  };
  paginar(todos);
  // guías principales (pilares): el artículo es su propio pilar; van destacadas en la primera página del índice
  const pilares = todos.filter((p) => p.data.pilar === slugDe(p)).sort((a, b) => (a.data.categoria === 'proyecto' ? -1 : b.data.categoria === 'proyecto' ? 1 : 0));
  rutas[0].props.pilares = pilares;
  const cats = [...new Set(todos.map((p) => p.data.categoria))];
  for (const c of cats) paginar(todos.filter((p) => p.data.categoria === c), c);
  for (const p of todos) rutas.push({ params: { ruta: slugDe(p) }, props: { tipo: 'post', l, post: p } });
  return rutas;
}

export async function categoriasDe(l: Idioma) {
  const cuenta: Record<string, number> = {};
  for (const p of await articulos()) if (p.data.idioma === l) cuenta[p.data.categoria] = (cuenta[p.data.categoria] || 0) + 1;
  return Object.keys(CATEGORIAS).filter((c) => cuenta[c]).map((c) => ({ c, n: cuenta[c] }));
}

export async function cuentaPorIdioma() {
  const n: Partial<Record<Idioma, number>> = {};
  for (const p of await articulos()) n[p.data.idioma] = (n[p.data.idioma] || 0) + 1;
  return n;
}

let porSlug: Map<string, Post> | null = null;
export async function postPorSlug(s: string) {
  if (!porSlug) porSlug = new Map((await articulos()).map((p) => [slugDe(p), p]));
  return porSlug.get(s);
}

let porGrupo: Map<string, Post[]> | null = null;
export async function traducciones(p: Post) {
  if (!p.data.grupo) return [];
  if (!porGrupo) {
    porGrupo = new Map();
    for (const x of await articulos()) if (x.data.grupo) porGrupo.set(x.data.grupo, [...(porGrupo.get(x.data.grupo) || []), x]);
  }
  return (porGrupo.get(p.data.grupo) || []).filter((x) => x.data.idioma !== p.data.idioma);
}
