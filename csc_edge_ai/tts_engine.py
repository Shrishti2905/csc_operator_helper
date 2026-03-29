from __future__ import annotations

import subprocess
import sys
from typing import Optional


def _init_engine():
    try:
        import pyttsx3
    except Exception:
        return None

    try:
        engine = pyttsx3.init()
    except Exception:
        return None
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


def _ps_quote(text: str) -> str:
    return text.replace("'", "''")


def _speak_with_powershell(text: str) -> bool:
    if sys.platform != "win32":
        return False

    escaped = _ps_quote(text)
    script = (
        "Add-Type -AssemblyName System.Speech; "
        "$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$speak.Rate = 0; "
        f"$speak.Speak('{escaped}');"
    )
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", script],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except Exception:
        return False


def speak(text: str, language: str = "hi") -> None:
    if not text:
        return

    if _ENGINE:
        try:
            voice_id = _pick_voice(language)
            if voice_id:
                _ENGINE.setProperty("voice", voice_id)

            _ENGINE.say(text)
            _ENGINE.runAndWait()
            return
        except Exception:
            pass

    _speak_with_powershell(text)
