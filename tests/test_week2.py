import psycopg
import pytest

from app.data import get_connection

NEW_POLICY = {
    "policy_code": "TEST-IDEM",
    "version": 1,
    "title": "Test",
    "body": "Test",
    "effective_from": "2030-01-01",
}


def post_policy(client, key, **changes):
    return client.post(
        "/v1/policies", json={**NEW_POLICY, **changes}, headers={"Idempotency-Key": key}
    )


# Profile and reporting lines

def test_profile_returns_manager_name_not_id(admin):
    body = admin.get("/me/profile", headers={"employee-id": "E001"}).json()
    assert body["manager_name"] == "Meera Shah"
    assert "manager_employee_id" not in body
    assert "salary" not in body


def test_top_boss_has_no_manager(admin):
    response = admin.get("/me/profile", headers={"employee-id": "E005"})
    assert response.status_code == 200
    assert response.json()["manager_name"] is None


def test_deleting_a_manager_is_refused(admin, test_employee):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO employees "
            "(employee_id, name, email, department, job_title, manager_employee_id) "
            "VALUES ('E901', 'Team Member', 'team@example.com', 'Testing', 'Tester', 'E900')"
        )
    assert admin.delete("/employees/E900").status_code == 409
    assert admin.get("/me/profile", headers={"employee-id": "E900"}).status_code == 200


# Holidays

def test_holidays_are_filtered_by_country(admin):
    body = admin.get("/v1/holidays?country=in").json()
    assert body["total"] == 3
    assert {h["country_code"] for h in body["items"]} == {"IN"}


def test_holiday_pages_cover_every_row_once(admin):
    total = admin.get("/v1/holidays").json()["total"]
    ids = []
    for offset in range(0, total, 4):
        page = admin.get(f"/v1/holidays?limit=4&offset={offset}").json()
        ids += [h["holiday_id"] for h in page["items"]]
    assert len(ids) == len(set(ids)) == total


@pytest.mark.parametrize("limit", [0, 101])
def test_bad_limit_is_rejected(admin, limit):
    assert admin.get(f"/v1/holidays?limit={limit}").status_code == 422


# Database problems

@pytest.mark.parametrize(
    "file, path",
    [
        ("data", "/me/profile"),
        ("holidays", "/v1/holidays"),
        ("policies", "/v1/policies"),
        ("policies", "/v1/policies/LEAVE/versions"),
    ],
)
def test_database_down_returns_503(admin, monkeypatch, file, path):
    def broken():
        raise psycopg.OperationalError("down")

    monkeypatch.setattr(f"app.{file}.get_connection", broken)
    response = admin.get(path, headers={"Employee-Id": "E001"})
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}


# Policies

def test_policies_show_only_the_current_version(admin):
    items = admin.get("/v1/policies").json()["items"]
    assert [p["version"] for p in items if p["policy_code"] == "LEAVE"] == [2]


def test_policies_hide_other_countries(admin):
    items = admin.get("/v1/policies?country=IN").json()["items"]
    codes = {p["policy_code"] for p in items}
    assert "NOTICE-IN" in codes
    assert "TRAVEL-AE" not in codes


def test_policy_history_is_kept(admin):
    body = admin.get("/v1/policies/LEAVE/versions").json()
    assert [p["version"] for p in body] == [2, 1]


def test_unknown_policy_returns_404(admin):
    assert admin.get("/v1/policies/NOPE/versions").status_code == 404


# Idempotency

def test_same_key_creates_only_one_policy(admin, clean_data):
    first = post_policy(admin, "pytest-key-1")
    second = post_policy(admin, "pytest-key-1")
    assert (first.status_code, second.status_code) == (201, 200)
    assert first.json() == second.json()
    assert len(admin.get("/v1/policies/TEST-IDEM/versions").json()) == 1


def test_same_key_with_different_data_is_rejected(admin, clean_data):
    post_policy(admin, "pytest-key-1")
    assert post_policy(admin, "pytest-key-1", title="Changed").status_code == 422


def test_duplicate_version_with_new_key_is_rejected(admin, clean_data):
    post_policy(admin, "pytest-key-1")
    assert post_policy(admin, "pytest-key-2").status_code == 409


def test_missing_key_is_rejected(admin):
    assert admin.post("/v1/policies", json=NEW_POLICY).status_code == 422