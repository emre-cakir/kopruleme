
import sys
import time
import psutil

from pywinauto import Desktop
from pywinauto.keyboard import send_keys


TEST_TEXT = "DOBBY_P1_KEYBOARD_TEST_20261206"
PLACEHOLDER = "ChatGPT'ye sor\n"

def main():
    print("DOBBY P1.3 - KEYBOARD INPUT TEST")
    print("MESSAGE WILL NOT BE SENT")

    target = None
    target_window = None

    for window in Desktop(backend="uia").windows(
        visible_only=True
    ):
        try:
            pid = window.process_id()
            name = (
                psutil.Process(pid).name()
                .lower()
                .removesuffix(".exe")
            )

            if name not in {"chat", "chatgpt"}:
                continue

            for control in window.descendants(
                control_type="Edit"
            ):
                if (
                    control.element_info.class_name
                    == "ProseMirror"
                ):
                    target = control
                    target_window = window
                    break

            if target is not None:
                break

        except Exception:
            continue

    if target is None:
        print("RESULT=FAIL")
        print("REASON=TARGET_NOT_FOUND")
        return 1

    print("TARGET_FOUND=1")

    try:
        current = target.iface_value.CurrentValue

        if current != PLACEHOLDER and current != "":
            print("RESULT=ABORTED")
            print("REASON=EDITOR_NOT_EMPTY")
            return 2

        target_window.set_focus()
        target.set_focus()
        time.sleep(0.5)

        focused = bool(
            target.iface_element.CurrentHasKeyboardFocus
        )

        print(f"EDITOR_HAS_FOCUS={int(focused)}")

        if not focused:
            print("RESULT=ABORTED")
            print("REASON=FOCUS_NOT_CONFIRMED")
            return 3

        send_keys(TEST_TEXT, pause=0.02)
        time.sleep(1)

        result = target.iface_value.CurrentValue

        print(f"VALUE_AFTER_INPUT={result!r}")

        if TEST_TEXT in result:
            print("RESULT=PASS")
            print("INPUT_VERIFIED=1")
        else:
            print("RESULT=INCONCLUSIVE")
            print("INPUT_VERIFIED=0")

        print("MESSAGE_SENT=0")
        print("ENTER_PRESSED=0")

        return 0

    except Exception as exc:
        print("RESULT=ERROR")
        print(f"ERROR_TYPE={type(exc).__name__}")
        print(f"ERROR={exc}")
        print("MESSAGE_SENT=0")
        return 4


if __name__ == "__main__":
    sys.exit(main())
