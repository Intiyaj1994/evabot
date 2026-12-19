from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

TEST_EMPLOYEE = {
    "employee_id": "E900",
    "name": "Test User",
    "email": "test.user@example.com",
    "department": "Testing",
    "job_title": "Tester",
    "salary": 30000,
}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_profile_found():
    response = client.get("/me/profile", headers={"Employee-Id": "E001"})
    assert response.status_code == 200
    assert response.json()["employee_id"] == "E001"


def test_profile_hides_salary():
    response = client.get("/me/profile", headers={"Employee-Id": "E001"})
    assert "salary" not in response.json()


def test_profile_not_found():
    response = client.get("/me/profile", headers={"Employee-Id": "E999"})
    assert response.status_code == 404


def test_profile_missing_header():
    response = client.get("/me/profile")
    assert response.status_code == 422


def test_add_employee():
    client.delete("/employees/E900")  # clean up from an earlier run
    response = client.post("/employees", json=TEST_EMPLOYEE)
    assert response.status_code == 200
    assert response.json() == {"message": "Employee added"}


def test_add_duplicate_employee():
    response = client.post("/employees", json=TEST_EMPLOYEE)
    assert response.status_code == 409


def test_update_employee():
    changed = dict(TEST_EMPLOYEE, job_title="Senior Tester")
    response = client.put("/employees/E900", json=changed)
    assert response.status_code == 200
    profile = client.get("/me/profile", headers={"Employee-Id": "E900"})
    assert profile.json()["job_title"] == "Senior Tester"


def test_delete_employee():
    response = client.delete("/employees/E900")
    assert response.status_code == 200
    profile = client.get("/me/profile", headers={"Employee-Id": "E900"})
    assert profile.status_code == 404