import pytest
from django.test import TestCase
from django.db import transaction
from core.models import Operation
from core.services.operationservice import OperationService


@pytest.mark.integration
@pytest.mark.django_db
class TestOperationServiceIntegration:
    """Integration tests for OperationService with real database"""

    def setup_method(self):
        """Set up test fixtures before each test method"""
        self.service = OperationService()

    def test_create_and_get_operation(self, operation_data):
        """Test creating and retrieving an operation"""
        # Create operation
        result = self.service.create_operation(**operation_data)

        # Verify creation
        assert result is not None
        assert result.type == operation_data["operation_type"]
        assert result.amount == operation_data["amount"]
        assert result.carbon_score == operation_data["carbon_score"]
        assert result.user_email == operation_data["user_email"]

        # Retrieve operation
        retrieved = self.service.get_operation(result.id)
        assert retrieved is not None
        assert retrieved.id == result.id
        assert retrieved.type == operation_data["operation_type"]

    def test_create_operation_without_email(self, operation_data_no_email):
        """Test creating an operation without email"""
        result = self.service.create_operation(**operation_data_no_email)

        assert result is not None
        assert result.user_email is None
        assert result.type == operation_data_no_email["operation_type"]

    def test_update_operation(self, operation_data):
        """Test updating an operation"""
        # Create operation
        created = self.service.create_operation(**operation_data)

        # Update operation
        updated = self.service.update_operation(
            operation_id=created.id, operation_type="updated_transport", amount=150.0
        )

        assert updated is not None
        assert updated.type == "updated_transport"
        assert updated.amount == 150.0
        assert updated.carbon_score == operation_data["carbon_score"]  # Unchanged

    def test_delete_operation(self, operation_data):
        """Test deleting an operation"""
        # Create operation
        created = self.service.create_operation(**operation_data)
        operation_id = created.id

        # Delete operation
        result = self.service.delete_operation(operation_id)
        assert result is True

        # Verify deletion
        retrieved = self.service.get_operation(operation_id)
        assert retrieved is None

    def test_get_operations_with_filters(self):
        """Test getting operations with various filters"""
        # Create test operations
        op1_data = {
            "operation_type": "transport",
            "amount": 100.0,
            "carbon_score": 100.0,
            "user_email": "user1@example.com",
        }
        op2_data = {
            "operation_type": "energy",
            "amount": 50.0,
            "carbon_score": 50.0,
            "user_email": "user2@example.com",
        }
        op3_data = {
            "operation_type": "transport",
            "amount": 75.0,
            "carbon_score": 75.0,
            "user_email": "user1@example.com",
        }

        self.service.create_operation(**op1_data)
        self.service.create_operation(**op2_data)
        self.service.create_operation(**op3_data)

        # Test filter by email
        user1_operations = self.service.get_operations(user_email="user1@example.com")
        assert len(user1_operations) == 2

        # Test filter by type
        transport_operations = self.service.get_operations(operation_type="transport")
        assert len(transport_operations) == 2

        # Test filter by both email and type
        user1_transport = self.service.get_operations(
            user_email="user1@example.com", operation_type="transport"
        )
        assert len(user1_transport) == 2

        # Test limit
        limited_operations = self.service.get_operations(limit=2)
        assert len(limited_operations) == 2

    def test_get_operations_by_email(self):
        """Test getting operations filtered by specific email"""
        email = "test@example.com"

        # Create operations with different emails
        self.service.create_operation(
            operation_type="transport",
            amount=100.0,
            carbon_score=100.0,
            user_email=email,
        )
        self.service.create_operation(
            operation_type="energy",
            amount=50.0,
            carbon_score=50.0,
            user_email="other@example.com",
        )

        # Get operations by email
        operations = self.service.get_operations_by_email(email)

        assert len(operations) == 1
        assert operations[0].user_email == email

    def test_statistics_methods(self):
        """Test count and carbon score aggregation methods"""
        # Create test operations
        operations_data = [
            {
                "operation_type": "transport",
                "amount": 100.0,
                "carbon_score": 100.0,
                "user_email": "user1@example.com",
            },
            {
                "operation_type": "energy",
                "amount": 50.0,
                "carbon_score": 50.0,
                "user_email": "user1@example.com",
            },
            {
                "operation_type": "transport",
                "amount": 75.0,
                "carbon_score": 75.0,
                "user_email": "user2@example.com",
            },
        ]

        for data in operations_data:
            self.service.create_operation(**data)

        # Test total count
        total_count = self.service.get_total_operations_count()
        assert total_count == 3

        # Test total carbon score
        total_carbon = self.service.get_total_carbon_score()
        assert total_carbon == 225.0  # 100 + 50 + 75

        # Test carbon score by user
        user1_carbon = self.service.get_total_carbon_score(
            user_email="user1@example.com"
        )
        assert user1_carbon == 150.0  # 100 + 50

    def test_edge_cases(self):
        """Test edge cases and error conditions"""
        # Test getting non-existent operation
        non_existent = self.service.get_operation(999999)
        assert non_existent is None

        # Test updating non-existent operation
        update_result = self.service.update_operation(999999, amount=100.0)
        assert update_result is None

        # Test deleting non-existent operation
        delete_result = self.service.delete_operation(999999)
        assert delete_result is False

        # Test getting operations by non-existent email
        no_ops = self.service.get_operations_by_email("nonexistent@example.com")
        assert len(no_ops) == 0

        # Test statistics with no operations
        Operation.objects.all().delete()
        assert self.service.get_total_operations_count() == 0
        assert self.service.get_total_carbon_score() == 0.0
