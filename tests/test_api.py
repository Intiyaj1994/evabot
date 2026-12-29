from tests.conftest import TEST_EMPLOYEE


def get_profile(client, employee_id):
    return client.get("/me/profile", headers={"Employee-Id": employee_id})


def test_health(admin):
    response = admin.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_profile_found(admin):
    response = get_profile(admin, "E001")
    assert response.status_code == 200
    assert response.json()["employee_id"] == "E001"


def test_profile_hides_salary(admin):
    assert "salary" not in get_profile(admin, "E001").json()


def test_profile_not_found(admin):
    assert get_profile(admin, "E999").status_code == 404


def test_profile_missing_header(admin):
    assert admin.get("/me/profile").status_code == 422


def test_add_employee(admin, clean_data):
    response = admin.post("/employees", json=TEST_EMPLOYEE)
    assert response.status_code == 200
    assert response.json() == {"message": "Employee added"}
    assert get_profile(admin, "E900").json()["name"] == "Test User"


def test_add_duplicate_employee(admin, test_employee):
    assert admin.post("/employees", json=test_employee).status_code == 409


def test_update_employee(admin, test_employee):
    changed = {**test_employee, "job_title": "Senior Tester"}
    assert admin.put("/employees/E900", json=changed).status_code == 200
    assert get_profile(admin, "E900").json()["job_title"] == "Senior Tester"


def test_update_unknown_employee(admin):
    assert admin.put("/employees/E999", json=TEST_EMPLOYEE).status_code == 404


def test_delete_employee(admin, test_employee):
    assert admin.delete("/employees/E900").status_code == 200
    assert get_profile(admin, "E900").status_code == 404


def test_delete_unknown_employee(admin):
    assert admin.delete("/employees/E999").status_code == 404