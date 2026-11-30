import allure
import pytest

from collections import namedtuple
from data.payloads import (CREATE_USER_PAYLOAD, LOGIN_PAYLOAD, PATCH_USER_PAYLOAD, REGISTER_PAYLOAD, UPDATE_USER_PAYLOAD)
from utils.assertions import assert_status
from utils.schema_validator import validate_schema

pytestmark = [pytest.mark.regression, pytest.mark.contract]

Case = namedtuple("Case", "call status schema extract")


def whole(body):
    return body


def data_field(body):
    return body["data"]


CONTRACT_CASES = [
    pytest.param(
        Case(lambda c: c.get_users(page=2), 200, "users_list_schema.json", whole),
        id="users-list",
    ),
    pytest.param(
        Case(lambda c: c.get_user(2), 200, "user_schema.json", data_field),
        id="single-user",
    ),
    pytest.param(
        Case(lambda c: c.get_resources(), 200, "resources_list_schema.json", whole),
        id="resources-list",
    ),
    pytest.param(
        Case(lambda c: c.get_resource(2), 200, "resource_schema.json", data_field),
        id="single-resource",
    ),
    pytest.param(
        Case(lambda c: c.create_user(CREATE_USER_PAYLOAD), 201, "user_mutation_schema.json", whole),
        id="create-user",
    ),
    pytest.param(
        Case(lambda c: c.update_user(2, UPDATE_USER_PAYLOAD), 200, "user_mutation_schema.json", whole),
        id="update-user",
    ),
    pytest.param(
        Case(lambda c: c.patch_user(2, PATCH_USER_PAYLOAD), 200, "user_patch_schema.json", whole),
        id="patch-user",
    ),
    pytest.param(
        Case(lambda c: c.login(LOGIN_PAYLOAD), 200, "auth_success_schema.json", whole),
        id="login-success",
    ),
    pytest.param(
        Case(lambda c: c.register(REGISTER_PAYLOAD), 200, "auth_success_schema.json", whole),
        id="register-success",
    ),
    pytest.param(
        Case(lambda c: c.login({"email": LOGIN_PAYLOAD["email"]}), 400, "error_schema.json", whole),
        id="login-error",
    ),
    pytest.param(
        Case(lambda c: c.register({"email": REGISTER_PAYLOAD["email"]}), 400, "error_schema.json", whole),
        id="register-error",
    ),
]


@allure.feature("Contract Testing")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.parametrize("case", CONTRACT_CASES)
def test_response_matches_schema(reqres_client, case):
    response = case.call(reqres_client)
    assert_status(response, case.status)

    validate_schema(case.extract(response.json()), case.schema)