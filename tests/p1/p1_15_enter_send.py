
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import time
import ctypes
import psutil
from ctypes import wintypes
from pywinauto import Desktop

REPORT = REPORT_DIR / "p1_15_enter_report.txt"
TEST_TEXT = "DOBBY_P1_SEND_TEST"

u = ctypes.windll.user32
u.SetForegroundWindow.argtypes = [wintypes.HWND]
u.GetForegroundWindow.restype = wintypes.HWND

out = []

try:
    windows = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            if psutil.Process(w.process_id()).name().casefold() in {"gemini", "gemini.exe"}:
                windows.append(w)
        except Exception:
            pass

    if len(windows) != 1:
        raise RuntimeError("GEMINI_WINDOW_NOT_UNIQUE")

    w = windows[0]
    w32 = w
    hwnd = wintypes.HWND(w32.handle)

    u.SetForegroundWindow(hwnd)
    time.sleep(1)

    out.append(f"WINDOW_ACTIVE={w.is_active()}")

    if not w.is_active():
        raise RuntimeError("FOREGROUND_FAILED")

    editors = [
        e for e in w.descendants(control_type="Edit")
        if "ql-editor" in e.element_info.class_name
    ]

    if len(editors) != 1:
        raise RuntimeError("EDITOR_NOT_UNIQUE")

    editor = editors[0]
    editor.set_focus()
    time.sleep(0.5)

    value = editor.iface_value.CurrentValue
    out.append(f"EDITOR_VALUE={value!r}")

    if value.strip() != TEST_TEXT:
        raise RuntimeError("EDITOR_VALUE_MISMATCH")

    if not editor.has_keyboard_focus():
        raise RuntimeError("EDITOR_FOCUS_NOT_CONFIRMED")

    out.append("ENTER_ATTEMPTED=1")
    editor.type_keys("{ENTER}")
    out.append("ENTER_CALL_RETURNED=1")

    time.sleep(3)

    after = editor.iface_value.CurrentValue
    out.append(f"EDITOR_AFTER={after!r}")
    out.append("AUTOMATIC_RETRY=0")
    out.append("RESULT=ENTER_ACTION_RETURNED")

except Exception as exc:
    out.append(f"ERROR={type(exc).__name__}: {exc}")
    out.append("AUTOMATIC_RETRY=0")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
