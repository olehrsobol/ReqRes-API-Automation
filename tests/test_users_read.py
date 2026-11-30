import allure
import pytest

from data.payloads import (EXISTING_USER_IDS, INVALID_PAGE_NUMBERS, NON_EXISTING_USER_IDS, VALID_PAGE_NUMBERS)
from utils.assertions import assert_status

pytestmark = [pytest.mark.regression, pytest.mark.users]


def fetch_all_users(client):
    first = client.get_users(page=1)
    assert_status(first, 200)
    first_body = first.json()
    users = list(first_body["data"])
    for page in range(2, first_body["total_pages"] + 1):
        response = client.get_users(page=page)
        assert_status(response, 200)
        users.extend(response.json()["data"])
    return first_body["total"], users


@allure.feature("Users")
class TestGetUsersList:

    @pytest.mark.smoke
    @allure.story("Get users list")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_returns_pagination_metadata_and_users(self, reqres_client):
        response = reqres_client.get_users(page=2)
        assert_status(response, 200)
        body = response.json()

        assert body["page"] == 2
        assert body["per_page"] > 0
        assert body["total_pages"] > 0
        assert body["total"] > 0
        assert isinstance(body["data"], list) and body["data"]

    @allure.story("Get users list")
    @allure.severity(allure.severity_level.NORMAL)
    def test_pagination_metadata_is_consistent(self, reqres_client):
        body = reqres_client.get_users(page=1).json()

        assert len(body["data"]) <= body["per_page"]
        assert body["total"] <= body["per_page"] * body["total_pages"]
        assert body["total"] > body["per_page"] * (body["total_pages"] - 1)

    @pytest.mark.parametrize("page", VALID_PAGE_NUMBERS, ids=lambda p: f"page-{p}")
    @allure.story("Pagination")
    @allure.severity(allure.severity_level.NORMAL)
    def test_valid_pages_return_requested_page(self, reqres_client, page):
        response = reqres_client.get_users(page=page)
        assert_status(response, 200)
        body = response.json()

        assert body["page"] == page
        assert body["data"]

    @allure.story("Pagination")
    @allure.severity(allure.severity_level.NORMAL)
    def test_pages_do_not_overlap(self, reqres_client):
        ids_page_1 = {u["id"] for u in reqres_client.get_users(page=1).json()["data"]}
        ids_page_2 = {u["id"] for u in reqres_client.get_users(page=2).json()["data"]}

        assert ids_page_1.isdisjoint(ids_page_2)

    @allure.story("Pagination")
    @allure.severity(allure.severity_level.NORMAL)
    def test_all_pages_add_up_to_total(self, reqres_client):
        total, users = fetch_all_users(reqres_client)
        ids = [u["id"] for u in users]

        assert len(users) == total
        assert len(set(ids)) == len(ids), "Duplicate user ids across pages"

    @pytest.mark.parametrize("page", INVALID_PAGE_NUMBERS)
    @allure.story("Pagination edge cases")
    @allure.severity(allure.severity_level.MINOR)
    def test_invalid_pages_still_return_a_users_list(self, reqres_client, page):
        response = reqres_client.get_users(page=page)
        assert_status(response, 200)
        body = response.json()

        assert isinstance(body["data"], list)


@allure.feature("Users")
class TestGetSingleUser:

    @allure.story("Get single user")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_returns_expected_user(self, reqres_client):
        response = reqres_client.get_user(2)
        assert_status(response, 200)
        user = response.json()["data"]

        assert user["id"] == 2
        assert user["email"] == "janet.weaver@reqres.in"
        assert user["first_name"] == "Janet"
        assert user["last_name"] == "Weaver"
        assert user["avatar"]

    @pytest.mark.smoke
    @pytest.mark.parametrize("user_id", EXISTING_USER_IDS, ids=lambda i: f"user-{i}")
    @allure.story("Get existing users")
    @allure.severity(allure.severity_level.NORMAL)
    def test_existing_users_have_required_fields(self, reqres_client, user_id):
        response = reqres_client.get_user(user_id)
        assert_status(response, 200)
        user = response.json()["data"]

        assert user["id"] == user_id
        for field in ("email", "first_name", "last_name", "avatar"):
            assert user[field], f"Field '{field}' is empty"

    @pytest.mark.parametrize("user_id", NON_EXISTING_USER_IDS)
    @allure.story("Get non-existing users")
    @allure.severity(allure.severity_level.NORMAL)
    def test_non_existing_users_return_not_found(self, reqres_client, user_id):
        response = reqres_client.get_user(user_id)

        assert_status(response, 404)
        assert response.json() == {}

    @allure.story("Data consistency")
    @allure.severity(allure.severity_level.NORMAL)
    def test_user_from_list_matches_single_user_endpoint(self, reqres_client):
        from_list = reqres_client.get_users(page=1).json()["data"][0]
        from_single = reqres_client.get_user(from_list["id"]).json()["data"]

        assert from_list == from_single
