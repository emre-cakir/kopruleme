
from __future__ import annotations

from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


import os
import sys
import traceback
from pathlib import Path
from collections import Counter

import psutil
from pywinauto import Desktop
from pywinauto.uia_defines import IUIA


# =========================================================
# P0.3 CONFIGURATION
# =========================================================

OUTPUT_FILE = Path(REPORT_DIR / "p0_3_report.txt")

TARGET_PROCESSES = {"chatgpt", "gemini"}

MAX_DEPTH = 20
MAX_NODES = 1500

VIEWS = (
    "RawViewWalker",
    "ControlViewWalker",
    "ContentViewWalker",
)

CONTROL_TYPES = {
    50000: "Button",
    50001: "Calendar",
    50002: "CheckBox",
    50003: "ComboBox",
    50004: "Edit",
    50005: "Hyperlink",
    50006: "Image",
    50007: "ListItem",
    50008: "List",
    50009: "Menu",
    50010: "MenuBar",
    50011: "MenuItem",
    50012: "ProgressBar",
    50013: "RadioButton",
    50014: "ScrollBar",
    50015: "Slider",
    50016: "Spinner",
    50017: "StatusBar",
    50018: "Tab",
    50019: "TabItem",
    50020: "Text",
    50021: "ToolBar",
    50022: "ToolTip",
    50023: "Tree",
    50024: "TreeItem",
    50025: "Custom",
    50026: "Group",
    50027: "Thumb",
    50028: "DataGrid",
    50029: "DataItem",
    50030: "Document",
    50031: "SplitButton",
    50032: "Window",
    50033: "Pane",
    50034: "Header",
    50035: "HeaderItem",
    50036: "Table",
    50037: "TitleBar",
    50038: "Separator",
}

PATTERNS = {
    10000: "Invoke",
    10001: "Selection",
    10002: "Value",
    10003: "RangeValue",
    10004: "Scroll",
    10005: "ExpandCollapse",
    10006: "Grid",
    10007: "GridItem",
    10009: "Window",
    10010: "SelectionItem",
    10012: "Table",
    10013: "TableItem",
    10014: "Text",
    10015: "Toggle",
    10016: "Transform",
    10017: "ScrollItem",
    10018: "LegacyIAccessible",
    10019: "ItemContainer",
    10020: "VirtualizedItem",
    10022: "ObjectModel",
    10024: "Text2",
    10028: "Transform2",
    10032: "TextEdit",
}


# =========================================================
# SAFE PROPERTY ACCESS
# =========================================================

def safe_property(element, property_name, default=None):
    try:
        return getattr(element, property_name)
    except Exception:
        return default


def safe_bool(value):
    try:
        return bool(value)
    except Exception:
        return False


def safe_pattern_check(element, pattern_id):
    """
    Checks whether a UIA pattern is available.
    Does not read pattern contents.
    """

    try:
        result = element.GetCurrentPattern(pattern_id)
        return safe_bool(result), None

    except Exception as exc:
        return False, type(exc).__name__


# =========================================================
# PROCESS DISCOVERY
# =========================================================

def discover_target_windows():

    desktop = Desktop(backend="uia")
    targets = []

    for window in desktop.windows(visible_only=True):

        try:
            pid = window.process_id()

            process_name = (
                psutil.Process(pid)
                .name()
                .lower()
                .removesuffix(".exe")
            )

            if process_name not in TARGET_PROCESSES:
                continue

            targets.append({
                "process": process_name,
                "pid": pid,
                "handle": window.handle,
                "class_name": window.class_name(),
                "window": window,
            })

        except Exception:
            continue

    return targets


# =========================================================
# PROCESS TREE
# =========================================================

def inspect_process_tree(pid, report):

    report.write("\nPROCESS TREE\n")
    report.write("-" * 70 + "\n")

    try:
        root = psutil.Process(pid)

        processes = [root] + root.children(recursive=True)

        for process in processes:

            try:
                report.write(
                    f"PID={process.pid} "
                    f"NAME={process.name()} "
                    f"PARENT={process.ppid()}\n"
                )

            except Exception:
                continue

    except Exception as exc:

        report.write(
            f"PROCESS TREE ERROR: {type(exc).__name__}: {exc}\n"
        )


# =========================================================
# ELEMENT INSPECTION
# =========================================================

def inspect_element(element, depth, index, report, pattern_counts):

    control_type_id = safe_property(
        element, "CurrentControlType"
    )

    class_name = safe_property(
        element, "CurrentClassName", ""
    )

    automation_id = safe_property(
        element, "CurrentAutomationId", ""
    )

    process_id = safe_property(
        element, "CurrentProcessId"
    )

    is_control = safe_property(
        element, "CurrentIsControlElement"
    )

    is_content = safe_property(
        element, "CurrentIsContentElement"
    )

    is_offscreen = safe_property(
        element, "CurrentIsOffscreen"
    )

    try:
        control_type_id = int(control_type_id)
    except (TypeError, ValueError):
        control_type_id = -1

    control_type_name = CONTROL_TYPES.get(
        control_type_id,
        f"Unknown({control_type_id})"
    )

    report.write(
        f"\n[{index}] "
        f"DEPTH={depth} "
        f"TYPE={control_type_name} "
        f"TYPE_ID={control_type_id}\n"
    )

    report.write(
        f"  CLASS={class_name!r}\n"
        f"  AUTOMATION_ID={automation_id!r}\n"
        f"  PID={process_id}\n"
        f"  IS_CONTROL={is_control}\n"
        f"  IS_CONTENT={is_content}\n"
        f"  IS_OFFSCREEN={is_offscreen}\n"
    )

    supported = []

    for pattern_id, pattern_name in PATTERNS.items():

        available, error = safe_pattern_check(
            element,
            pattern_id
        )

        if available:
            supported.append(pattern_name)
            pattern_counts[pattern_name] += 1

    report.write(
        f"  PATTERNS={', '.join(supported) if supported else 'NONE'}\n"
    )


# =========================================================
# UIA TREE WALKER
# =========================================================

def inspect_view(window, view_name, report):

    report.write("\n")
    report.write("=" * 80 + "\n")
    report.write(f"VIEW: {view_name}\n")
    report.write("=" * 80 + "\n")

    pattern_counts = Counter()
    control_counts = Counter()

    try:
        uia = IUIA().iuia
        walker = getattr(uia, view_name)

        root = window.element_info.element

        stack = [(root, 0)]
        node_count = 0

        while stack and node_count < MAX_NODES:

            element, depth = stack.pop()

            if depth > MAX_DEPTH:
                continue

            node_count += 1

            inspect_element(
                element,
                depth,
                node_count,
                report,
                pattern_counts
            )

            control_type_id = safe_property(
                element,
                "CurrentControlType"
            )

            try:
                control_counts[
                    CONTROL_TYPES.get(
                        int(control_type_id),
                        f"Unknown({control_type_id})"
                    )
                ] += 1
            except (TypeError, ValueError):
                control_counts["Unknown"] += 1

            if depth >= MAX_DEPTH:
                continue

            try:
                child = walker.GetFirstChildElement(element)

            except Exception:
                continue

            sibling_count = 0

            while child is not None and sibling_count < MAX_NODES:

                stack.append((child, depth + 1))
                sibling_count += 1

                try:
                    child = walker.GetNextSiblingElement(child)

                except Exception:
                    break

        report.write("\nVIEW SUMMARY\n")
        report.write("-" * 50 + "\n")

        report.write(f"TOTAL NODES: {node_count}\n")

        report.write("\nCONTROL TYPE COUNTS:\n")

        for name, count in control_counts.most_common():
            report.write(f"  {name}: {count}\n")

        report.write("\nPATTERN COUNTS:\n")

        for name, count in sorted(pattern_counts.items()):
            report.write(f"  {name}: {count}\n")

        if node_count >= MAX_NODES:
            report.write(
                "\nWARNING: MAX_NODES LIMIT REACHED\n"
            )

    except Exception as exc:

        report.write(
            f"\nVIEW ERROR: {type(exc).__name__}: {exc}\n"
        )

        report.write(traceback.format_exc())


# =========================================================
# MAIN
# =========================================================

def main():

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    print("P0.3 Accessibility Diagnostic")
    print("Searching for ChatGPT and Gemini...")

    targets = discover_target_windows()

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as report:

        report.write("P0.3 ACCESSIBILITY DIAGNOSTIC REPORT\n")
        report.write("=" * 80 + "\n")

        report.write(f"Python: {sys.version}\n")
        report.write(f"Operating System: {os.name}\n")

        report.write(
            f"Target processes: {', '.join(sorted(TARGET_PROCESSES))}\n"
        )

        report.write(
            f"Discovered windows: {len(targets)}\n"
        )

        if not targets:

            report.write(
                "\nERROR: No target application windows found.\n"
            )

            print("ERROR: No target windows found.")

        for target in targets:

            print(
                f"Inspecting {target['process']} "
                f"(PID={target['pid']})..."
            )

            report.write("\n\n")
            report.write("#" * 80 + "\n")

            report.write(
                f"APPLICATION: {target['process']}\n"
            )

            report.write(
                f"PID: {target['pid']}\n"
            )

            report.write(
                f"HWND: {target['handle']}\n"
            )

            report.write(
                f"WINDOW CLASS: {target['class_name']}\n"
            )

            inspect_process_tree(
                target["pid"],
                report
            )

            for view_name in VIEWS:

                inspect_view(
                    target["window"],
                    view_name,
                    report
                )

    print("\nP0.3 diagnostic completed.")
    print(f"Report: {OUTPUT_FILE}")


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print("\nDiagnostic interrupted.")

    except Exception:
        traceback.print_exc()
        sys.exit(1)
