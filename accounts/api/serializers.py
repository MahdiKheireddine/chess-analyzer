"""Serializers for the authenticated user's own profile."""
from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractBaseUser
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    """Read/update the current user's profile.

    Only ``first_name`` and ``last_name`` are writable. Email changes and email
    verification are owned by allauth, so ``email`` and ``email_verified`` are
    read-only here.
    """

    email_verified = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "date_joined",
            "email_verified",
        ]
        read_only_fields = ["id", "email", "date_joined", "email_verified"]

    @extend_schema_field(OpenApiTypes.BOOL)
    def get_email_verified(self, obj: AbstractBaseUser) -> bool:
        """Whether the user has a verified email address, per allauth."""
        return EmailAddress.objects.filter(user=obj, verified=True).exists()
