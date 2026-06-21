from .base import *
from config.env import env

# Print verification / password-reset emails to the console during dev.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# CORS: allow the Vite dev server (and anything overridden via env) to call
# the API during local development.
CORS_ALLOWED_ORIGINS = env.list(
    "CORS_ALLOWED_ORIGINS",
    default=["http://localhost:5173"],
)