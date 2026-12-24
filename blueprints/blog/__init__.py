from flask import Blueprint

blog_bp = Blueprint('blog', __name__, url_prefix='/blog')

from . import models  # noqa: E402, F401
from . import routes  # noqa: E402, F401
