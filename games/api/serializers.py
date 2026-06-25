"""Serializers for the chess-accounts API."""
from rest_framework import serializers

from games.models import ChessAccount


class ChessAccountSerializer(serializers.ModelSerializer):
    """Represent and validate a linked chess-platform account.

    ``platform`` is write-once: it is accepted on create but ignored on update
    (unlink and re-link to change platforms). Uniqueness and external-username
    verification are enforced by the service layer, not here — hence the model's
    auto-generated unique validators are disabled (``user`` isn't a serializer
    field, so they couldn't run anyway).
    """

    class Meta:
        model = ChessAccount
        fields = [
            "id",
            "platform",
            "username",
            "is_active",
            "last_synced_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "last_synced_at", "created_at", "updated_at"]
        validators = []
