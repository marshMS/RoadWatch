from django.contrib import admin
from django.db.models import Count

from core.models import Category

admin.site.site_header = "RoadWatch Dhaka moderation"
admin.site.site_title = "RoadWatch Dhaka admin"
admin.site.index_title = "Moderation dashboard"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "incident_count"]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ["name"]}
    ordering = ["name"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(incident_count=Count("incidents"))

    @admin.display(description="Incidents", ordering="incident_count")
    def incident_count(self, category):
        return category.incident_count
