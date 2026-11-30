import allure
import pytest

from data.payloads import (CREATE_USER_PAYLOAD, CREATE_USER_PAYLOADS, PATCH_USER_PAYLOADS, UPDATE_USER_PAYLOADS)
from utils.assertions import assert_recent, assert_status

pytestmark = [pytest.mark.regression, pytest.mark.users]

EXISTING_USER_ID = 2


@allure.feature("Users")
class TestCreateUser:

    @pytest.mark.smoke
    @pytest.mark.parametrize("payload", CREATE_USER_PAYLOADS)
    @allure.story("Create user")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_returns_created_user(self, reqres_client, payload):
        response = reqres_client.create_user(payload)
        assert_status(response, 201)
        body = response.json()

        assert body["name"] == payload["name"]
        assert body["job"] == payload["job"]
        assert body["id"]
        assert_recent(body["createdAt"])

    @allure.story("Create user")
    @allure.severity(allure.severity_level.NORMAL)
    def test_generated_ids_are_unique(self, reqres_client):
        first = reqres_client.create_user(CREATE_USER_PAYLOAD).json()["id"]
        second = reqres_client.create_user(CREATE_USER_PAYLOAD).json()["id"]

        assert first != second

    @allure.story("Create user")
    @allure.severity(allure.severity_level.MINOR)
    def test_response_is_json(self, reqres_client):
        response = reqres_client.create_user(CREATE_USER_PAYLOAD)

        assert "application/json" in response.headers.get("Content-Type", "")


@allure.feature("Users")
class TestUpdateUser:

    @pytest.mark.smoke
    @pytest.mark.parametrize("payload", UPDATE_USER_PAYLOADS)
    @allure.story("Update user")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_put_returns_updated_user(self, reqres_client, payload):
        response = reqres_client.update_user(EXISTING_USER_ID, payload)
        assert_status(response, 200)
        body = response.json()

        assert body["name"] == payload["name"]
        assert body["job"] == payload["job"]
        assert_recent(body["updatedAt"])

    @pytest.mark.smoke
    @pytest.mark.parametrize("payload", PATCH_USER_PAYLOADS)
    @allure.story("Partially update user")
    @allure.severity(allure.severity_level.NORMAL)
    def test_patch_returns_updated_user(self, reqres_client, payload):
        response = reqres_client.patch_user(EXISTING_USER_ID, payload)
        assert_status(response, 200)
        body = response.json()

        assert body["job"] == payload["job"]
        assert_recent(body["updatedAt"])


@allure.feature("Users")
class TestDeleteUser:

    @pytest.mark.smoke
    @allure.story("Delete user")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_returns_no_content(self, reqres_client):
        response = reqres_client.delete_user(EXISTING_USER_ID)

        assert_status(response, 204)
        assert not response.content
