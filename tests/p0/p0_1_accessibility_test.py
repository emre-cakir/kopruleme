
from __future__ import annotations

import os
import sys
from collections import Counter

import psutil
from pywinauto import Desktop


MAX_DEPTH = 6
MAX_NODES = 300

CONTROL_TYPES_OF_INTEREST = {
    "Edit",
    "Document",
    "Text",
    "Button",
    "Pane",
    "Group",
    "Window",
}


def process_info(pid: int) -> str:
    try:
        process = psutil.Process(pid)
        return process.name()
    except (psutil.Error, OSError):
        return "UNKNOWN"


def safe_value(func, default="UNKNOWN"):
    try:
        return func()
    except Exception:
        return default


def discover_windows():
    print("\n=== VISIBLE WINDOWS ===")

    desktop = Desktop(backend="uia")
    results = []

    for index, window in enumerate(desktop.windows(visible_only=True)):
        pid = safe_value(window.process_id)
        if not isinstance(pid, int):
            continue

        exe_name = process_info(pid)
        class_name = safe_value(window.class_name)

        print(
            f"[{index}] PID={pid} "
            f"EXE={exe_name} "
            f"CLASS={class_name}"
        )

        results.append({
            "index": index,
            "pid": pid,
            "exe": exe_name,
            "class": class_name,
        })

    return desktop, results


def inspect_window(desktop, window_index):
    windows = desktop.windows(visible_only=True)

    if window_index < 0 or window_index >= len(windows):
        print("ERROR: Invalid window index.")
        return

    window = windows[window_index]

    print(f"\n=== UI AUTOMATION TREE: WINDOW {window_index} ===")
    print("Privacy mode: control names and text are NOT collected.")

    counts = Counter()
    total = 0
    stack = [(window, 0)]

    while stack and total < MAX_NODES:
        element, depth = stack.pop()

        info = element.element_info

        control_type = safe_value(
            lambda: info.control_type, "UNKNOWN"
        )
        class_name = safe_value(
            lambda: info.class_name, "UNKNOWN"
        )
        automation_id = safe_value(
            lambda: info.automation_id, ""
        )

        counts[control_type] += 1
        total += 1

        if control_type in CONTROL_TYPES_OF_INTEREST:
            print(
                f"{'  ' * depth}"
                f"TYPE={control_type} "
                f"CLASS={class_name} "
                f"AUTO_ID={automation_id}"
            )

        if depth >= MAX_DEPTH:
            continue

        children = safe_value(element.children, [])

        if isinstance(children, list):
            for child in reversed(children):
                stack.append((child, depth + 1))

    print("\n=== SUMMARY ===")
    print(f"Total inspected controls: {total}")

    for control_type, count in sorted(counts.items()):
        print(f"{control_type}: {count}")

    if stack:
        print("WARNING: Node limit reached.")

    print("\nInspection completed.")


def main():
    if os.name != "nt":
        print("ERROR: This test requires Windows.")
        sys.exit(1)

    print("P0 DESKTOP ACCESSIBILITY TEST")
    print("Read-only inspection.")
    print("No clicks, typing, clipboard or message reading.")

    desktop, windows = discover_windows()

    if not windows:
        print("ERROR: No visible UIA windows found.")
        return

    print("\nSelect a window index to inspect.")
    print("Inspect ChatGPT and Gemini separately.")
    print("Enter Q to exit.")

    while True:
        choice = input("\nWindow index: ").strip()

        if choice.lower() == "q":
            break

        if not choice.isdigit():
            print("Invalid input.")
            continue

        inspect_window(desktop, int(choice))


if __name__ == "__main__":
    main()
