import requests

from datetime import datetime, timedelta, timezone


def assert_status(response: requests.Response, expected: int) -> None:
    assert response.status_code == expected, (
        f"Expected status {expected}, got {response.status_code}. "
        f"Body: {response.text[:500]!r}"
    )


def assert_error(response: requests.Response, status: int = 400, message: str | None = None) -> None:
    assert_status(response, status)
    body = response.json()
    assert isinstance(body.get("error"), str) and body["error"], (
        f"Response has no non-empty 'error' field: {body}"
    )
    if message is not None:
        assert body["error"] == message


def parse_iso8601(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def assert_recent(value: str, tolerance: timedelta = timedelta(minutes=10)) -> None:
    timestamp = parse_iso8601(value)
    assert timestamp.tzinfo is not None, f"Timestamp without timezone: {value}"
    delta = abs(datetime.now(timezone.utc) - timestamp)
    assert delta <= tolerance, f"Timestamp {value} differs from now by {delta}"