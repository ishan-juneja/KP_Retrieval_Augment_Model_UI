# 🧪 KP RAG Dashboard Test Suite

This directory contains comprehensive tests for the KP RAG Dashboard backend system.

## 📋 Test Overview

### Test Categories

1. **Unit Tests** - Test individual functions and classes in isolation
2. **Integration Tests** - Test interactions between components
3. **API Tests** - Test FastAPI endpoints and responses
4. **RAG Pipeline Tests** - Test the RAG system integration
5. **Code Quality Tests** - Linting, type checking, and style validation

### Test Coverage

- ✅ RAG Pipeline functionality
- ✅ API endpoints (Chat, Analysis, Articles, Batch)
- ✅ Database models and operations
- ✅ Error handling and edge cases
- ✅ Async operations
- ✅ Data validation and serialization

## 🚀 Running Tests

### Quick Start

```bash
# Run all tests
python run_tests.py

# Run specific test categories
python -m pytest tests/ -m unit
python -m pytest tests/ -m integration
python -m pytest tests/ -m api
python -m pytest tests/ -m rag
```

### Individual Test Commands

```bash
# Run unit tests only
python -m pytest tests/ -m unit -v

# Run integration tests only
python -m pytest tests/ -m integration -v

# Run API tests only
python -m pytest tests/ -m api -v

# Run RAG pipeline tests only
python -m pytest tests/test_rag_pipeline.py -v

# Run with coverage
python -m pytest tests/ --cov=app --cov-report=html

# Run specific test file
python -m pytest tests/test_rag_pipeline.py::TestRAGPipeline::test_initialization -v
```

### Test Runner Script

The `run_tests.py` script provides a comprehensive test suite with reporting:

```bash
# Run complete test suite
python run_tests.py

# This will:
# 1. Check dependencies
# 2. Run unit tests
# 3. Run integration tests
# 4. Run API tests
# 5. Run code quality checks
# 6. Generate coverage reports
# 7. Create a detailed test report
```

## 📁 Test Structure

```
tests/
├── __init__.py
├── test_rag_pipeline.py      # RAG system tests
├── test_api_endpoints.py     # API endpoint tests
├── test_database.py          # Database model tests
├── test_models.py            # Pydantic model tests
├── conftest.py              # Shared test fixtures
└── README.md                # This file
```

## 🧪 Test Files

### `test_rag_pipeline.py`

Tests the RAG pipeline wrapper around the existing `embedPinecone.py` functionality:

- **TestRAGPipeline**: Unit tests for RAG pipeline methods
- **TestRAGPipelineIntegration**: Integration tests with real dependencies

**Key Test Cases:**
- Pipeline initialization and connectivity
- Query processing and response generation
- Knowledge base searching
- Batch analysis processing
- Article re-embedding
- Query quality analysis
- Test query generation

### `test_api_endpoints.py`

Tests FastAPI endpoints and responses:

- **TestChatAPI**: Chat and RAG query endpoints
- **TestAnalysisAPI**: Analytics and reporting endpoints
- **TestArticlesAPI**: Article management endpoints
- **TestBatchAPI**: Batch processing endpoints

**Key Test Cases:**
- Endpoint availability and routing
- Request/response validation
- Error handling
- Authentication (if implemented)
- Rate limiting (if implemented)

### `test_database.py`

Tests database models and operations:

- **TestDatabaseModels**: Database model validation
- **TestDatabaseOperations**: CRUD operations
- **TestDatabaseMigrations**: Schema migrations

### `test_models.py`

Tests Pydantic models and data validation:

- **TestSchemas**: Request/response model validation
- **TestSerialization**: Data serialization/deserialization

## 🔧 Test Configuration

### pytest.ini

Configuration file for pytest settings:

```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --tb=short
    --strict-markers
    --disable-warnings
    --cov=app
    --cov-report=term-missing
    --cov-report=html:htmlcov
    --cov-report=json:coverage.json
    --cov-fail-under=80
markers =
    unit: Unit tests
    integration: Integration tests
    api: API endpoint tests
    slow: Slow running tests
    rag: RAG system tests
asyncio_mode = auto
```

### Test Markers

Use markers to categorize and run specific test types:

```python
import pytest

@pytest.mark.unit
def test_unit_function():
    """Unit test for a function"""
    pass

@pytest.mark.integration
def test_integration_workflow():
    """Integration test for a workflow"""
    pass

@pytest.mark.api
def test_api_endpoint():
    """API endpoint test"""
    pass

@pytest.mark.rag
def test_rag_functionality():
    """RAG system test"""
    pass

@pytest.mark.slow
def test_slow_operation():
    """Slow running test"""
    pass
```

## 📊 Coverage Reports

The test suite generates multiple coverage reports:

- **Terminal**: Coverage summary in terminal output
- **HTML**: Detailed HTML report in `htmlcov/` directory
- **JSON**: Machine-readable coverage data in `coverage.json`

### Coverage Targets

- **Minimum Coverage**: 80% (configured in pytest.ini)
- **Target Coverage**: 90%+
- **Critical Paths**: 100% coverage for core RAG functionality

## 🐛 Debugging Tests

### Verbose Output

```bash
# Run with verbose output
python -m pytest tests/ -v -s

# Run with maximum verbosity
python -m pytest tests/ -vvv -s
```

### Debugging Specific Tests

```bash
# Run single test with debug output
python -m pytest tests/test_rag_pipeline.py::TestRAGPipeline::test_initialization -v -s

# Run tests matching pattern
python -m pytest tests/ -k "test_initialization" -v
```

### Test Isolation

```bash
# Run tests in isolation
python -m pytest tests/ --tb=long --maxfail=1
```

## 🔄 Continuous Integration

### GitHub Actions

The test suite is designed to run in CI/CD pipelines:

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python run_tests.py
      - name: Upload coverage
        uses: codecov/codecov-action@v1
```

### Pre-commit Hooks

Configure pre-commit hooks for automatic testing:

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: pytest
        name: pytest
        entry: python -m pytest tests/ -m unit
        language: system
        pass_filenames: false
```

## 📝 Writing Tests

### Test Structure

Follow this structure for new tests:

```python
import pytest
from unittest.mock import Mock, patch

class TestNewFeature:
    """Test cases for new feature"""
    
    @pytest.fixture
    def setup_data(self):
        """Setup test data"""
        return {"test": "data"}
    
    @pytest.mark.unit
    def test_basic_functionality(self, setup_data):
        """Test basic functionality"""
        # Arrange
        expected = "expected result"
        
        # Act
        result = function_under_test(setup_data)
        
        # Assert
        assert result == expected
    
    @pytest.mark.integration
    async def test_async_functionality(self):
        """Test async functionality"""
        # Arrange
        expected = "async result"
        
        # Act
        result = await async_function_under_test()
        
        # Assert
        assert result == expected
```

### Best Practices

1. **Test Naming**: Use descriptive test names that explain what is being tested
2. **Arrange-Act-Assert**: Structure tests with clear sections
3. **Fixtures**: Use fixtures for common setup and teardown
4. **Mocking**: Mock external dependencies to isolate units under test
5. **Edge Cases**: Test error conditions and edge cases
6. **Async Testing**: Use `pytest-asyncio` for async function testing
7. **Coverage**: Aim for high coverage, especially for critical paths

### Mocking Examples

```python
from unittest.mock import Mock, patch, AsyncMock

# Mock a function
@patch('app.api.pipelines.rag_pipeline.rag_chat')
def test_with_mock(mock_rag_chat):
    mock_rag_chat.return_value = {"answer": "mocked answer"}
    # Test implementation

# Mock async function
@patch('app.api.pipelines.rag_pipeline.rag_chat')
async def test_async_with_mock(mock_rag_chat):
    mock_rag_chat.return_value = {"answer": "mocked answer"}
    # Test implementation

# Mock with side effects
mock_function.side_effect = Exception("Test error")
```

## 🚨 Common Issues

### Import Errors

If you encounter import errors:

```bash
# Add the backend directory to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Or run from the backend directory
cd backend
python -m pytest tests/
```

### Async Test Issues

For async test issues:

```python
# Use pytest-asyncio
import pytest

@pytest.mark.asyncio
async def test_async_function():
    result = await async_function()
    assert result == expected
```

### Database Test Issues

For database test issues:

```python
# Use test database
@pytest.fixture
def test_db():
    # Setup test database
    yield test_db
    # Cleanup test database
```

## 📞 Support

For test-related issues:

1. Check the test output for specific error messages
2. Review the coverage report to identify untested code
3. Consult the pytest documentation for advanced features
4. Check the FastAPI testing documentation for API testing patterns

## 📈 Performance

### Test Performance Tips

1. **Parallel Execution**: Use `pytest-xdist` for parallel test execution
2. **Test Selection**: Use markers to run only relevant tests during development
3. **Mocking**: Mock slow external dependencies
4. **Database**: Use in-memory databases for tests
5. **Caching**: Use pytest-cov for coverage caching

### Performance Monitoring

```bash
# Run tests with timing
python -m pytest tests/ --durations=10

# Profile slow tests
python -m pytest tests/ --profile
```

---

**Last Updated**: December 2024  
**Test Coverage Target**: 90%+  
**Maintained By**: KP RAG Dashboard Team 