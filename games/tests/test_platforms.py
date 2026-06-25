"""Tests for the platform-verification clients and registry (no real network)."""
import httpx
import pytest
import respx

from games.models import Platform
from games.services.platforms.base import (
    PlatformUnavailableError,
    UserNotFoundError,
)
from games.services.platforms.chesscom import ChessComClient
from games.services.platforms.lichess import LichessClient
from games.services.platforms.registry import get_platform_client


@respx.mock
def test_chesscom_returns_canonical_username() -> None:
    respx.get("https://api.chess.com/pub/player/hikaru").mock(
        return_value=httpx.Response(200, json={"username": "hikaru"})
    )

    assert ChessComClient().verify_user("Hikaru") == "hikaru"


@respx.mock
def test_chesscom_raises_not_found_on_404() -> None:
    respx.get("https://api.chess.com/pub/player/ghost").mock(
        return_value=httpx.Response(404)
    )

    with pytest.raises(UserNotFoundError):
        ChessComClient().verify_user("ghost")


@respx.mock
def test_chesscom_raises_unavailable_on_server_error() -> None:
    respx.get("https://api.chess.com/pub/player/hikaru").mock(
        return_value=httpx.Response(500)
    )

    with pytest.raises(PlatformUnavailableError):
        ChessComClient().verify_user("hikaru")


@respx.mock
def test_chesscom_raises_unavailable_on_network_error() -> None:
    respx.get("https://api.chess.com/pub/player/hikaru").mock(
        side_effect=httpx.ConnectError("connection refused")
    )

    with pytest.raises(PlatformUnavailableError):
        ChessComClient().verify_user("hikaru")


@respx.mock
def test_lichess_returns_canonical_username_casing() -> None:
    respx.get("https://lichess.org/api/user/drnykterstein").mock(
        return_value=httpx.Response(
            200, json={"id": "drnykterstein", "username": "DrNykterstein"}
        )
    )

    assert LichessClient().verify_user("drnykterstein") == "DrNykterstein"


@respx.mock
def test_lichess_raises_not_found_on_404() -> None:
    respx.get("https://lichess.org/api/user/ghost").mock(
        return_value=httpx.Response(404)
    )

    with pytest.raises(UserNotFoundError):
        LichessClient().verify_user("ghost")


@respx.mock
def test_lichess_treats_closed_account_as_not_found() -> None:
    respx.get("https://lichess.org/api/user/closedguy").mock(
        return_value=httpx.Response(
            200, json={"id": "closedguy", "username": "ClosedGuy", "closed": True}
        )
    )

    with pytest.raises(UserNotFoundError):
        LichessClient().verify_user("closedguy")


def test_registry_returns_a_client_for_each_platform() -> None:
    assert isinstance(get_platform_client("chess.com"), ChessComClient)
    assert isinstance(get_platform_client("lichess"), LichessClient)


def test_registry_rejects_unknown_platform() -> None:
    with pytest.raises(ValueError):
        get_platform_client("myspace-chess")


def test_registry_covers_every_platform_choice() -> None:
    # Guards against adding a Platform without registering a client.
    for value in Platform.values:
        assert get_platform_client(value) is not None
