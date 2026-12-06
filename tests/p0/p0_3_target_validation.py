
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


import psutil
from pathlib import Path
from pywinauto import Desktop
from pywinauto.uia_defines import IUIA

OUTPUT = Path(REPORT_DIR / "p0_3_target_validation.txt")

TARGETS = {
    "chatgpt": ("ProseMirror",),
    "gemini": ("ql-editor",),
}

PATTERNS = {
    10000: "Invoke",
    10002: "Value",
    10014: "Text",
    10018: "LegacyIAccessible",
    10032: "TextEdit",
}

MAX_NODES = 2000
MAX_DEPTH = 25


def prop(element, name):
    try:
        return getattr(element, name)
    except Exception:
        return None


def pattern_list(element):
    found = []

    for pid, name in PATTERNS.items():
        try:
            if bool(element.GetCurrentPattern(pid)):
                found.append(name)
        except Exception:
            pass

    return found


def describe(element, depth, report):

    control_type = prop(element, "CurrentControlType")
    class_name = prop(element, "CurrentClassName")
    automation_id = prop(element, "CurrentAutomationId")

    focusable = prop(element, "CurrentIsKeyboardFocusable")
    focused = prop(element, "CurrentHasKeyboardFocus")
    offscreen = prop(element, "CurrentIsOffscreen")
    rect = prop(element, "CurrentBoundingRectangle")

    report.write(
        f"DEPTH={depth} "
        f"TYPE={control_type} "
        f"CLASS={class_name!r} "
        f"AUTOMATION_ID={automation_id!r}\n"
    )

    report.write(
        f"  KEYBOARD_FOCUSABLE={focusable}\n"
        f"  HAS_KEYBOARD_FOCUS={focused}\n"
        f"  OFFSCREEN={offscreen}\n"
        f"  BOUNDING_RECTANGLE={rect}\n"
        f"  PATTERNS={pattern_list(element)}\n"
    )


def inspect_target(root, walker, target_classes, report):

    stack = [(root, 0)]
    visited = 0
    matches = 0

    while stack and visited < MAX_NODES:

        element, depth = stack.pop()
        visited += 1

        class_name = prop(element, "CurrentClassName") or ""
        control_type = prop(element, "CurrentControlType")

        if control_type == 50004 and any(
            target in class_name for target in target_classes
        ):

            matches += 1

            report.write("\n")
            report.write("=" * 70 + "\n")
            report.write(f"TARGET MATCH #{matches}\n")
            report.write("=" * 70 + "\n")

            # Target element
            describe(element, depth, report)

            # Walk upward using UIA parent navigation.
            parent = walker.GetParentElement(element)
            ancestor_depth = depth - 1
            ancestor_count = 0

            while parent is not None and ancestor_count < MAX_DEPTH:

                report.write("ANCESTOR:\n")
                describe(parent, ancestor_depth, report)

                parent = walker.GetParentElement(parent)
                ancestor_depth -= 1
                ancestor_count += 1

        if depth >= MAX_DEPTH:
            continue

        try:
            child = walker.GetFirstChildElement(element)
        except Exception:
            continue

        siblings = 0

        while child is not None and siblings < MAX_NODES:

            stack.append((child, depth + 1))
            siblings += 1

            try:
                child = walker.GetNextSiblingElement(child)
            except Exception:
                break

    report.write(f"\nNODES_VISITED={visited}\n")
    report.write(f"MATCHES={matches}\n")


def main():

    uia = IUIA().iuia
    walker = uia.ControlViewWalker

    desktop = Desktop(backend="uia")
    windows = desktop.windows(visible_only=True)

    with OUTPUT.open("w", encoding="utf-8") as report:

        report.write("P0.3 TARGET VALIDATION\n")

        for window in windows:

            try:
                pid = window.process_id()
                process = (
                    psutil.Process(pid)
                    .name()
                    .lower()
                    .removesuffix(".exe")
                )

                if process not in TARGETS:
                    continue

                report.write("\n\n")
                report.write("#" * 70 + "\n")
                report.write(f"APPLICATION={process}\n")
                report.write(f"PID={pid}\n")

                inspect_target(
                    window.element_info.element,
                    walker,
                    TARGETS[process],
                    report
                )

            except Exception as exc:

                report.write(
                    f"APPLICATION ERROR: {type(exc).__name__}: {exc}\n"
                )

    print(f"Validation completed: {OUTPUT}")


if __name__ == "__main__":
    main()
