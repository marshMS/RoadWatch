from django.contrib import admin
from places.models import Area

@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "is_active")
    list_filter = ("kind", "is_active")
    search_fields = ("name", "aliases")
    fields = ("name","aliases","kind","is_active",("min_lat", "max_lat"),("min_lng", "max_lng"))