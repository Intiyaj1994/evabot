"""Shared test setup. Tests only change E900, E901 and TEST-IDEM, never real employees."""
import pytest
from fastapi.testclient import TestClient

from app.data import get_connection
from app.main import app
from app.security import ADMIN_API_KEY, READ_API_KEY

TEST_EMPLOYEE = {
    "employee_id": "E900",
    "name": "Test User",
    "email": "test.user@example.com",
    "department": "Testing",
    "job_title": "Tester",
    "salary": 30000,
}


def remove_test_data():
    with get_connection() as conn:
        conn.execute("DELETE FROM employees WHERE employee_id IN ('E900', 'E901')")
        conn.execute("DELETE FROM policies WHERE policy_code = 'TEST-IDEM'")


@pytest.fixture
def clean_data():
    """Remove test data before and after a test."""
    remove_test_data()
    yield
    remove_test_data()


@pytest.fixture
def admin():
    return TestClient(app, headers={"X-API-Key": ADMIN_API_KEY})


@pytest.fixture
def reader():
    return TestClient(app, headers={"X-API-Key": READ_API_KEY})


@pytest.fixture
def no_key():
    return TestClient(app)


@pytest.fixture
def test_employee(admin, clean_data):
    """Add employee E900 for one test."""
    assert admin.post("/employees", json=TEST_EMPLOYEE).status_code == 200
    return TEST_EMPLOYEE