from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

_CONFIG_PATH = Path(__file__).resolve().parent / "api_config.json"

_DEFAULT_CONFIG: dict[str, Any] = {
    "base_url": "https://example.gov.api",
    "api_key": "DEMO_KEY",
    "mock_mode": True,
    "timeout_seconds": 5,
}


def _merge_config(data: dict[str, Any]) -> dict[str, Any]:
    merged = dict(_DEFAULT_CONFIG)
    for key, value in data.items():
        merged[key] = value
    return merged


def get_config() -> dict[str, Any]:
    if not _CONFIG_PATH.exists():
        return dict(_DEFAULT_CONFIG)
    try:
        raw = _CONFIG_PATH.read_text(encoding="utf-8")
        data = json.loads(raw)
        if isinstance(data, dict):
            return _merge_config(data)
    except Exception:
        pass
    return dict(_DEFAULT_CONFIG)


def save_config(base_url: str, api_key: str, mock_mode: bool, timeout_seconds: float) -> None:
    payload = {
        "base_url": str(base_url),
        "api_key": str(api_key),
        "mock_mode": bool(mock_mode),
        "timeout_seconds": float(timeout_seconds),
    }
    _CONFIG_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def sync_logs(rows: Iterable[tuple[int, str, str, str]]) -> bool:
    items = list(rows)
    if not items:
        return True

    config = get_config()
    if config.get("mock_mode", True):
        print(f"Mock sync: {len(items)} log(s)")
        return True

    base_url = str(config.get("base_url", ""))
    print(f"Sync skipped (no API client). Base URL: {base_url}")
    return True
