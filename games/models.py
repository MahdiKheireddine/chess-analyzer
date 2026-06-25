"""Domain models for the games app.

Currently holds linked external chess-platform accounts; games and analysis
models will live here in later steps.
"""
from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class Platform(models.TextChoices):
    """Supported external chess platforms.

    The stored ``value`` (e.g. ``"chess.com"``) is also the key used by the
    platform-verification registry, so the two must stay in sync.
    """

    CHESS_COM = "chess.com", "Chess.com"
    LICHESS = "lichess", "Lichess"


class ChessAccount(TimeStampedModel):
    """An external chess-platform account linked to a Chess Analyzer user.

    Two uniqueness rules are enforced:

    * ``unique_user_platform_username`` — the same account can't be linked twice.
    * ``unique_user_platform`` — a user may currently link at most **one**
      account per platform. To allow multiple accounts per platform later, drop
      this constraint; the per-username constraint can remain to keep the exact
      same handle from being linked twice. No other code assumes one-per-platform
      (look-ups filter on ``user`` and ``platform`` but never ``.get()`` a unique
      row by that pair), so relaxing it is a migration-only change.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="chess_accounts",
        on_delete=models.CASCADE,
    )
    platform = models.CharField(max_length=20, choices=Platform.choices)
    username = models.CharField(
        max_length=150,
        help_text="The platform's canonical/normalized username casing.",
    )
    is_active = models.BooleanField(default=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["platform", "username"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "platform", "username"],
                name="unique_user_platform_username",
            ),
            models.UniqueConstraint(
                fields=["user", "platform"],
                name="unique_user_platform",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.get_platform_display()}: {self.username}"
