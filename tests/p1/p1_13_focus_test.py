
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import time
import ctypes
import psutil
from ctypes import wintypes
from pywinauto import Desktop

REPORT = REPORT_DIR / "p1_13_focus_report.txt"

def main():
    lines = []

    windows = Desktop(backend="uia").windows(visible_only=True)
    targets = []

    for w in windows:
        try:
            if psutil.Process(w.process_id()).name().casefold() in {"gemini", "gemini.exe"}:
                targets.append(w)
        except Exception:
            pass

    lines.append(f"GEMINI_WINDOW_COUNT={len(targets)}")

    if len(targets) != 1:
        lines.append("RESULT=ABORT")
        return lines

    w = targets[0]
    editors = [
        e for e in w.descendants(control_type="Edit")
        if "ql-editor" in e.element_info.class_name
    ]

    lines.append(f"EDITOR_COUNT={len(editors)}")

    if len(editors) != 1:
        lines.append("RESULT=ABORT")
        return lines

    editor = editors[0]

    lines.append(f"BEFORE_ACTIVE={w.is_active()}")
    lines.append(f"BEFORE_FOCUSED={editor.has_keyboard_focus()}")

    editor.set_focus()
    time.sleep(1)

    lines.append(f"AFTER_ACTIVE={w.is_active()}")
    lines.append(f"AFTER_FOCUSED={editor.has_keyboard_focus()}")

    u = ctypes.windll.user32
    u.GetForegroundWindow.restype = wintypes.HWND
    u.GetWindowThreadProcessId.argtypes = [
        wintypes.HWND,
        ctypes.POINTER(wintypes.DWORD)
    ]

    hwnd = u.GetForegroundWindow()
    pid = wintypes.DWORD()
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

    lines.append(f"FOREGROUND_PID={pid.value}")

    try:
        lines.append(f"FOREGROUND_PROCESS={psutil.Process(pid.value).name()}")
    except Exception:
        lines.append("FOREGROUND_PROCESS=UNKNOWN")

    lines.append("NO_KEYBOARD_INPUT=1")
    lines.append("NO_MESSAGE_SENT=1")
    lines.append("RESULT=COMPLETE")

    return lines

try:
    result = main()
except Exception as exc:
    result = [f"ERROR={type(exc).__name__}: {exc}"]

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(result) + "\n")
