.PHONY: test test-unit test-integration test-coverage test-verbose clean

# Run all tests
test:
	pytest

# Run only unit tests
test-unit:
	pytest tests/unit/ -m unit

# Run only integration tests  
test-integration:
	pytest tests/integration/ -m integration

# Run tests with coverage report
test-coverage:
	pytest --cov=core --cov=api --cov-report=html --cov-report=term

# Run tests with verbose output
test-verbose:
	pytest -v -s

# Run specific test file
test-operation-service:
	pytest tests/unit/test_operation_service.py -v

# Run specific test method
test-method:
	pytest tests/unit/test_operation_service.py::TestOperationService::test_create_operation_success -v

# Clean test artifacts
clean:
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -name "*.pyc" -delete

# Setup test environment
setup-test:
	pip install -r requirements.txt

# Run tests in watch mode (requires pytest-watch)
test-watch:
	ptw -- tests/