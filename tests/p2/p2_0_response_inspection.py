
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import time
import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_response_inspection.txt"

APPS = {
    "CHATGPT": {"chat", "chat.exe", "chatgpt", "chatgpt.exe"},
    "GEMINI": {"gemini", "gemini.exe"}
}

def inspect_app(label, process_names, output):
    output.append("")
    output.append("=" * 70)
    output.append(f"APPLICATION={label}")
    output.append("=" * 70)

    targets = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            name = psutil.Process(w.process_id()).name().casefold()
            if name in process_names:
                targets.append(w)
        except Exception:
            pass

    output.append(f"WINDOW_COUNT={len(targets)}")

    if len(targets) != 1:
        output.append("RESULT=ABORT_WINDOW_COUNT")
        return

    w = targets[0]
    output.append(f"WINDOW_PID={w.process_id()}")
    output.append(f"WINDOW_ACTIVE={w.is_active()}")

    candidates = []

    for e in w.descendants():
        try:
            info = e.element_info
            control_type = info.control_type
            name = info.name or ""
            class_name = info.class_name or ""

            if control_type not in ("Text", "Document"):
                continue

            if info.is_offscreen:
                continue

            if not name.strip() and not class_name.strip():
                continue

            candidates.append(e)

        except Exception:
            continue

    output.append(f"VISIBLE_TEXT_CANDIDATES={len(candidates)}")
    output.append("LAST_CANDIDATES_BEGIN")

    for index, e in enumerate(candidates[-35:]):
        try:
            info = e.element_info

            output.append(f"--- ITEM {index} ---")
            output.append(f"TYPE={info.control_type}")
            output.append(f"NAME={info.name!r}")
            output.append(f"CLASS={info.class_name!r}")

            try:
                text = e.iface_text.DocumentRange.GetText(500)
                output.append(f"TEXTPATTERN={text!r}")
            except Exception as exc:
                output.append(f"TEXTPATTERN_ERROR={type(exc).__name__}")

        except Exception as exc:
            output.append(f"ITEM_ERROR={type(exc).__name__}")

    output.append("LAST_CANDIDATES_END")
    output.append("NO_ACTION_PERFORMED=1")

output = []

try:
    for label, names in APPS.items():
        inspect_app(label, names, output)
except Exception as exc:
    output.append(f"FATAL_ERROR={type(exc).__name__}: {exc}")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(output) + "\n")

print(f"REPORT_CREATED={REPORT}")
