import os
import urllib.parse
import random
import logging
import re
import unicodedata
import time
from datetime import datetime
from flask import Flask, render_template, jsonify, send_from_directory, request, redirect, flash, url_for, Response
from werkzeug.utils import secure_filename
from extensions import db, migrate, csrf

# ==============================================================================
# KONNYX — Plataforma Web Oficial + Catálogos de Diseño Gráfico y Desarrollo Web
# ==============================================================================

base_dir = os.path.abspath(os.path.dirname(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(base_dir, 'templates'),
    static_folder=base_dir,
    static_url_path=''
)
app.secret_key = os.environ.get('SECRET_KEY', 'konnyx-web-agency-secret-key-2026')
application = app

# Configuración del logger
app.logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
app.logger.addHandler(handler)

# --- CONFIGURACIÓN DE MARCA ---
CONFIG = {
    'brand_name': 'Konnyx',
    'brand_tagline': 'Marcas que se ven y sitios que rinden',
    'brand_description': 'Estudio de diseño gráfico y desarrollo web. Diseñamos identidades visuales estratégicas y construimos plataformas web de alto rendimiento y conversión.',
    'whatsapp_number': '584241925167',  # WhatsApp oficial de Konnyx
    'whatsapp_message': 'Hola Konnyx, vengo de su sitio web y me gustaría cotizar un proyecto.',
    'email': 'hola@konnyx.com',
    'instagram': 'https://www.instagram.com/konnyxweb',
    'tiktok': 'https://www.tiktok.com/@konnyxweb',
    'site_url': os.environ.get('SITE_URL', 'https://konnyx.com').rstrip('/')
}

# --- BASE DE DATOS & BLUEPRINT BLOG ---
_db_url = os.environ.get('DATABASE_URL', '').strip()
if _db_url.startswith('postgres://'):
    _db_url = _db_url.replace('postgres://', 'postgresql://', 1)
if not _db_url:
    os.makedirs(os.path.join(base_dir, 'instance'), exist_ok=True)
    _db_url = 'sqlite:///' + os.path.join(base_dir, 'instance', 'konnyx_blog.db')

app.config['SQLALCHEMY_DATABASE_URI'] = _db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['KONNYX_CONFIG'] = CONFIG

db.init_app(app)
migrate.init_app(app, db)
csrf.init_app(app)

from blueprints.blog import blog_bp  # noqa: E402
from blueprints.blog.models import Post  # noqa: E402
from blueprints.blog.services import get_blog_menu_data, get_home_blog_posts  # noqa: E402

app.register_blueprint(blog_bp)

with app.app_context():
    db.create_all()


@app.context_processor
def inject_blog_menu():
    return {'blog_menu': get_blog_menu_data()}


# ==============================================================================
# PORTAFOLIO BASE DE KONNYX (Garantiza catálogos siempre activos y atractivos)
# ==============================================================================
BASE_DISENO_PROJECTS = []

def _resolve_project_images(slug, root_names=None):
    """Busca capturas reales en static/web/<slug>/ y también archivos directos en static/web/."""
    imgs = []
    valid_exts = {'.png', '.jpg', '.jpeg', '.webp'}

    # 1. Buscar archivo directo en static/web/ (ej. equipo.png, perfoca.png, recambios.png)
    for name in (root_names or [slug]):
        for ext in ('.png', '.jpg', '.jpeg', '.webp'):
            direct_path = os.path.join(base_dir, 'static', 'web', f"{name}{ext}")
            if os.path.isfile(direct_path):
                rel = f"/static/web/{name}{ext}"
                if rel not in imgs:
                    imgs.append(rel)

    # 2. Buscar imágenes adicionales en static/web/<slug>/
    folder = os.path.join(base_dir, 'static', 'web', slug)
    if os.path.isdir(folder):
        files = sorted(
            f for f in os.listdir(folder)
            if os.path.splitext(f)[1].lower() in valid_exts
        )
        files.sort(key=lambda f: (0 if os.path.splitext(f)[0].lower() in {'cover', 'home', 'principal', '01'} else 1, f.lower()))
        for f in files:
            rel = f"/static/web/{slug}/{f}"
            if rel not in imgs:
                imgs.append(rel)

    return imgs[:6]


def _build_base_web_projects():
    equipo_imgs = _resolve_project_images('equipo', ['equipo'])
    perfoca_imgs = _resolve_project_images('perfoca', ['perfoca'])
    recambios_imgs = _resolve_project_images('recambios-santander', ['recambios', 'recambios-santander'])
    gotravel_imgs = _resolve_project_images('gotravelworld', ['gotravelworld', 'go-travel-world'])
    damas_imgs = _resolve_project_images('damas-lideres', ['damaslideres', 'damas-lideres'])
    omni_imgs = _resolve_project_images('omnimedical', ['omnimedical', 'omnimedical-la'])
    vive_imgs = _resolve_project_images('viveturismo', ['viveturismo'])
    magna_imgs = _resolve_project_images('magnaviajes', ['magnaviajes'])
    inaica_imgs = _resolve_project_images('inaica', ['inaica', 'galleterainaica'])
    fusion_imgs = _resolve_project_images('fusion', ['fusion', 'fusionconsazon'])
    eds_imgs = _resolve_project_images('eds-cleaning', ['eds-cleaning', 'edscleaning'])

    return [
        {
            'id': 'web-equipo',
            'slug': 'equipo',
            'name': 'Equipo.com.uy',
            'category': 'E-commerce / Catálogo comercial',
            'project_type': 'E-commerce / Catálogo comercial',
            'short_description': 'Plataforma digital para una empresa dedicada a la comercialización de electrodomésticos y productos para el hogar.',
            'tech_specs': 'Plataforma digital orientada a la exhibición y comercialización de electrodomésticos y artículos para el hogar, estructurada para facilitar la exploración por categorías, marcas y búsqueda directa de productos.',
            'tags': ['ECOMMERCE', 'CATÁLOGO DIGITAL', 'DESARROLLO WEB'],
            'tools': ['ECOMMERCE', 'CATÁLOGO DIGITAL', 'DESARROLLO WEB'],
            'features': [
                'Catálogo de productos',
                'Navegación por categorías',
                'Organización de productos por marcas',
                'Buscador',
                'Secciones de productos destacados',
                'Secciones de novedades',
                'Información corporativa',
                'Manuales y servicio técnico',
                'Contacto comercial',
            ],
            'highlights_label': 'Marcas presentes en el sitio',
            'highlights': ['TEM', 'Mabe', 'General Electric'],
            'demo_url': 'https://equipo.com.uy/',
            'image_src': equipo_imgs[0] if equipo_imgs else None,
            'gallery': equipo_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'E-commerce / Catálogo comercial',
                'categoria': 'Electrodomésticos y hogar',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Catálogo comercial web',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Manuales y servicio técnico, Contacto comercial',
                'herramientas': 'Buscador interno, Organización por marcas (TEM, Mabe, General Electric)',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Estructuración del catálogo comercial digital, organización de productos por categorías y marcas, secciones de destacados y novedades, módulo de manuales y servicio técnico, y canales de contacto comercial.',
        },
        {
            'id': 'web-perfoca',
            'slug': 'perfoca',
            'name': 'Perfoca',
            'category': 'Web corporativa / Ingeniería y geotecnia',
            'project_type': 'Sitio web corporativo',
            'short_description': 'Sitio web corporativo para una empresa especializada en servicios de ingeniería, geotecnia, construcción y soluciones técnicas.',
            'tech_specs': 'Sitio web institucional desarrollado para presentar los servicios de ingeniería, geotecnia y construcción de Perfoca, junto con su equipo de trabajo, equipamiento técnico, portafolio de proyectos ejecutados y canales de contacto.',
            'tags': ['CORPORATIVO', 'INGENIERÍA', 'DESARROLLO WEB'],
            'tools': ['CORPORATIVO', 'INGENIERÍA', 'DESARROLLO WEB'],
            'features': [
                'Presentación institucional',
                'Sección Nosotros',
                'Presentación de personal de trabajo',
                'Equipos y materiales',
                'Catálogo de servicios',
                'Portafolio de proyectos ejecutados',
                'Preguntas frecuentes',
                'Formulario de contacto',
            ],
            'highlights_label': 'Servicios destacados',
            'highlights': [
                'Estudios geotécnicos',
                'Estabilización de taludes',
                'Fundaciones especiales',
                'Micropilotes',
                'Pilotes excavados',
                'Movimientos de tierra',
                'Análisis de riesgos',
                'Diseño y cálculo estructural',
            ],
            'demo_url': 'https://perfoca.com.ve/',
            'image_src': perfoca_imgs[0] if perfoca_imgs else None,
            'gallery': perfoca_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web corporativa',
                'categoria': 'Ingeniería y geotecnia',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Sitio institucional modular',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Formulario de contacto',
                'herramientas': 'Catálogo de servicios, Portafolio de proyectos, Preguntas frecuentes',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Desarrollo de la presencia institucional digital, organización del catálogo de servicios geotécnicos y estructurales, secciones de personal, equipos y materiales, portafolio de obras y preguntas frecuentes.',
        },
        {
            'id': 'web-recambios-santander',
            'slug': 'recambios-santander',
            'name': 'Recambios Santander',
            'category': 'Web corporativa / Automoción / Servicios digitales',
            'project_type': 'Web corporativa y servicios digitales',
            'short_description': 'Plataforma digital para una empresa especializada en recambios de automoción, distribución de repuestos y servicios mecánicos.',
            'tech_specs': 'Plataforma digital enfocada en el sector automoción para presentar la oferta de recambios multimarca, servicios de taller mecánico, marcas y aliados estratégicos, sedes y ubicaciones, soluciones logísticas y acceso a herramienta externa de consulta de lubricantes.',
            'tags': ['AUTOMOCIÓN', 'WEB CORPORATIVA', 'SOLUCIONES DIGITALES'],
            'tools': ['AUTOMOCIÓN', 'WEB CORPORATIVA', 'SOLUCIONES DIGITALES'],
            'features': [
                'Presentación corporativa',
                'Catálogo de servicios',
                'Venta de recambios multimarca',
                'Información sobre taller mecánico',
                'Sección de marcas y aliados estratégicos',
                'Información de sedes y ubicaciones',
                'Formulario de contacto',
                'Herramienta externa de consulta de lubricantes',
                'Presentación de soluciones logísticas',
            ],
            'highlights_label': 'Áreas clave',
            'highlights': ['Recambios multimarca', 'Taller mecánico', 'Soluciones logísticas', 'Consulta de lubricantes'],
            'demo_url': 'https://recambiossantander.com/',
            'image_src': recambios_imgs[0] if recambios_imgs else None,
            'gallery': recambios_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web corporativa / Servicios digitales',
                'categoria': 'Automoción y repuestos',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Plataforma web corporativa multiservicio',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Herramienta externa de consulta de lubricantes, Formulario de contacto',
                'herramientas': 'Directorio de sedes y ubicaciones, Sección de marcas y aliados estratégicos',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Diseño y desarrollo de la plataforma digital corporativa, estructuración de servicios de taller y recambios multimarca, exhibición de marcas aliadas, sedes, soluciones logísticas y enlace a consulta externa de lubricantes.',
        },
        {
            'id': 'web-gotravelworld',
            'slug': 'gotravelworld',
            'name': 'Go Travel World',
            'category': 'Turismo / Agencia de viajes',
            'project_type': 'Web corporativa y catálogo de paquetes turísticos',
            'short_description': 'Plataforma digital para agencia de viajes especializada en boletos aéreos nacionales e internacionales y paquetes turísticos globales.',
            'tech_specs': 'Sitio web orientado a la presentación de paquetes turísticos internacionales, rutas destacadas por Europa y Latinoamérica, gestión de boletos aéreos y canales directos de asesoría y ventas.',
            'tags': ['TURISMO', 'PAQUETES', 'DESARROLLO WEB'],
            'tools': ['TURISMO', 'PAQUETES', 'DESARROLLO WEB'],
            'features': [
                'Presentación institucional de agencia de viajes',
                'Exhibición de paquetes turísticos',
                'Destinos internacionales y regionales',
                'Gestión de boletos aéreos nacionales e internacionales',
                'Información de contacto y ubicación',
                'Canales de atención comercial',
            ],
            'highlights_label': 'Destinos y tours destacados',
            'highlights': [
                'Perú Espectacular',
                'Lo mejor de Brasil',
                'Buenos Aires - Bariloche',
                'Europa Monumental',
                'Escapada Europea',
                'Gran Tour Europa',
            ],
            'demo_url': 'https://gotravelworld.com.ve/',
            'image_src': gotravel_imgs[0] if gotravel_imgs else None,
            'gallery': gotravel_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web corporativa y catálogo turístico',
                'categoria': 'Turismo y agencia de viajes',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Sitio web comercial de destinos y paquetes',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Canales de contacto comercial y redes sociales',
                'herramientas': 'Catálogo de destinos y paquetes turísticos',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Diseño y estructuración de la plataforma turística, organización de paquetes y destinos internacionales, y disposición de canales directos de contacto y cotización.',
        },
        {
            'id': 'web-damas-lideres',
            'slug': 'damas-lideres',
            'name': 'Damas Líderes',
            'category': 'Comunidad / Networking empresarial',
            'project_type': 'Plataforma institucional y de eventos',
            'short_description': 'Plataforma digital para red de networking enfocada en el empoderamiento de mujeres emprendedoras, empresarias y ejecutivas.',
            'tech_specs': 'Sitio web institucional creado para comunicar la filosofía de colaboración empresarial de Damas Líderes, su historia, presencia regional, encuentros corporativos, espacios de formación, bazar y oportunidades de patrocinio.',
            'tags': ['COMUNIDAD', 'EVENTOS', 'DESARROLLO WEB'],
            'tools': ['COMUNIDAD', 'EVENTOS', 'DESARROLLO WEB'],
            'features': [
                'Presentación institucional y propósito',
                'Historia y liderazgo de la organización',
                'Información de eventos y encuentros corporativos',
                'Espacios de formación y bazar de marcas',
                'Sección de patrocinio y aliados comerciales',
                'Canales de contacto y vinculación',
            ],
            'highlights_label': 'Áreas visibles',
            'highlights': [
                'Networking empresarial',
                'Encuentros corporativos',
                'Formación y bazar',
                'Patrocinios (Diamante, Gold y Aliados)',
            ],
            'demo_url': 'https://damaslideres.com/',
            'image_src': damas_imgs[0] if damas_imgs else None,
            'gallery': damas_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web institucional y eventos',
                'categoria': 'Networking y liderazgo empresarial',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Sitio web institucional modular',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Canales de contacto y registro de aliados',
                'herramientas': 'Presentación de eventos, formación y niveles de patrocinio',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Desarrollo de la presencia digital de la comunidad, estructuración de secciones institucionales, difusión de encuentros corporativos y exposición de categorías de patrocinio.',
        },
        {
            'id': 'web-omnimedical',
            'slug': 'omnimedical',
            'name': 'OmniMedical LLC',
            'category': 'Salud / Equipamiento médico',
            'project_type': 'Web corporativa y catálogo médico B2B',
            'short_description': 'Sitio web corporativo para empresa proveedora de tecnología médica avanzada, instrumental quirúrgico y servicio técnico especializado.',
            'tech_specs': 'Plataforma digital B2B diseñada para presentar la oferta de equipamiento médico de alta precisión por especialidades clínicas, servicio técnico de reparación de endoscopios e instrumental quirúrgico, y datos de contacto corporativo.',
            'tags': ['SALUD', 'CATÁLOGO B2B', 'DESARROLLO WEB'],
            'tools': ['SALUD', 'CATÁLOGO B2B', 'DESARROLLO WEB'],
            'features': [
                'Presentación corporativa internacional',
                'Catálogo de equipos médicos por especialidad',
                'Sección de instrumental quirúrgico',
                'Servicio técnico y reparación especializada',
                'Información corporativa y contacto directo',
            ],
            'highlights_label': 'Especialidades y líneas médicas',
            'highlights': [
                'Urología',
                'Laparoscopia',
                'Otorrinolaringología',
                'Gastroenterología',
                'Energía electroquirúrgica y láser',
                'Reparación de endoscopios',
            ],
            'demo_url': 'https://omnimedical-la.com/',
            'image_src': omni_imgs[0] if omni_imgs else None,
            'gallery': omni_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web corporativa y catálogo B2B',
                'categoria': 'Tecnología y equipamiento médico',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Catálogo corporativo por especialidades médicas',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Contacto corporativo directo',
                'herramientas': 'Organización por especialidades clínicas y servicio técnico',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Diseño y desarrollo del sitio corporativo B2B, organización del catálogo de equipos por especialidades médicas, sección de servicio técnico especializado y canales de contacto.',
        },
        {
            'id': 'web-viveturismo',
            'slug': 'viveturismo',
            'name': 'Vive Turismo',
            'category': 'Turismo / Agencia de viajes',
            'project_type': 'Web corporativa y catálogo de paquetes turísticos',
            'short_description': 'Plataforma digital para agencia de viajes y operadora turística enfocada en boletos aéreos, paquetes nacionales e internacionales y asesoría de viaje.',
            'tech_specs': 'Sitio web diseñado para presentar paquetes turísticos nacionales e internacionales, planes de hotelería todo incluido, excursiones, servicios de ferry, boletos aéreos y orientación sobre requisitos de viaje y visado.',
            'tags': ['TURISMO', 'OPERADORA', 'DESARROLLO WEB'],
            'tools': ['TURISMO', 'OPERADORA', 'DESARROLLO WEB'],
            'features': [
                'Venta y asesoría de boletos nacionales e internacionales',
                'Paquetes turísticos a destinos nacionales',
                'Planes de hotelería y todo incluido',
                'Excursiones y servicios de ferry',
                'Asesoría de viajes y requisitos migratorios',
                'Canales de atención y soporte comercial',
            ],
            'highlights_label': 'Destinos nacionales destacados',
            'highlights': [
                'Margarita',
                'Canaima',
                'Mérida',
                'Los Roques',
            ],
            'demo_url': 'https://viveturismo.com.ve/',
            'image_src': vive_imgs[0] if vive_imgs else None,
            'gallery': vive_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web corporativa y catálogo turístico',
                'categoria': 'Turismo y agencia de viajes',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Sitio web comercial de destinos y servicios turísticos',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Canales de atención comercial y soporte al viajero',
                'herramientas': 'Exhibición de paquetes, hotelería y asesoría de viaje',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Diseño y desarrollo de la plataforma turística, organización de paquetes nacionales e internacionales, planes todo incluido y canales de asesoría directa.',
        },
        {
            'id': 'web-magnaviajes',
            'slug': 'magnaviajes',
            'name': 'Magnaviajes',
            'category': 'Turismo / Agencia de viajes',
            'project_type': 'Web corporativa y catálogo de tours y boletos',
            'short_description': 'Sitio web para agencia de viajes especializada en emisión de boletos aéreos, tours internacionales y paquetes turísticos personalizados.',
            'tech_specs': 'Plataforma web corporativa orientada a la presentación de boletos nacionales e internacionales, circuitos por Europa y Latinoamérica, promociones vigentes y atención personalizada para viajeros.',
            'tags': ['TURISMO', 'TOURS', 'DESARROLLO WEB'],
            'tools': ['TURISMO', 'TOURS', 'DESARROLLO WEB'],
            'features': [
                'Presentación institucional de agencia de viajes',
                'Emisión de boletos nacionales e internacionales',
                'Catálogo de tours y paquetes todo incluido',
                'Circuitos por Europa y Latinoamérica',
                'Sección de promociones vigentes',
                'Asesoría personalizada y contacto directo',
            ],
            'highlights_label': 'Tours y paquetes destacados',
            'highlights': [
                'Perú Espectacular',
                'Lo mejor de Brasil',
                'Buenos Aires - Bariloche',
                'Europa Monumental',
                'Escapada Europea',
            ],
            'demo_url': 'https://magnaviajes.com/',
            'image_src': magna_imgs[0] if magna_imgs else None,
            'gallery': magna_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web corporativa y catálogo turístico',
                'categoria': 'Turismo y agencia de viajes',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Sitio web comercial de tours y boletos',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Canales de contacto y asesoría personalizada',
                'herramientas': 'Catálogo de tours, circuitos y promociones',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Diseño y estructuración del sitio web de la agencia, catálogo de circuitos internacionales y nacionales, sección de promociones y canales de contacto directo.',
        },
        {
            'id': 'web-inaica',
            'slug': 'inaica',
            'name': 'Galletas Inaica',
            'category': 'Industria alimentaria / Venta al mayor',
            'project_type': 'Web corporativa y catálogo de productos',
            'short_description': 'Sitio web corporativo para empresa fabricante y distribuidora al mayor de galletas con más de dos décadas de trayectoria.',
            'tech_specs': 'Plataforma web institucional para Industrias Alimenticias Italia, C.A. (Galletas Inaica), orientada a presentar su historia desde 1998, su portafolio de galletas en diversas presentaciones, ubicación industrial y canales de ventas al mayor.',
            'tags': ['ALIMENTOS', 'CORPORATIVO', 'DESARROLLO WEB'],
            'tools': ['ALIMENTOS', 'CORPORATIVO', 'DESARROLLO WEB'],
            'features': [
                'Presentación institucional e historia de la marca',
                'Catálogo de líneas y presentaciones de galletas',
                'Información de ventas al mayor',
                'Ubicación de planta industrial y datos de contacto',
                'Canales directos de atención comercial',
            ],
            'highlights_label': 'Líneas de producto destacadas',
            'highlights': [
                'María',
                'Buona',
                'Taky',
                'Takyta',
            ],
            'demo_url': 'https://galleterainaica.com/',
            'image_src': inaica_imgs[0] if inaica_imgs else None,
            'gallery': inaica_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web corporativa y catálogo industrial',
                'categoria': 'Industria alimentaria y consumo masivo',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Sitio web institucional de producto y contacto mayorista',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Canales de ventas y contacto comercial',
                'herramientas': 'Exhibición de líneas de producto e historia corporativa',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Diseño y desarrollo del sitio corporativo de marca, presentación de la trayectoria industrial y exhibición estructurada del catálogo de galletas y canales de venta al mayor.',
        },
        {
            'id': 'web-fusion-con-sazon',
            'slug': 'fusion',
            'name': 'Fusión con Sazón',
            'category': 'Gastronomía / Catering y eventos',
            'project_type': 'Web corporativa y catálogo gastronómico',
            'short_description': 'Plataforma digital para emprendimiento gastronómico en Montevideo especializado en catering, tortas, postres y eventos.',
            'tech_specs': 'Sitio web diseñado para presentar la historia culinaria de Fusión con Sazón, su propuesta de comida venezolana, uruguaya e internacional, servicios de catering para eventos, repostería casera, combos y contacto directo por WhatsApp.',
            'tags': ['GASTRONOMÍA', 'CATERING', 'DESARROLLO WEB'],
            'tools': ['GASTRONOMÍA', 'CATERING', 'DESARROLLO WEB'],
            'features': [
                'Presentación de marca e historia gastronómica',
                'Catálogo de servicios de catering para eventos',
                'Propuesta de comida venezolana, uruguaya e internacional',
                'Exhibición de tortas, postres, picadas y combos',
                'Ubicación y atención directa por WhatsApp',
            ],
            'highlights_label': 'Especialidades visibles',
            'highlights': [
                'Catering para eventos',
                'Comida venezolana y uruguaya',
                'Tortas y postres caseros',
                'Picadas y combos',
            ],
            'demo_url': 'https://fusionconsazon.uy/',
            'image_src': fusion_imgs[0] if fusion_imgs else None,
            'gallery': fusion_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web corporativa y catálogo de servicios',
                'categoria': 'Gastronomía, catering y repostería',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Sitio web comercial enfocado en conversión directa',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Atención directa por WhatsApp',
                'herramientas': 'Catálogo de menús de catering, combos y repostería',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Diseño y desarrollo del sitio gastronómico, estructuración de la oferta de catering, tortas y combos, y enlace directo de pedidos y consultas por WhatsApp.',
        },
        {
            'id': 'web-eds-cleaning',
            'slug': 'eds-cleaning',
            'name': "Ed's Cleaning",
            'category': 'Servicios / Mantenimiento y limpieza exterior',
            'project_type': 'Web corporativa y catálogo de servicios',
            'short_description': 'Sitio web corporativo para empresa de limpieza exterior residencial y comercial en Melbourne, Australia.',
            'tech_specs': "Plataforma web desarrollada para presentar los servicios especializados de Ed's Cleaning en Melbourne, Victoria: limpieza de canaletas y bajantes, paneles solares, vidrios en altura, lavado a presión y canales de contacto directo.",
            'tags': ['SERVICIOS', 'CORPORATIVO', 'DESARROLLO WEB'],
            'tools': ['SERVICIOS', 'CORPORATIVO', 'DESARROLLO WEB'],
            'features': [
                'Presentación corporativa y cobertura en Melbourne',
                'Catálogo detallado de servicios de limpieza exterior',
                'Información de certificaciones y seguridad en altura',
                'Canales de contacto y solicitud de presupuesto',
                'Diseño adaptado a escritorio y dispositivos móviles',
            ],
            'highlights_label': 'Servicios destacados',
            'highlights': [
                'Gutter Cleaning & Downpipes',
                'Solar Panel Cleaning',
                'Window Cleaning',
                'After Builders Cleaning',
                'Soft & Pressure Washing',
            ],
            'demo_url': 'https://edscleaning.com.au/',
            'image_src': eds_imgs[0] if eds_imgs else None,
            'gallery': eds_imgs,
            'icon': '</>',
            'tech_sheet': {
                'tipo': 'Web corporativa de servicios',
                'categoria': 'Limpieza exterior y mantenimiento',
                'plataforma': 'Información no publicada',
                'arquitectura': 'Sitio web corporativo de servicios locales',
                'frontend': 'Información no publicada',
                'backend': 'Información no publicada',
                'base_datos': 'Información no publicada',
                'integraciones': 'Canales directos de contacto y cotización',
                'herramientas': 'Catálogo de servicios y área de cobertura en Melbourne',
                'optimizacion': 'Información no publicada',
                'seo_tecnico': 'Información no publicada',
                'responsive': 'Adaptado para desktop y móvil',
            },
            'participation': 'Diseño y estructuración del sitio web corporativo, presentación clara de los servicios de limpieza exterior y optimización de canales de contacto directo.',
        },
    ]


BASE_WEB_PROJECTS = _build_base_web_projects()


# Mapeo de nombres limpios de carpetas a categorías con acentos/estilo para el front-end
CATEGORY_DISPLAY_MAP = {
    'logotipos': 'Logotipos',
    'banners': 'Banners',
    'flyers-afiches': 'Banners',
    'tarjetas-presentacion': 'Tarjetas de Presentación',
    'empaques-packaging': 'Empaques & Packaging',
    'redes-sociales': 'Redes Sociales',
    'ecommerce': 'E-Commerce',
    'landing-pages': 'Landing Pages',
    'plataformas-web': 'Plataformas Web',
    'saas-dashboards': 'SaaS & Dashboards',
    'sitios-corporativos': 'Sitios Corporativos',
    'wordpress': 'Wordpress',
}


def slugify(text):
    """Genera un slug limpio y seguro para carpetas y nombres de archivo."""
    if not text:
        return ""
    text = unicodedata.normalize('NFKD', str(text)).encode('ascii', 'ignore').decode('utf-8')
    text = re.sub(r'[^\w\s-]', '', text.lower()).strip()
    return re.sub(r'[-\s]+', '-', text)


def save_uploaded_project(catalog_type, category, name, file_storage, specs="", tools="", demo_url="", price="Cotizar"):
    """
    Guarda la imagen subida en la carpeta correspondiente de static:
    - Diseño Gráfico: 'static/diseno/<categoria_slug>/<nombre_archivo>'
    - Desarrollo Web: 'static/web/<categoria_slug>/<nombre_archivo>'
    Y crea un archivo complementario .txt con sus metadatos para que el escáner lo lea de inmediato.
    """
    is_diseno = (catalog_type == 'diseno')
    sub_dir_name = 'diseno' if is_diseno else 'web'
    base_folder = os.path.join(base_dir, 'static', sub_dir_name)
    
    cat_slug = slugify(category) if category else ('general' if is_diseno else 'sitios-web')
    target_dir = os.path.join(base_folder, cat_slug)
    os.makedirs(target_dir, exist_ok=True)
    
    # Validar extensión
    orig_ext = os.path.splitext(file_storage.filename)[1].lower()
    valid_exts = {'.jpg', '.jpeg', '.png', '.webp', '.svg', '.gif'}
    if orig_ext not in valid_exts:
        orig_ext = '.jpg'
    
    clean_base = slugify(name) if name else f"proyecto-{int(time.time())}"
    final_filename = f"{clean_base}{orig_ext}"
    final_path = os.path.join(target_dir, final_filename)
    
    # Si ya existe un archivo con ese nombre exacto, agregar timestamp
    if os.path.exists(final_path):
        final_filename = f"{clean_base}-{int(time.time())}{orig_ext}"
        final_path = os.path.join(target_dir, final_filename)
        
    file_storage.save(final_path)
    
    # Archivo complementario de metadatos (.txt)
    txt_filename = os.path.splitext(final_filename)[0] + '.txt'
    txt_path = os.path.join(target_dir, txt_filename)
    
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(f"Nombre: {name.strip()}\n")
        f.write(f"Categoria: {category.strip()}\n")
        if demo_url and demo_url.strip():
            f.write(f"Demo: {demo_url.strip()}\n")
        if tools and tools.strip():
            f.write(f"Stack: {tools.strip()}\n")
        if price and price.strip():
            f.write(f"Precio: {price.strip()}\n")
        if specs and specs.strip():
            f.write(f"Specs: {specs.strip()}\n")
            
    rel_url = f"/static/{sub_dir_name}/{cat_slug}/{final_filename}"
    return final_filename, cat_slug, rel_url


def delete_project_file(rel_path):
    """Elimina de forma segura la imagen y su archivo .txt asociado."""
    clean_rel = rel_path.lstrip('/')
    if not (clean_rel.startswith('static/diseno/') or clean_rel.startswith('static/web/')):
        return False, "Ruta no permitida por seguridad"
        
    full_path = os.path.join(base_dir, clean_rel.replace('/', os.sep))
    if os.path.exists(full_path):
        try:
            os.remove(full_path)
            txt_path = os.path.splitext(full_path)[0] + '.txt'
            if os.path.exists(txt_path):
                os.remove(txt_path)
            return True, "Archivo eliminado correctamente"
        except Exception as e:
            return False, f"Error al eliminar: {str(e)}"
    return False, "El archivo ya no existe en el disco"


def get_local_diseno_projects():
    """
    Escanea dinámicamente la carpeta local 'static/diseno/' buscando subcarpetas
    (cada subcarpeta es una categoría: 'logotipos', 'flyers-afiches', etc.)
    y lee automáticamente cada archivo de imagen (.jpg, .jpeg, .png, .webp, .svg, .gif).
    
    ¡Cada vez que agregues, renombres o elimines una foto en esas subcarpetas,
    el catálogo se actualiza al instante en la siguiente recarga (F5)!
    """
    local_dir = os.path.join(base_dir, 'static', 'diseno')
    if not os.path.exists(local_dir):
        return []

    valid_exts = {'.jpg', '.jpeg', '.png', '.webp', '.svg', '.gif'}
    projects = []

    try:
        for entry in os.scandir(local_dir):
            if entry.is_dir():
                cat_folder = entry.name
                default_cat_name = CATEGORY_DISPLAY_MAP.get(cat_folder.lower(), cat_folder.replace('-', ' ').title())

                # Agrupar imágenes por subcarpeta de proyecto (ej. logotipos/maiquetia/ o social media/monpe/)
                groups = {}
                sub_carousels = {}
                for item in os.scandir(entry.path):
                    if item.is_dir():
                        sub_name = item.name
                        sub_key = sub_name.lower()
                        for sub_entry in os.scandir(item.path):
                            if sub_entry.is_file():
                                ext = os.path.splitext(sub_entry.name)[1].lower()
                                if ext not in valid_exts:
                                    continue
                                raw_name = os.path.splitext(sub_entry.name)[0]
                                m = re.match(r'^(.+?)[-_]?(\d+)$', raw_name)
                                num_order = int(m.group(2)) if m else None
                                groups.setdefault(sub_key, []).append({
                                    'file': sub_entry,
                                    'raw_name': raw_name,
                                    'num': num_order,
                                    'sub_folder': sub_name,
                                })
                            elif sub_entry.is_dir():
                                # Subcarpeta anidada (ej. social media/monpe/carrusel1/) -> Carrusel dentro del proyecto
                                car_name = sub_entry.name
                                car_items = []
                                for car_file in os.scandir(sub_entry.path):
                                    ext = os.path.splitext(car_file.name)[1].lower()
                                    if not (car_file.is_file() and ext in valid_exts):
                                        continue
                                    c_raw = os.path.splitext(car_file.name)[0]
                                    cm = re.match(r'^(.+?)[-_]?(\d+)$', c_raw)
                                    c_num = int(cm.group(2)) if cm else None
                                    car_items.append({
                                        'file': car_file,
                                        'num': c_num,
                                    })
                                if car_items:
                                    car_items.sort(key=lambda it: (
                                        0 if it['num'] is not None else 1,
                                        it['num'] if it['num'] is not None else 999999,
                                        it['file'].name.lower()
                                    ))
                                    pretty_car = re.sub(r'(\D)(\d+)$', r'\1 \2', car_name.replace('-', ' ').replace('_', ' ')).title()
                                    sub_carousels.setdefault(sub_key, []).append({
                                        'title': pretty_car,
                                        'images': [
                                            f"/static/diseno/{cat_folder}/{sub_name}/{car_name}/{it['file'].name}"
                                            for it in car_items
                                        ],
                                        'mtime': max(it['file'].stat().st_mtime for it in car_items),
                                    })
                    elif item.is_file():
                        ext = os.path.splitext(item.name)[1].lower()
                        if ext not in valid_exts:
                            continue
                        raw_name = os.path.splitext(item.name)[0]
                        m = re.match(r'^(.+?)[-_]?(\d+)$', raw_name)
                        if m and not re.match(r'^.+[-_]\d{2,}$', raw_name):
                            group_key = m.group(1).lower()
                            num_order = int(m.group(2))
                        else:
                            group_key = raw_name.lower()
                            num_order = None

                        groups.setdefault(group_key, []).append({
                            'file': item,
                            'raw_name': raw_name,
                            'num': num_order,
                            'sub_folder': None,
                        })

                for group_key, items in groups.items():
                    has_sub = any(it.get('sub_folder') for it in items)
                    numbered = [it for it in items if it['num'] is not None]
                    if has_sub:
                        # En subcarpeta de proyecto: incluir TODAS las imágenes (numeradas primero en orden, luego el resto)
                        ordered_items = sorted(
                            items,
                            key=lambda it: (
                                0 if it['num'] is not None else 1,
                                it['num'] if it['num'] is not None else 999999,
                                it['file'].name.lower()
                            )
                        )
                    elif numbered:
                        numbered.sort(key=lambda it: (it['num'], it['file'].name.lower()))
                        ordered_items = numbered
                    else:
                        ordered_items = sorted(items, key=lambda it: it['file'].name.lower())

                    primary = ordered_items[0]
                    raw_name = primary['raw_name']
                    sub_folder = primary.get('sub_folder')
                    base_raw = sub_folder if sub_folder else (group_key if numbered else raw_name)
                    clean_name = base_raw.replace('-', ' ').replace('_', ' ').title()
                    cat_name = default_cat_name

                    gallery_urls = [
                        (f"/static/diseno/{cat_folder}/{it['sub_folder']}/{it['file'].name}"
                         if it.get('sub_folder')
                         else f"/static/diseno/{cat_folder}/{it['file'].name}")
                        for it in ordered_items
                    ]
                    rel_url = gallery_urls[0]

                    # Determinar herramientas según categoría (sin Photoshop, Figma ni After Effects)
                    cat_lower = cat_folder.lower()
                    tools = ['Illustrator']
                    if 'logo' in cat_lower or 'identidad' in cat_lower:
                        tools = ['Illustrator', 'ChatGPT']
                    elif 'tarjeta' in cat_lower or 'empaque' in cat_lower or 'packaging' in cat_lower:
                        tools = ['Illustrator', 'InDesign']

                    # Buscar .txt por nombre base (ej. maiquetia.txt) en la categoría o dentro de la subcarpeta
                    txt_candidates = [
                        os.path.join(entry.path, f"{base_raw}.txt"),
                        os.path.join(entry.path, f"{raw_name}.txt"),
                    ]
                    if sub_folder:
                        sub_dir = os.path.join(entry.path, sub_folder)
                        txt_candidates.extend([
                            os.path.join(sub_dir, f"{sub_folder}.txt"),
                            os.path.join(sub_dir, "info.txt"),
                        ])
                        try:
                            for f_sub in sorted(os.listdir(sub_dir)):
                                if f_sub.lower().endswith('.txt'):
                                    txt_candidates.append(os.path.join(sub_dir, f_sub))
                        except OSError:
                            pass
                    txt_path = next((p for p in txt_candidates if os.path.exists(p)), None)
                    custom_specs = None
                    custom_price = 'Cotizar'
                    custom_name = None

                    if txt_path:
                        try:
                            with open(txt_path, 'r', encoding='utf-8') as f_txt:
                                specs_lines = []
                                for line in f_txt:
                                    line_str = line.strip()
                                    if not line_str:
                                        continue
                                    lower_str = line_str.lower()
                                    if lower_str.startswith('nombre:'):
                                        custom_name = line_str.split(':', 1)[1].strip()
                                    elif lower_str.startswith('categoria:') or lower_str.startswith('categoría:'):
                                        cat_name = line_str.split(':', 1)[1].strip()
                                    elif lower_str.startswith('stack:') or lower_str.startswith('tools:'):
                                        tools_raw = line_str.split(':', 1)[1].strip()
                                        tools = [t.strip() for t in tools_raw.split(',') if t.strip()]
                                    elif lower_str.startswith('precio:'):
                                        custom_price = line_str.split(':', 1)[1].strip()
                                    elif lower_str.startswith('specs:') or lower_str.startswith('detalles:'):
                                        specs_lines.append(line_str.split(':', 1)[1].strip())
                                    else:
                                        specs_lines.append(line_str)
                                if specs_lines:
                                    custom_specs = ' '.join(specs_lines)
                        except Exception:
                            pass

                    safe_id = f"local-dg-{cat_folder.lower()}-{base_raw.lower()}".replace(' ', '-')
                    # Normalizar etiquetas finales: quitar Photoshop, Figma y After Effects; asegurar Illustrator (+ ChatGPT en logos)
                    blocked_tools = {'photoshop', 'figma', 'after effects'}
                    clean_tools = [t for t in tools if t.strip().lower() not in blocked_tools]
                    if not any(t.strip().lower() == 'illustrator' for t in clean_tools):
                        clean_tools.insert(0, 'Illustrator')
                    if ('logo' in cat_lower or 'identidad' in cat_lower) and not any(t.strip().lower() == 'chatgpt' for t in clean_tools):
                        clean_tools.append('ChatGPT')
                    tools = clean_tools
                    carousels_list = sorted(
                        sub_carousels.get(group_key, []),
                        key=lambda c: c['title'].lower()
                    )
                    max_mtime = max(
                        [it['file'].stat().st_mtime for it in ordered_items] +
                        [c['mtime'] for c in carousels_list]
                    )
                    total_media_count = len(gallery_urls) + sum(len(c['images']) for c in carousels_list)

                    projects.append({
                        'id': safe_id,
                        'name': custom_name or clean_name,
                        'category': cat_name,
                        'tech_specs': custom_specs or f"Diseño profesional para {cat_name}. Archivo de alta resolución listo para entrega/producción.",
                        'price': custom_price,
                        'tools': tools,
                        'icon': 'Aa' if ('logo' in cat_lower or 'identidad' in cat_lower) else '◆',
                        'thumb_class': 'thumb-1',
                        'image_src': rel_url,
                        'image_href': rel_url,
                        'gallery': gallery_urls,
                        'carousels': [{'title': c['title'], 'images': c['images']} for c in carousels_list],
                        'media_count': total_media_count,
                        'rel_path': rel_url,
                        'catalog_type': 'diseno',
                        'mtime': max_mtime
                    })
    except Exception as e:
        app.logger.warning(f"Aviso al escanear carpeta local 'static/diseno/': {e}")
        return []

    # Ordenar por fecha de modificación (los más nuevos primero)
    projects.sort(key=lambda x: x.get('mtime', 0), reverse=True)
    return projects


def get_local_web_projects():
    """
    Escanea dinámicamente la carpeta local 'static/web/' buscando proyectos web.
    Soporta:
    1. Subcarpetas por categoría (ej: 'Landing Pages', 'E-Commerce', 'Plataformas Web', etc.)
    2. Imágenes colocadas directamente dentro de 'static/web/'
    3. Archivos opcionales de metadatos .txt con el mismo nombre (ej: 'mi-sitio.txt')
       con Nombre, Categoria, Demo, Stack, Metricas, Precio y Detalles.
    """
    local_dir = os.path.join(base_dir, 'static', 'web')
    if not os.path.exists(local_dir):
        return []

    valid_exts = {'.jpg', '.jpeg', '.png', '.webp', '.svg', '.gif'}
    projects = []

    def process_image(img_path, default_category, rel_category_path=""):
        filename = os.path.basename(img_path)
        ext = os.path.splitext(filename)[1].lower()
        if ext not in valid_exts:
            return None

        raw_name = os.path.splitext(filename)[0]
        clean_name = raw_name.replace('-', ' ').replace('_', ' ').title()

        rel_cat = rel_category_path.strip().replace('\\', '/') if rel_category_path else ""
        rel_url = f"/static/web/{rel_cat}/{filename}".replace('//', '/') if rel_cat else f"/static/web/{filename}"

        # Metadatos por defecto
        cat_key = rel_cat.lower() if rel_cat else ""
        category = CATEGORY_DISPLAY_MAP.get(cat_key, default_category) if cat_key else default_category
        custom_name = clean_name
        demo_url = None
        price = "Cotizar a medida"
        specs = "Plataforma web desarrollada a medida con arquitectura limpia, responsive design, alta velocidad y optimización SEO."
        tools = ['HTML5', 'Tailwind CSS', 'JavaScript', 'Python/Flask']

        # Verificar archivo complementario .txt
        dir_name = os.path.dirname(img_path)
        txt_path = os.path.join(dir_name, f"{raw_name}.txt")
        if os.path.exists(txt_path):
            try:
                with open(txt_path, 'r', encoding='utf-8') as f_txt:
                    specs_lines = []
                    for line in f_txt:
                        l = line.strip()
                        if not l: continue
                        lower_l = l.lower()
                        if lower_l.startswith('nombre:'):
                            custom_name = l.split(':', 1)[1].strip()
                        elif lower_l.startswith('categoria:') or lower_l.startswith('categoría:'):
                            category = l.split(':', 1)[1].strip()
                        elif lower_l.startswith('demo:') or lower_l.startswith('link:') or lower_l.startswith('url:'):
                            demo_url = l.split(':', 1)[1].strip()
                        elif lower_l.startswith('precio:'):
                            price = l.split(':', 1)[1].strip()
                        elif lower_l.startswith('stack:') or lower_l.startswith('tools:'):
                            tools_raw = l.split(':', 1)[1].strip()
                            tools = [t.strip() for t in tools_raw.split(',') if t.strip()]
                        elif lower_l.startswith('specs:') or lower_l.startswith('detalles:'):
                            specs_lines.append(l.split(':', 1)[1].strip())
                        else:
                            specs_lines.append(l)
                    if specs_lines:
                        specs = ' '.join(specs_lines)
            except Exception:
                pass

        safe_id = f"local-web-{category.lower()}-{raw_name.lower()}".replace(' ', '-')

        return {
            'id': safe_id,
            'name': custom_name,
            'category': category,
            'tech_specs': specs,
            'price': price,
            'tools': tools,
            'demo_url': demo_url,
            'icon': '</>',
            'thumb_class': 'thumb-2',
            'image_src': rel_url,
            'image_href': rel_url,
            'rel_path': rel_url,
            'catalog_type': 'web',
            'mtime': os.path.getmtime(img_path)
        }

    try:
        for entry in os.scandir(local_dir):
            if entry.is_dir():
                cat_name = entry.name
                for sub_file in os.scandir(entry.path):
                    if sub_file.is_file():
                        p = process_image(sub_file.path, cat_name, cat_name)
                        if p: projects.append(p)
            elif entry.is_file():
                p = process_image(entry.path, "Sitios Web", "")
                if p: projects.append(p)
    except Exception as e:
        app.logger.warning(f"Aviso al escanear carpeta local 'static/web/': {e}")
        return []

    projects.sort(key=lambda x: x.get('mtime', 0), reverse=True)
    return projects


# ==============================================================================
# RUTAS DE LA APLICACIÓN FLASK
# ==============================================================================


@app.route('/')
def home():
    """
    Página principal de Konnyx (con secciones completas, pilares y portafolios destacados).
    Muestra de manera aleatoria hasta 10 proyectos de diseño gráfico y 10 de desarrollo web
    como vista previa representativa y dinámica en cada visita o recarga.
    """
    local_diseno = get_local_diseno_projects()
    all_diseno = list(local_diseno) if local_diseno else []
    existing_diseno_names = {p['name'].lower() for p in all_diseno}
    for bp in BASE_DISENO_PROJECTS:
        if bp['name'].lower() not in existing_diseno_names:
            all_diseno.append(bp)

    local_web = get_local_web_projects()
    base_web = _build_base_web_projects()
    reserved_web_imgs = {img for bp in base_web for img in (bp.get('gallery') or [])}
    ordered_base_web = list(reversed(base_web))
    base_web_names = {p['name'].lower() for p in ordered_base_web}

    # Lo más nuevo primero (proyectos nuevos subidos en static/web/ corren a los anteriores)
    all_web = []
    for lp in local_web:
        if lp.get('image_src') in reserved_web_imgs or lp.get('name', '').lower() in base_web_names:
            continue
        all_web.append(lp)
    all_web.extend(ordered_base_web)

    # 2 filas en desktop: 10 proyectos de diseño (5x2) y 6 proyectos web (3x2), los más nuevos primero
    preview_diseno = all_diseno[:10]
    preview_web = all_web[:6]

    return render_template(
        'index.html',
        config=CONFIG,
        preview_diseno=preview_diseno,
        preview_web=preview_web,
        blog_posts=get_home_blog_posts(3)
    )


@app.route('/diseno-grafico')
def diseno_grafico():
    """
    Página interna: Catálogo de Diseño Gráfico.
    Escanea automáticamente la carpeta local 'static/diseno/' organizada por subcarpetas
    (ej: Logotipos, Tarjetas de Presentación, Flyers & Afiches, etc.).
    Si está vacía, muestra los proyectos base de Konnyx.
    """
    local_projects = get_local_diseno_projects()
    projects = local_projects if local_projects else list(BASE_DISENO_PROJECTS)
    categories = sorted(list({p.get('category', 'General') for p in projects}))

    return render_template(
        'diseno-grafico.html',
        config=CONFIG,
        products=projects,
        categories=categories
    )


@app.route('/desarrollo-web')
def desarrollo_web():
    """
    Página interna: Catálogo de Desarrollo Web.
    1. Escanea automáticamente la carpeta local 'static/web/' (subcarpetas o imágenes directas).
    2. Si hay imágenes locales, las muestra en tiempo real.
    3. Si aún no hay imágenes locales o hay pocas, complementa con BASE_WEB_PROJECTS.
    """
    local_projects = get_local_web_projects()
    base_projects = _build_base_web_projects()
    reserved_imgs = {img for bp in base_projects for img in (bp.get('gallery') or [])}

    projects = list(base_projects)
    existing_names = {p.get('name', '').lower() for p in projects}
    for lp in local_projects:
        if lp.get('image_src') in reserved_imgs or lp.get('name', '').lower() in existing_names:
            continue
        projects.append(lp)

    categories = sorted(list({p.get('category', 'Sitios Web') for p in projects}))

    return render_template(
        'desarrollo-web.html',
        config=CONFIG,
        products=projects,
        categories=categories
    )


@app.route('/catalogo')
def catalogo():
    """
    Página de presentación: Catálogo Digital Interactivo para Comerciantes.
    Explica la solución e-commerce ágil con pedidos directos por WhatsApp.
    """
    return render_template(
        'catalogo.html',
        config=CONFIG
    )


@app.route('/sobre-mi')
def sobre_mi():
    """
    Página profesional de presentación personal: Sobre mí / Detrás de Konnyx.
    """
    return render_template(
        'sobre-mi.html',
        config=CONFIG
    )


# ==============================================================================
# PANEL DE ADMINISTRACIÓN (ADMIN) — SUBIDA DE FOTOS Y GESTIÓN DE CATÁLOGOS
# ==============================================================================


@app.route('/admin')
def admin():
    """Panel de administración para cargar fotos y gestionar catálogos de diseño y web."""
    diseno_projects = get_local_diseno_projects()
    web_projects = get_local_web_projects()

    # Obtener categorías únicas existentes para sugerir
    diseno_cats = sorted(list({p.get('category') for p in (diseno_projects + BASE_DISENO_PROJECTS) if p.get('category')}))
    web_cats = sorted(list({p.get('category') for p in (web_projects + BASE_WEB_PROJECTS) if p.get('category')}))

    return render_template(
        'admin.html',
        config=CONFIG,
        diseno_projects=diseno_projects,
        web_projects=web_projects,
        diseno_cats=diseno_cats,
        web_cats=web_cats
    )


@app.route('/admin/upload', methods=['POST'])
@csrf.exempt
def admin_upload():
    """Procesa la subida de un nuevo trabajo con su foto y metadatos a static/."""
    try:
        catalog_type = request.form.get('catalog_type', 'diseno')
        category = request.form.get('category', '').strip()
        custom_category = request.form.get('custom_category', '').strip()
        if custom_category:
            category = custom_category
        if not category:
            category = 'General' if catalog_type == 'diseno' else 'Sitios Web'

        name = request.form.get('name', '').strip()
        if not name:
            name = "Proyecto " + datetime.now().strftime("%d/%m/%Y %H:%M")

        specs = request.form.get('specs', '').strip()
        tools = request.form.get('tools', '').strip()
        demo_url = request.form.get('demo_url', '').strip()
        price = request.form.get('price', 'Cotizar').strip()

        file = request.files.get('image')
        if not file or file.filename == '':
            flash('Debes seleccionar un archivo de imagen válido (.jpg, .png, .webp, .svg).', 'error')
            return redirect('/admin')

        filename, cat_slug, rel_url = save_uploaded_project(
            catalog_type=catalog_type,
            category=category,
            name=name,
            file_storage=file,
            specs=specs,
            tools=tools,
            demo_url=demo_url,
            price=price
        )

        cat_title = "Diseño Gráfico" if catalog_type == 'diseno' else "Desarrollo Web"
        flash(f'¡Trabajo "{name}" agregado exitosamente al catálogo de {cat_title} ({category})!', 'success')
        return redirect('/admin')
    except Exception as e:
        app.logger.error(f"Error al subir trabajo en admin: {e}")
        flash(f'Error al procesar la subida: {str(e)}', 'error')
        return redirect('/admin')


@app.route('/admin/delete', methods=['POST'])
@csrf.exempt
def admin_delete():
    """Elimina una foto y su archivo de metadatos desde el admin."""
    try:
        rel_path = request.form.get('rel_path', '').strip()
        if not rel_path:
            return jsonify({'success': False, 'error': 'Ruta de archivo no especificada'}), 400

        success, msg = delete_project_file(rel_path)
        if success:
            return jsonify({'success': True, 'message': msg})
        else:
            return jsonify({'success': False, 'error': msg}), 400
    except Exception as e:
        app.logger.error(f"Error al eliminar archivo en admin: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/diseno')
def api_diseno():
    """API JSON para el catálogo de diseño."""
    local_projects = get_local_diseno_projects()
    projects = local_projects if local_projects else list(BASE_DISENO_PROJECTS)
    return jsonify({'status': 'success', 'projects': projects})


@app.route('/api/web')
def api_web():
    """API JSON para el catálogo web."""
    local_projects = get_local_web_projects()
    projects = local_projects if local_projects else list(BASE_WEB_PROJECTS)
    return jsonify({'status': 'success', 'projects': projects})


@app.route('/robots.txt')
def robots_txt():
    site_url = CONFIG['site_url']
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin\n"
        "Disallow: /blog/admin\n"
        "Disallow: /api/\n"
        f"\nSitemap: {site_url}/sitemap.xml\n"
    )
    return Response(content, mimetype='text/plain')


@app.route('/favicon.ico')
def favicon_ico():
    return send_from_directory(os.path.join(base_dir, 'static'), 'favicon.png', mimetype='image/png')


@app.route('/sitemap.xml')
def sitemap_xml():
    base_url = request.url_root.rstrip('/')
    if not base_url or 'localhost' in base_url or '127.0.0.1' in base_url:
        base_url = os.environ.get('SITE_URL', 'https://konnyx.com').rstrip('/')

    static_pages = [
        ('/', 'weekly', '1.0'),
        ('/diseno-grafico', 'weekly', '0.9'),
        ('/desarrollo-web', 'weekly', '0.9'),
        ('/catalogo', 'weekly', '0.8'),
        ('/sobre-mi', 'monthly', '0.8'),
        ('/blog', 'daily', '0.9'),
    ]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, freq, prio in static_pages:
        lines.append(f'  <url><loc>{base_url}{path}</loc><changefreq>{freq}</changefreq><priority>{prio}</priority></url>')

    posts = Post.query.filter_by(is_published=True).order_by(Post.published_at.desc()).all()
    for p in posts:
        lastmod = (p.updated_at or p.published_at or p.created_at).strftime('%Y-%m-%d')
        lines.append(
            f'  <url><loc>{base_url}/blog/{p.slug}</loc><lastmod>{lastmod}</lastmod>'
            f'<changefreq>monthly</changefreq><priority>0.8</priority></url>'
        )
    lines.append('</urlset>')
    return Response('\n'.join(lines), mimetype='application/xml')


@app.route('/static/<path:filename>')
def serve_static(filename):
    """Servicio directo de archivos estáticos para compatibilidad con hosting y desarrollo."""
    return send_from_directory(os.path.join(base_dir, 'static'), filename)


# ==============================================================================
# INICIO DE SERVIDOR LOCAL
# ==============================================================================
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"\n==================================================================")
    print(f"🚀 KONNYX — Plataforma Web & Catálogos Digitales")
    print(f"📍 Servidor Flask activo en: http://localhost:{port}")
    print(f"   • Inicio (Home):               http://localhost:{port}/")
    print(f"   • Catálogo Diseño Gráfico:     http://localhost:{port}/diseno-grafico")
    print(f"   • Catálogo Desarrollo Web:     http://localhost:{port}/desarrollo-web")
    print(f"   • Catálogo Comerciantes:       http://localhost:{port}/catalogo")
    print(f"   • Panel de Administración:     http://localhost:{port}/admin")
    print(f"==================================================================\n")
    app.run(debug=True, host='0.0.0.0', port=port)
