from django.urls import path
from rest_framework.routers import DefaultRouter

from . import api

router = DefaultRouter()
router.register("transactions", api.TransactionViewSet, basename="transaction")

urlpatterns = [
    path("summary/", api.SummaryView.as_view(), name="summary"),
    *router.urls,
]
