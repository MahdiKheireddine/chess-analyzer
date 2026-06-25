"""Tests for the chess-accounts CRUD API (platform HTTP mocked via respx)."""
import httpx
import pytest
import respx
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests.factories import UserFactory
from games.models import ChessAccount, Platform
from games.tests.factories import ChessAccountFactory

pytestmark = pytest.mark.django_db


def _list_url() -> str:
    return reverse("v1:chess-account-list")


def _detail_url(pk: int) -> str:
    return reverse("v1:chess-account-detail", args=[pk])


def _client_for(user) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=user)
    return client


def _mock_chesscom(handle: str, **response_kwargs) -> None:
    respx.get(f"https://api.chess.com/pub/player/{handle}").mock(**response_kwargs)


def test_list_requires_authentication() -> None:
    response = APIClient().get(_list_url())

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@respx.mock
def test_link_valid_chesscom_account_stores_canonical_username() -> None:
    _mock_chesscom("hikaru", return_value=httpx.Response(200, json={"username": "hikaru"}))
    user = UserFactory()

    response = _client_for(user).post(
        _list_url(), {"platform": "chess.com", "username": "Hikaru"}, format="json"
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["username"] == "hikaru"  # canonical casing, not input
    account = ChessAccount.objects.get(user=user)
    assert account.platform == Platform.CHESS_COM
    assert account.username == "hikaru"


@respx.mock
def test_link_nonexistent_username_returns_400() -> None:
    _mock_chesscom("ghost", return_value=httpx.Response(404))
    user = UserFactory()

    response = _client_for(user).post(
        _list_url(), {"platform": "chess.com", "username": "ghost"}, format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "username" in response.json()
    assert ChessAccount.objects.count() == 0


@respx.mock
def test_platform_outage_returns_503_not_400() -> None:
    _mock_chesscom("hikaru", side_effect=httpx.ConnectError("upstream down"))
    user = UserFactory()

    response = _client_for(user).post(
        _list_url(), {"platform": "chess.com", "username": "hikaru"}, format="json"
    )

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert ChessAccount.objects.count() == 0


@respx.mock
def test_duplicate_platform_link_is_rejected() -> None:
    _mock_chesscom("hikaru", return_value=httpx.Response(200, json={"username": "hikaru"}))
    user = UserFactory()
    client = _client_for(user)

    first = client.post(
        _list_url(), {"platform": "chess.com", "username": "hikaru"}, format="json"
    )
    assert first.status_code == status.HTTP_201_CREATED

    # Second link on the same platform is rejected before any network call.
    second = client.post(
        _list_url(), {"platform": "chess.com", "username": "MagnusCarlsen"}, format="json"
    )
    assert second.status_code == status.HTTP_400_BAD_REQUEST
    assert "platform" in second.json()
    assert ChessAccount.objects.filter(user=user).count() == 1


def test_list_returns_only_the_requesting_users_accounts() -> None:
    owner = UserFactory()
    other = UserFactory()
    ChessAccountFactory(user=owner, platform=Platform.CHESS_COM)
    ChessAccountFactory(user=owner, platform=Platform.LICHESS)
    ChessAccountFactory(user=other, platform=Platform.CHESS_COM)

    response = _client_for(owner).get(_list_url())

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 2


def test_user_cannot_access_or_modify_another_users_account() -> None:
    owner = UserFactory()
    other = UserFactory()
    account = ChessAccountFactory(user=owner, platform=Platform.CHESS_COM)
    client = _client_for(other)

    assert client.get(_detail_url(account.pk)).status_code == status.HTTP_404_NOT_FOUND
    assert (
        client.patch(_detail_url(account.pk), {"is_active": False}, format="json").status_code
        == status.HTTP_404_NOT_FOUND
    )
    assert client.delete(_detail_url(account.pk)).status_code == status.HTTP_404_NOT_FOUND
    assert ChessAccount.objects.filter(pk=account.pk).exists()


@respx.mock
def test_update_revalidates_new_username() -> None:
    _mock_chesscom("newname", return_value=httpx.Response(200, json={"username": "newname"}))
    owner = UserFactory()
    account = ChessAccountFactory(
        user=owner, platform=Platform.CHESS_COM, username="oldname"
    )

    response = _client_for(owner).patch(
        _detail_url(account.pk), {"username": "NewName"}, format="json"
    )

    assert response.status_code == status.HTTP_200_OK
    account.refresh_from_db()
    assert account.username == "newname"


@respx.mock
def test_update_with_invalid_new_username_returns_400() -> None:
    _mock_chesscom("ghost", return_value=httpx.Response(404))
    owner = UserFactory()
    account = ChessAccountFactory(
        user=owner, platform=Platform.CHESS_COM, username="oldname"
    )

    response = _client_for(owner).patch(
        _detail_url(account.pk), {"username": "ghost"}, format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    account.refresh_from_db()
    assert account.username == "oldname"


@respx.mock
def test_toggling_is_active_does_not_hit_the_platform() -> None:
    # No routes are mocked: any outbound HTTP call would raise, proving the
    # is_active-only update performs no verification.
    owner = UserFactory()
    account = ChessAccountFactory(user=owner, username="stable", is_active=True)

    response = _client_for(owner).patch(
        _detail_url(account.pk), {"is_active": False}, format="json"
    )

    assert response.status_code == status.HTTP_200_OK
    account.refresh_from_db()
    assert account.is_active is False


def test_delete_unlinks_account() -> None:
    owner = UserFactory()
    account = ChessAccountFactory(user=owner)

    response = _client_for(owner).delete(_detail_url(account.pk))

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not ChessAccount.objects.filter(pk=account.pk).exists()
