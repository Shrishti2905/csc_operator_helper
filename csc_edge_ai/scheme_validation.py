from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str]


_TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
_SCHEMES_PATH = Path(__file__).resolve().parent / "schemes.json"


def _load_template(document: str) -> Dict[str, Any]:
    path = _TEMPLATES_DIR / f"{document}.json"
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _load_schemes() -> Dict[str, Any]:
    if not _SCHEMES_PATH.exists():
        return {}
    with _SCHEMES_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def list_schemes() -> list[str]:
    schemes = _load_schemes()
    return sorted(schemes.keys())


def _match_any(value: str, patterns: list[str]) -> bool:
    for pattern in patterns:
        if re.fullmatch(pattern, value, flags=re.IGNORECASE):
            return True
    return False


def validate_fields(
    document: str,
    fields: Dict[str, str],
    scheme: str | None = None,
) -> ValidationResult:
    template = _load_template(document)
    rules = dict(template.get("validation", {}))

    schemes = _load_schemes()
    if scheme:
        scheme_rules = schemes.get(scheme, {}).get(document, {})
        # Merge scheme rules (scheme overrides template)
        for key, value in scheme_rules.items():
            rules[key] = value
    errors: list[str] = []

    required = rules.get("required", [])
    for key in required:
        if not fields.get(key):
            errors.append(f"Missing required field: {key}")

    patterns = rules.get("patterns", {})
    for key, pats in patterns.items():
        if key not in fields:
            continue
        value = str(fields.get(key, "")).strip()
        if not value:
            continue
        if isinstance(pats, list) and not _match_any(value, pats):
            errors.append(f"Invalid format for: {key}")

    min_len = rules.get("min_length", {})
    for key, n in min_len.items():
        if key not in fields:
            continue
        value = str(fields.get(key, ""))
        if isinstance(n, int) and len(value) < n:
            errors.append(f"{key} is too short")

    return ValidationResult(ok=not errors, errors=errors)
