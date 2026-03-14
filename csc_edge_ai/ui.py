import json
import threading
import queue
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional
import tkinter as tk
from tkinter import ttk

from command_engine import interpret_command
from database import save_log
from document_processor import process_document
from network_manager import internet_available
from speech_engine import SpeechConfig, listen_loop
from sync_manager import sync_pending
from language_packs import available_packs, get_pack
from tts_engine import speak
from api_client import get_config, save_config
from scheme_validation import validate_fields, list_schemes


def _handle_text(
    text: str,
    language: str,
    speak_confirm: bool,
    on_fields: Optional[Callable[[str, dict[str, str]], None]],
) -> None:
    command, document = interpret_command(text, language=language)
    pack = get_pack(language)

    if not command:
        if speak_confirm:
            speak(pack.unknown_command, language=language)
        return

    result = process_document(command, document)
    save_log(command, document or "")

    if internet_available():
        sync_pending()

    if result and on_fields:
        doc_name, fields = result
        on_fields(doc_name, fields)

    if not speak_confirm:
        return

    if command == "open_form":
        speak(pack.confirm_open_form, language=language)
    elif command == "sync":
        speak(pack.confirm_sync, language=language)


def run_ui() -> None:
    root = tk.Tk()
    root.title("CSC Edge AI Assistant")
    root.geometry("720x520")
    root.deiconify()
    root.lift()
    root.attributes("-topmost", True)
    root.after(300, lambda: root.attributes("-topmost", False))

    main = ttk.Frame(root, padding=12)
    main.pack(fill=tk.BOTH, expand=True)

    splitter = ttk.Panedwindow(main, orient=tk.HORIZONTAL)
    splitter.pack(fill=tk.BOTH, expand=True)

    chat_frame = ttk.Frame(splitter)
    fields_frame = ttk.Frame(splitter)
    splitter.add(chat_frame, weight=3)
    splitter.add(fields_frame, weight=2)

    output = tk.Text(chat_frame, height=20, wrap=tk.WORD, state=tk.DISABLED)
    output.pack(fill=tk.BOTH, expand=True)

    fields_label = ttk.Label(fields_frame, text="Extracted Fields (Form View)")
    fields_label.pack(anchor=tk.W)
    form_canvas = tk.Canvas(fields_frame, borderwidth=0, highlightthickness=0)
    form_scroll = ttk.Scrollbar(fields_frame, orient="vertical", command=form_canvas.yview)
    form_container = ttk.Frame(form_canvas)
    form_container.bind(
        "<Configure>",
        lambda _e: form_canvas.configure(scrollregion=form_canvas.bbox("all")),
    )
    form_canvas.create_window((0, 0), window=form_container, anchor="nw")
    form_canvas.configure(yscrollcommand=form_scroll.set)
    form_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    form_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    fields_btn_row = ttk.Frame(fields_frame)
    fields_btn_row.pack(fill=tk.X, pady=(6, 0))
    save_fields_btn = ttk.Button(fields_btn_row, text="Save Fields")
    save_fields_btn.pack(side=tk.LEFT)

    entry_frame = ttk.Frame(main)
    entry_frame.pack(fill=tk.X, pady=(10, 0))

    entry = ttk.Entry(entry_frame)
    entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

    send_btn = ttk.Button(entry_frame, text="Send")
    send_btn.pack(side=tk.LEFT, padx=(8, 0))

    controls = ttk.Frame(main)
    controls.pack(fill=tk.X, pady=(10, 0))

    lang_label = ttk.Label(controls, text="Language:")
    lang_label.pack(side=tk.LEFT)

    packs = available_packs()
    lang_names = [p.display_name for p in packs]
    lang_codes = {p.display_name: p.code for p in packs}

    lang_box = ttk.Combobox(controls, values=lang_names, state="readonly", width=16)
    lang_box.current(0)
    lang_box.pack(side=tk.LEFT, padx=(6, 12))

    tts_var = tk.BooleanVar(value=True)
    tts_check = ttk.Checkbutton(controls, text="Voice Confirm", variable=tts_var)
    tts_check.pack(side=tk.LEFT, padx=(0, 12))

    start_btn = ttk.Button(controls, text="Start Voice")
    start_btn.pack(side=tk.LEFT)

    stop_btn = ttk.Button(controls, text="Stop Voice", state=tk.DISABLED)
    stop_btn.pack(side=tk.LEFT, padx=(8, 0))

    sync_btn = ttk.Button(controls, text="Sync Now")
    sync_btn.pack(side=tk.LEFT, padx=(8, 0))

    status = ttk.Label(main, text="Status: Idle")
    status.pack(anchor=tk.W, pady=(10, 0))

    validation_label = ttk.Label(main, text="Validation: Not checked")
    validation_label.pack(anchor=tk.W, pady=(4, 0))

    config_frame = ttk.LabelFrame(main, text="API Config")
    config_frame.pack(fill=tk.X, pady=(10, 0))

    cfg = get_config()
    base_url_var = tk.StringVar(value=str(cfg.get("base_url", "")))
    api_key_var = tk.StringVar(value=str(cfg.get("api_key", "")))
    mock_var = tk.BooleanVar(value=bool(cfg.get("mock_mode", True)))
    timeout_var = tk.StringVar(value=str(cfg.get("timeout_seconds", 5)))

    ttk.Label(config_frame, text="Base URL").pack(side=tk.LEFT)
    base_entry = ttk.Entry(config_frame, textvariable=base_url_var, width=28)
    base_entry.pack(side=tk.LEFT, padx=(6, 12))

    ttk.Label(config_frame, text="API Key").pack(side=tk.LEFT)
    key_entry = ttk.Entry(config_frame, textvariable=api_key_var, width=20)
    key_entry.pack(side=tk.LEFT, padx=(6, 12))

    mock_check = ttk.Checkbutton(config_frame, text="Mock Mode", variable=mock_var)
    mock_check.pack(side=tk.LEFT, padx=(0, 12))

    ttk.Label(config_frame, text="Timeout").pack(side=tk.LEFT)
    timeout_entry = ttk.Entry(config_frame, textvariable=timeout_var, width=6)
    timeout_entry.pack(side=tk.LEFT, padx=(6, 12))

    save_btn = ttk.Button(config_frame, text="Save Config")
    save_btn.pack(side=tk.LEFT)

    scheme_frame = ttk.Frame(main)
    scheme_frame.pack(fill=tk.X, pady=(6, 0))

    ttk.Label(scheme_frame, text="Scheme:").pack(side=tk.LEFT)
    scheme_list = list_schemes()
    scheme_box = ttk.Combobox(scheme_frame, values=scheme_list, state="readonly", width=20)
    if scheme_list:
        scheme_box.current(0)
    scheme_box.pack(side=tk.LEFT, padx=(6, 12))

    template_frame = ttk.LabelFrame(main, text="Template Editor")
    template_frame.pack(fill=tk.BOTH, expand=False, pady=(10, 0))

    templates_dir = Path(__file__).resolve().parent / "templates"
    template_files = sorted([p.stem for p in templates_dir.glob("*.json")])
    if not template_files:
        template_files = ["aadhaar", "pan", "caste", "income"]

    template_select = ttk.Combobox(
        template_frame, values=template_files, state="readonly", width=16
    )
    template_select.current(0)
    template_select.pack(side=tk.LEFT, padx=(0, 8))

    template_text = tk.Text(template_frame, height=8, wrap=tk.NONE)
    template_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    template_btns = ttk.Frame(template_frame)
    template_btns.pack(side=tk.LEFT, padx=(8, 0))
    load_template_btn = ttk.Button(template_btns, text="Load")
    load_template_btn.pack(fill=tk.X)
    save_template_btn = ttk.Button(template_btns, text="Save")
    save_template_btn.pack(fill=tk.X, pady=(6, 0))

    message_q: "queue.Queue[str]" = queue.Queue()
    stop_event = threading.Event()
    voice_thread: list[threading.Thread | None] = [None]
    log_path = Path(__file__).resolve().parent / "chat_history.log"
    current_doc: list[str | None] = [None]
    current_fields: dict[str, str] = {}
    field_entries: dict[str, tk.Entry] = {}

    def _log(text: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(f"[{timestamp}] {text}\n")

    def _append(text: str) -> None:
        output.config(state=tk.NORMAL)
        output.insert(tk.END, text + "\n")
        output.see(tk.END)
        output.config(state=tk.DISABLED)
        _log(text)

    def _render_form(fields: dict[str, str]) -> None:
        for child in list(form_container.winfo_children()):
            child.destroy()
        field_entries.clear()

        if not fields:
            ttk.Label(form_container, text="No fields extracted yet.").pack(anchor=tk.W)
            return

        for key, value in fields.items():
            row = ttk.Frame(form_container)
            row.pack(fill=tk.X, pady=2)
            ttk.Label(row, text=key, width=18).pack(side=tk.LEFT)
            entry = ttk.Entry(row)
            entry.insert(0, str(value))
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
            field_entries[key] = entry

    def _show_fields(doc_name: str, fields: dict[str, str]) -> None:
        current_doc[0] = doc_name
        current_fields.clear()
        current_fields.update(fields)
        _render_form(fields)

    def _drain_queue() -> None:
        try:
            while True:
                msg = message_q.get_nowait()
                _append(msg)
        except queue.Empty:
            pass
        root.after(100, _drain_queue)

    def _on_text(text: str) -> None:
        message_q.put(f"User (voice): {text}")
        lang = lang_codes.get(lang_box.get(), "hi")
        _handle_text(text, lang, tts_var.get(), _show_fields)

    def _send_text() -> None:
        text = entry.get().strip()
        if not text:
            return
        entry.delete(0, tk.END)
        message_q.put(f"User (chat): {text}")
        lang = lang_codes.get(lang_box.get(), "hi")
        _handle_text(text, lang, tts_var.get(), _show_fields)

    def _save_fields() -> None:
        doc = current_doc[0]
        if not doc:
            _append("System: No extracted fields to save yet.")
            return
        if not field_entries:
            _append("System: No fields to save.")
            return
        data = {key: entry.get().strip() for key, entry in field_entries.items()}
        scheme = scheme_box.get().strip() or None
        result = validate_fields(doc, data, scheme=scheme)
        if result.ok:
            validation_label.config(text="Validation: OK")
        else:
            validation_label.config(text="Validation: " + "; ".join(result.errors))
        extracted_dir = Path(__file__).resolve().parent / "extracted"
        extracted_dir.mkdir(parents=True, exist_ok=True)
        out_path = extracted_dir / f"{doc}.json"
        with out_path.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
        _append(f"System: Saved fields to {out_path.name}.")

    def _start_voice() -> None:
        if voice_thread[0] and voice_thread[0].is_alive():
            return
        stop_event.clear()
        status.config(text="Status: Listening")
        start_btn.config(state=tk.DISABLED)
        stop_btn.config(state=tk.NORMAL)

        def _run() -> None:
            lang = lang_codes.get(lang_box.get(), "hi")
            config = SpeechConfig(language=lang)
            listen_loop(_on_text, config, stop_event=stop_event)

        t = threading.Thread(target=_run, daemon=True)
        voice_thread[0] = t
        t.start()

    def _stop_voice() -> None:
        stop_event.set()
        status.config(text="Status: Idle")
        start_btn.config(state=tk.NORMAL)
        stop_btn.config(state=tk.DISABLED)

    def _save_config() -> None:
        try:
            timeout = float(timeout_var.get())
        except ValueError:
            timeout = 5.0
        save_config(base_url_var.get(), api_key_var.get(), mock_var.get(), timeout)
        _append("System: API config saved.")

    def _sync_now() -> None:
        sync_pending()
        _append("System: Sync triggered.")

    def _load_template() -> None:
        name = template_select.get().strip()
        path = templates_dir / f"{name}.json"
        if not path.exists():
            template_text.delete("1.0", tk.END)
            template_text.insert(tk.END, "{}")
            return
        template_text.delete("1.0", tk.END)
        template_text.insert(tk.END, path.read_text(encoding="utf-8"))

    def _save_template() -> None:
        name = template_select.get().strip()
        path = templates_dir / f"{name}.json"
        try:
            data = json.loads(template_text.get("1.0", tk.END).strip() or "{}")
        except json.JSONDecodeError:
            _append("System: Invalid JSON in template editor.")
            return
        templates_dir.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
        _append(f"System: Template saved to {path.name}.")

    def _on_close() -> None:
        stop_event.set()
        root.destroy()

    send_btn.config(command=_send_text)
    start_btn.config(command=_start_voice)
    stop_btn.config(command=_stop_voice)
    sync_btn.config(command=_sync_now)
    save_btn.config(command=_save_config)
    save_fields_btn.config(command=_save_fields)
    load_template_btn.config(command=_load_template)
    save_template_btn.config(command=_save_template)
    entry.bind("<Return>", lambda _e: _send_text())
    root.protocol("WM_DELETE_WINDOW", _on_close)

    _load_template()
    _drain_queue()
    root.mainloop()


if __name__ == "__main__":
    run_ui()
