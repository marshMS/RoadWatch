from django import forms
from django.contrib import admin
from django.contrib.admin.forms import AdminAuthenticationForm
from django.urls import reverse

# The sidebar, grouped by the job at hand. Entries are models ("app.Model") or plain admin pages.
NAVIGATION = [
    ("Moderation", ["dashboard", "core.Incident", "moderation.AIAnalysis", "map"]),
    ("Follow-up", ["moderation.StatusHistory", "moderation.RepairRecord"]),
    ("People", ["users.User"]),
    ("Community", ["community.Message"]),
]
NAV_NAMES = {
    "moderation.AIAnalysis": "AI checks",
    "moderation.StatusHistory": "Status changes",
    "moderation.RepairRecord": "Repairs",
}
PAGES = {"dashboard": ("Dashboard", "admin:index"), "map": ("Live map", "moderation_map")}


class AdministratorLoginForm(AdminAuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            raise forms.ValidationError("Only administrators can sign in here.", code="invalid_login")


class RoadWatchAdminSite(admin.AdminSite):
    """The moderation site is for administrators only: one role, full access."""

    site_header = "RoadWatch Dhaka moderation"
    site_title = "RoadWatch Dhaka admin"
    index_title = "Moderation dashboard"
    login_form = AdministratorLoginForm

    def has_permission(self, request):
        return super().has_permission(request) and request.user.is_superuser

    def index(self, request, extra_context=None):
        from moderation.admin_views import dashboard_context  # needs the app registry ready

        return super().index(request, {**dashboard_context(), **(extra_context or {})})

    def get_app_list(self, request, app_label=None):
        apps = super().get_app_list(request, app_label)
        if app_label:
            return apps
        models = {entry["model"]._meta.label: entry for app in apps for entry in app["models"]}
        sections = [self._section(request, name, keys, models) for name, keys in NAVIGATION]
        # Anything registered later still shows up instead of silently disappearing
        leftovers = [self._model_item(request, label, entry) for label, entry in models.items()]
        if leftovers:
            sections.append({"name": "Other", "app_label": "other", "models": leftovers})
        return [section for section in sections if section["models"]]

    def _section(self, request, name, keys, models):
        items = []
        for key in keys:
            if key in PAGES:
                items.append(self._page_item(request, key))
            elif key in models:
                items.append(self._model_item(request, key, models.pop(key)))
        return {"name": name, "app_label": name.lower(), "models": items}

    @staticmethod
    def _page_item(request, key):
        name, url_name = PAGES[key]
        url = reverse(url_name)
        return {"name": name, "object_name": key, "admin_url": url, "add_url": None, "current": request.path == url}

    @staticmethod
    def _model_item(request, label, entry):
        url = entry["admin_url"]
        return {
            "name": NAV_NAMES.get(label, entry["name"]),
            "object_name": entry["object_name"],
            "admin_url": url,
            "add_url": entry["add_url"],
            "current": bool(url) and request.path.startswith(url),
        }
