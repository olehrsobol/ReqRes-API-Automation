import re

import allure
import pytest

from data.payloads import EXISTING_RESOURCE_IDS, NON_EXISTING_RESOURCE_IDS
from utils.assertions import assert_status

pytestmark = [pytest.mark.regression, pytest.mark.resources]

HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")


@allure.feature("Resources")
class TestResources:

    @pytest.mark.smoke
    @allure.story("Get resources list")
    @allure.severity(allure.severity_level.NORMAL)
    def test_list_returns_resources(self, reqres_client):
        response = reqres_client.get_resources()
        assert_status(response, 200)
        body = response.json()

        assert body["page"] == 1
        assert body["data"]
        assert len(body["data"]) <= body["per_page"]

    @allure.story("Get resources list")
    @allure.severity(allure.severity_level.MINOR)
    def test_list_items_have_valid_colors_and_years(self, reqres_client):
        for resource in reqres_client.get_resources().json()["data"]:
            assert HEX_COLOR.match(resource["color"]), resource
            assert 1900 < resource["year"] < 2100, resource

    @pytest.mark.parametrize(
        "resource_id", EXISTING_RESOURCE_IDS, ids=lambda i: f"resource-{i}"
    )
    @allure.story("Get single resource")
    @allure.severity(allure.severity_level.NORMAL)
    def test_existing_resource_is_returned(self, reqres_client, resource_id):
        response = reqres_client.get_resource(resource_id)
        assert_status(response, 200)

        assert response.json()["data"]["id"] == resource_id

    @pytest.mark.parametrize(
        "resource_id", NON_EXISTING_RESOURCE_IDS, ids=lambda i: f"resource-{i}"
    )
    @allure.story("Get single resource")
    @allure.severity(allure.severity_level.NORMAL)
    def test_non_existing_resource_returns_not_found(self, reqres_client, resource_id):
        response = reqres_client.get_resource(resource_id)

        assert_status(response, 404)