"""Registry mapping a platform code to its verification client.

Keyed by the platform code stored on ``ChessAccount.platform`` (which mirrors
``games.models.Platform.values``). Kept as plain strings so this subpackage
stays Django-free; ``games.tests.test_platforms`` asserts the keys stay in sync
with the ``Platform`` enum. Register a new platform by adding one entry here.
"""
from __future__ import annotations

from games.services.platforms.base import ChessPlatformClient
from games.services.platforms.chesscom import ChessComClient
from games.services.platforms.lichess import LichessClient

_CLIENTS: dict[str, type[ChessPlatformClient]] = {
    "chess.com": ChessComClient,
    "lichess": LichessClient,
}


def get_platform_client(platform: str) -> ChessPlatformClient:
    """Return a verification client instance for the given platform code.

    Raises:
        ValueError: The platform code has no registered client.
    """
    try:
        client_class = _CLIENTS[platform]
    except KeyError as exc:
        raise ValueError(f"Unsupported chess platform: {platform!r}") from exc
    return client_class()
