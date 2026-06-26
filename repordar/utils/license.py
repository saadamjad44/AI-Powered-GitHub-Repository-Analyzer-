import json
import uuid
from datetime import datetime
from pathlib import Path
from repordar.utils.config import LICENSES_FILE


def _ensure_file():
    LICENSES_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not LICENSES_FILE.exists():
        LICENSES_FILE.write_text(json.dumps({"licenses": []}, indent=2))


def _read_licenses() -> dict:
    _ensure_file()
    try:
        return json.loads(LICENSES_FILE.read_text())
    except json.JSONDecodeError:
        return {"licenses": []}


def _write_licenses(data: dict):
    LICENSES_FILE.write_text(json.dumps(data, indent=2))


def generate_license_key() -> str:
    return str(uuid.uuid4())


def register_license(key: str, owner: str = "user") -> bool:
    data = _read_licenses()
    for lic in data["licenses"]:
        if lic["key"] == key:
            return False
    data["licenses"].append({
        "key": key,
        "owner": owner,
        "activated_at": datetime.now().isoformat(),
        "active": True,
    })
    _write_licenses(data)
    return True


def validate_license(key: str) -> bool:
    data = _read_licenses()
    for lic in data["licenses"]:
        if lic["key"] == key and lic.get("active", False):
            return True
    return False


def is_licensed() -> bool:
    from repordar.utils.config import get
    key = get("REPORADAR_LICENSE_KEY")
    if not key:
        return False
    return validate_license(key)


def deactivate_license(key: str) -> bool:
    data = _read_licenses()
    for lic in data["licenses"]:
        if lic["key"] == key:
            lic["active"] = False
            _write_licenses(data)
            return True
    return False


def list_licenses() -> list[dict]:
    data = _read_licenses()
    return data["licenses"]
