
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
from collections import Counter
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_1_tree_report.txt"

APPS = {
    "CHATGPT": {"chat", "chat.exe", "chatgpt", "chatgpt.exe"},
    "GEMINI": {"gemini", "gemini.exe"}
}

output = []

for label, process_names in APPS.items():
    output += ["", "=" * 70, f"APPLICATION={label}", "=" * 70]

    targets = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            if psutil.Process(w.process_id()).name().casefold() in process_names:
                targets.append(w)
        except Exception:
            pass

    output.append(f"WINDOW_COUNT={len(targets)}")

    if len(targets) != 1:
        continue

    w = targets[0]
    nodes = w.descendants()
    output.append(f"TOTAL_NODES={len(nodes)}")
    output.append(f"WINDOW_ACTIVE={w.is_active()}")

    type_counts = Counter()
    records = []

    for e in nodes:
        try:
            info = e.element_info
            control_type = info.control_type or "UNKNOWN"
            name = info.name or ""
            class_name = info.class_name or ""

            type_counts[control_type] += 1

            if name.strip() or class_name.strip():
                records.append((e, control_type, name, class_name))

        except Exception:
            continue

    output.append("CONTROL_TYPE_COUNTS_BEGIN")
    for control_type, count in type_counts.most_common():
        output.append(f"TYPE={control_type!r} COUNT={count}")
    output.append("CONTROL_TYPE_COUNTS_END")

    output.append(f"NONEMPTY_RECORDS={len(records)}")
    output.append("LAST_RECORDS_BEGIN")

    for index, (e, control_type, name, class_name) in enumerate(records[-100:]):
        try:
            info = e.element_info
            output.append(f"--- NODE {index} ---")
            output.append(f"TYPE={control_type!r}")
            output.append(f"NAME={name!r}")
            output.append(f"CLASS={class_name!r}")
            output.append(f"OFFSCREEN={info.is_offscreen}")

            try:
                value = e.window_text()
                if value:
                    output.append(f"WINDOW_TEXT={value[:500]!r}")
            except Exception:
                pass

            if control_type in ("Text", "Document", "Pane", "Custom", "Group"):
                try:
                    value = e.iface_text.DocumentRange.GetText(1000)
                    if value.strip():
                        output.append(f"TEXTPATTERN={value!r}")
                except Exception:
                    pass

        except Exception as exc:
            output.append(f"NODE_ERROR={type(exc).__name__}")

    output.append("LAST_RECORDS_END")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(output) + "\n")

print(f"REPORT_CREATED={REPORT}")
