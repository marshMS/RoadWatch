from django import forms
from django.contrib import admin
from django.contrib.admin.forms import AdminAuthenticationForm


class AdministratorLoginForm(AdminAuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            raise forms.ValidationError("Only administrators can sign in here.", code="invalid_login")


class RoadWatchAdminSite(admin.AdminSite):
    """The moderation site is for administrators only: one role, full access."""

    login_form = AdministratorLoginForm

    def has_permission(self, request):
        return super().has_permission(request) and request.user.is_superuser
