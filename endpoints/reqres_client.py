import json
import logging
import allure
import requests

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from utils.config import Settings, settings as default_settings

logger = logging.getLogger(__name__)


def _pretty(raw) -> str:
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", errors="replace")
    try:
        return json.dumps(json.loads(raw), indent=2, ensure_ascii=False)
    except (json.JSONDecodeError, TypeError):
        return str(raw)


def attach_exchange(response: requests.Response) -> None:
    request = response.request
    allure.attach(
        f"{request.method} {request.url}",
        name="Request",
        attachment_type=allure.attachment_type.TEXT,
    )
    if request.body:
        allure.attach(
            _pretty(request.body),
            name="Request body",
            attachment_type=allure.attachment_type.JSON,
        )
    allure.attach(
        f"{response.status_code} {response.reason} "
        f"({response.elapsed.total_seconds():.3f}s)",
        name="Response status",
        attachment_type=allure.attachment_type.TEXT,
    )
    allure.attach(
        _pretty(response.text),
        name="Response body",
        attachment_type=allure.attachment_type.JSON,
    )


class ReqResClient:
    USERS = "/api/users"
    RESOURCES = "/api/unknown"
    LOGIN = "/api/login"
    REGISTER = "/api/register"

    def __init__(self, config: Settings = default_settings):
        self.config = config
        self.session = requests.Session()
        self.session.headers["Accept"] = "application/json"
        if config.api_key:
            self.session.headers["x-api-key"] = config.api_key

        retry = Retry(
            total=3,
            connect=3,
            read=False,
            status=3,
            backoff_factor=0.5,
            status_forcelist=(429, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _request(self, method: str, path: str, *, timeout=None, **kwargs):
        url = f"{self.config.base_url}{path}"
        response = self.session.request(
            method, url, timeout=timeout or self.config.timeout, **kwargs
        )
        logger.info(
            "%s %s -> %s (%.3fs)",
            method, url, response.status_code, response.elapsed.total_seconds(),
        )
        attach_exchange(response)
        return response

    # Users
    @allure.step("GET users list (page={page})")
    def get_users(self, page=1, delay=None, timeout=None):
        params = {"page": page}
        if delay is not None:
            params["delay"] = delay
        return self._request("GET", self.USERS, params=params, timeout=timeout)

    @allure.step("GET user {user_id}")
    def get_user(self, user_id):
        return self._request("GET", f"{self.USERS}/{user_id}")

    @allure.step("POST create user")
    def create_user(self, payload):
        return self._request("POST", self.USERS, json=payload)

    @allure.step("PUT update user {user_id}")
    def update_user(self, user_id, payload):
        return self._request("PUT", f"{self.USERS}/{user_id}", json=payload)

    @allure.step("PATCH user {user_id}")
    def patch_user(self, user_id, payload):
        return self._request("PATCH", f"{self.USERS}/{user_id}", json=payload)

    @allure.step("DELETE user {user_id}")
    def delete_user(self, user_id):
        return self._request("DELETE", f"{self.USERS}/{user_id}")

    # Resources
    @allure.step("GET resources list (page={page})")
    def get_resources(self, page=1):
        return self._request("GET", self.RESOURCES, params={"page": page})

    @allure.step("GET resource {resource_id}")
    def get_resource(self, resource_id):
        return self._request("GET", f"{self.RESOURCES}/{resource_id}")

    # Auth
    @allure.step("POST login")
    def login(self, payload):
        return self._request("POST", self.LOGIN, json=payload)

    @allure.step("POST register")
    def register(self, payload):
        return self._request("POST", self.REGISTER, json=payload)

    def close(self):
        self.session.close()
