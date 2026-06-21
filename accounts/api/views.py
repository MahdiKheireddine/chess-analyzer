"""Profile endpoint for the authenticated user."""
from django.contrib.auth.models import AbstractBaseUser
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated

from accounts.api.serializers import UserProfileSerializer


@extend_schema_view(
    get=extend_schema(tags=["users"], summary="Retrieve the current user's profile"),
    patch=extend_schema(tags=["users"], summary="Update the current user's profile"),
)
class UserProfileView(RetrieveUpdateAPIView):
    """Retrieve or partially update the authenticated user's own profile.

    Full replacement (``PUT``) is intentionally disabled; only ``PATCH`` of the
    writable name fields is supported.
    """

    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self) -> AbstractBaseUser:
        """Return the user making the request."""
        return self.request.user
