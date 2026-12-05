from django.contrib import admin
from django.utils.html import format_html

from maps.models import Incident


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
