from django.urls import path
from .views import (
    PublicTokenObtainPairView,
    create_public_operation,
    public_user_operations,
)

urlpatterns = [
    # Authentication for public users
    path(
        "auth/login/", PublicTokenObtainPairView.as_view(), name="public-token-obtain"
    ),
    # Operations endpoints for public users
    path("operations/", create_public_operation, name="public-create-operation"),
    path("my-operations/", public_user_operations, name="public-user-operations"),
]
