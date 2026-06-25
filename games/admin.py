from django.contrib import admin

from games.models import ChessAccount


@admin.register(ChessAccount)
class ChessAccountAdmin(admin.ModelAdmin):
    """Admin for linked chess-platform accounts."""

    list_display = ("username", "platform", "user", "is_active", "last_synced_at")
    list_filter = ("platform", "is_active")
    search_fields = ("username", "user__email")
    autocomplete_fields = ("user",)
    readonly_fields = ("created_at", "updated_at")
