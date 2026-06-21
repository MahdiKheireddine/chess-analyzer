"""Integration test bridging the allauth headless lifecycle and JWT issuance.

allauth.headless owns registration and email verification. This test drives a
real headless signup through the "app" client, asserts that a verification
email was queued (mandatory verification) and the address recorded as
unverified, then obtains a JWT pair for the newly registered account.

Driving the full email-link confirmation inside a unit test is brittle (it
depends on parsing a one-time key out of the rendered email), so the
verification *state* is asserted directly via allauth's ``EmailAddress`` model
and Django's locmem outbox instead.
"""
import pytest
from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.core import mail
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests.factories import TEST_PASSWORD

pytestmark = pytest.mark.django_db

# allauth headless "app" client signup endpoint (non-browser SPA flow).
HEADLESS_SIGNUP_URL = "/api/auth/app/v1/auth/signup"

User = get_user_model()


def test_headless_signup_sends_verification_then_issues_jwt(
    api_client: APIClient,
) -> None:
    email = "newplayer@example.com"

    signup = api_client.post(
        HEADLESS_SIGNUP_URL,
        {"email": email, "password": TEST_PASSWORD},
        format="json",
    )

    # With mandatory verification, headless reports the pending-verification
    # flow (HTTP 401) rather than a completed login; the user is created either
    # way.
    assert signup.status_code in (status.HTTP_200_OK, status.HTTP_401_UNAUTHORIZED)

    user = User.objects.get(email=email)

    # A verification email was queued and the address is recorded but unverified.
    assert len(mail.outbox) == 1
    assert email in mail.outbox[0].to
    address = EmailAddress.objects.get(user=user, email=email)
    assert address.verified is False

    # The SPA can still obtain a JWT pair for the registered account.
    token_response = api_client.post(
        reverse("v1:token-obtain-pair"),
        {"email": email, "password": TEST_PASSWORD},
        format="json",
    )
    assert token_response.status_code == status.HTTP_200_OK
    assert {"access", "refresh"} <= token_response.json().keys()
