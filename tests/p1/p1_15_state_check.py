
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p1_15_state_report.txt"

out = []
for w in Desktop(backend="uia").windows(visible_only=True):
    try:
        if psutil.Process(w.process_id()).name().casefold() not in {"gemini", "gemini.exe"}:
            continue

        editors = [
            e for e in w.descendants(control_type="Edit")
            if "ql-editor" in e.element_info.class_name
        ]

        out.append(f"WINDOW_PID={w.process_id()}")
        out.append(f"EDITOR_COUNT={len(editors)}")

        if len(editors) == 1:
            out.append(f"EDITOR_VALUE={editors[0].iface_value.CurrentValue!r}")

        out.append(f"WINDOW_ACTIVE={w.is_active()}")

    except Exception as exc:
        out.append(f"ERROR={type(exc).__name__}: {exc}")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
