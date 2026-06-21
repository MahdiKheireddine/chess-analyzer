from typing import Any

from django.conf import settings
from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from common.api.serializers import HealthCheckSerializer


class HealthCheckView(APIView):
    """Public liveness probe for the API stack.

    Used by load balancers, uptime monitors and smoke tests to confirm the
    service is up. Requires no authentication and never touches the database.
    """

    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="health_check",
        responses=HealthCheckSerializer,
        examples=[
            OpenApiExample(
                "Healthy",
                value={"status": "ok", "version": settings.API_VERSION},
                response_only=True,
            )
        ],
        description="Return the service status and current API version.",
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Return a static health payload describing the running service."""
        return Response({"status": "ok", "version": settings.API_VERSION})
