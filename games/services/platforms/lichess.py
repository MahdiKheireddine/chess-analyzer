"""Lichess username verification via the public user API."""
from __future__ import annotations

import httpx

from games.services.platforms.base import (
    ChessPlatformClient,
    PlatformUnavailableError,
    UserNotFoundError,
)
from games.services.platforms.chesscom import TIMEOUT, USER_AGENT


class LichessClient(ChessPlatformClient):
    """Verify usernames against the Lichess public user API."""

    BASE_URL = "https://lichess.org/api/user"

    def verify_user(self, username: str) -> str:
        """Return the canonical Lichess username, or raise if it doesn't exist."""
        handle = username.strip()
        url = f"{self.BASE_URL}/{handle}"
        try:
            response = httpx.get(
                url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT
            )
        except httpx.HTTPError as exc:
            raise PlatformUnavailableError("Lichess API is unreachable.") from exc

        if response.status_code == httpx.codes.NOT_FOUND:
            raise UserNotFoundError(f"No Lichess user named '{username}'.")
        if response.status_code != httpx.codes.OK:
            raise PlatformUnavailableError(
                f"Lichess API returned status {response.status_code}."
            )

        data = response.json()
        # Closed / disabled accounts still return 200; treat them as non-existent.
        if data.get("closed") or data.get("disabled"):
            raise UserNotFoundError(f"The Lichess account '{username}' is closed.")

        # Lichess preserves the display casing in `username` (`id` is lowercased).
        return data.get("username") or handle
