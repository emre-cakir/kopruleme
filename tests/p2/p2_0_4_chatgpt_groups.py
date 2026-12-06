
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_4_chatgpt_groups.txt"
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
    nodes = w.descendants()

    scrolls = []
    for e in nodes:
        try:
            info = e.element_info
            if (
                info.control_type == "Group"
                and "thread-scroll-container" in (info.class_name or "")
            ):
                scrolls.append(e)
        except Exception:
            pass

    lines.append(f"SCROLL_CONTAINERS={len(scrolls)}")

    if len(scrolls) == 1:
        groups = [
            e for e in scrolls[0].descendants()
            if e.element_info.control_type == "Group"
        ]

        lines.append(f"GROUP_COUNT={len(groups)}")

        for i, group in enumerate(groups):
            try:
                info = group.element_info
                children = group.children()
                descendants = group.descendants()

                samples = []
                for child in descendants:
                    try:
                        if child.element_info.control_type == "Text":
                            value = (child.element_info.name or "").strip()
                            if value and value not in samples:
                                samples.append(value[:180])
                    except Exception:
                        pass

                if not samples and not children:
                    continue

                lines.append(f"\nGROUP_{i}")
                lines.append(f"CLASS={info.class_name!r}")
                lines.append(f"NAME={(info.name or '')[:150]!r}")
                lines.append(f"DIRECT_CHILDREN={len(children)}")
                lines.append(f"DESCENDANTS={len(descendants)}")

                for j, sample in enumerate(samples[:8]):
                    lines.append(f"TEXT_{j}={sample!r}")

            except Exception as exc:
                lines.append(f"GROUP_{i}_ERROR={type(exc).__name__}")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"REPORT_CREATED={REPORT}")
