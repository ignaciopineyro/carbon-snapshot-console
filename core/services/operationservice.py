from core.models import Operation
from core.representations.operations import OperationRepresentation
from typing import Optional, List
from django.core.exceptions import ObjectDoesNotExist
from django.db import models


class OperationService:
    def __init__(self):
        self.operation_manager = Operation.objects

    def create_operation(
        self,
        operation_type: str,
        amount: float,
        carbon_score: float,
        user_email: str = None,
    ) -> OperationRepresentation:
        """Create a new operation"""
        operation = self.operation_manager.create(
            type=operation_type,
            amount=amount,
            carbon_score=carbon_score,
            user_email=user_email,
        )
        return OperationRepresentation.from_model(operation)

    def get_operation(self, operation_id: int) -> Optional[OperationRepresentation]:
        """Get a single operation by ID"""
        try:
            operation = self.operation_manager.get(id=operation_id)
            return OperationRepresentation.from_model(operation)
        except ObjectDoesNotExist:
            return None

    def get_operations(
        self,
        user_email: Optional[str] = None,
        operation_type: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[OperationRepresentation]:
        """Get multiple operations with optional filters"""
        queryset = self.operation_manager.all()

        if user_email:
            queryset = queryset.filter(user_email=user_email)

        if operation_type:
            queryset = queryset.filter(type=operation_type)

        if limit:
            queryset = queryset[:limit]

        return [OperationRepresentation.from_model(op) for op in queryset]

    def update_operation(
        self,
        operation_id: int,
        operation_type: Optional[str] = None,
        amount: Optional[float] = None,
        carbon_score: Optional[float] = None,
        user_email: Optional[str] = None,
    ) -> Optional[OperationRepresentation]:
        """Update an existing operation"""
        try:
            operation = self.operation_manager.get(id=operation_id)

            if operation_type is not None:
                operation.type = operation_type
            if amount is not None:
                operation.amount = amount
            if carbon_score is not None:
                operation.carbon_score = carbon_score
            if user_email is not None:
                operation.user_email = user_email

            operation.save()
            return OperationRepresentation.from_model(operation)
        except ObjectDoesNotExist:
            return None

    def delete_operation(self, operation_id: int) -> bool:
        """Delete an operation by ID"""
        try:
            operation = self.operation_manager.get(id=operation_id)
            operation.delete()
            return True
        except ObjectDoesNotExist:
            return False

    def get_operations_by_email(self, user_email: str) -> List[OperationRepresentation]:
        """Get all operations for a specific user email"""
        operations = self.operation_manager.filter(user_email=user_email)
        return [OperationRepresentation.from_model(op) for op in operations]

    def get_total_operations_count(self) -> int:
        """Get total count of operations"""
        return self.operation_manager.count()

    def get_total_carbon_score(self, user_email: Optional[str] = None) -> float:
        """Get total carbon score, optionally filtered by user email"""
        queryset = self.operation_manager.all()

        if user_email:
            queryset = queryset.filter(user_email=user_email)

        total = queryset.aggregate(total_score=models.Sum("carbon_score"))[
            "total_score"
        ]

        return total or 0.0

    def calculate_carbon_score(self, operation_type: str, amount: float) -> float:
        """Calculate carbon score based on operation type and amount"""
        # Placeholder logic for carbon score calculation
        # In a real implementation, this would involve complex calculations
        base_scores = {
            "driving": 0.21,  # kg CO2 per mile
            "flying": 0.45,  # kg CO2 per mile
            "electricity": 0.5,  # kg CO2 per kWh
        }

        base_score = base_scores.get(operation_type.lower(), 0.1)
        return base_score * amount
