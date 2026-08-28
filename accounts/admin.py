from django.contrib import admin
from .models import Track


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "genre",
        "bpm",
        "key",
        "published",
        "created_at",
    )

    list_filter = (
        "published",
        "genre",
    )

    search_fields = (
        "title",
        "genre",
        "key",
    )