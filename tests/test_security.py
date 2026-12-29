import pytest

from app.security import check_keys

READ_ENDPOINTS = [
    ("GET", "/me/profile"),
    ("GET", "/v1/holidays"),
    ("GET", "/v1/policies"),
    ("GET", "/v1/policies/LEAVE/versions"),
]
WRITE_ENDPOINTS = [
    ("POST", "/employees"),
    ("PUT", "/employees/E999"),
    ("DELETE", "/employees/E999"),
    ("POST", "/v1/policies"),
]


@pytest.mark.parametrize("method, path", READ_ENDPOINTS + WRITE_ENDPOINTS)
@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "wrong"}])
def test_missing_or_wrong_key_is_refused(no_key, method, path, headers):
    assert no_key.request(method, path, headers=headers).status_code == 401


@pytest.mark.parametrize("method, path", READ_ENDPOINTS)
def test_reader_can_read(reader, method, path):
    response = reader.request(method, path, headers={"Employee-Id": "E001"})
    assert response.status_code == 200


@pytest.mark.parametrize("method, path", WRITE_ENDPOINTS)
def test_reader_cannot_change_data(reader, method, path):
    assert reader.request(method, path).status_code == 403


def test_health_needs_no_key(no_key):
    assert no_key.get("/health").status_code == 200


@pytest.mark.parametrize("admin_key, read_key", [(None, "a"), ("a", ""), ("same", "same")])
def test_unsafe_keys_stop_the_app(admin_key, read_key):
    with pytest.raises(RuntimeError):
        check_keys(admin_key, read_key)