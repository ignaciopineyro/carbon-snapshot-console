from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OperationViewSet, operation_stats, operations_by_email

# Create a router for ViewSets
router = DefaultRouter()
router.register(r"operations", OperationViewSet, basename="operation")

urlpatterns = [
    # ViewSet URLs (handles CRUD automatically)
    path("", include(router.urls)),
    # Additional endpoints
    path("operations/stats/", operation_stats, name="operation-stats"),
    path(
        "operations/by-email/<str:user_email>/",
        operations_by_email,
        name="operations-by-email",
    ),
]
