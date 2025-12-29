import pytest
from unittest.mock import Mock, patch, MagicMock
from django.core.exceptions import ObjectDoesNotExist
from core.services.operationservice import OperationService
from core.models import Operation
from core.representations.operations import OperationRepresentation


@pytest.mark.unit
@pytest.mark.django_db
class TestOperationService:
    """Unit tests for OperationService"""

    def setup_method(self):
        """Set up test fixtures before each test method"""
        self.service = OperationService()

    def test_service_initialization(self):
        """Test that the service initializes correctly"""
        assert self.service.operation_manager == Operation.objects

    def test_create_operation_success(self):
        """Test successful operation creation"""
        # Act
        result = self.service.create_operation(
            operation_type="transport",
            amount=100.0,
            carbon_score=100.0,
            user_email="test@example.com",
        )

        # Assert
        assert result is not None
        assert result.type == "transport"
        assert result.amount == 100.0
        assert result.carbon_score == 100.0
        assert result.user_email == "test@example.com"

    def test_create_operation_without_email(self):
        """Test operation creation without user email"""
        # Act
        result = self.service.create_operation(
            operation_type="energy", amount=50.0, carbon_score=50.0
        )

        # Assert
        assert result is not None
        assert result.type == "energy"
        assert result.amount == 50.0
        assert result.carbon_score == 50.0
        assert result.user_email is None

    def test_get_operation_success(self):
        """Test successful operation retrieval"""
        # Arrange - Create operation first
        created = self.service.create_operation(
            operation_type="transport", amount=100.0, carbon_score=100.0
        )

        # Act
        result = self.service.get_operation(operation_id=created.id)

        # Assert
        assert result is not None
        assert result.id == created.id
        assert result.type == "transport"

    def test_get_operation_not_found(self):
        """Test operation retrieval when operation doesn't exist"""
        # Act
        result = self.service.get_operation(operation_id=999)

        # Assert
        assert result is None

    def test_get_operations_no_filters(self):
        """Test getting all operations without filters"""
        # Arrange - Create some operations
        self.service.create_operation(
            operation_type="transport", amount=100.0, carbon_score=100.0
        )
        self.service.create_operation(
            operation_type="energy", amount=50.0, carbon_score=50.0
        )

        # Act
        result = self.service.get_operations()

        # Assert
        assert len(result) >= 2

    def test_get_operations_with_filters(self):
        """Test getting operations with filters"""
        # Arrange - Create operations
        self.service.create_operation(
            operation_type="transport",
            amount=100.0,
            carbon_score=100.0,
            user_email="test1@example.com",
        )
        self.service.create_operation(
            operation_type="energy",
            amount=50.0,
            carbon_score=50.0,
            user_email="test2@example.com",
        )

        # Act
        result = self.service.get_operations(
            operation_type="transport", user_email="test1@example.com"
        )

        # Assert
        assert len(result) >= 1
        for op in result:
            assert op.type == "transport"
            assert op.user_email == "test1@example.com"

    def test_update_operation_success(self):
        """Test successful operation update"""
        # Arrange - Create operation first
        created = self.service.create_operation(
            operation_type="transport", amount=100.0, carbon_score=100.0
        )

        # Act
        result = self.service.update_operation(
            operation_id=created.id, operation_type="energy", amount=150.0
        )

        # Assert
        assert result is not None
        assert result.type == "energy"
        assert result.amount == 150.0

    def test_update_operation_not_found(self):
        """Test operation update when operation doesn't exist"""
        # Act
        result = self.service.update_operation(operation_id=999, amount=100.0)

        # Assert
        assert result is None

    def test_delete_operation_success(self):
        """Test successful operation deletion"""
        # Arrange - Create operation first
        created = self.service.create_operation(
            operation_type="transport", amount=100.0, carbon_score=100.0
        )

        # Act
        result = self.service.delete_operation(operation_id=created.id)

        # Assert
        assert result is True

        # Verify deletion
        deleted_op = self.service.get_operation(operation_id=created.id)
        assert deleted_op is None

    def test_delete_operation_not_found(self):
        """Test operation deletion when operation doesn't exist"""
        # Act
        result = self.service.delete_operation(operation_id=999)

        # Assert
        assert result is False

    def test_get_operations_by_email(self):
        """Test getting operations by email"""
        # Arrange - Create operations
        self.service.create_operation(
            operation_type="transport",
            amount=100.0,
            carbon_score=100.0,
            user_email="test@example.com",
        )
        self.service.create_operation(
            operation_type="energy",
            amount=50.0,
            carbon_score=50.0,
            user_email="test@example.com",
        )
        self.service.create_operation(
            operation_type="transport",
            amount=75.0,
            carbon_score=75.0,
            user_email="other@example.com",
        )

        # Act
        result = self.service.get_operations_by_email("test@example.com")

        # Assert
        assert len(result) >= 2
        for op in result:
            assert op.user_email == "test@example.com"

    def test_get_total_operations_count(self):
        """Test getting total operations count"""
        # Arrange - Create operations
        initial_count = self.service.get_total_operations_count()
        self.service.create_operation(
            operation_type="transport", amount=100.0, carbon_score=100.0
        )
        self.service.create_operation(
            operation_type="energy", amount=50.0, carbon_score=50.0
        )

        # Act
        result = self.service.get_total_operations_count()

        # Assert
        assert result == initial_count + 2

    def test_get_total_carbon_score(self):
        """Test getting total carbon score"""
        # Arrange - Clear any existing operations and create new ones
        Operation.objects.all().delete()
        self.service.create_operation(
            operation_type="transport", amount=100.0, carbon_score=100.0
        )
        self.service.create_operation(
            operation_type="energy", amount=50.0, carbon_score=50.0
        )

        # Act
        result = self.service.get_total_carbon_score()

        # Assert
        assert result == 150.0

    def test_get_total_carbon_score_with_email_filter(self):
        """Test getting total carbon score with email filter"""
        # Arrange - Clear existing and create operations
        Operation.objects.all().delete()
        self.service.create_operation(
            operation_type="transport",
            amount=100.0,
            carbon_score=100.0,
            user_email="test@example.com",
        )
        self.service.create_operation(
            operation_type="energy",
            amount=50.0,
            carbon_score=50.0,
            user_email="test@example.com",
        )
        self.service.create_operation(
            operation_type="transport",
            amount=75.0,
            carbon_score=75.0,
            user_email="other@example.com",
        )

        # Act
        result = self.service.get_total_carbon_score(user_email="test@example.com")

        # Assert
        assert result == 150.0

    def test_get_total_carbon_score_none_result(self):
        """Test getting total carbon score when no operations exist"""
        # Arrange - Clear all operations
        Operation.objects.all().delete()

        # Act
        result = self.service.get_total_carbon_score()

        # Assert
        assert result == 0.0

    def test_calculate_carbon_score_driving(self):
        """Test carbon score calculation for driving activity"""
        # Act
        result = self.service.calculate_carbon_score("driving", 100.0)

        # Assert
        assert result == 21.0  # 100 * 0.21

    def test_calculate_carbon_score_flying(self):
        """Test carbon score calculation for flying activity"""
        # Act
        result = self.service.calculate_carbon_score("flying", 50.0)

        # Assert
        assert result == 22.5  # 50 * 0.45

    def test_calculate_carbon_score_electricity(self):
        """Test carbon score calculation for electricity activity"""
        # Act
        result = self.service.calculate_carbon_score("electricity", 200.0)

        # Assert
        assert result == 100.0  # 200 * 0.5

    def test_calculate_carbon_score_unknown_type(self):
        """Test carbon score calculation for unknown activity type"""
        # Act
        result = self.service.calculate_carbon_score("unknown", 100.0)

        # Assert
        assert result == 10.0  # 100 * 0.1 (default factor)

    def test_calculate_carbon_score_case_insensitive(self):
        """Test carbon score calculation is case insensitive"""
        # Act
        result1 = self.service.calculate_carbon_score("DRIVING", 100.0)
        result2 = self.service.calculate_carbon_score("driving", 100.0)
        result3 = self.service.calculate_carbon_score("Driving", 100.0)

        # Assert
        assert result1 == result2 == result3 == 21.0

    def test_calculate_carbon_score_zero_amount(self):
        """Test carbon score calculation with zero amount"""
        # Act
        result = self.service.calculate_carbon_score("driving", 0.0)

        # Assert
        assert result == 0.0

    def test_calculate_carbon_score_fractional_amount(self):
        """Test carbon score calculation with fractional amount"""
        # Act
        result = self.service.calculate_carbon_score("driving", 10.5)

        # Assert
        assert result == 2.205  # 10.5 * 0.21

    def test_calculate_carbon_score_large_amount(self):
        """Test carbon score calculation with large amount"""
        # Act
        result = self.service.calculate_carbon_score("driving", 10000.0)

        # Assert
        assert result == 2100.0  # 10000 * 0.21

    def test_calculate_carbon_score_empty_string_type(self):
        """Test carbon score calculation with empty string type"""
        # Act
        result = self.service.calculate_carbon_score("", 100.0)

        # Assert
        assert result == 10.0  # Uses default factor 0.1

    def test_calculate_carbon_score_all_known_types(self):
        """Test carbon score calculation for all known activity types"""
        # Test all known types
        test_cases = [
            ("driving", 100.0, 21.0),
            ("flying", 100.0, 45.0),
            ("electricity", 100.0, 50.0),
        ]

        for activity_type, amount, expected in test_cases:
            result = self.service.calculate_carbon_score(activity_type, amount)
            assert (
                result == expected
            ), f"Failed for {activity_type}: expected {expected}, got {result}"

    def test_calculate_carbon_score_negative_amount(self):
        """Test carbon score calculation with negative amount"""
        # Act
        result = self.service.calculate_carbon_score("driving", -100.0)

        # Assert
        assert result == -21.0  # -100 * 0.21
