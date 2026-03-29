from __future__ import annotations

from pathlib import Path
from typing import Optional

from ocr_engine import ocr_image
from template_mapping import map_fields

_DOCS_DIR = Path(__file__).resolve().parent / "documents"


def _load_cv2():
    try:
        import cv2  # type: ignore
        return cv2
    except Exception:
        return None


def _show_image(path: Path) -> None:
    cv2 = _load_cv2()
    if not cv2:
        return

    img = cv2.imread(str(path))
    if img is None:
        print("Document not found")
        return

    cv2.imshow("Document Viewer", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def process_document(
    command_or_path: str,
    document: Optional[str] = None,
) -> Optional[tuple[str, dict[str, str]]]:
    if document is None:
        path = Path(command_or_path)
        if not path.exists():
            candidate = _DOCS_DIR / command_or_path
            path = candidate if candidate.exists() else path
        if not path.exists():
            print("Document not found")
            return None
        _show_image(path)
        return None

    if command_or_path != "open_form":
        return None

    doc = document.strip().lower()
    if not doc:
        return None

    image_path = _DOCS_DIR / f"{doc}.jpg"
    if not image_path.exists():
        print("Document not found")
        return None

    _show_image(image_path)
    text = ocr_image(image_path, language="eng") or ""
    fields = map_fields(doc, text) if text else {}
    return doc, fields
