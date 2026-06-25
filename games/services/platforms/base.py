"""Abstract base and typed errors for chess-platform verification clients."""
from __future__ import annotations

import abc


class PlatformError(Exception):
    """Base class for all platform-verification errors."""


class UserNotFoundError(PlatformError):
    """The requested username does not exist on the platform."""


class PlatformUnavailableError(PlatformError):
    """The platform API could not be reached or returned an unexpected status."""


class ChessPlatformClient(abc.ABC):
    """Verifies that a username exists on an external chess platform.

    Concrete clients are stateless and dependency-light: implement
    :meth:`verify_user` for each platform. Adding a new platform is then a
    matter of writing one subclass and registering it (Open/Closed).
    """

    @abc.abstractmethod
    def verify_user(self, username: str) -> str:
        """Return the canonical username if it exists on the platform.

        Args:
            username: The username to look up (any casing / surrounding space).

        Returns:
            The platform's canonical username casing.

        Raises:
            UserNotFoundError: The username does not exist on the platform.
            PlatformUnavailableError: The platform API is unreachable or errored.
        """
        raise NotImplementedError
