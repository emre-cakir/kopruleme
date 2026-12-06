
from __future__ import annotations

import os
import sys
from collections import Counter

import psutil
from pywinauto import Desktop
from pywinauto.uia_defines import IUIA


# ---------------------------------------------------------
# P0.2 CONFIGURATION
# ---------------------------------------------------------

MAX_DEPTH = 12
MAX_NODES = 500

TARGET_PROCESSES = {
    "chatgpt",
    "gemini",
}

# UI Automation ControlType identifiers.
CONTROL_TYPES = {
    50000: "Button",
    50002: "CheckBox",
    50003: "ComboBox",
    50004: "Edit",
    50005: "Hyperlink",
    50006: "Image",
    50008: "List",
    50009: "Menu",
    50011: "MenuItem",
    50013: "RadioButton",
    50015: "Slider",
    50018: "Tab",
    50019: "TabItem",
    50020: "Text",
    50023: "Tree",
    50024: "TreeItem",
    50026: "Group",
    50028: "DataGrid",
    50029: "DataItem",
    50030: "Document",
    50032: "Window",
    50033: "Pane",
}

# UI Automation Pattern identifiers.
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


def safe_get(obj, property_name, default=None):
    try:
        return getattr(obj, property_name)
    except Exception:
        return default


def get_process_name(pid):
    try:
        return psutil.Process(pid).name()
    except (psutil.Error, OSError):
        return "UNKNOWN"


def discover_target_windows():
    desktop = Desktop(backend="uia")
    windows = desktop.windows(visible_only=True)

    print("\n=== TARGET WINDOW DISCOVERY ===")

    targets = []

    for index, window in enumerate(windows):
        try:
            pid = window.process_id()
        except Exception:
            continue

        if not isinstance(pid, int):
            continue

        exe = get_process_name(pid)

        process_name = exe.lower().removesuffix(".exe")

        if process_name not in TARGET_PROCESSES:
            continue

        try:
            class_name = window.class_name()
        except Exception:
            class_name = "UNKNOWN"

        print(
            f"INDEX={index} "
            f"PID={pid} "
            f"EXE={exe} "
            f"CLASS={class_name}"
        )

        targets.append({
            "index": index,
            "pid": pid,
            "exe": exe,
            "window": window,
        })

    return desktop, windows, targets


def inspect_process_tree(pid):
    print("\n=== PROCESS TREE ===")

    try:
        root = psutil.Process(pid)
    except psutil.Error as exc:
        print(f"PROCESS ERROR: {type(exc).__name__}")
        return

    # Parent chain.
    print("PARENT CHAIN:")

    current = root

    for _ in range(6):
        try:
            print(
                f"PID={current.pid} "
                f"EXE={current.name()}"
            )

            parent = current.parent()

            if parent is None:
                break

            current = parent

        except psutil.Error:
            break

    # Child processes.
    print("\nCHILD PROCESSES:")

    try:
        children = root.children(recursive=True)
    except psutil.Error:
        children = []

    if not children:
        print("No child processes found.")

    for child in children[:100]:
        try:
            print(
                f"PID={child.pid} "
                f"PPID={child.ppid()} "
                f"EXE={child.name()}"
            )
        except psutil.Error:
            continue

    if len(children) > 100:
        print("WARNING: Child process output truncated.")


def get_raw_property(element, name, default=None):
    try:
        return getattr(element, name)
    except Exception:
        return default


def inspect_raw_tree(window):
    print("\n=== RAW UI AUTOMATION TREE ===")
    print("Names and text values are intentionally excluded.")

    try:
        root = window.element_info.element
        walker = IUIA().iuia.RawViewWalker
    except Exception as exc:
        print(
            "RAW VIEW INITIALIZATION FAILED:",
            type(exc).__name__
        )
        return

    counts = Counter()
    total = 0
    stack = [(root, 0)]

    while stack and total < MAX_NODES:
        element, depth = stack.pop()

        control_id = get_raw_property(
            element, "CurrentControlType"
        )

        control_name = CONTROL_TYPES.get(
            control_id, f"ControlType-{control_id}"
        )

        class_name = get_raw_property(
            element, "CurrentClassName", "UNKNOWN"
        )

        automation_id = get_raw_property(
            element, "CurrentAutomationId", ""
        )

        process_id = get_raw_property(
            element, "CurrentProcessId", -1
        )

        is_control = get_raw_property(
            element, "CurrentIsControlElement", None
        )

        is_content = get_raw_property(
            element, "CurrentIsContentElement", None
        )

        is_offscreen = get_raw_property(
            element, "CurrentIsOffscreen", None
        )

        counts[control_name] += 1
        total += 1

        print(
            f"{'  ' * depth}"
            f"TYPE={control_name} "
            f"CLASS={class_name} "
            f"AUTO_ID={automation_id} "
            f"PID={process_id} "
            f"CONTROL={is_control} "
            f"CONTENT={is_content} "
            f"OFFSCREEN={is_offscreen}"
        )

        if depth >= MAX_DEPTH:
            continue

        try:
            child = walker.GetFirstChildElement(element)
        except Exception:
            child = None

        siblings = 0

        while child is not None and siblings < MAX_NODES:
            stack.append((child, depth + 1))
            siblings += 1

            try:
                child = walker.GetNextSiblingElement(child)
            except Exception:
                break

    print("\nRAW TREE SUMMARY")
    print(f"TOTAL NODES: {total}")

    for name, count in sorted(counts.items()):
        print(f"{name}: {count}")

    if stack:
        print("WARNING: Raw tree node limit reached.")


def inspect_patterns(window):
    print("\n=== UI AUTOMATION PATTERN INSPECTION ===")
    print("Only pattern availability is checked.")
    print("No pattern methods are invoked.")

    try:
        root = window.element_info.element
        walker = IUIA().iuia.RawViewWalker
    except Exception as exc:
        print("PATTERN INITIALIZATION FAILED:", type(exc).__name__)
        return

    stack = [(root, 0)]
    total = 0
    pattern_counts = Counter()

    while stack and total < MAX_NODES:
        element, depth = stack.pop()
        total += 1

        control_id = get_raw_property(
            element, "CurrentControlType"
        )

        control_name = CONTROL_TYPES.get(
            control_id, f"ControlType-{control_id}"
        )

        class_name = get_raw_property(
            element, "CurrentClassName", "UNKNOWN"
        )

        automation_id = get_raw_property(
            element, "CurrentAutomationId", ""
        )

        supported = []

        for pattern_id, pattern_name in PATTERNS.items():
            try:
                result = element.GetCurrentPattern(pattern_id)

                if bool(result):
                    supported.append(pattern_name)
                    pattern_counts[pattern_name] += 1

            except Exception:
                pass

        if supported:
            print(
                f"TYPE={control_name} "
                f"CLASS={class_name} "
                f"AUTO_ID={automation_id} "
                f"PATTERNS={','.join(supported)}"
            )

        if depth >= MAX_DEPTH:
            continue

        try:
            child = walker.GetFirstChildElement(element)
        except Exception:
            child = None

        siblings = 0

        while child is not None and siblings < MAX_NODES:
            stack.append((child, depth + 1))
            siblings += 1

            try:
                child = walker.GetNextSiblingElement(child)
            except Exception:
                break

    print("\nPATTERN SUMMARY")

    if not pattern_counts:
        print("No supported patterns detected.")

    for name, count in sorted(pattern_counts.items()):
        print(f"{name}: {count}")


def main():
    if os.name != "nt":
        print("ERROR: Windows is required.")
        sys.exit(1)

    print("P0.2 ACCESSIBILITY INSPECTION")
    print("READ-ONLY MODE")
    print("No clicks, keyboard input or message reading.")
    print("No clipboard access.")
    print("Window titles and command-line arguments excluded.")

    desktop, windows, targets = discover_target_windows()

    if not targets:
        print("\nERROR: ChatGPT.exe or Gemini.exe not detected.")
        return

    print("\n=== AVAILABLE TARGETS ===")

    for target in targets:
        print(
            f"{target['index']}: "
            f"{target['exe']} "
            f"(PID={target['pid']})"
        )

    print("\nEnter a target window index.")
    print("Enter Q to exit.")

    while True:
        choice = input("\nTarget index: ").strip()

        if choice.lower() == "q":
            break

        if not choice.isdigit():
            print("Invalid index.")
            continue

        index = int(choice)

        target = next(
            (item for item in targets if item["index"] == index),
            None
        )

        if target is None:
            print("Target not found.")
            continue

        print(f"\nINSPECTING: {target['exe']}")

        inspect_process_tree(target["pid"])
        inspect_raw_tree(target["window"])
        inspect_patterns(target["window"])

        print("\nInspection completed.")


if __name__ == "__main__":
    main()
