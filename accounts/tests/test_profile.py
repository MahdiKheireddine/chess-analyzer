"""Tests for the /api/v1/me/ profile endpoint."""
import pytest
from allauth.account.models import EmailAddress
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests.factories import TEST_PASSWORD, UserFactory

pytestmark = pytest.mark.django_db


def _authenticate(api_client: APIClient, email: str) -> None:
    """Log in via the token endpoint and attach the access token."""
    access = api_client.post(
        reverse("v1:token-obtain-pair"),
        {"email": email, "password": TEST_PASSWORD},
        format="json",
    ).json()["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")


def test_me_requires_authentication(api_client: APIClient) -> None:
    response = api_client.get(reverse("v1:me"))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_me_returns_profile_payload(api_client: APIClient) -> None:
    user = UserFactory()
    _authenticate(api_client, user.email)

    response = api_client.get(reverse("v1:me"))

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == user.id
    assert data["email"] == user.email
    assert data["first_name"] == user.first_name
    assert data["last_name"] == user.last_name
    assert data["email_verified"] is False
    assert "date_joined" in data


def test_me_email_verified_reflects_allauth(api_client: APIClient) -> None:
    user = UserFactory()
    EmailAddress.objects.create(
        user=user, email=user.email, primary=True, verified=True
    )
    _authenticate(api_client, user.email)

    response = api_client.get(reverse("v1:me"))

    assert response.json()["email_verified"] is True


def test_me_patch_updates_names(api_client: APIClient) -> None:
    user = UserFactory()
    _authenticate(api_client, user.email)

    response = api_client.patch(
        reverse("v1:me"),
        {"first_name": "Magnus", "last_name": "Carlsen"},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    user.refresh_from_db()
    assert user.first_name == "Magnus"
    assert user.last_name == "Carlsen"


def test_me_patch_cannot_change_email(api_client: APIClient) -> None:
    user = UserFactory()
    original_email = user.email
    _authenticate(api_client, user.email)

    response = api_client.patch(
        reverse("v1:me"),
        {"email": "attacker@example.com", "first_name": "Bobby"},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    user.refresh_from_db()
    assert user.email == original_email  # email is read-only and ignored
    assert user.first_name == "Bobby"


def test_me_rejects_full_replacement_put(api_client: APIClient) -> None:
    user = UserFactory()
    _authenticate(api_client, user.email)

    response = api_client.put(
        reverse("v1:me"), {"first_name": "X", "last_name": "Y"}, format="json"
    )

    assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED
