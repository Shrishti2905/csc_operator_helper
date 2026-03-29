import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional
from threading import Event
import sys

import pyaudio
from vosk import KaldiRecognizer, Model


@dataclass(frozen=True)
class SpeechConfig:
    language: str = "en"
    sample_rate: int = 16000
    device_index: Optional[int] = None


def _resolve_model_path(language: str) -> Path:
    base = Path(__file__).resolve().parent / "model"
    lang = language.lower().strip()

    if lang.startswith("hi"):
        candidates = [
            "vosk-model-small-hi-0.22",
            "vosk-model-small-hi",
        ]
    else:
        candidates = [
            "vosk-model-small-en-us-0.15",
            "vosk-model-small-en-us",
        ]

    for name in candidates:
        path = base / name
        if path.exists():
            return path

    raise FileNotFoundError(
        f"Vosk model not found for language '{language}'. "
        f"Looked for: {', '.join(candidates)} in {base}"
    )


def listen_loop(
    on_text: Callable[[str], None],
    config: SpeechConfig,
    stop_event: Optional[Event] = None,
) -> None:
    model_path = _resolve_model_path(config.language)
    model = Model(str(model_path))
    recognizer = KaldiRecognizer(model, config.sample_rate)

    mic = pyaudio.PyAudio()
    stream = mic.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=config.sample_rate,
        input=True,
        frames_per_buffer=8000,
        input_device_index=config.device_index,
    )

    stream.start_stream()
    print("Voice assistant ready. Speak Hindi or English.")

    def _safe_print_user(text: str) -> None:
        try:
            print("User:", text)
        except UnicodeEncodeError:
            safe = text.encode("ascii", errors="backslashreplace").decode("ascii")
            print("User:", safe)

    try:
        while True:
            if stop_event and stop_event.is_set():
                break
            data = stream.read(4000, exception_on_overflow=False)
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip()
                if text:
                    _safe_print_user(text)
                    on_text(text)
    except KeyboardInterrupt:
        print("Stopping voice assistant.")
    finally:
        stream.stop_stream()
        stream.close()
        mic.terminate()


if __name__ == "__main__":
    def _debug_print(t: str) -> None:
        print(f"Captured: {t}")

    listen_loop(_debug_print, SpeechConfig(language="hi"))
