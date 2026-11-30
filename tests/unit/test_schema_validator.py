import copy
import pytest

from utils.schema_validator import validate_schema

pytestmark = pytest.mark.unit

VALID_USER = {
    "id": 1,
    "email": "george.bluth@reqres.in",
    "first_name": "George",
    "last_name": "Bluth",
    "avatar": "https://reqres.in/img/faces/1-image.jpg",
}


def users_list(users):
    return {"page": 1, "per_page": 6, "total": 12, "total_pages": 2, "data": users}


def test_valid_user_passes():
    validate_schema(VALID_USER, "user_schema.json")


def test_missing_required_field_fails():
    user = {k: v for k, v in VALID_USER.items() if k != "email"}

    with pytest.raises(AssertionError, match="email"):
        validate_schema(user, "user_schema.json")


def test_wrong_type_fails():
    user = {**VALID_USER, "id": "1"}

    with pytest.raises(AssertionError, match=r"\$\.id"):
        validate_schema(user, "user_schema.json")


def test_invalid_email_format_fails():
    user = {**VALID_USER, "email": "not-an-email"}

    with pytest.raises(AssertionError, match="email"):
        validate_schema(user, "user_schema.json")


def test_nested_ref_is_resolved_and_enforced():
    broken = copy.deepcopy(VALID_USER)
    del broken["last_name"]

    validate_schema(users_list([VALID_USER]), "users_list_schema.json")
    with pytest.raises(AssertionError, match=r"\$\.data\[0\]"):
        validate_schema(users_list([broken]), "users_list_schema.json")


def test_error_reports_all_violations():
    with pytest.raises(AssertionError) as exc:
        validate_schema({"id": "x", "email": 5}, "user_schema.json")

    message = str(exc.value)
    assert "first_name" in message and "$.id" in message
