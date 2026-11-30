import pytest

CREATE_USER_PAYLOAD = {
    "name": "John Doe",
    "job": "QA Engineer",
}


UPDATE_USER_PAYLOAD = {
    "name": "John Doe",
    "job": "Senior QA Engineer",
}


PATCH_USER_PAYLOAD = {
    "job": "Lead QA Engineer",
}


LOGIN_PAYLOAD = {
    "email": "eve.holt@reqres.in",
    "password": "cityslicka",
}


REGISTER_PAYLOAD = {
    "email": "eve.holt@reqres.in",
    "password": "pistol",
}

# User IDs
EXISTING_USER_IDS = [1, 2, 3, 4, 5, 6]

# NON_EXISTING_USER_IDS = [0, 23, 999]
NON_EXISTING_USER_IDS = [
    pytest.param(0, id="zero"),
    pytest.param(23, id="just-above-range"),
    pytest.param(999, id="large"),
    pytest.param(-1, id="negative"),
    pytest.param("abc", id="non-numeric"),
]

# Pagination
VALID_PAGE_NUMBERS = [1, 2]

# INVALID_PAGE_NUMBERS = [0, -1, 999]
INVALID_PAGE_NUMBERS = [
    pytest.param(0, id="page-zero"),
    pytest.param(-1, id="page-negative"),
    pytest.param(999, id="page-out-of-range"),
]

# User mutation payloads
CREATE_USER_PAYLOADS = [
    pytest.param(
        {
            "name": "John Doe",
            "job": "QA Engineer"
        }, id="qa-engineer"
    ),
    pytest.param(
        {
            "name": "Jane Smith",
            "job": "Automation Engineer"
        }, id="automation-engineer",
    ),
    pytest.param(
        {
            "name": "Zoë Müller",
            "job": "QC"
        }, id="unicode"),
]

UPDATE_USER_PAYLOADS = [
    pytest.param(
        {
            "name": "John Doe",
            "job": "Senior QA Engineer"
        }, id="senior-qa-engineer"
    ),
    pytest.param(
        {
            "name": "Jane Smith",
            "job": "Senior Automation Engineer"
        }, id="senior-automation-engineer",
    ),
]

PATCH_USER_PAYLOADS = [
    pytest.param(
        {
            "job": "Lead QA Engineer"
        }, id="lead-qa-engineer"
    ),
    pytest.param(
        {
            "job": "QA Automation Lead"
        }, id="qa-automation-lead"
    ),
]

LOGIN_INVALID_CASES = [
    pytest.param({"email": "eve.holt@reqres.in"}, "Missing password", id="missing-password"),
    pytest.param({"password": "cityslicka"}, "Missing email or username", id="missing-email"),
    pytest.param({}, "Missing email or username", id="empty-payload"),
    pytest.param(
        {"email": "nobody@unknown.example", "password": "x"},
        "user not found",
        id="unknown-user",
    ),
]

REGISTER_INVALID_CASES = [
    pytest.param({"email": "eve.holt@reqres.in"}, "Missing password", id="missing-password"),
    pytest.param({"password": "pistol"}, "Missing email or username", id="missing-email"),
    pytest.param({}, "Missing email or username", id="empty-payload"),
    pytest.param(
        {"email": "nobody@unknown.example", "password": "pistol"},
        "Note: Only defined users succeed registration",
        id="undefined-user",
    ),
]

# Resources
EXISTING_RESOURCE_IDS = [1, 2, 3, 4, 5, 6]
NON_EXISTING_RESOURCE_IDS = [0, 23, 999]
