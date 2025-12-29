from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    # Dashboard principal - redirige a operaciones
    path("", views.dashboard_home, name="dashboard-home"),
    # Lista de operaciones (backoffice principal)
    path("operations/", views.OperationListView.as_view(), name="operations-list"),
    # Detalle de una operación específica
    path(
        "operations/<int:pk>/",
        views.OperationDetailView.as_view(),
        name="operation-detail",
    ),
]
