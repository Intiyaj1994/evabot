import psycopg
import pytest
from fastapi.testclient import TestClient

from app.data import get_connection
from app.main import app

client = TestClient(app)

NEW_POLICY = {
    "policy_code": "TEST-IDEM",
    "version": 1,
    "title": "Test",
    "body": "Test",
    "effective_from": "2030-01-01",
}


@pytest.fixture
def clean_policy():
    def clean():
        with get_connection() as conn:
            conn.execute("DELETE FROM policies WHERE policy_code = 'TEST-IDEM'")

    clean()
    yield
    clean()


def post_policy(key, **changes):
    return client.post(
        "/v1/policies", json={**NEW_POLICY, **changes}, headers={"Idempotency-Key": key}
    )


# Profile and reporting lines

def test_profile_returns_manager_name_not_id():
    body = client.get("/me/profile", headers={"employee-id": "E001"}).json()
    assert body["manager_name"] == "Meera Shah"
    assert "manager_employee_id" not in body
    assert "salary" not in body


def test_top_boss_has_no_manager():
    response = client.get("/me/profile", headers={"employee-id": "E005"})
    assert response.status_code == 200
    assert response.json()["manager_name"] is None


def test_deleting_a_manager_is_refused():
    assert client.delete("/employees/E004").status_code == 409
    assert client.get("/me/profile", headers={"employee-id": "E004"}).status_code == 200


# Holidays

def test_holidays_are_filtered_by_country():
    body = client.get("/v1/holidays?country=in").json()
    assert body["total"] == 3
    assert {h["country_code"] for h in body["items"]} == {"IN"}


def test_holiday_pages_cover_every_row_once():
    total = client.get("/v1/holidays").json()["total"]
    ids = []
    for offset in range(0, total, 4):
        page = client.get(f"/v1/holidays?limit=4&offset={offset}").json()
        ids += [h["holiday_id"] for h in page["items"]]
    assert len(ids) == len(set(ids)) == total


@pytest.mark.parametrize("limit", [0, 101])
def test_bad_limit_is_rejected(limit):
    assert client.get(f"/v1/holidays?limit={limit}").status_code == 422


def test_database_down_returns_503(monkeypatch):
    def broken():
        raise psycopg.OperationalError("down")

    monkeypatch.setattr("app.holidays.get_connection", broken)
    assert client.get("/v1/holidays").status_code == 503


# Policies

def test_policies_show_only_the_current_version():
    items = client.get("/v1/policies").json()["items"]
    assert [p["version"] for p in items if p["policy_code"] == "LEAVE"] == [2]


def test_policies_hide_other_countries():
    items = client.get("/v1/policies?country=IN").json()["items"]
    codes = {p["policy_code"] for p in items}
    assert "NOTICE-IN" in codes
    assert "TRAVEL-AE" not in codes


def test_policy_history_is_kept():
    body = client.get("/v1/policies/LEAVE/versions").json()
    assert [p["version"] for p in body] == [2, 1]


def test_unknown_policy_returns_404():
    assert client.get("/v1/policies/NOPE/versions").status_code == 404


# Idempotency

def test_same_key_creates_only_one_policy(clean_policy):
    first = post_policy("pytest-key-1")
    second = post_policy("pytest-key-1")
    assert (first.status_code, second.status_code) == (201, 200)
    assert first.json() == second.json()
    assert len(client.get("/v1/policies/TEST-IDEM/versions").json()) == 1


def test_same_key_with_different_data_is_rejected(clean_policy):
    post_policy("pytest-key-1")
    assert post_policy("pytest-key-1", title="Changed").status_code == 422


def test_duplicate_version_with_new_key_is_rejected(clean_policy):
    post_policy("pytest-key-1")
    assert post_policy("pytest-key-2").status_code == 409


def test_missing_key_is_rejected():
    assert client.post("/v1/policies", json=NEW_POLICY).status_code == 422
