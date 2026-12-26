import os
import re
import time
import unicodedata
import markdown as md_lib
import bleach
from sqlalchemy import func
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
from extensions import db
from .models import Post, BlogCategory

ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.gif'}

ALLOWED_HTML_TAGS = [
    'p', 'br', 'strong', 'em', 'u', 's', 'blockquote', 'code', 'pre',
    'h2', 'h3', 'h4', 'ul', 'ol', 'li', 'a', 'img', 'hr',
    'table', 'thead', 'tbody', 'tr', 'th', 'td'
]

ALLOWED_HTML_ATTRS = {
    'a': ['href', 'title', 'target', 'rel'],
    'img': ['src', 'alt', 'title', 'loading'],
    'th': ['align'],
    'td': ['align'],
}

CATEGORY_ICONS = {
    'diseño gráfico': 'fa-pen-nib',
    'desarrollo web': 'fa-code',
    'catálogo digital': 'fa-store',
    'inteligencia artificial': 'fa-wand-magic-sparkles',
    'seo & marketing': 'fa-magnifying-glass-chart',
    'branding': 'fa-palette',
}


def slugify_text(text):
    text = unicodedata.normalize('NFKD', str(text or '')).encode('ascii', 'ignore').decode('utf-8')
    text = re.sub(r'[^\w\s-]', '', text.lower()).strip()
    return re.sub(r'[-\s]+', '-', text) or 'articulo'


def ensure_unique_slug(raw_text, exclude_id=None):
    base_slug = slugify_text(raw_text)
    candidate = base_slug
    counter = 2
    while True:
        q = Post.query.filter(Post.slug == candidate)
        if exclude_id is not None:
            q = q.filter(Post.id != exclude_id)
        if not q.first():
            return candidate
        candidate = f"{base_slug}-{counter}"
        counter += 1


def render_markdown_safe(md_text):
    """Convierte Markdown a HTML y lo sanitiza con bleach para evitar XSS."""
    raw_html = md_lib.markdown(
        md_text or '',
        extensions=['extra', 'fenced_code', 'tables', 'nl2br']
    )
    cleaned = bleach.clean(
        raw_html,
        tags=ALLOWED_HTML_TAGS,
        attributes=ALLOWED_HTML_ATTRS,
        protocols=['http', 'https', 'mailto'],
        strip=True
    )
    return bleach.linkify(cleaned, skip_tags=['pre', 'code'])


def save_blog_image(file_storage, base_dir):
    if not file_storage or not file_storage.filename:
        return None
    safe_name = secure_filename(file_storage.filename)
    ext = os.path.splitext(safe_name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return None
    upload_dir = os.path.join(base_dir, 'static', 'blog')
    os.makedirs(upload_dir, exist_ok=True)
    final_name = f"blog_{int(time.time() * 1000)}_{safe_name}"
    file_storage.save(os.path.join(upload_dir, final_name))
    return f"/static/blog/{final_name}"


def verify_admin_credentials(username, password):
    expected_user = os.environ.get('ADMIN_USER', 'admin')
    password_hash = os.environ.get('ADMIN_PASSWORD_HASH')
    if not password_hash:
        default_pw = os.environ.get('ADMIN_PASSWORD', 'konnyx2026')
        password_hash = generate_password_hash(default_pw)
    return (username or '').strip() == expected_user and check_password_hash(password_hash, password or '')


def get_blog_menu_data():
    """Datos ligeros para el Mega Menú del navbar."""
    try:
        rows = (
            db.session.query(Post.category, func.count(Post.id))
            .filter(Post.is_published.is_(True))
            .group_by(Post.category)
            .order_by(func.count(Post.id).desc())
            .all()
        )
        categories = []
        for cat, count in rows:
            cat_name = cat or 'General'
            icon = CATEGORY_ICONS.get(cat_name.lower(), 'fa-newspaper')
            categories.append({'name': cat_name, 'count': count, 'icon': icon})

        recent_posts = (
            Post.query.filter_by(is_published=True)
            .order_by(Post.is_featured.desc(), Post.published_at.desc(), Post.id.desc())
            .limit(3)
            .all()
        )
        return {'categories': categories, 'recent_posts': recent_posts}
    except Exception:
        return {'categories': [], 'recent_posts': []}


def get_home_blog_posts(limit=3):
    """Devuelve los 3 artículos publicados más recientes (priorizando destacados)."""
    try:
        return (
            Post.query.filter_by(is_published=True)
            .order_by(Post.is_featured.desc(), Post.published_at.desc(), Post.id.desc())
            .limit(limit)
            .all()
        )
    except Exception:
        return []


DEFAULT_BLOG_CATEGORIES = [
    'Diseño Gráfico',
    'Desarrollo Web',
    'Catálogo Digital',
    'Inteligencia Artificial',
    'SEO & Marketing',
    'Branding',
]


def ensure_default_blog_categories():
    """Crea la tabla si no existe y sincroniza categorías base y las usadas en posts."""
    db.create_all()
    existing_names = {c.name.lower() for c in BlogCategory.query.all()}
    to_add = []
    if not existing_names:
        to_add.extend(DEFAULT_BLOG_CATEGORIES)
    for (cat_name,) in db.session.query(Post.category).distinct().all():
        if cat_name and cat_name.strip():
            to_add.append(cat_name.strip())

    changed = False
    for name in to_add:
        if name.lower() not in existing_names:
            slug = slugify_text(name)
            if not BlogCategory.query.filter_by(slug=slug).first():
                db.session.add(BlogCategory(name=name, slug=slug))
                existing_names.add(name.lower())
                changed = True
    if changed:
        db.session.commit()


def get_all_blog_categories():
    ensure_default_blog_categories()
    return BlogCategory.query.order_by(BlogCategory.name.asc()).all()
