from __future__ import annotations

from pathlib import Path
from typing import Optional


def _load_pytesseract():
    try:
        import pytesseract  # type: ignore
        return pytesseract
    except Exception:
        return None


def _load_pillow():
    try:
        from PIL import Image  # type: ignore
        return Image
    except Exception:
        return None


_PYTESSERACT = _load_pytesseract()
_PIL = _load_pillow()


def ocr_image(image_path: Path, language: str = "eng") -> Optional[str]:
    if not _PYTESSERACT or not _PIL:
        return None

    try:
        img = _PIL.open(image_path)
        text = _PYTESSERACT.image_to_string(img, lang=language)
        return text
    except Exception:
        return None
