
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import time
import ctypes
import psutil
from ctypes import wintypes
from pywinauto import Desktop

REPORT = REPORT_DIR / "p1_17_chatgpt_send_report.txt"
TEXT = "DOBBY_P1_CHATGPT_SEND_TEST"

u = ctypes.windll.user32
u.SetForegroundWindow.argtypes = [wintypes.HWND]
u.GetForegroundWindow.restype = wintypes.HWND

out = []
enter_attempted = False

try:
    targets = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            name = psutil.Process(w.process_id()).name().casefold()
            if name in {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}:
                targets.append(w)
        except Exception:
            pass

    out.append(f"WINDOW_COUNT={len(targets)}")

    if len(targets) != 1:
        raise RuntimeError("CHATGPT_WINDOW_NOT_UNIQUE")

    w = targets[0]

    u.SetForegroundWindow(w.handle)
    time.sleep(1)

    out.append(f"WINDOW_ACTIVE={w.is_active()}")

    if not w.is_active():
        raise RuntimeError("WINDOW_NOT_ACTIVE")

    editors = [
        e for e in w.descendants(control_type="Edit")
        if "ProseMirror" in e.element_info.class_name
    ]

    out.append(f"EDITOR_COUNT={len(editors)}")

    if len(editors) != 1:
        raise RuntimeError("PROSEMIRROR_EDITOR_NOT_UNIQUE")

    editor = editors[0]
    editor.set_focus()
    time.sleep(0.5)

    before = editor.iface_value.CurrentValue
    out.append(f"BEFORE={before!r}")

    if before.strip() != "ChatGPT'ye sor":
        raise RuntimeError("EDITOR_NOT_EMPTY")

    editor.type_keys(TEXT, with_spaces=True)
    time.sleep(1)

    value = editor.iface_value.CurrentValue
    out.append(f"AFTER_TYPING={value!r}")

    if TEXT not in value:
        raise RuntimeError("INPUT_VERIFICATION_FAILED")

    if not w.is_active():
        raise RuntimeError("WINDOW_LOST_FOCUS")

    editor.set_focus()
    time.sleep(0.3)

    if not editor.has_keyboard_focus():
        raise RuntimeError("EDITOR_FOCUS_FAILED")

    enter_attempted = True
    out.append("ENTER_ATTEMPTED=1")

    editor.type_keys("{ENTER}")

    out.append("ENTER_CALL_RETURNED=1")

    time.sleep(3)

    after = editor.iface_value.CurrentValue
    out.append(f"EDITOR_AFTER_SEND={after!r}")
    out.append("AUTOMATIC_RETRY=0")
    out.append("RESULT=SEND_ACTION_RETURNED")

except Exception as exc:
    out.append(f"ERROR={type(exc).__name__}: {exc}")
    out.append(f"ENTER_ATTEMPTED={int(enter_attempted)}")
    out.append("AUTOMATIC_RETRY=0")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
