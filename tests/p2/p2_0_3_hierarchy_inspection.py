
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
from pywinauto import Desktop

APPS = {
    "CHATGPT": {"chat", "chat.exe", "chatgpt", "chatgpt.exe"},
    "GEMINI": {"gemini", "gemini.exe"}
}

REPORT = REPORT_DIR / "p2_0_3_hierarchy_report.txt"
lines = []

for label, process_names in APPS.items():
    lines += ["", "=" * 65, f"APPLICATION={label}", "=" * 65]

    targets = []
    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            pname = psutil.Process(w.process_id()).name().casefold()
            if pname in process_names:
                targets.append(w)
        except Exception:
            pass

    lines.append(f"WINDOW_COUNT={len(targets)}")
    if len(targets) != 1:
        continue

    w = targets[0]
    nodes = w.descendants()

    if label == "CHATGPT":
        markers = (
            "Raporu inceledim.",
            "Bundan sonra ayrı ayrı okuyucu",
            "Bu, Gemini yanıtını UIA"
        )

        selected = []
        for e in nodes:
            try:
                if e.element_info.control_type != "Text":
                    continue
                name = e.element_info.name or ""
                if any(m in name for m in markers):
                    selected.append(e)
            except Exception:
                pass

        lines.append(f"SELECTED_TEXTS={len(selected)}")

        for i, e in enumerate(selected):
            lines.append(f"\nTEXT_{i}={e.element_info.name!r}")
            current = e

            for level in range(9):
                try:
                    info = current.element_info
                    lines.append(
                        f"PARENT_{level}: TYPE={info.control_type!r} "
                        f"NAME={(info.name or '')[:180]!r} "
                        f"CLASS={(info.class_name or '')[:350]!r}"
                    )
                    current = current.parent()
                except Exception as exc:
                    lines.append(
                        f"PARENT_{level}: END={type(exc).__name__}"
                    )
                    break

    else:
        groups = []
        for e in nodes:
            try:
                info = e.element_info
                if (
                    info.control_type == "Group"
                    and "markdown-main-panel" in (info.class_name or "")
                ):
                    groups.append(e)
            except Exception:
                pass

        lines.append(f"MARKDOWN_GROUPS={len(groups)}")

        for gi, group in enumerate(groups):
            lines.append(f"\nMARKDOWN_GROUP_{gi}")
            try:
                children = group.children()
                lines.append(f"DIRECT_CHILDREN={len(children)}")

                for ci, child in enumerate(children):
                    info = child.element_info
                    lines.append(
                        f"CHILD_{ci}: TYPE={info.control_type!r} "
                        f"NAME={(info.name or '')[:1000]!r} "
                        f"CLASS={(info.class_name or '')[:250]!r}"
                    )
            except Exception as exc:
                lines.append(f"CHILD_ERROR={type(exc).__name__}")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"REPORT_CREATED={REPORT}")
