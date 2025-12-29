from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.authentication import JWTAuthentication

from core.models import Operation
from core.services.operationservice import OperationService
from core.permissions import IsPublicUser
from api.serializers import OperationCreateSerializer, OperationSerializer


class PublicTokenObtainPairView(TokenObtainPairView):
    """
    Custom token obtain view for public users
    Only allows public users to get tokens
    """

    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)

        # Add user type validation after successful authentication
        if response.status_code == 200:
            # Get user from token (we can validate user type here if needed)
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            user = serializer.user

            if hasattr(user, "user_type") and user.user_type != "public":
                return Response(
                    {"error": "Only public users can use this endpoint"},
                    status=status.HTTP_403_FORBIDDEN,
                )

        return response


@api_view(["POST"])
@permission_classes([IsPublicUser])
def create_public_operation(request):
    """
    Create a new operation for public users
    Sends email notification after creation
    """
    serializer = OperationCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    # Use OperationService to calculate carbon score
    operation_service = OperationService()
    operation_type = serializer.validated_data["type"]
    amount = serializer.validated_data["amount"]

    # Calculate carbon score using the service
    carbon_score = operation_service.calculate_carbon_score(operation_type, amount)

    # Create operation
    operation_representation = operation_service.create_operation(
        operation_type=operation_type,
        amount=amount,
        carbon_score=carbon_score,
        user_email=serializer.validated_data.get("user_email", request.user.email),
    )

    # TODO: Send email notification
    # EmailService.send_operation_confirmation(operation_representation)

    # Convert back to serializer format for response
    operation = Operation.objects.get(id=operation_representation.id)
    response_serializer = OperationSerializer(operation)

    return Response(response_serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([IsPublicUser])
def public_user_operations(request):
    """
    Get all operations for the current public user
    """
    user_email = request.user.email
    service = OperationService()
    operations_representations = service.get_operations_by_email(user_email)

    # Convert representations to model instances for serialization
    operation_ids = [op.id for op in operations_representations]
    operations = Operation.objects.filter(id__in=operation_ids)

    serializer = OperationSerializer(operations, many=True)
    return Response(serializer.data)
