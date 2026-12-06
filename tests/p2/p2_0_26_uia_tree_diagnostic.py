from __future__ import annotations

from collections import Counter
from pathlib import Path
import os
import traceback

import psutil
from pywinauto import Desktop
from pywinauto.uia_defines import IUIA


PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT = REPORT_DIR / "p2_0_26_uia_tree_diagnostic.txt"
TARGET_PROCESSES = {"chat", "chat.exe", "chatgpt", "chatgpt.exe", "gemini", "gemini.exe"}
MAX_NODES_PER_VIEW = 3000
MAX_CANDIDATES_TO_REPORT = 40

CONTROL_TYPES = {
    50020: "Text",
    50030: "Document",
    50032: "Window",
    50033: "Pane",
    50025: "Custom",
}


def safe_get(obj, name, default=None):
    try:
        return getattr(obj, name)
    except Exception:
        return default


def process_name(pid):
    try:
        return psutil.Process(pid).name().casefold()
    except (psutil.Error, OSError):
        return ""


def children_of(element, walker):
    children = []
    child = walker.GetFirstChildElement(element)
    while child is not None:
        children.append(child)
        child = walker.GetNextSiblingElement(child)
    return children


def inspect_view(window, view_name, report):
    uia = IUIA().iuia
    walker = getattr(uia, view_name)
    root = window.element_info.element

    counts = Counter()
    candidates = []
    errors = Counter()
    stack = [root]
    visited = 0

    while stack and visited < MAX_NODES_PER_VIEW:
        element = stack.pop()
        visited += 1

        control_id = safe_get(element, "CurrentControlType", -1)
        try:
            control_id = int(control_id)
        except (TypeError, ValueError):
            control_id = -1

        control_name = CONTROL_TYPES.get(control_id, f"ControlType-{control_id}")
        counts[control_name] += 1

        if control_id in (50020, 50030):
            candidates.append({
                "type": control_name,
                "class": safe_get(element, "CurrentClassName", ""),
                "automation_id": safe_get(element, "CurrentAutomationId", ""),
                "offscreen": safe_get(element, "CurrentIsOffscreen", None),
                "control": safe_get(element, "CurrentIsControlElement", None),
                "content": safe_get(element, "CurrentIsContentElement", None),
            })

        try:
            stack.extend(reversed(children_of(element, walker)))
        except Exception as exc:
            errors[type(exc).__name__] += 1

    report.append(f"VIEW={view_name}")
    report.append(f"TOTAL_NODES={visited}")
    report.append(f"NODE_LIMIT_REACHED={int(bool(stack))}")
    report.append(f"TEXT_DOCUMENT_CANDIDATES={len(candidates)}")
    report.append(f"CHILD_ENUMERATION_ERRORS={sum(errors.values())}")

    for error_name, count in sorted(errors.items()):
        report.append(f"ERROR_{error_name}={count}")

    report.append("CONTROL_TYPE_COUNTS_BEGIN")
    for name, count in sorted(counts.items()):
        report.append(f"{name}={count}")
    report.append("CONTROL_TYPE_COUNTS_END")

    report.append("CANDIDATES_BEGIN")
    for index, item in enumerate(candidates[:MAX_CANDIDATES_TO_REPORT]):
        report.append(
            f"CANDIDATE_{index}=TYPE:{item['type']} "
            f"CLASS:{item['class']!r} "
            f"AUTO_ID:{item['automation_id']!r} "
            f"OFFSCREEN:{item['offscreen']} "
            f"CONTROL:{item['control']} "
            f"CONTENT:{item['content']}"
        )
    report.append("CANDIDATES_END")
    report.append("")


def main():
    report = [
        "P2.0.26 UI AUTOMATION TREE DIAGNOSTIC",
        "READ_ONLY=1",
        "MESSAGE_TEXT_CAPTURED=0",
        f"OS={os.name}",
    ]

    desktop = Desktop(backend="uia")
    targets = []

    for window in desktop.windows(visible_only=True):
        try:
            pid = window.process_id()
            exe = process_name(pid)
            if exe in TARGET_PROCESSES:
                targets.append((window, pid, exe))
        except Exception:
            continue

    report.append(f"TARGET_WINDOW_COUNT={len(targets)}")

    for window, pid, exe in targets:
        report.extend([
            "",
            "=" * 70,
            f"APPLICATION={exe}",
            f"PID={pid}",
            f"HWND={window.handle}",
            f"WINDOW_ACTIVE={safe_get(window, 'is_active', lambda: False)() if callable(safe_get(window, 'is_active')) else safe_get(window, 'is_active', False)}",
            f"WINDOW_CLASS={safe_get(window, 'class_name', lambda: '')() if callable(safe_get(window, 'class_name')) else ''}",
        ])

        for view_name in ("RawViewWalker", "ControlViewWalker", "ContentViewWalker"):
            try:
                inspect_view(window, view_name, report)
            except Exception as exc:
                report.append(f"VIEW={view_name}")
                report.append(f"VIEW_ERROR={type(exc).__name__}: {exc}")
                report.append(traceback.format_exc())

    if not targets:
        report.append("RESULT=NO_TARGET_WINDOWS")
    else:
        report.append("RESULT=COMPLETE")

    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    print(f"REPORT_CREATED={REPORT}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("INTERRUPTED")
    except Exception as exc:
        print(f"FATAL_ERROR={type(exc).__name__}: {exc}")
        traceback.print_exc()
