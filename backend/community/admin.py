from django.contrib import admin

from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("room", "user", "text", "created_at")
    list_filter = ("room",)
    search_fields = ("text", "user__email", "user__full_name")
    list_select_related = ("user",)
    autocomplete_fields = ("user",)
