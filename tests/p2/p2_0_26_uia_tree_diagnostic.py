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
CONTROL_TYPES = {50020: "Text", 50030: "Document", 50032: "Window", 50033: "Pane", 50025: "Custom"}


def safe_get(obj, name, default=None):
    try:
        value = getattr(obj, name)
        return value() if callable(value) else value
    except Exception:
        return default


def exception_details(exc):
    parts = [f"{type(exc).__name__}: {exc!s}"]
    parts.append(f"ARGS={getattr(exc, 'args', None)!r}")
    hresult = getattr(exc, "hresult", None)
    if hresult is not None:
        parts.append(f"HRESULT={hresult} (0x{hresult & 0xffffffff:08X})")
    excepinfo = getattr(exc, "excepinfo", None)
    if excepinfo:
        parts.append(f"EXCEPINFO={excepinfo!r}")
    return " | ".join(parts)


def process_name(pid):
    try:
        return psutil.Process(pid).name().casefold()
    except (psutil.Error, OSError):
        return ""


def probe_root(label, root, walker, report):
    report.append(f"ROOT_PROBE={label}")
    for prop in ("CurrentControlType", "CurrentProcessId", "CurrentNativeWindowHandle"):
        try:
            report.append(f"  {prop}={getattr(root, prop)!r}")
        except Exception as exc:
            report.append(f"  {prop}_ERROR={exception_details(exc)}")
    try:
        child = walker.GetFirstChildElement(root)
        report.append(f"  GET_FIRST_CHILD={'FOUND' if child is not None else 'NONE'}")
        if child is not None:
            report.append(f"  CHILD_CONTROL_TYPE={safe_get(child, 'CurrentControlType', 'UNAVAILABLE')}")
    except Exception as exc:
        report.append(f"  GET_FIRST_CHILD_ERROR={exception_details(exc)}")
    report.append("")


def inspect_view(root, view_name, report):
    uia = IUIA().iuia
    walker = getattr(uia, view_name)
    probe_root(view_name, root, walker, report)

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
            candidates.append((
                control_name,
                safe_get(element, "CurrentClassName", ""),
                safe_get(element, "CurrentAutomationId", ""),
                safe_get(element, "CurrentIsOffscreen", None),
                safe_get(element, "CurrentIsControlElement", None),
                safe_get(element, "CurrentIsContentElement", None),
            ))

        try:
            child = walker.GetFirstChildElement(element)
        except Exception as exc:
            errors["GetFirstChildElement"] += 1
            if sum(errors.values()) <= 10:
                report.append(f"GET_FIRST_CHILD_ERROR={exception_details(exc)}")
            continue

        siblings = 0
        while child is not None and siblings < MAX_NODES_PER_VIEW:
            stack.append(child)
            siblings += 1
            try:
                next_sibling = walker.GetNextSiblingElement(child)
            except Exception as exc:
                errors["GetNextSiblingElement"] += 1
                if sum(errors.values()) <= 10:
                    report.append(f"GET_NEXT_SIBLING_ERROR={exception_details(exc)}")
                break
            child = next_sibling

    report.append(f"VIEW={view_name}")
    report.append(f"TOTAL_NODES={visited}")
    report.append(f"NODE_LIMIT_REACHED={int(bool(stack))}")
    report.append(f"TEXT_DOCUMENT_CANDIDATES={len(candidates)}")
    report.append(f"GET_FIRST_CHILD_ERRORS={errors['GetFirstChildElement']}")
    report.append(f"GET_NEXT_SIBLING_ERRORS={errors['GetNextSiblingElement']}")
    report.append(f"TREE_ENUMERATION_ERRORS={sum(errors.values())}")
    report.append("CONTROL_TYPE_COUNTS_BEGIN")
    for name, count in sorted(counts.items()):
        report.append(f"{name}={count}")
    report.append("CONTROL_TYPE_COUNTS_END")
    report.append("CANDIDATES_BEGIN")
    for index, item in enumerate(candidates[:MAX_CANDIDATES_TO_REPORT]):
        report.append(
            f"CANDIDATE_{index}=TYPE:{item[0]} CLASS:{item[1]!r} "
            f"AUTO_ID:{item[2]!r} OFFSCREEN:{item[3]} CONTROL:{item[4]} CONTENT:{item[5]}"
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
    uia = IUIA().iuia

    for window, pid, exe in targets:
        report.extend([
            "",
            "=" * 70,
            f"APPLICATION={exe}",
            f"PID={pid}",
            f"HWND={window.handle}",
            f"WINDOW_ACTIVE={safe_get(window, 'is_active', False)}",
            f"WINDOW_CLASS={safe_get(window, 'class_name', '')}",
        ])

        roots = []
        try:
            roots.append(("PYWINAUTO_ELEMENT", window.element_info.element))
        except Exception as exc:
            report.append(f"PYWINAUTO_ROOT_ERROR={exception_details(exc)}")
        try:
            roots.append(("ELEMENT_FROM_HANDLE", uia.ElementFromHandle(window.handle)))
        except Exception as exc:
            report.append(f"ELEMENT_FROM_HANDLE_ERROR={exception_details(exc)}")
        try:
            roots.append(("ELEMENT_FROM_HANDLE_BUILD_CACHE", uia.ElementFromHandleBuildCache(window.handle, None)))
        except Exception as exc:
            report.append(f"ELEMENT_FROM_HANDLE_BUILD_CACHE_ERROR={exception_details(exc)}")

        for root_label, root in roots:
            report.append(f"ROOT_SOURCE={root_label}")
            for view_name in ("RawViewWalker", "ControlViewWalker", "ContentViewWalker"):
                try:
                    inspect_view(root, view_name, report)
                except Exception as exc:
                    report.append(f"VIEW={view_name}")
                    report.append(f"VIEW_ERROR={exception_details(exc)}")
                    report.append(traceback.format_exc())

    report.append("RESULT=DIAGNOSTIC_FINISHED")
    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    print(f"REPORT_CREATED={REPORT}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("INTERRUPTED")
    except Exception as exc:
        print(f"FATAL_ERROR={exception_details(exc)}")
        traceback.print_exc()
