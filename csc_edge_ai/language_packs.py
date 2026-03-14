from dataclasses import dataclass


@dataclass(frozen=True)
class LanguagePack:
    code: str
    display_name: str
    open_form_aadhaar: tuple[str, ...]
    open_form_pan: tuple[str, ...]
    open_form_caste: tuple[str, ...]
    open_form_income: tuple[str, ...]
    sync: tuple[str, ...]
    confirm_open_form: str
    confirm_sync: str
    unknown_command: str


_PACKS = {
    "hi": LanguagePack(
        code="hi",
        display_name="Hindi",
        open_form_aadhaar=("aadhaar", "आधार"),
        open_form_pan=("pan", "पैन"),
        open_form_caste=("caste", "जाति"),
        open_form_income=("income", "आय"),
        sync=("sync", "सिंक"),
        confirm_open_form="ठीक है, फॉर्म खोल रहे हैं।",
        confirm_sync="ठीक है, सिंक कर रहे हैं।",
        unknown_command="माफ़ कीजिए, मैं समझ नहीं पाई।",
    ),
    "en": LanguagePack(
        code="en",
        display_name="English",
        open_form_aadhaar=("aadhaar", "aadhar"),
        open_form_pan=("pan",),
        open_form_caste=("caste",),
        open_form_income=("income",),
        sync=("sync",),
        confirm_open_form="Okay, opening the form.",
        confirm_sync="Okay, syncing now.",
        unknown_command="Sorry, I didn't catch that.",
    ),
    "hi_bhojpuri": LanguagePack(
        code="hi_bhojpuri",
        display_name="Bhojpuri (Beta)",
        open_form_aadhaar=("aadhaar", "आधार", "आधार कार्ड"),
        open_form_pan=("pan", "पैन"),
        open_form_caste=("caste", "जाति", "जाती"),
        open_form_income=("income", "आय", "आय प्रमाण"),
        sync=("sync", "सिंक"),
        confirm_open_form="ठीक बा, फॉर्म खोलत बानी।",
        confirm_sync="ठीक बा, सिंक करत बानी।",
        unknown_command="माफ करीं, समझ में ना आइल।",
    ),
    "hi_marathi": LanguagePack(
        code="hi_marathi",
        display_name="Marathi (Beta)",
        open_form_aadhaar=("aadhaar", "आधार", "आधार कार्ड"),
        open_form_pan=("pan", "पॅन"),
        open_form_caste=("caste", "जात", "जाती"),
        open_form_income=("income", "उत्पन्न"),
        sync=("sync", "सिंक"),
        confirm_open_form="ठीक आहे, फॉर्म उघडत आहे.",
        confirm_sync="ठीक आहे, सिंक करत आहे.",
        unknown_command="माफ करा, मला समजले नाही.",
    ),
    "hi_awadhi": LanguagePack(
        code="hi_awadhi",
        display_name="Awadhi (Beta)",
        open_form_aadhaar=("aadhaar", "आधार", "आधार कार्ड"),
        open_form_pan=("pan", "पैन"),
        open_form_caste=("caste", "जात"),
        open_form_income=("income", "आय"),
        sync=("sync", "सिंक"),
        confirm_open_form="ठीक बा, फॉर्म खोलत हईं.",
        confirm_sync="ठीक बा, सिंक करत हईं.",
        unknown_command="माफ करीं, समुझ नाहीं आईल.",
    ),
}


def get_pack(language: str) -> LanguagePack:
    key = language.lower().strip()
    if key in _PACKS:
        return _PACKS[key]

    if key.startswith("hi"):
        return _PACKS["hi"]
    return _PACKS["en"]


def available_packs() -> list[LanguagePack]:
    return list(_PACKS.values())
