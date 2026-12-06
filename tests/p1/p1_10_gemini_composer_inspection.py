
import psutil
from pywinauto import Desktop

PROCESS_NAMES = {"gemini"}
MAX_DEPTH = 4
MAX_CHILDREN = 100


def get_meta(control):
    try:
        e = control.element_info.element
        rect = e.CurrentBoundingRectangle

        return {
            "type": control.element_info.control_type,
            "name": e.CurrentName or "",
            "class": e.CurrentClassName or "",
            "aid": e.CurrentAutomationId or "",
            "enabled": bool(e.CurrentIsEnabled),
            "offscreen": bool(e.CurrentIsOffscreen),
            "rect": (
                f"{rect.left},{rect.top},"
                f"{rect.right},{rect.bottom}"
            )
        }
    except Exception as exc:
        return {"error": repr(exc)}


def print_control(control, depth):
    m = get_meta(control)
    indent = "  " * depth

    if "error" in m:
        print(indent + "ERROR=" + m["error"])
        return

    print(
        f"{indent}TYPE={m['type']} "
        f"NAME={m['name']!r} "
        f"AID={m['aid']!r} "
        f"CLASS={m['class']!r} "
        f"ENABLED={int(m['enabled'])} "
        f"OFFSCREEN={int(m['offscreen'])} "
        f"RECT={m['rect']}"
    )

    for pattern in (
        "iface_invoke",
        "iface_value",
        "iface_text",
        "iface_legacy_iaccessible"
    ):
        try:
            available = bool(getattr(control, pattern))
        except Exception:
            available = False

        print(f"{indent}  {pattern.upper()}={int(available)}")


def main():
    print("DOBBY P1.10 - GEMINI COMPOSER INSPECTION")
    print("READ ONLY")
    print("NO CLICK / NO INVOKE / NO KEYBOARD INPUT")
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

    editor = None

    for control in window.descendants(control_type="Edit"):
        try:
            cls = (
                control.element_info.element.CurrentClassName
                or ""
            )
            if "ql-editor" in cls:
                editor = control
                break
        except Exception:
            continue

    if editor is None:
        print("EDITOR_FOUND=0")
        return

    print("EDITOR_FOUND=1")

    print("\n=== EDITOR ===")
    print_control(editor, 0)

    current = editor

    for depth in range(1, MAX_DEPTH + 1):
        try:
            current = current.parent()
            if current is None:
                break

            print(f"\n=== ANCESTOR LEVEL {depth} ===")
            print_control(current, 0)

            children = current.children()

            print(f"DIRECT_CHILDREN={len(children)}")

            for index, child in enumerate(
                children[:MAX_CHILDREN]
            ):
                print(f"CHILD_INDEX={index}")
                print_control(child, 1)

        except Exception as exc:
            print("ANCESTOR_ERROR=", repr(exc))
            break

    print("\nINSPECTION_COMPLETE=1")
    print("NO_ACTION_PERFORMED=1")


if __name__ == "__main__":
    main()
