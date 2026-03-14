from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Mapping

import requests


_CONFIG_PATH = Path(__file__).resolve().parent / "api_config.json"


def _load_config() -> dict:
    if not _CONFIG_PATH.exists():
        return {"mock_mode": True}
    with _CONFIG_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_config(base_url: str, api_key: str, mock_mode: bool, timeout_seconds: float) -> None:
    data = {
        "base_url": base_url.strip(),
        "api_key": api_key.strip(),
        "mock_mode": bool(mock_mode),
        "timeout_seconds": float(timeout_seconds),
    }
    with _CONFIG_PATH.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)


def get_config() -> dict:
    return _load_config()


def sync_logs(logs: Iterable[Mapping]) -> bool:
    config = _load_config()
    if config.get("mock_mode", True):
        for row in logs:
            print(f"[MOCK API] synced log: {row}")
        return True

    base_url = config.get("base_url", "").rstrip("/")
    api_key = config.get("api_key", "")
    timeout = float(config.get("timeout_seconds", 5))
    if not base_url:
        return False

    url = f"{base_url}/sync"
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        resp = requests.post(url, json=list(logs), headers=headers, timeout=timeout)
        return resp.status_code in {200, 201, 204}
    except requests.RequestException:
        return False
