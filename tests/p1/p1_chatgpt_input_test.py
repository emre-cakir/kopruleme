
import sys
import traceback

import psutil
from pywinauto import Desktop


TEST_TEXT = "DOBBY_P1_INPUT_TEST_20261206"
TARGET_CLASS = "ProseMirror"
TARGET_CONTROL_TYPE = "Edit"

ALLOWED_PROCESS_NAMES = {"chat", "chatgpt"}


def find_chatgpt_editor():
    desktop = Desktop(backend="uia")

    for window in desktop.windows(visible_only=True):
        try:
            pid = window.process_id()

            process_name = (
                psutil.Process(pid)
                .name()
                .lower()
                .removesuffix(".exe")
            )

            if process_name not in ALLOWED_PROCESS_NAMES:
                continue

            for control in window.descendants(
                control_type=TARGET_CONTROL_TYPE
            ):
                try:
                    if (
                        control.element_info.class_name
                        == TARGET_CLASS
                    ):
                        return control, pid

                except Exception:
                    continue

        except Exception:
            continue

    return None, None


def main():
    print("DOBBY P1 - CHATGPT INPUT TEST")
    print("MODE: CONTROLLED INPUT")
    print("MESSAGE WILL NOT BE SENT")
    print("-" * 60)

    editor, pid = find_chatgpt_editor()

    if editor is None:
        print("RESULT=FAIL")
        print("REASON=TARGET_EDITOR_NOT_FOUND")
        return 1

    print(f"TARGET_PID={pid}")
    print("TARGET_CLASS=ProseMirror")

    try:
        value_pattern = editor.iface_value
        current_value = value_pattern.CurrentValue

        PLACEHOLDER = "ChatGPT'ye sor\n"

        if current_value not in ("", PLACEHOLDER):
            print("RESULT=ABORTED")
            print("REASON=EDITOR_CONTAINS_USER_CONTENT")
            print("NO_CHANGES_MADE=1")
            return 2

        print("EDITOR_EMPTY=1")

        editor.set_focus()
        print("FOCUS_REQUESTED=1")

        value_pattern.SetValue(TEST_TEXT)
        print("VALUE_SET_REQUESTED=1")

        verified_value = value_pattern.CurrentValue

        if verified_value == TEST_TEXT:
            print("RESULT=PASS")
            print("INPUT_VERIFIED=1")
        else:
            print("RESULT=FAIL")
            print("INPUT_VERIFIED=0")

        print("MESSAGE_SENT=0")
        print("ENTER_PRESSED=0")

        return 0 if verified_value == TEST_TEXT else 3

    except Exception as exc:
        print("RESULT=ERROR")
        print(f"ERROR_TYPE={type(exc).__name__}")
        print(f"ERROR={exc}")
        print("MESSAGE_SENT=0")
        return 4


if __name__ == "__main__":
    sys.exit(main())
