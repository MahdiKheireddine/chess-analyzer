"""Accounts API routes (JWT auth + profile), plugged into the v1 namespace.

These names live directly under the ``v1`` namespace established by
``common.api.urls`` (e.g. ``v1:token-obtain-pair``, ``v1:me``).
"""
from django.urls import path

from accounts.api.auth import (
    EmailTokenObtainPairView,
    TokenLogoutView,
    TokenRefreshView,
)
from accounts.api.views import UserProfileView

urlpatterns = [
    path("auth/token/", EmailTokenObtainPairView.as_view(), name="token-obtain-pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("auth/token/logout/", TokenLogoutView.as_view(), name="token-logout"),
    path("me/", UserProfileView.as_view(), name="me"),
]
