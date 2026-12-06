
import sys
import time
import psutil

from pywinauto import Desktop
from pywinauto.keyboard import send_keys


TEST_TEXT = "DOBBY_P1_GEMINI_TEST_20261206"
PLACEHOLDER = "Gemini'a sorun\n"


def main():
    print("DOBBY P1.6 - GEMINI KEYBOARD TEST")
    print("MESSAGE WILL NOT BE SENT")
    print("-" * 55)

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

            if name != "gemini":
                continue

            for control in window.descendants(
                control_type="Edit"
            ):
                if "ql-editor" in (
                    control.element_info.class_name or ""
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

        if current not in ("", PLACEHOLDER, PLACEHOLDER + "\n"):
            print("RESULT=ABORTED")
            print("REASON=EDITOR_NOT_EMPTY")
            print(f"CURRENT_VALUE={current!r}")
            return 2

        print("EDITOR_EMPTY=1")

        target_window.set_focus()
        target.set_focus()
        time.sleep(0.7)

        element = target.element_info.element
        focused = bool(element.CurrentHasKeyboardFocus)

        print(f"EDITOR_HAS_FOCUS={int(focused)}")

        if not focused:
            print("RESULT=ABORTED")
            print("REASON=FOCUS_NOT_CONFIRMED")
            return 3

        send_keys(TEST_TEXT, pause=0.02)
        time.sleep(1)

        value_result = target.iface_value.CurrentValue
        text_result = (
            target.iface_text.DocumentRange.GetText(-1)
        )

        print(f"VALUE_PATTERN={value_result!r}")
        print(f"TEXT_PATTERN={text_result!r}")

        if (
            TEST_TEXT in value_result
            and TEST_TEXT in text_result
        ):
            print("RESULT=PASS")
            print("INPUT_VERIFIED=1")
        else:
            print("RESULT=FAIL")
            print("INPUT_VERIFIED=0")

        print("MESSAGE_SENT=0")
        print("ENTER_PRESSED=0")

        return 0 if TEST_TEXT in value_result and TEST_TEXT in text_result else 4

    except Exception as exc:
        print("RESULT=ERROR")
        print(f"ERROR_TYPE={type(exc).__name__}")
        print(f"ERROR={exc}")
        print("MESSAGE_SENT=0")
        return 5


if __name__ == "__main__":
    sys.exit(main())
