import os
from pathlib import Path
from dotenv import load_dotenv, set_key, get_key


APP_DIR = Path.home() / ".repordar"
ENV_PATH = APP_DIR / ".env"
LICENSES_DIR = APP_DIR / "licenses"
LICENSES_FILE = LICENSES_DIR / "licenses.json"

_loaded = False


def _ensure_dirs():
    APP_DIR.mkdir(parents=True, exist_ok=True)
    LICENSES_DIR.mkdir(parents=True, exist_ok=True)


def load_env():
    global _loaded
    if _loaded:
        return
    _ensure_dirs()
    if ENV_PATH.exists():
        load_dotenv(ENV_PATH)
    _loaded = True


def get(key: str, default: str | None = None) -> str | None:
    load_env()
    return os.environ.get(key, default)


def set_env(key: str, value: str):
    _ensure_dirs()
    if not ENV_PATH.exists():
        ENV_PATH.touch()
    set_key(str(ENV_PATH), key, value)
    os.environ[key] = value


def has_env(key: str) -> bool:
    load_env()
    return key in os.environ and bool(os.environ[key])
