"""API views for linking and managing chess-platform accounts."""
from __future__ import annotations

from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from games.api.permissions import IsOwner
from games.api.serializers import ChessAccountSerializer
from games.models import ChessAccount
from games.selectors.chess_accounts import chess_account_list
from games.services.chess_accounts import (
    create_chess_account,
    update_chess_account,
)


@extend_schema_view(
    list=extend_schema(tags=["accounts"], summary="List the current user's linked accounts"),
    create=extend_schema(tags=["accounts"], summary="Link a chess-platform account"),
    retrieve=extend_schema(tags=["accounts"], summary="Retrieve a linked account"),
    partial_update=extend_schema(tags=["accounts"], summary="Update a linked account"),
    destroy=extend_schema(tags=["accounts"], summary="Unlink an account"),
)
class ChessAccountViewSet(viewsets.ModelViewSet):
    """CRUD for the requesting user's linked chess-platform accounts.

    Thin by design: linking rules (verification, uniqueness) live in the
    service layer. The queryset is always scoped to the requesting user, and
    ``IsOwner`` adds object-level defence in depth. ``PUT`` is disabled — only
    ``PATCH`` of the writable fields is supported.
    """

    serializer_class = ChessAccountSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]
    # Declared for routing/schema introspection only; every request is scoped
    # to the owner by get_queryset().
    queryset = ChessAccount.objects.all()

    def get_queryset(self) -> QuerySet[ChessAccount]:
        return chess_account_list(user=self.request.user)

    def perform_create(self, serializer: ChessAccountSerializer) -> None:
        data = serializer.validated_data
        serializer.instance = create_chess_account(
            user=self.request.user,
            platform=data["platform"],
            username=data["username"],
            is_active=data.get("is_active", True),
        )

    def perform_update(self, serializer: ChessAccountSerializer) -> None:
        data = serializer.validated_data
        serializer.instance = update_chess_account(
            account=serializer.instance,
            username=data.get("username"),
            is_active=data.get("is_active"),
        )
