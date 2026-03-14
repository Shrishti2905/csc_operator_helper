import json
import os
from pathlib import Path

from ocr_engine import ocr_image
from template_mapping import map_fields


def process_document(command: str, document: str | None) -> tuple[str, dict[str, str]] | None:
    if command != "open_form" or not document:
        return None

    doc_path = Path(__file__).resolve().parent / "documents" / f"{document}.jpg"
    if doc_path.exists():
        print(f"Processing document: {doc_path.name}")
        try:
            os.startfile(doc_path)
        except OSError as exc:
            print(f"Could not open document: {exc}")

        text = ocr_image(doc_path, language="eng")
        if not text:
            print("OCR unavailable or failed. Install Tesseract + pytesseract + pillow.")
            return None

        fields = map_fields(document, text)
        extracted_dir = Path(__file__).resolve().parent / "extracted"
        extracted_dir.mkdir(parents=True, exist_ok=True)
        out_path = extracted_dir / f"{document}.json"
        with out_path.open("w", encoding="utf-8") as handle:
            json.dump(fields, handle, ensure_ascii=False, indent=2)

        print(f"Extracted fields saved to: {out_path.name}")
        return document, fields
    else:
        print(f"Document not found: {doc_path.name}")
        return None
