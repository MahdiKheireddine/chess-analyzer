"""Read-side queries for chess accounts."""
from __future__ import annotations

from django.contrib.auth.models import AbstractBaseUser
from django.db.models import QuerySet

from games.models import ChessAccount


def chess_account_list(*, user: AbstractBaseUser) -> QuerySet[ChessAccount]:
    """Return the chess accounts owned by ``user``."""
    return ChessAccount.objects.filter(user=user)


def chess_account_exists(*, user: AbstractBaseUser, platform: str) -> bool:
    """Whether ``user`` already has an account linked on ``platform``."""
    return ChessAccount.objects.filter(user=user, platform=platform).exists()
