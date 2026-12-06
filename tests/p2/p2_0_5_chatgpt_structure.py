
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_5_chatgpt_structure.txt"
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

    scrolls = [
        e for e in nodes
        if e.element_info.control_type == "Group"
        and "thread-scroll-container" in (e.element_info.class_name or "")
    ]

    lines.append(f"SCROLL_COUNT={len(scrolls)}")

    if len(scrolls) == 1:
        root = scrolls[0]
        children = root.children()
        lines.append(f"ROOT_CHILDREN={len(children)}")

        for i, child in enumerate(children):
            try:
                info = child.element_info
                descendants = child.descendants()

                lines.append(f"\nROOT_CHILD_{i}")
                lines.append(f"TYPE={info.control_type!r}")
                lines.append(f"NAME={(info.name or '')[:200]!r}")
                lines.append(f"CLASS={(info.class_name or '')[:500]!r}")
                lines.append(f"DESCENDANTS={len(descendants)}")

                for j, item in enumerate(descendants[:35]):
                    try:
                        ii = item.element_info
                        value = (ii.name or "").strip()
                        if value or ii.control_type in ("Document", "Edit"):
                            lines.append(
                                f"NODE_{j}: TYPE={ii.control_type!r} "
                                f"NAME={value[:300]!r} "
                                f"CLASS={(ii.class_name or '')[:180]!r}"
                            )
                    except Exception:
                        pass

            except Exception as exc:
                lines.append(f"CHILD_{i}_ERROR={type(exc).__name__}")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"REPORT_CREATED={REPORT}")
