"""JWT bearer-token endpoints consumed by the SPA: obtain, refresh, logout.

allauth.headless owns the account lifecycle (registration, email verification,
password reset). These endpoints only mint and revoke the JWTs that authorize
calls to the rest of the API.
"""
from typing import Any

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractBaseUser
from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken, Token
from rest_framework_simplejwt.views import (
    TokenObtainPairView as BaseTokenObtainPairView,
)
from rest_framework_simplejwt.views import TokenRefreshView as BaseTokenRefreshView

User = get_user_model()


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Obtain an access/refresh pair using ``email`` + ``password``.

    The project's user model is email-based, so the credential field is the
    email address (authenticated through allauth's backend). An ``email`` claim
    is embedded in the access token for client convenience; it must never be
    trusted for authorization decisions on the server.
    """

    username_field = User.EMAIL_FIELD

    @classmethod
    def get_token(cls, user: AbstractBaseUser) -> Token:
        """Build the refresh token and embed a non-authoritative email claim."""
        token = super().get_token(user)
        token["email"] = user.email
        return token


class TokenPairResponseSerializer(serializers.Serializer):
    """Response body for a successful token-obtain request."""

    access = serializers.CharField()
    refresh = serializers.CharField()


class TokenRefreshResponseSerializer(serializers.Serializer):
    """Response body for a successful token refresh."""

    access = serializers.CharField()
    refresh = serializers.CharField(
        help_text="A fresh refresh token (refresh-token rotation is enabled)."
    )


class LogoutSerializer(serializers.Serializer):
    """Validate a refresh token and blacklist it."""

    refresh = serializers.CharField(
        write_only=True, help_text="The refresh token to blacklist."
    )
    default_error_messages = {"invalid": "Invalid or expired refresh token."}

    def validate_refresh(self, value: str) -> str:
        try:
            self._token = RefreshToken(value)
        except TokenError:
            self.fail("invalid")
        return value

    def save(self, **kwargs: Any) -> None:
        """Blacklist the validated refresh token (idempotent)."""
        self._token.blacklist()


@extend_schema_view(
    post=extend_schema(
        tags=["auth"],
        summary="Obtain a JWT access/refresh pair",
        request=EmailTokenObtainPairSerializer,
        responses={200: TokenPairResponseSerializer},
    )
)
class EmailTokenObtainPairView(BaseTokenObtainPairView):
    """Issue an access/refresh pair from email + password credentials."""

    serializer_class = EmailTokenObtainPairSerializer


@extend_schema_view(
    post=extend_schema(
        tags=["auth"],
        summary="Refresh an access token",
        responses={200: TokenRefreshResponseSerializer},
    )
)
class TokenRefreshView(BaseTokenRefreshView):
    """Exchange a valid refresh token for a new access (and refresh) token."""


class TokenLogoutView(APIView):
    """Blacklist a refresh token, revoking the caller's session.

    Authentication is required: only the authenticated owner may revoke a
    token, and the refresh token to revoke must be supplied — and valid — in
    the request body.
    """

    permission_classes = [IsAuthenticated]
    serializer_class = LogoutSerializer

    @extend_schema(
        tags=["auth"],
        summary="Log out (blacklist a refresh token)",
        request=LogoutSerializer,
        responses={205: OpenApiResponse(description="Refresh token blacklisted.")},
    )
    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Validate and blacklist the supplied refresh token."""
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=status.HTTP_205_RESET_CONTENT)
