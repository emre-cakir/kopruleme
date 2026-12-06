
import psutil
from pywinauto import Desktop

TARGET_CLASS = "ProseMirror"

for window in Desktop(backend="uia").windows(visible_only=True):
    try:
        pid = window.process_id()
        name = (
            psutil.Process(pid).name()
            .lower()
            .removesuffix(".exe")
        )

        if name not in {"chat", "chatgpt"}:
            continue

        print(f"WINDOW_PID={pid}")

        for control in window.descendants(control_type="Edit"):
            try:
                if control.element_info.class_name != TARGET_CLASS:
                    continue

                print("TARGET_FOUND=1")

                element = control.element_info.element

                print(
                    "HAS_KEYBOARD_FOCUS=",
                    element.CurrentHasKeyboardFocus
                )
                print(
                    "KEYBOARD_FOCUSABLE=",
                    element.CurrentIsKeyboardFocusable
                )
                print(
                    "OFFSCREEN=",
                    element.CurrentIsOffscreen
                )

                try:
                    value = control.iface_value.CurrentValue
                    print("VALUE_PATTERN=", repr(value))
                except Exception as exc:
                    print("VALUE_PATTERN_ERROR=", repr(exc))

                try:
                    text_pattern = control.iface_text
                    document = text_pattern.DocumentRange
                    text_value = document.GetText(-1)

                    print("TEXT_PATTERN_AVAILABLE=1")
                    print("TEXT_PATTERN_VALUE=", repr(text_value))

                except Exception as exc:
                    print("TEXT_PATTERN_AVAILABLE=0")
                    print("TEXT_PATTERN_ERROR=", repr(exc))

                print("NO_CHANGES_MADE=1")

            except Exception as exc:
                print("CONTROL_ERROR=", repr(exc))

    except Exception:
        continue
