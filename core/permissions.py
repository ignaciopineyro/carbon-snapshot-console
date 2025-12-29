from rest_framework.permissions import BasePermission


class IsInternalUser(BasePermission):
    """
    Custom permission to only allow internal users to access the view.
    """

    def has_permission(self, request, view):
        # Check if user is authenticated and is an internal user
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "user_type")
            and request.user.user_type == "internal"
        )


class IsPublicUser(BasePermission):
    """
    Custom permission to only allow public users to access the view.
    """

    def has_permission(self, request, view):
        # Check if user is authenticated and is a public user
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "user_type")
            and request.user.user_type == "public"
        )


class IsInternalOrPublicUser(BasePermission):
    """
    Custom permission to allow both internal and public users.
    """

    def has_permission(self, request, view):
        # Check if user is authenticated and has a user_type
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "user_type")
            and request.user.user_type in ["internal", "public"]
        )
