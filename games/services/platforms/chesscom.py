"""Chess.com username verification via the public player API."""
from __future__ import annotations

import httpx

from games.services.platforms.base import (
    ChessPlatformClient,
    PlatformUnavailableError,
    UserNotFoundError,
)

# Chess.com rejects requests without a descriptive User-Agent.
USER_AGENT = "ChessAnalyzer/0.1.0 (+https://github.com/MahdiKheireddine/chess-analyzer)"
TIMEOUT = httpx.Timeout(10.0, connect=5.0)


class ChessComClient(ChessPlatformClient):
    """Verify usernames against the Chess.com public data API."""

    BASE_URL = "https://api.chess.com/pub/player"

    def verify_user(self, username: str) -> str:
        """Return the canonical Chess.com handle, or raise if it doesn't exist."""
        handle = username.strip().lower()
        url = f"{self.BASE_URL}/{handle}"
        try:
            response = httpx.get(
                url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT
            )
        except httpx.HTTPError as exc:
            raise PlatformUnavailableError("Chess.com API is unreachable.") from exc

        if response.status_code == httpx.codes.NOT_FOUND:
            raise UserNotFoundError(f"No Chess.com user named '{username}'.")
        if response.status_code != httpx.codes.OK:
            raise PlatformUnavailableError(
                f"Chess.com API returned status {response.status_code}."
            )

        # Chess.com returns the canonical (lowercased) handle in `username`.
        return response.json().get("username") or handle
