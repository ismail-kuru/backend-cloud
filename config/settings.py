"""Settings of the cloud backend.

The server only receives an image and answers. It keeps no data, so there is no database,
no user accounts, no sessions and no admin site.
"""

import os
from pathlib import Path

from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent
VERSION = (BASE_DIR / "VERSION").read_text().strip()

DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
# Nothing is signed with this key (no sessions or logins), so a new one per start is fine.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or get_random_secret_key()
# The names the server answers to, separated by commas. The CD workflow sets the VM's address.
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

INSTALLED_APPS = ["images"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

# The URLs have no slash at the end; do not redirect to one.
APPEND_SLASH = False
USE_TZ = True
TIME_ZONE = "Europe/Istanbul"

# The largest image file that is accepted.
MAX_IMAGE_BYTES = 10 * 1024 * 1024

# Print the logs to the console, so that "docker logs" shows them.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "line": {"format": "{asctime} {levelname} {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "line"},
    },
    "loggers": {
        "images": {"handlers": ["console"], "level": "INFO"},
        "django": {"handlers": ["console"], "level": "WARNING", "propagate": False},
    },
}
