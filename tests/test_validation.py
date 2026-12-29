import pytest

from tests.conftest import TEST_EMPLOYEE

# E999 does not exist, so these tests never change real data.


@pytest.mark.parametrize(
    "field, value",
    [
        ("email", "hello"),
        ("email", ""),
        ("salary", -5000),
        ("salary", 99_000_000),
        ("salary", "a lot"),
        ("name", ""),
    ],
)
def test_wrong_data_is_rejected(admin, field, value):
    response = admin.put("/employees/E999", json={**TEST_EMPLOYEE, field: value})
    assert response.status_code == 422


@pytest.mark.parametrize("employee_id", ["", "E 1", "E1\nfake log line", "E" * 21])
def test_wrong_employee_id_is_rejected(admin, employee_id):
    response = admin.post("/employees", json={**TEST_EMPLOYEE, "employee_id": employee_id})
    assert response.status_code == 422


@pytest.mark.parametrize(
    "path",
    [
        "/v1/holidays?offset=99999999999999999999",
        "/v1/policies/%00/versions",
    ],
)
def test_value_the_database_refuses_returns_422(admin, path):
    assert admin.get(path).status_code == 422