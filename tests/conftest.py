import pytest
import os
import django
from django.conf import settings


# Configure Django settings for testing
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "carbon_snapshot.settings")
django.setup()


@pytest.fixture
def operation_data():
    """Sample operation data for testing"""
    return {
        "operation_type": "transport",
        "amount": 100.0,
        "carbon_score": 100.0,
        "user_email": "test@example.com",
    }


@pytest.fixture
def operation_data_no_email():
    """Sample operation data without email for testing"""
    return {
        "operation_type": "energy",
        "amount": 50.0,
        "carbon_score": 50.0,
        "user_email": None,
    }
