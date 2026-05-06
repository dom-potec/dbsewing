from django.apps import AppConfig


class ShopConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "shop"
    verbose_name = "Sewing shop"

    def ready(self):
        # Connect signals (e.g. log stage transitions)
        from . import signals  # noqa: F401
