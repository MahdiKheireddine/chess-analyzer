from django.apps import AppConfig


class CommonConfig(AppConfig):
    """App config for cross-cutting API pieces shared across the project."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "common"
