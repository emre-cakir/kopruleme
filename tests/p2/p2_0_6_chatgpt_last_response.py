
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_6_chatgpt_last_response.txt"
lines = []

targets = []
for w in Desktop(backend="uia").windows(visible_only=True):
    try:
        name = psutil.Process(w.process_id()).name().casefold()
        if name in {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}:
            targets.append(w)
    except Exception:
        pass

lines.append(f"WINDOW_COUNT={len(targets)}")

if len(targets) == 1:
    w = targets[0]

    scrolls = []
    for e in w.descendants():
        try:
            if (
                e.element_info.control_type == "Group"
                and "thread-scroll-container" in
                (e.element_info.class_name or "")
            ):
                scrolls.append(e)
        except Exception:
            pass

    lines.append(f"SCROLL_COUNT={len(scrolls)}")

    if len(scrolls) == 1:
        children = scrolls[0].children()

        role_indexes = [
            i for i, child in enumerate(children)
            if child.element_info.control_type == "Text"
            and child.element_info.name.strip() == "ChatGPT dedi:"
        ]

        lines.append(f"ASSISTANT_MARKERS={len(role_indexes)}")

        if role_indexes:
            start = role_indexes[-1] + 1
            response = []

            for child in children[start:]:
                try:
                    info = child.element_info

                    if info.control_type == "Text":
                        value = (info.name or "").strip()
                        if value and value != "Son yanıt":
                            response.append(value)

                    elif info.control_type == "Group":
                        break

                except Exception:
                    pass

            result = "\n".join(response).strip()

            lines.append(f"RESPONSE_LENGTH={len(result)}")
            lines.append(f"RESPONSE_BEGIN={result[:3000]!r}")
            lines.append("RESULT=READ_COMPLETE" if result else "RESULT=EMPTY")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"REPORT_CREATED={REPORT}")
