"""WSGI config for sewing_shop project."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "sewing_shop.settings")
application = get_wsgi_application()
