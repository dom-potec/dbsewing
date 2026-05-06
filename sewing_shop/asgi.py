"""ASGI config for sewing_shop project."""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "sewing_shop.settings")
application = get_asgi_application()
