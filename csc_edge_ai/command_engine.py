from typing import Optional, Tuple

from language_packs import get_pack


def interpret_command(text: str, language: str = "hi") -> Tuple[Optional[str], Optional[str]]:
    t = text.lower()

    pack = get_pack(language)

    for keyword in pack.open_form_aadhaar:
        if keyword in t:
            return "open_form", "aadhaar"
    for keyword in pack.open_form_pan:
        if keyword in t:
            return "open_form", "pan"
    for keyword in pack.open_form_caste:
        if keyword in t:
            return "open_form", "caste"
    for keyword in pack.open_form_income:
        if keyword in t:
            return "open_form", "income"

    for keyword in pack.sync:
        if keyword in t:
            return "sync", None

    return None, None
