from django.apps import AppConfig


class GamesConfig(AppConfig):
    """Chess games domain: linked platform accounts, games and analysis."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "games"
