from django.contrib import admin
from django.utils.html import format_html

from maps.models import Incident, ResolveAttempt


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "user", "latitude", "longitude")
    list_display_links = ("id", "title")
    list_filter = ("category",)
    search_fields = ("title", "description", "user__email", "user__full_name")
    # load each incident's user together with it, instead of one query per row
    list_select_related = ("user",)
    # search for the user instead of listing every account
    autocomplete_fields = ("user",)
    readonly_fields = ("photo_preview",)
    fields = ("title", "description", "category", "user", "photo", "photo_preview", "latitude", "longitude")

    @admin.display(description="Preview")
    def photo_preview(self, incident):
        if not incident.photo:
            return "No photo"
        return format_html('<img src="{}" alt="" style="max-width: 320px">', incident.photo.url)


@admin.register(ResolveAttempt)
class ResolveAttemptAdmin(admin.ModelAdmin):
    """Every photo sent to resolve an incident, and what the AI answered. Read only."""

    list_display = ("created_at", "incident", "user", "status")
    list_filter = ("status", "created_at")
    search_fields = ("incident__title", "user__email", "reason")
    list_select_related = ("incident", "user")
    fields = ("incident", "user", "status", "reason", "created_at", "photos")
    readonly_fields = fields

    @admin.display(description="Report photo / new photo")
    def photos(self, attempt):
        before = attempt.incident.photo.url if attempt.incident.photo else ""
        return format_html(
            '<img src="{}" alt="" style="max-width: 320px"> <img src="{}" alt="" style="max-width: 320px">',
            before, attempt.photo.url,
        )

    # Attempts are made by the app; here you can only look at them
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False