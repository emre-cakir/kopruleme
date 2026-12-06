
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_2_response_report.txt"

APPS = {
    "CHATGPT": {"chat", "chat.exe", "chatgpt", "chatgpt.exe"},
    "GEMINI": {"gemini", "gemini.exe"}
}

lines = []

for label, process_names in APPS.items():
    lines += ["", "=" * 65, f"APPLICATION={label}", "=" * 65]

    targets = []
    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            name = psutil.Process(w.process_id()).name().casefold()
            if name in process_names:
                targets.append(w)
        except Exception:
            pass

    lines.append(f"WINDOW_COUNT={len(targets)}")

    if len(targets) != 1:
        continue

    w = targets[0]
    lines.append(f"PID={w.process_id()}")

    nodes = w.descendants()
    lines.append(f"TOTAL_NODES={len(nodes)}")

    text_records = []
    container_records = []

    for e in nodes:
        try:
            info = e.element_info
            name = (info.name or "").strip()
            cls = info.class_name or ""
            typ = info.control_type or ""

            if typ == "Text" and len(name) >= 35:
                text_records.append((name, cls))

            if typ == "Group":
                lower = cls.casefold()
                if any(x in lower for x in (
                    "markdown", "response", "message",
                    "prose", "conversation", "content"
                )):
                    container_records.append((name, cls))

        except Exception:
            continue

    lines.append(f"LONG_TEXT_COUNT={len(text_records)}")
    lines.append("TEXT_RECORDS_BEGIN")

    for i, (name, cls) in enumerate(text_records[-60:]):
        lines.append(f"TEXT_{i}={name[:1200]!r}")
        lines.append(f"CLASS_{i}={cls!r}")

    lines.append("TEXT_RECORDS_END")
    lines.append(f"CONTAINER_COUNT={len(container_records)}")
    lines.append("CONTAINERS_BEGIN")

    for i, (name, cls) in enumerate(container_records[-40:]):
        lines.append(f"CONTAINER_{i}_NAME={name[:300]!r}")
        lines.append(f"CONTAINER_{i}_CLASS={cls!r}")

    lines.append("CONTAINERS_END")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"REPORT_CREATED={REPORT}")
