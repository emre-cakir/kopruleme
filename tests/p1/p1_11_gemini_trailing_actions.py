
import psutil
import sys
from pywinauto import Desktop

PROCESS_NAMES = {"gemini"}
TARGET_CLASS = "trailing-actions-wrapper"
MAX_DEPTH = 5
MAX_NODES = 100


def inspect(control, depth, counter):
    if counter[0] >= MAX_NODES:
        return

    counter[0] += 1
    indent = "  " * depth

    try:
        e = control.element_info.element
        rect = e.CurrentBoundingRectangle

        print(
            f"{indent}TYPE={control.element_info.control_type} "
            f"NAME={e.CurrentName!r} "
            f"CLASS={e.CurrentClassName!r} "
            f"AID={e.CurrentAutomationId!r} "
            f"ENABLED={int(e.CurrentIsEnabled)} "
            f"OFFSCREEN={int(e.CurrentIsOffscreen)} "
            f"RECT={rect.left},{rect.top},"
            f"{rect.right},{rect.bottom}"
        )

        for pattern in (
            "iface_invoke",
            "iface_value",
            "iface_text",
            "iface_toggle",
            "iface_selection"
        ):
            try:
                available = bool(getattr(control, pattern))
            except Exception:
                available = False

            print(
                f"{indent}  {pattern.upper()}="
                f"{int(available)}"
            )

    except Exception as exc:
        print(indent + "CONTROL_ERROR=" + repr(exc))
        return

    if depth >= MAX_DEPTH:
        return

    try:
        children = control.children()
    except Exception as exc:
        print(indent + "CHILD_ERROR=" + repr(exc))
        return

    for child in children:
        inspect(child, depth + 1, counter)


def main():
    sys.stdout.reconfigure(
        encoding="utf-8",
        errors="backslashreplace"
    )

    sys.stderr.reconfigure(
        encoding="utf-8",
        errors="backslashreplace"
    )
    print("DOBBY P1.11 - TRAILING ACTIONS INSPECTION")
    print("READ ONLY")
    print("NO CLICK / NO INVOKE / NO KEYBOARD")
    print("MESSAGE WILL NOT BE SENT")

    window = None

    for candidate in Desktop(backend="uia").windows(
        visible_only=True
    ):
        try:
            name = (
                psutil.Process(candidate.process_id())
                .name().lower().removesuffix(".exe")
            )

            if name in PROCESS_NAMES:
                window = candidate
                break
        except Exception:
            continue

    if window is None:
        print("WINDOW_FOUND=0")
        return

    print("WINDOW_FOUND=1")

    wrappers = []

    for control in window.descendants():
        try:
            cls = (
                control.element_info.element.CurrentClassName
                or ""
            )

            if TARGET_CLASS in cls:
                wrappers.append(control)
        except Exception:
            continue

    print("WRAPPERS_FOUND=", len(wrappers))

    if not wrappers:
        return

    for index, wrapper in enumerate(wrappers):
        print(f"\n=== WRAPPER {index} ===")
        counter = [0]
        inspect(wrapper, 0, counter)
        print("NODES_INSPECTED=", counter[0])

    print("\nINSPECTION_COMPLETE=1")
    print("NO_ACTION_PERFORMED=1")


if __name__ == "__main__":
    main()
