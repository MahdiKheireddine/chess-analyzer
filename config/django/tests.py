from .base import *

# A dedicated, sufficiently long signing key keeps JWT tests independent of the
# developer's .env secret and satisfies HS256's recommended minimum key length.
SECRET_KEY = "test-secret-key-not-for-production-use-0123456789abcdef"

# Tests must be hermetic: never depend on a developer's local PostgreSQL
# instance or a real email backend. Override the environment-driven settings
# from base.py with fast, in-memory equivalents.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# Speed up the (few) tests that create users.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# Avoid the hashed-manifest static storage during tests so views/templates
# don't require a prior `collectstatic` run.
STORAGES = {
    **STORAGES,
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}
