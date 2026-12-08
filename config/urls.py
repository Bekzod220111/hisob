from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="finance:dashboard")),
    path("", include("apps.users.urls")),
    path("", include("apps.finance.urls")),
    path("api/", include("apps.finance.api_urls")),
    path("admin/", admin.site.urls),
]
