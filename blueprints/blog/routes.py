from datetime import datetime, timezone
from functools import wraps
from flask import (
    current_app, render_template, request, redirect, url_for,
    session, flash, abort, jsonify
)
from sqlalchemy import or_, func
from extensions import db
from . import blog_bp
from .models import Post, BlogCategory
from .services import (
    ensure_unique_slug, render_markdown_safe, save_blog_image,
    verify_admin_credentials, get_all_blog_categories, slugify_text
)


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def blog_admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('blog_admin_logged_in'):
            return redirect(url_for('blog.admin_login', next=request.path))
        return f(*args, **kwargs)
    return decorated


def _get_config():
    return current_app.config.get('KONNYX_CONFIG', {})


# ==================== RUTAS PÚBLICAS DEL BLOG ====================

@blog_bp.route('/')
@blog_bp.route('')
def index():
    page = max(1, request.args.get('page', 1, type=int))
    per_page = 6
    q_text = (request.args.get('q') or '').strip()
    cat_filter = (request.args.get('categoria') or '').strip()

    query = Post.query.filter_by(is_published=True)
    if cat_filter:
        query = query.filter(Post.category == cat_filter)
    if q_text:
        like_pat = f"%{q_text}%"
        query = query.filter(
            or_(
                Post.title.ilike(like_pat),
                Post.excerpt.ilike(like_pat),
                Post.content.ilike(like_pat),
                Post.tags.ilike(like_pat),
                Post.category.ilike(like_pat),
            )
        )

    pagination = query.order_by(
        Post.is_featured.desc(),
        Post.published_at.desc(),
        Post.id.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)

    cat_rows = (
        db.session.query(Post.category, func.count(Post.id))
        .filter(Post.is_published.is_(True))
        .group_by(Post.category)
        .order_by(func.count(Post.id).desc())
        .all()
    )
    categories = [{'name': c or 'General', 'count': n} for c, n in cat_rows]

    return render_template(
        'blog/index.html',
        config=_get_config(),
        posts=pagination.items,
        pagination=pagination,
        categories=categories,
        current_category=cat_filter,
        search_query=q_text,
    )


@blog_bp.route('/<slug>')
def detail(slug):
    post = Post.query.filter_by(slug=slug).first()
    if not post:
        abort(404)
    if not post.is_published and not session.get('blog_admin_logged_in'):
        abort(404)

    rendered_content = render_markdown_safe(post.content)
    related_posts = (
        Post.query.filter(
            Post.is_published.is_(True),
            Post.id != post.id,
            Post.category == post.category
        )
        .order_by(Post.published_at.desc(), Post.id.desc())
        .limit(3)
        .all()
    )
    if len(related_posts) < 3:
        exclude_ids = [post.id] + [rp.id for rp in related_posts]
        extra = (
            Post.query.filter(
                Post.is_published.is_(True),
                ~Post.id.in_(exclude_ids)
            )
            .order_by(Post.published_at.desc(), Post.id.desc())
            .limit(3 - len(related_posts))
            .all()
        )
        related_posts.extend(extra)

    return render_template(
        'blog/detail.html',
        config=_get_config(),
        post=post,
        rendered_content=rendered_content,
        related_posts=related_posts,
    )


# ==================== ADMINISTRACIÓN DEL BLOG ====================

@blog_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if session.get('blog_admin_logged_in'):
        return redirect(url_for('blog.admin_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        if verify_admin_credentials(username, password):
            session['blog_admin_logged_in'] = True
            next_url = request.args.get('next') or url_for('blog.admin_dashboard')
            return redirect(next_url)
        flash('Usuario o contraseña incorrectos.', 'error')

    return render_template('blog/admin_login.html', config=_get_config())


@blog_bp.route('/admin/logout')
def admin_logout():
    session.pop('blog_admin_logged_in', None)
    return redirect(url_for('blog.index'))


@blog_bp.route('/admin')
@blog_admin_required
def admin_dashboard():
    posts = Post.query.order_by(Post.updated_at.desc(), Post.id.desc()).all()
    categories = get_all_blog_categories()
    published_count = sum(1 for p in posts if p.is_published)
    featured_count = sum(1 for p in posts if p.is_featured)
    return render_template(
        'blog/admin_dashboard.html',
        config=_get_config(),
        posts=posts,
        categories=categories,
        published_count=published_count,
        featured_count=featured_count,
    )


@blog_bp.route('/admin/categories/new', methods=['POST'])
@blog_admin_required
def admin_create_category():
    is_json = request.is_json
    raw_name = (request.get_json(silent=True) or {}).get('name', '') if is_json else request.form.get('name', '')
    name = (raw_name or '').strip()
    if not name:
        if is_json:
            return jsonify({'success': False, 'error': 'El nombre de la categoría es obligatorio.'}), 400
        flash('El nombre de la categoría es obligatorio.', 'error')
        return redirect(url_for('blog.admin_dashboard'))

    slug = slugify_text(name)
    existing = BlogCategory.query.filter(
        or_(func.lower(BlogCategory.name) == name.lower(), BlogCategory.slug == slug)
    ).first()
    if existing:
        if is_json:
            return jsonify({'success': True, 'category': existing.to_dict(), 'existed': True})
        flash(f'La categoría "{existing.name}" ya existe.', 'error')
        return redirect(url_for('blog.admin_dashboard'))

    cat = BlogCategory(name=name, slug=slug)
    db.session.add(cat)
    db.session.commit()
    if is_json:
        return jsonify({'success': True, 'category': cat.to_dict()})
    flash(f'Categoría "{cat.name}" creada correctamente.', 'success')
    return redirect(url_for('blog.admin_dashboard'))


@blog_bp.route('/admin/categories/delete/<int:cat_id>', methods=['POST'])
@blog_admin_required
def admin_delete_category(cat_id):
    cat = BlogCategory.query.get_or_404(cat_id)
    db.session.delete(cat)
    db.session.commit()
    flash(f'Categoría "{cat.name}" eliminada.', 'success')
    return redirect(url_for('blog.admin_dashboard'))


@blog_bp.route('/admin/new', methods=['GET', 'POST'])
@blog_admin_required
def admin_create():
    if request.method == 'POST':
        return _save_post_form(post=None)
    return render_template('blog/admin_form.html', config=_get_config(), post=None, categories=get_all_blog_categories())


@blog_bp.route('/admin/edit/<int:post_id>', methods=['GET', 'POST'])
@blog_admin_required
def admin_edit(post_id):
    post = Post.query.get_or_404(post_id)
    if request.method == 'POST':
        return _save_post_form(post=post)
    return render_template('blog/admin_form.html', config=_get_config(), post=post, categories=get_all_blog_categories())


def _save_post_form(post=None):
    title = (request.form.get('title') or '').strip()
    if not title:
        flash('El título es obligatorio.', 'error')
        return render_template('blog/admin_form.html', config=_get_config(), post=post), 400

    raw_slug = (request.form.get('slug') or '').strip() or title
    slug = ensure_unique_slug(raw_slug, exclude_id=post.id if post else None)
    is_published = request.form.get('action') == 'publish' or request.form.get('is_published') == '1'
    is_featured = request.form.get('is_featured') == '1'

    img_url = save_blog_image(request.files.get('featured_image_file'), current_app.root_path)
    if not img_url:
        manual_url = (request.form.get('featured_image') or '').strip()
        img_url = manual_url if manual_url else (post.featured_image if post else '')

    if post is None:
        post = Post(
            title=title,
            slug=slug,
            excerpt=(request.form.get('excerpt') or '').strip(),
            content=request.form.get('content') or '',
            featured_image=img_url,
            category=(request.form.get('category') or 'Diseño Gráfico').strip(),
            tags=(request.form.get('tags') or '').strip(),
            meta_title=(request.form.get('meta_title') or '').strip(),
            meta_description=(request.form.get('meta_description') or '').strip(),
            meta_keywords=(request.form.get('meta_keywords') or '').strip(),
            is_published=is_published,
            is_featured=is_featured,
            published_at=_utcnow() if is_published else None,
        )
        db.session.add(post)
        flash('Artículo creado correctamente.', 'success')
    else:
        post.title = title
        post.slug = slug
        post.excerpt = (request.form.get('excerpt') or '').strip()
        post.content = request.form.get('content') or ''
        post.featured_image = img_url
        post.category = (request.form.get('category') or 'Diseño Gráfico').strip()
        post.tags = (request.form.get('tags') or '').strip()
        post.meta_title = (request.form.get('meta_title') or '').strip()
        post.meta_description = (request.form.get('meta_description') or '').strip()
        post.meta_keywords = (request.form.get('meta_keywords') or '').strip()
        post.is_featured = is_featured
        if is_published and not post.is_published and not post.published_at:
            post.published_at = _utcnow()
        post.is_published = is_published
        flash('Artículo actualizado correctamente.', 'success')

    db.session.commit()
    return redirect(url_for('blog.admin_dashboard'))


@blog_bp.route('/admin/delete/<int:post_id>', methods=['POST'])
@blog_admin_required
def admin_delete(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('Artículo eliminado.', 'success')
    return redirect(url_for('blog.admin_dashboard'))


@blog_bp.route('/admin/preview-markdown', methods=['POST'])
@blog_admin_required
def admin_preview_markdown():
    data = request.get_json(silent=True) or {}
    html = render_markdown_safe(data.get('content') or '')
    return jsonify({'html': html})
