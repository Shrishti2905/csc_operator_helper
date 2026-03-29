from __future__ import annotations

from typing import Optional

from database import save_log
from document_processor import process_document
from language_packs import get_pack


def interpret_command(text: str, language: str = "hi") -> tuple[Optional[str], Optional[str]]:
    normalized = text.lower().strip()
    pack = get_pack(language)

    def _matches(candidates: tuple[str, ...]) -> bool:
        return any(token in normalized for token in candidates)

    if _matches(pack.sync):
        return "sync", None
    if _matches(pack.open_form_aadhaar):
        return "open_form", "aadhaar"
    if _matches(pack.open_form_pan):
        return "open_form", "pan"
    if _matches(pack.open_form_caste):
        return "open_form", "caste"
    if _matches(pack.open_form_income):
        return "open_form", "income"

    return None, None


def run_command(text: str, language: str = "hi") -> None:
    command, document = interpret_command(text, language=language)

    if not command:
        print("Command not recognized")
        return

    if command == "open_form":
        process_document(command, document)
        save_log(command, document or "")
        return

    if command == "sync":
        save_log(command, "")
