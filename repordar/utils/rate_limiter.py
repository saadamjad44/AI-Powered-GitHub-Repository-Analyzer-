import json
import time
from pathlib import Path
from datetime import datetime, date
from repordar.utils.config import APP_DIR


COUNTER_FILE = APP_DIR / "usage_counter.json"


def _read_counter() -> dict:
    if COUNTER_FILE.exists():
        try:
            data = json.loads(COUNTER_FILE.read_text())
            if data.get("date") == str(date.today()):
                return data
        except (json.JSONDecodeError, KeyError):
            pass
    return {"date": str(date.today()), "count": 0}


def _write_counter(data: dict):
    COUNTER_FILE.parent.mkdir(parents=True, exist_ok=True)
    COUNTER_FILE.write_text(json.dumps(data, indent=2))


def get_daily_usage() -> int:
    data = _read_counter()
    return data["count"]


def increment_usage():
    data = _read_counter()
    data["count"] += 1
    _write_counter(data)


def check_free_limit(max_free: int = 3) -> bool:
    return get_daily_usage() < max_free
