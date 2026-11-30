import os

from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

DEFAULT_BASE_URL = "https://reqres.in"
DEFAULT_TIMEOUT = 10.0


@dataclass(frozen=True)
class Settings:
    base_url: str
    api_key: str | None
    timeout: float


def load_settings() -> Settings:
    return Settings(
        base_url=os.getenv("REQRES_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
        api_key=os.getenv("REQRES_API_KEY") or None,
        timeout=float(os.getenv("REQRES_TIMEOUT", DEFAULT_TIMEOUT)),
    )

settings = load_settings()