"""Tests for the health-check endpoint."""
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


def test_health_check_returns_ok() -> None:
    """GET /api/v1/health/ is public and reports an OK status.

    The endpoint touches no database, so no ``django_db`` marker is needed.
    """
    client = APIClient()
    url = reverse("v1:health")

    response = client.get(url)

    assert url == "/api/v1/health/"
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok", "version": "0.1.0"}
