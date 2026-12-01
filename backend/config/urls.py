"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

from moderation.admin_views import moderation_map

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='admin:index')),
    # Before admin.site.urls, which would read "map" as an app name
    path('admin/map/', admin.site.admin_view(moderation_map), name='moderation_map'),
    path('admin/', admin.site.urls),
    path('api/', include('maps.urls')), 
    path('api/', include('moderation.urls')),
    path('api/community/', include('community.urls')),
    # Sign-up, current user, password reset (djoser) and JWT create/refresh/verify
    path('api/auth/', include('djoser.urls')),
    path('api/auth/', include('djoser.urls.jwt')),
    path("api/", include("places.urls")),
]

# Show uploaded photos in development (does nothing when DEBUG is off)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
