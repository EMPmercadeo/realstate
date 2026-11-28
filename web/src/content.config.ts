import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

/**
 * Blog multilingüe. Cada artículo vive en src/content/blog/<idioma>/<slug>.md.
 * Los escribe web/scripts/importar_blog.py a partir de la fábrica de artículos (Documents/residencia-blog/salida).
 */
const blog = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/blog', generateId: ({ entry }) => entry.replace(/\.md$/, '') }),
  schema: z.object({
    titulo: z.string(),
    resumen: z.string().default(''),
    fecha: z.coerce.date(),
    idioma: z.enum(['es', 'en', 'de', 'fr', 'it', 'pt', 'zh']).default('es'),
    categoria: z.string().default('proyecto'),
    frase_clave: z.string().default(''),
    pilar: z.string().default(''),
    intencion: z.string().default(''),
    cta: z.string().default(''),
    enlaces: z.array(z.string()).default([]),
    fuentes: z.array(z.string()).default([]),
    grupo: z.string().default(''),
    imagen: z.string().default('/blog-img/fotos-despues--comedor'),
    imagen_prompt: z.string().default(''),
    minutos: z.number().default(5),
    borrador: z.boolean().default(false),
  }),
});

export const collections = { blog };
