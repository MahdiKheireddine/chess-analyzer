"""Root URLconf for version 1 of the Chess Analyzer API.

Mounted under ``/api/v1/`` (see ``config.urls``). Establishes the ``v1``
namespace; future apps plug their own routes in here via ``include()``.
"""
from django.urls import include, path

from common.api.views import HealthCheckView

app_name = "v1"

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health"),
    # User accounts: JWT auth (auth/token*) and profile (me/).
    path("", include("accounts.api.urls")),
    # Games domain: linked chess-platform accounts (accounts/).
    path("", include("games.api.urls")),
]
