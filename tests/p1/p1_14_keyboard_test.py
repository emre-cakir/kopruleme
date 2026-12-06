
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import time
import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p1_14_keyboard_report.txt"
TEST_TEXT = "DOBBY_P1_14_FOCUS_TEST"

def run():
    lines = []
    windows = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            if psutil.Process(w.process_id()).name().casefold() in {"gemini", "gemini.exe"}:
                windows.append(w)
        except Exception:
            pass

    lines.append(f"WINDOW_COUNT={len(windows)}")

    if len(windows) != 1:
        lines.append("RESULT=ABORT")
        return lines

    w = windows[0]
    editors = [
        e for e in w.descendants(control_type="Edit")
        if "ql-editor" in e.element_info.class_name
    ]

    lines.append(f"EDITOR_COUNT={len(editors)}")

    if len(editors) != 1:
        lines.append("RESULT=ABORT")
        return lines

    editor = editors[0]
    before = editor.iface_value.CurrentValue
    lines.append(f"VALUE_BEFORE={before!r}")

    if before.strip() != "Gemini'a sorun":
        lines.append("RESULT=ABORT_EDITOR_NOT_EMPTY")
        return lines

    editor.set_focus()
    time.sleep(1)

    if not w.is_active():
        lines.append("RESULT=ABORT_WINDOW_NOT_ACTIVE")
        return lines

    editor.type_keys(TEST_TEXT, with_spaces=True)
    time.sleep(1)

    value = editor.iface_value.CurrentValue
    lines.append(f"VALUE_AFTER={value!r}")
    lines.append(f"INPUT_VERIFIED={int(TEST_TEXT in value)}")
    lines.append("MESSAGE_SENT=0")
    lines.append("ENTER_PRESSED=0")

    if TEST_TEXT in value:
        lines.append("RESULT=PASS")
    else:
        lines.append("RESULT=FAIL")

    return lines

try:
    result = run()
except Exception as exc:
    result = [f"ERROR={type(exc).__name__}: {exc}", "MESSAGE_SENT=0"]

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(result) + "\n")
