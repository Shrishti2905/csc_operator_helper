from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict


_TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


def _load_template(document: str) -> Dict[str, Any]:
    path = _TEMPLATES_DIR / f"{document}.json"
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _extract_by_regex(text: str, patterns: list[str]) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return match.group(0).strip()
    return None


def map_fields(document: str, text: str) -> Dict[str, str]:
    template = _load_template(document)
    fields = template.get("fields", {})
    results: Dict[str, str] = {}

    for field, patterns in fields.items():
        if not isinstance(patterns, list):
            continue
        value = _extract_by_regex(text, patterns)
        if value:
            results[field] = value

    return results
