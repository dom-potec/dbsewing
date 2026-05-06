"""
Django settings for sewing_shop project.

Generated for the Sewing Shop Management System project.
Authors: Dominic Potec, Ali Al-Shaheeb, Ana Pintilie
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


# ----- Core security ---------------------------------------------------------
SECRET_KEY = os.getenv(
    "DJANGO_SECRET_KEY",
    "django-insecure-change-me-in-production-1234567890abcdefg",
)
DEBUG = os.getenv("DJANGO_DEBUG", "True").lower() == "true"
ALLOWED_HOSTS = [
    h.strip()
    for h in os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if h.strip()
]


# ----- Applications ----------------------------------------------------------
# IMPORTANT: django-unfold apps must be listed BEFORE django.contrib.admin
INSTALLED_APPS = [
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.inlines",
    "unfold.contrib.import_export",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Local apps
    "shop.apps.ShopConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "sewing_shop.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "sewing_shop.wsgi.application"


# ----- Database (MySQL) ------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.getenv("DB_NAME", "sewing_shop"),
        "USER": os.getenv("DB_USER", "sewing_user"),
        "PASSWORD": os.getenv("DB_PASSWORD", "sewing_password"),
        "HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "PORT": os.getenv("DB_PORT", "3306"),
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# Quick switch: uncomment the block below to run on SQLite without installing MySQL.
# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.sqlite3",
#         "NAME": BASE_DIR / "db.sqlite3",
#     }
# }


# ----- Password validation ---------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# ----- Internationalization --------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Europe/Bucharest"
USE_I18N = True
USE_TZ = True


# ----- Static / media --------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ----- Django Unfold theme configuration -------------------------------------
UNFOLD = {
    "SITE_TITLE": "Sewing Shop Admin",
    "SITE_HEADER": "Sewing Shop Management System",
    "SITE_SUBHEADER": "Custom tailoring · orders · production · delivery",
    "SITE_URL": "/",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "BORDER_RADIUS": "8px",
    "COLORS": {
        "primary": {
            "50":  "250 245 255",
            "100": "243 232 255",
            "200": "233 213 255",
            "300": "216 180 254",
            "400": "192 132 252",
            "500": "168 85 247",
            "600": "147 51 234",
            "700": "126 34 206",
            "800": "107 33 168",
            "900": "88 28 135",
            "950": "59 7 100",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Dashboard",
                "items": [
                    {
                        "title": "Overview",
                        "icon": "dashboard",
                        "link": "/admin/",
                    },
                    {
                        "title": "Operations report",
                        "icon": "analytics",
                        "link": "/dashboard/",
                    },
                ],
            },
            {
                "title": "Customers & orders",
                "items": [
                    {"title": "Customers", "icon": "people", "link": "/admin/shop/customer/"},
                    {"title": "Orders",    "icon": "receipt_long", "link": "/admin/shop/order/"},
                    {"title": "Garments",  "icon": "checkroom", "link": "/admin/shop/garment/"},
                ],
            },
            {
                "title": "Production",
                "items": [
                    {"title": "Work tickets", "icon": "engineering", "link": "/admin/shop/workticket/"},
                    {"title": "Stage history", "icon": "history", "link": "/admin/shop/stagehistory/"},
                    {"title": "Materials",      "icon": "inventory", "link": "/admin/shop/material/"},
                    {"title": "Service catalog","icon": "price_change","link": "/admin/shop/servicetype/"},
                    {"title": "Employees",      "icon": "badge", "link": "/admin/shop/employee/"},
                ],
            },
            {
                "title": "Delivery",
                "items": [
                    {"title": "Deliveries", "icon": "local_shipping", "link": "/admin/shop/delivery/"},
                ],
            },
        ],
    },
}
