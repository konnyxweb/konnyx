from datetime import datetime, timedelta, timezone
from app import app
from extensions import db
from blueprints.blog.models import Post


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


SAMPLE_POSTS = [
    {
        'title': 'Cómo un Catálogo Digital conectado a WhatsApp multiplica tus ventas sin comisiones',
        'slug': 'catalogo-digital-conectado-whatsapp-ventas',
        'category': 'Catálogo Digital',
        'tags': 'catálogo digital, whatsapp business, ventas online, ecommerce',
        'featured_image': '/static/catalogos/banner-hommyshop.jpg',
        'is_featured': True,
        'is_published': True,
        'excerpt': 'Descubre por qué cada vez más negocios reemplazan los PDFs pesados por catálogos web interactivos donde el cliente arma su pedido y lo envía directo a WhatsApp.',
        'meta_title': 'Catálogo Digital con WhatsApp sin comisiones | Blog Konnyx',
        'meta_description': 'Aprende cómo organizar tus productos en un catálogo digital rápido, filtrable y conectado a WhatsApp para cerrar pedidos sin intermediarios.',
        'meta_keywords': 'catálogo digital, ventas por whatsapp, tienda sin comisiones, konnyx',
        'content': """## El problema de vender enviando decenas de fotos por chat

Cuando un cliente pregunta por tus productos en WhatsApp o Instagram, enviar 15 imágenes sueltas o un PDF de 20 MB suele frenar la compra. El catálogo se vuelve lento de consultar en el teléfono y los precios cambian más rápido que el archivo.

## Qué resuelve un Catálogo Digital interactivo

Un **catálogo web moderno** organiza todo tu inventario en una dirección única y ligera:

- **Filtros instantáneos:** por categoría, talla, marca o referencia en segundos.
- **Imágenes optimizadas:** carga rápida desde cualquier conexión móvil.
- **Carrito directo a WhatsApp:** el cliente selecciona lo que desea y te envía el resumen ordenado en un solo mensaje.

> Menos fricción al buscar significa más conversaciones listas para cerrar la venta.

### Ideal para comercios en crecimiento

Ya sea una boutique, una tienda de repuestos automotrices o una imprenta, centralizar tu oferta en un catálogo propio te da imagen profesional y **cero comisiones por venta**.""",
    },
    {
        'title': 'Identidad visual coherente: por qué tu logotipo necesita un sistema de marca completo',
        'slug': 'identidad-visual-sistema-marca-completo',
        'category': 'Diseño Gráfico',
        'tags': 'branding, logotipos, identidad visual, adobe illustrator',
        'featured_image': '/static/diseno/logotipos/trattoria/trattoria1.png',
        'is_featured': True,
        'is_published': True,
        'excerpt': 'Un buen logotipo es solo el punto de partida. Conoce los elementos clave que hacen que una marca se vea sólida en redes, empaques y web.',
        'meta_title': 'Identidad visual y sistema de marca | Blog Konnyx',
        'meta_description': 'Por qué tu logotipo necesita paleta cromática, tipografía definida y aplicaciones consistentes para destacar frente a tu competencia.',
        'meta_keywords': 'diseño gráfico, identidad visual, logotipo profesional, branding',
        'content': """## Más allá de un símbolo bonito

Muchas empresas invierten en un logotipo aislado, pero al momento de aplicarlo en empaques, avisos o redes sociales pierden consistencia porque no cuentan con reglas claras de uso.

## Elementos esenciales de una identidad sólida

1. **Versiones adaptables del logotipo:** principal, horizontal, isotipo y versiones en positivo/negativo.
2. **Paleta cromática definida:** colores principales y secundarios con códigos exactos para pantalla e imprenta.
3. **Sistema tipográfico:** combinación de fuentes legibles que transmitan la personalidad del negocio.
4. **Aplicaciones reales:** mockups en papelería, uniformes, fachada y piezas digitales.

### El impacto en la confianza del cliente

Una marca visualmente coherente comunica **trayectoria y profesionalismo** desde el primer vistazo, diferenciándote de inmediato en mercados saturados.""",
    },
    {
        'title': 'Diseño web orientado a conversión: velocidad, jerarquía y experiencia móvil',
        'slug': 'diseno-web-velocidad-jerarquia-movil',
        'category': 'Desarrollo Web',
        'tags': 'desarrollo web, ux ui, responsive, core web vitals',
        'featured_image': '/static/web/recambios.png',
        'is_featured': True,
        'is_published': True,
        'excerpt': 'Más del 75% de tus visitas llegan desde el teléfono. Estos son los criterios técnicos y visuales que convierten un sitio corporativo en un canal comercial efectivo.',
        'meta_title': 'Diseño web rápido y orientado a conversión | Blog Konnyx',
        'meta_description': 'Claves de arquitectura, velocidad, diseño responsive y llamados a la acción claros para que tu sitio web genere contactos reales.',
        'meta_keywords': 'desarrollo web, diseño web responsive, seo técnico, sitios corporativos',
        'content': """## Un sitio lento pierde clientes antes de mostrarse

De nada sirve tener una web visualmente llamativa si tarda 6 segundos en abrir desde datos móviles o si el botón de contacto queda escondido.

## Cuatro pilares de una web que rinde

- **Propuesta clara en el primer pantallazo:** en 3 segundos el visitante debe entender qué haces y cómo contactarte.
- **Diseño pensado para móvil primero:** botones cómodos, menús limpios y tarjetas bien proporcionadas.
- **SEO técnico limpio:** encabezados jerárquicos (`h1`, `h2`, `h3`), metadatos completos y `sitemap.xml`.
- **Llamados a la acción directos:** enlaces claros a WhatsApp o formularios sin pasos innecesarios.

### Conclusión

Combinar criterio de diseño gráfico con código limpio logra sitios rápidos, fáciles de mantener y preparados para crecer.""",
    },
    {
        'title': 'Inteligencia artificial aplicada al diseño y desarrollo web con criterio profesional',
        'slug': 'inteligencia-artificial-aplicada-diseno-web',
        'category': 'Inteligencia Artificial',
        'tags': 'inteligencia artificial, productividad, python flask, diseño digital',
        'featured_image': '/static/sobre-mi.png',
        'is_featured': False,
        'is_published': True,
        'excerpt': 'Cómo herramientas como ChatGPT, Claude y Gemini potencian el flujo creativo y técnico cuando están guiadas por experiencia real en diseño y web.',
        'meta_title': 'IA aplicada al diseño y desarrollo web | Blog Konnyx',
        'meta_description': 'El verdadero valor de la inteligencia artificial está en combinar su velocidad con criterio visual, estructura y supervisión profesional.',
        'meta_keywords': 'inteligencia artificial aplicada, diseño web con ia, python flask, konnyx',
        'content': """## La herramienta no reemplaza el criterio

En los últimos años han surgido decenas de herramientas de inteligencia artificial capaces de generar textos, bocetos o fragmentos de código. Sin embargo, el resultado final sigue dependiendo de **quién dirige el proyecto**.

## Cómo la integramos en el día a día

En nuestro flujo de trabajo utilizamos modelos como **ChatGPT, Claude y Google Gemini** como aliados estratégicos para:

- Explorar conceptos y estructurar arquitectura de información.
- Acelerar prototipos y aplicaciones web en **Python y Flask**.
- Optimizar tareas repetitivas y depurar detalles técnicos con mayor rapidez.

### Dirección humana + potencia tecnológica

Cuando la experiencia en diseño y desarrollo guía a la IA, se reducen los tiempos de entrega sin sacrificar identidad de marca, legibilidad ni calidad técnica.""",
    },
]


def seed_blog():
    now = _utcnow()
    created = 0
    updated = 0
    with app.app_context():
        db.create_all()
        for idx, item in enumerate(SAMPLE_POSTS):
            existing = Post.query.filter_by(slug=item['slug']).first()
            if existing:
                updated += 1
                continue
            post = Post(
                title=item['title'],
                slug=item['slug'],
                category=item['category'],
                tags=item['tags'],
                featured_image=item['featured_image'],
                is_featured=item['is_featured'],
                is_published=item['is_published'],
                excerpt=item['excerpt'],
                meta_title=item['meta_title'],
                meta_description=item['meta_description'],
                meta_keywords=item['meta_keywords'],
                content=item['content'],
                published_at=now - timedelta(days=(idx + 1) * 3),
            )
            db.session.add(post)
            created += 1
        db.session.commit()
    print(f"Seed blog completado: {created} artículos creados, {updated} ya existentes.")


if __name__ == '__main__':
    seed_blog()
