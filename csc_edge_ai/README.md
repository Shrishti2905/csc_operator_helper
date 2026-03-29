# CSC Edge AI Assistant

A voice-first, multilingual assistant designed for CSC-style workflows. It helps open document forms, run OCR, extract fields via templates, and validate results with simple rules.

**Highlights**
- Voice + text command UI (Tkinter)
- Offline speech recognition via Vosk (Hindi/English)
- Multilingual prompts (Hindi, English, Bhojpuri, Marathi, Awadhi)
- Template-based field extraction + validation
- Local log storage (SQLite) with a mock sync flow
- TTS output with a Windows PowerShell fallback

**Quick Start**
1. Create a virtual environment (recommended)
2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app

```bash
python main.py
```

**Documents Folder**
Place sample images in `documents/` with these exact names:
- `aadhaar.jpg`
- `pan.jpg`
- `caste.jpg`
- `income.jpg`

See `documents/README.md` for details.

**Templates**
Templates live in `templates/*.json` and define regex-based fields + validation rules. See `templates/README.md` for the format.

**Notes**
- OCR uses `pytesseract` and requires the Tesseract engine installed on your system.
- Vosk models are expected under `model/`.
- Sync is in mock mode by default (see `api_config.json`).
