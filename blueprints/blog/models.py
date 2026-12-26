import math
import re
from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class BlogCategory(db.Model):
    __tablename__ = 'blog_categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(120), unique=True, index=True, nullable=False)
    created_at = db.Column(db.DateTime, default=_utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
        }


class Post(db.Model):
    __tablename__ = 'blog_posts'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(220), unique=True, index=True, nullable=False)
    excerpt = db.Column(db.Text, default='')
    content = db.Column(db.Text, nullable=False, default='')
    featured_image = db.Column(db.String(300), default='')
    category = db.Column(db.String(100), index=True, default='Diseño & Estrategia')
    tags = db.Column(db.String(255), default='')

    # SEO Técnico
    meta_title = db.Column(db.String(200), default='')
    meta_description = db.Column(db.String(320), default='')
    meta_keywords = db.Column(db.String(320), default='')

    # Estado editorial
    is_published = db.Column(db.Boolean, default=False, index=True)
    is_featured = db.Column(db.Boolean, default=False, index=True)

    created_at = db.Column(db.DateTime, default=_utcnow)
    updated_at = db.Column(db.DateTime, default=_utcnow, onupdate=_utcnow)
    published_at = db.Column(db.DateTime, nullable=True, index=True)

    @property
    def reading_time(self):
        """Calcula tiempo estimado de lectura en minutos (200 palabras/min)."""
        plain = re.sub(r'[#*`>\-\[\]()!_]', ' ', self.content or '')
        words = len(plain.split())
        return max(1, math.ceil(words / 200))

    @property
    def tag_list(self):
        return [t.strip() for t in (self.tags or '').split(',') if t.strip()]

    @property
    def display_date(self):
        dt = self.published_at or self.created_at
        return dt.strftime('%d/%m/%Y') if dt else ''

    @property
    def iso_date(self):
        dt = self.published_at or self.created_at
        return dt.strftime('%Y-%m-%dT%H:%M:%SZ') if dt else ''

    @property
    def iso_updated(self):
        dt = self.updated_at or self.published_at or self.created_at
        return dt.strftime('%Y-%m-%dT%H:%M:%SZ') if dt else ''

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'excerpt': self.excerpt or '',
            'content': self.content or '',
            'featured_image': self.featured_image or '',
            'category': self.category or 'General',
            'tags': self.tag_list,
            'meta_title': self.meta_title or '',
            'meta_description': self.meta_description or '',
            'meta_keywords': self.meta_keywords or '',
            'is_published': bool(self.is_published),
            'is_featured': bool(self.is_featured),
            'reading_time': self.reading_time,
            'display_date': self.display_date,
        }
