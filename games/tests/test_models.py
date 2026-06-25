"""Tests for ChessAccount model constraints and behaviour."""
import pytest
from django.db import IntegrityError, transaction

from accounts.tests.factories import UserFactory
from games.models import Platform
from games.tests.factories import ChessAccountFactory

pytestmark = pytest.mark.django_db


def test_str_uses_platform_label_and_username() -> None:
    account = ChessAccountFactory(platform=Platform.LICHESS, username="Magnus")

    assert str(account) == "Lichess: Magnus"


def test_a_user_cannot_link_two_accounts_on_one_platform() -> None:
    user = UserFactory()
    ChessAccountFactory(user=user, platform=Platform.CHESS_COM, username="first")

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            ChessAccountFactory(
                user=user, platform=Platform.CHESS_COM, username="second"
            )


def test_different_users_can_link_the_same_handle() -> None:
    ChessAccountFactory(platform=Platform.CHESS_COM, username="shared")

    # A different user (new SubFactory) linking the same handle is allowed.
    ChessAccountFactory(platform=Platform.CHESS_COM, username="shared")
