
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import time
import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p1_15_send_final_report.txt"
TEST_TEXT = "DOBBY_P1_SEND_TEST"

out = []

try:
    windows = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            if psutil.Process(w.process_id()).name().casefold() in {"gemini", "gemini.exe"}:
                windows.append(w)
        except Exception:
            pass

    out.append(f"WINDOW_COUNT={len(windows)}")

    if len(windows) != 1:
        raise RuntimeError("GEMINI_WINDOW_NOT_UNIQUE")

    w = windows[0]
    if not w.is_active():
        raise RuntimeError("GEMINI_NOT_ACTIVE")

    editors = [
        e for e in w.descendants(control_type="Edit")
        if "ql-editor" in e.element_info.class_name
    ]

    if len(editors) != 1:
        raise RuntimeError("EDITOR_NOT_UNIQUE")

    editor = editors[0]
    value = editor.iface_value.CurrentValue
    out.append(f"EDITOR_VALUE={value!r}")

    if value.strip() != TEST_TEXT:
        raise RuntimeError("EDITOR_VALUE_MISMATCH")

    wrappers = [
        c for c in w.descendants(control_type="Group")
        if "trailing-actions-wrapper" in c.element_info.class_name
    ]

    if len(wrappers) != 1:
        raise RuntimeError("SEND_WRAPPER_NOT_UNIQUE")

    groups = [
        c for c in wrappers[0].descendants(control_type="Group")
        if "send-button" in c.element_info.class_name.split()
    ]

    if len(groups) != 1:
        raise RuntimeError("SEND_GROUP_NOT_UNIQUE")

    buttons = [
        b for b in groups[0].descendants(control_type="Button")
        if b.element_info.name == "Mesaj gönder"
    ]

    if len(buttons) != 1:
        raise RuntimeError("SEND_BUTTON_NOT_UNIQUE")

    button = buttons[0]

    out.append(f"BUTTON_ENABLED={button.is_enabled()}")
    out.append(f"BUTTON_OFFSCREEN={button.element_info.is_offscreen}")

    if not button.is_enabled() or button.element_info.is_offscreen:
        raise RuntimeError("SEND_BUTTON_NOT_READY")

    invoke = button.iface_invoke
    out.append("INVOKE_PATTERN=1")

    out.append("SEND_ATTEMPTED=1")
    invoke.Invoke()
    out.append("INVOKE_RETURNED=1")

    time.sleep(2)

    out.append(f"EDITOR_AFTER={editor.iface_value.CurrentValue!r}")
    out.append("AUTOMATIC_RETRY=0")
    out.append("RESULT=SEND_ACTION_RETURNED")

except Exception as exc:
    out.append(f"ERROR={type(exc).__name__}: {exc}")
    out.append("AUTOMATIC_RETRY=0")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
