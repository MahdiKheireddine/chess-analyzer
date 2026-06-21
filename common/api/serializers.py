from rest_framework import serializers


class HealthCheckSerializer(serializers.Serializer):
    """Schema for the health-check response payload."""

    status = serializers.CharField(help_text="Service status indicator.")
    version = serializers.CharField(help_text="Current API version.")
