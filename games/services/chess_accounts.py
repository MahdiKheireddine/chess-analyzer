"""Write-side operations for chess accounts.

These services own all linking rules: external-username verification and
uniqueness. Views stay thin by delegating here. Verification failures are
translated to API semantics — a bad username is a 400 (client error), while an
upstream outage is a 503 (not the client's fault).
"""
from __future__ import annotations

from django.contrib.auth.models import AbstractBaseUser
from django.db import IntegrityError
from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError

from games.models import ChessAccount
from games.selectors.chess_accounts import chess_account_exists
from games.services.platforms.base import (
    PlatformUnavailableError,
    UserNotFoundError,
)
from games.services.platforms.registry import get_platform_client


class PlatformUnavailable(APIException):
    """Raised when an upstream chess platform is unreachable (HTTP 503)."""

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "The chess platform is currently unavailable. Please try again later."
    default_code = "platform_unavailable"


def _verify_username(*, platform: str, username: str) -> str:
    """Verify the username on the platform and return its canonical casing.

    Raises:
        ValidationError: The username does not exist on the platform (400).
        PlatformUnavailable: The platform API is unreachable (503).
    """
    client = get_platform_client(platform)
    try:
        return client.verify_user(username)
    except UserNotFoundError as exc:
        raise ValidationError({"username": str(exc)}) from exc
    except PlatformUnavailableError as exc:
        raise PlatformUnavailable(str(exc)) from exc


def create_chess_account(
    *,
    user: AbstractBaseUser,
    platform: str,
    username: str,
    is_active: bool = True,
) -> ChessAccount:
    """Link a verified chess-platform account to ``user``.

    Rejects a duplicate platform link before any network call, verifies the
    username upstream, then persists the canonical username.
    """
    if chess_account_exists(user=user, platform=platform):
        raise ValidationError(
            {"platform": "You already linked an account on this platform."}
        )

    canonical_username = _verify_username(platform=platform, username=username)

    try:
        return ChessAccount.objects.create(
            user=user,
            platform=platform,
            username=canonical_username,
            is_active=is_active,
        )
    except IntegrityError as exc:  # pragma: no cover - guards a race condition
        raise ValidationError("This chess account is already linked.") from exc


def update_chess_account(
    *,
    account: ChessAccount,
    username: str | None = None,
    is_active: bool | None = None,
) -> ChessAccount:
    """Update a linked account's username (re-verified) and/or active flag.

    The platform is immutable once linked; unlink and re-link to change it.
    """
    if username is not None and username != account.username:
        account.username = _verify_username(
            platform=account.platform, username=username
        )
    if is_active is not None:
        account.is_active = is_active

    account.save()
    return account
