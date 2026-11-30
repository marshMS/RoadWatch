from django.contrib.admin.apps import AdminConfig


class RoadWatchAdminConfig(AdminConfig):
    default_site = "config.admin.RoadWatchAdminSite"
