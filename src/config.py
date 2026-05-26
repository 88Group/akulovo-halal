from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


def _bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "да"}


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    return int(raw)


@dataclass(frozen=True)
class Settings:
    dry_run: bool
    headless: bool
    stop_before_submit: bool
    yandex_login: str
    yandex_password: str
    chrome_user_data_dir: str
    chrome_profile: str
    yandex_geocoder_api_key: str
    browser_timeout_ms: int
    slow_mo_ms: int


def load_settings(project_root: Path | None = None) -> Settings:
    if load_dotenv is not None:
        env_path = (project_root or Path.cwd()) / ".env"
        load_dotenv(env_path if env_path.exists() else None)

    return Settings(
        dry_run=_bool_env("DRY_RUN", True),
        headless=_bool_env("HEADLESS", False),
        stop_before_submit=_bool_env("STOP_BEFORE_SUBMIT", True),
        yandex_login=os.getenv("YANDEX_LOGIN", ""),
        yandex_password=os.getenv("YANDEX_PASSWORD", ""),
        chrome_user_data_dir=os.getenv("CHROME_USER_DATA_DIR", ""),
        chrome_profile=os.getenv("CHROME_PROFILE", "Default"),
        yandex_geocoder_api_key=os.getenv("YANDEX_GEOCODER_API_KEY", ""),
        browser_timeout_ms=_int_env("BROWSER_TIMEOUT_MS", 60000),
        slow_mo_ms=_int_env("SLOW_MO_MS", 300),
    )
