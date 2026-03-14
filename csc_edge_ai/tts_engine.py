from __future__ import annotations

from typing import Optional


def _init_engine():
    try:
        import pyttsx3
    except Exception:
        return None

    engine = pyttsx3.init()
    engine.setProperty("rate", 165)
    return engine


_ENGINE = _init_engine()


def _pick_voice(language: str) -> Optional[str]:
    if not _ENGINE:
        return None

    try:
        voices = _ENGINE.getProperty("voices") or []
    except Exception:
        return None

    target = language.lower()
    for v in voices:
        langs = []
        try:
            langs = v.languages or []
        except Exception:
            langs = []

        for lang in langs:
            try:
                lang_str = lang.decode("utf-8") if isinstance(lang, (bytes, bytearray)) else str(lang)
            except Exception:
                lang_str = str(lang)

            if target in lang_str.lower():
                return v.id

    return None


def speak(text: str, language: str = "hi") -> None:
    if not _ENGINE:
        return

    voice_id = _pick_voice(language)
    if voice_id:
        _ENGINE.setProperty("voice", voice_id)

    _ENGINE.say(text)
    _ENGINE.runAndWait()
