from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.authentication import JWTAuthentication

from core.models import Operation
from core.services.operationservice import OperationService
from core.permissions import IsInternalUser
from .serializers import OperationSerializer, OperationCreateSerializer


class OperationViewSet(ModelViewSet):
    """
    ViewSet for Operation CRUD operations
    Handles: GET, POST, PUT, PATCH, DELETE for operations
    """

    queryset = Operation.objects.all()
    serializer_class = OperationSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsInternalUser]  # Only internal users can access

    # TODO: Aplicar Rate Limiter
    def get_serializer_class(self):
        """Use different serializers for different actions"""
        if self.action == "create":
            return OperationCreateSerializer
        return OperationSerializer

    # TODO: Aplicar Rate Limiter
    def create(self, request, *args, **kwargs):
        """Create a new operation with automatic carbon_score calculation"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Calculate carbon score (simple formula for now)
        carbon_score = (
            serializer.validated_data["amount"] * 1.0
        )  # TODO: Use CarbonCalculationService

        # Create operation using the service
        operation_service = OperationService()
        operation_representation = operation_service.create_operation(
            operation_type=serializer.validated_data["type"],
            amount=serializer.validated_data["amount"],
            carbon_score=carbon_score,
            user_email=serializer.validated_data.get("user_email", ""),
        )

        # Convert back to serializer format for response
        operation = Operation.objects.get(id=operation_representation.id)
        response_serializer = OperationSerializer(operation)

        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([IsInternalUser])
def operation_stats(request):
    """
    Get operation statistics
    Returns total operations count and total carbon score
    """
    service = OperationService()

    stats = {
        "total_operations": service.get_total_operations_count(),
        "total_carbon_score": service.get_total_carbon_score(),
    }

    # If user_email is provided, filter stats by that email
    user_email = request.query_params.get("user_email")
    if user_email:
        stats.update(
            {
                "user_total_operations": len(
                    service.get_operations_by_email(user_email)
                ),
                "user_total_carbon_score": service.get_total_carbon_score(
                    user_email=user_email
                ),
            }
        )

    return Response(stats)


@api_view(["GET"])
@permission_classes([IsInternalUser])
def operations_by_email(request, user_email):
    """
    Get all operations for a specific user email
    """
    service = OperationService()
    operations_representations = service.get_operations_by_email(user_email)

    # Convert representations to model instances for serialization
    operation_ids = [op.id for op in operations_representations]
    operations = Operation.objects.filter(id__in=operation_ids)

    serializer = OperationSerializer(operations, many=True)
    return Response(serializer.data)
