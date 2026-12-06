
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import time
import sys

sys.stdout = open(
    REPORT_DIR / "p1_12_foreground_report.txt",
    "w",
    encoding="utf-8"
)
sys.stderr = sys.stdout
import ctypes
import psutil
from ctypes import wintypes
from pywinauto import Desktop

time.sleep(8)

u = ctypes.windll.user32
u.GetForegroundWindow.restype = wintypes.HWND
u.GetWindowThreadProcessId.argtypes = [
    wintypes.HWND,
    ctypes.POINTER(wintypes.DWORD)
]

hwnd = u.GetForegroundWindow()
pid = wintypes.DWORD()
u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

print("FOREGROUND_PID=", pid.value)

try:
    print("FOREGROUND_PROCESS=", psutil.Process(pid.value).name())
except Exception:
    print("FOREGROUND_PROCESS=UNKNOWN")

for w in Desktop(backend="uia").windows(visible_only=True):
    try:
        if psutil.Process(w.process_id()).name().casefold() not in {"gemini", "gemini.exe"}:
            continue

        editors = [
            e for e in w.descendants(control_type="Edit")
            if "ql-editor" in e.element_info.class_name
        ]

        print("GEMINI_PID=", w.process_id())
        print("GEMINI_ACTIVE=", w.is_active())
        print("EDITOR_COUNT=", len(editors))

        if len(editors) == 1:
            print("EDITOR_FOCUSED=", editors[0].has_keyboard_focus())
            print("EDITOR_VALUE=", repr(editors[0].iface_value.CurrentValue))

    except Exception as exc:
        print("ERROR=", type(exc).__name__)