"""Tests for the JWT auth endpoints (obtain / refresh / logout)."""
import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from accounts.tests.factories import TEST_PASSWORD, UserFactory

pytestmark = pytest.mark.django_db


def _obtain_tokens(api_client: APIClient, email: str) -> dict:
    """Obtain a token pair and assert the request succeeded."""
    response = api_client.post(
        reverse("v1:token-obtain-pair"),
        {"email": email, "password": TEST_PASSWORD},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    return response.json()


def test_obtain_token_pair_with_valid_credentials(api_client: APIClient) -> None:
    user = UserFactory()

    data = _obtain_tokens(api_client, user.email)

    assert "access" in data
    assert "refresh" in data


def test_obtain_token_with_invalid_credentials_returns_401(api_client: APIClient) -> None:
    user = UserFactory()

    response = api_client.post(
        reverse("v1:token-obtain-pair"),
        {"email": user.email, "password": "wrong-password"},
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_access_token_carries_email_claim(api_client: APIClient) -> None:
    user = UserFactory()

    access = _obtain_tokens(api_client, user.email)["access"]

    assert AccessToken(access)["email"] == user.email


def test_refresh_returns_new_access_token(api_client: APIClient) -> None:
    user = UserFactory()
    refresh = _obtain_tokens(api_client, user.email)["refresh"]

    response = api_client.post(
        reverse("v1:token-refresh"), {"refresh": refresh}, format="json"
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.json()


def test_logout_blacklists_refresh_token(api_client: APIClient) -> None:
    user = UserFactory()
    tokens = _obtain_tokens(api_client, user.email)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

    logout = api_client.post(
        reverse("v1:token-logout"), {"refresh": tokens["refresh"]}, format="json"
    )
    assert logout.status_code == status.HTTP_205_RESET_CONTENT

    # The blacklisted refresh token can no longer be exchanged.
    api_client.credentials()
    refreshed = api_client.post(
        reverse("v1:token-refresh"), {"refresh": tokens["refresh"]}, format="json"
    )
    assert refreshed.status_code == status.HTTP_401_UNAUTHORIZED


def test_logout_requires_authentication(api_client: APIClient) -> None:
    user = UserFactory()
    tokens = _obtain_tokens(api_client, user.email)

    # No Authorization header: blacklisting must not be available anonymously.
    response = api_client.post(
        reverse("v1:token-logout"), {"refresh": tokens["refresh"]}, format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_logout_rejects_invalid_refresh_token(api_client: APIClient) -> None:
    user = UserFactory()
    tokens = _obtain_tokens(api_client, user.email)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

    response = api_client.post(
        reverse("v1:token-logout"), {"refresh": "not-a-real-token"}, format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
