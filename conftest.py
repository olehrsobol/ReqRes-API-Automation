import pytest

from endpoints.reqres_client import ReqResClient
from utils.config import settings


def pytest_report_header(config):
    key_state = "set" if settings.api_key else "NOT SET (ReqRes may reject requests)"
    return f"ReqRes base URL: {settings.base_url} | API key: {key_state}"


def pytest_collection_modifyitems(items):
    epic = pytest.mark.allure_label("ReqRes API", label_type="epic")
    for item in items:
        item.add_marker(epic)


@pytest.fixture(scope="session")
def reqres_client():
    client = ReqResClient()

    yield client

    client.close()