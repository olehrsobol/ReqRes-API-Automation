import allure
import pytest

from data.payloads import (LOGIN_INVALID_CASES, LOGIN_PAYLOAD, REGISTER_INVALID_CASES, REGISTER_PAYLOAD)
from utils.assertions import assert_error, assert_status

pytestmark = [pytest.mark.regression, pytest.mark.auth]


@allure.feature("Authentication")
class TestLogin:

    @pytest.mark.smoke
    @allure.story("Login")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_valid_credentials_return_token(self, reqres_client):
        response = reqres_client.login(LOGIN_PAYLOAD)
        assert_status(response, 200)
        token = response.json().get("token")

        assert isinstance(token, str) and token

    @pytest.mark.parametrize("payload, expected_error", LOGIN_INVALID_CASES)
    @allure.story("Login validation")
    @allure.severity(allure.severity_level.NORMAL)
    def test_invalid_payload_returns_bad_request(
        self, reqres_client, payload, expected_error
    ):
        response = reqres_client.login(payload)

        assert_error(response, 400, expected_error)

    @allure.story("Login validation")
    @allure.severity(allure.severity_level.NORMAL)
    def test_error_response_does_not_contain_token(self, reqres_client):
        response = reqres_client.login({"email": LOGIN_PAYLOAD["email"]})

        assert "token" not in response.json()


@allure.feature("Authentication")
class TestRegister:

    @pytest.mark.smoke
    @allure.story("Register")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_valid_credentials_return_id_and_token(self, reqres_client):
        response = reqres_client.register(REGISTER_PAYLOAD)
        assert_status(response, 200)
        body = response.json()

        assert isinstance(body["id"], int) and body["id"] > 0
        assert isinstance(body["token"], str) and body["token"]

    @pytest.mark.parametrize("payload, expected_error", REGISTER_INVALID_CASES)
    @allure.story("Register validation")
    @allure.severity(allure.severity_level.NORMAL)
    def test_invalid_payload_returns_bad_request(
        self, reqres_client, payload, expected_error
    ):
        response = reqres_client.register(payload)

        assert_error(response, 400, expected_error)
