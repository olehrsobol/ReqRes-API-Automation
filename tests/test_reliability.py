import allure
import pytest
import requests

from utils.assertions import assert_status

pytestmark = [pytest.mark.regression, pytest.mark.reliability]

MAX_RESPONSE_TIME_SECONDS = 5


@allure.feature("Reliability")
class TestReliability:

    @allure.story("Delayed response")
    @allure.severity(allure.severity_level.NORMAL)
    def test_delayed_response_within_timeout_succeeds(self, reqres_client):
        response = reqres_client.get_users(page=2, delay=2, timeout=5)
        assert_status(response, 200)

        assert isinstance(response.json()["data"], list)
        assert response.elapsed.total_seconds() >= 2

    @allure.story("Request timeout")
    @allure.severity(allure.severity_level.NORMAL)
    def test_response_slower_than_timeout_raises_timeout(self, reqres_client):
        with pytest.raises(requests.exceptions.Timeout):
            reqres_client.get_users(page=2, delay=5, timeout=2)

    @allure.story("Response time")
    @allure.severity(allure.severity_level.MINOR)
    def test_users_list_responds_in_reasonable_time(self, reqres_client):
        response = reqres_client.get_users(page=1)
        assert_status(response, 200)

        assert response.elapsed.total_seconds() < MAX_RESPONSE_TIME_SECONDS

    @allure.story("Response format")
    @allure.severity(allure.severity_level.MINOR)
    def test_users_list_content_type_is_json(self, reqres_client):
        response = reqres_client.get_users(page=1)

        assert "application/json" in response.headers.get("Content-Type", "")

    @allure.story("Idempotency")
    @allure.severity(allure.severity_level.NORMAL)
    def test_repeated_get_returns_identical_data(self, reqres_client):
        first = reqres_client.get_users(page=1).json()
        second = reqres_client.get_users(page=1).json()

        assert first["data"] == second["data"]