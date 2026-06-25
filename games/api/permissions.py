"""Object-level permissions for the games API."""
from __future__ import annotations

from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Allow access only to objects owned by the requesting user."""

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.user_id == request.user.id
