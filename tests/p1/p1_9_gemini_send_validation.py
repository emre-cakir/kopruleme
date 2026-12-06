
import time
import psutil
from pywinauto import Desktop
from pywinauto.keyboard import send_keys


PROCESS_NAMES = {"gemini"}
EXPECTED = "DOBBY_P1_8_SEND_VALIDATION_GEMINI"
PLACEHOLDER = "Gemini'a sorun\n"

KEYWORDS = (
    "send", "submit", "gönder", "yolla",
    "arrow", "message", "mesaj"
)

MAX_BUTTONS = 80
MAX_OTHER_CONTROLS = 40


def get_value(control):
    try:
        return control.iface_value.CurrentValue
    except Exception:
        return None


def inspect_controls(window):
    print("\n--- GEMINI CONTROL INSPECTION ---")

    button_count = 0
    other_count = 0

    for control_type in ("Button", "Custom", "Image"):
        try:
            controls = window.descendants(
                control_type=control_type
            )
        except Exception:
            continue

        for control in controls:
            try:
                element = control.element_info.element
                name = element.CurrentName or ""
                aid = element.CurrentAutomationId or ""
                cls = element.CurrentClassName or ""

                metadata = (name + " " + aid + " " + cls).lower()

                if control_type == "Button":
                    button_count += 1
                    if button_count > MAX_BUTTONS:
                        continue
                else:
                    if not any(k in metadata for k in KEYWORDS):
                        continue

                    other_count += 1
                    if other_count > MAX_OTHER_CONTROLS:
                        continue

                try:
                    invoke = bool(control.iface_invoke)
                except Exception:
                    invoke = False

                print(
                    f"TYPE={control_type} "
                    f"NAME={name!r} "
                    f"AID={aid!r} "
                    f"CLASS={cls!r} "
                    f"ENABLED={int(element.CurrentIsEnabled)} "
                    f"OFFSCREEN={int(element.CurrentIsOffscreen)} "
                    f"INVOKE={int(invoke)}"
                )

            except Exception as exc:
                print("CONTROL_ERROR=", repr(exc))

    print(f"BUTTONS_INSPECTED={min(button_count, MAX_BUTTONS)}")
    print(f"OTHER_CANDIDATES={min(other_count, MAX_OTHER_CONTROLS)}")


def main():
    print("DOBBY P1.9 - GEMINI SEND VALIDATION")
    print("NO CLICK / NO INVOKE / NO ENTER")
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
            cls = control.element_info.element.CurrentClassName or ""
            if "ql-editor" in cls:
                editor = control
                break
        except Exception:
            continue

    if editor is None:
        print("EDITOR_FOUND=0")
        return

    print("EDITOR_FOUND=1")

    before = get_value(editor)
    print(f"VALUE_BEFORE={before!r}")

    if before not in ("", None, PLACEHOLDER):
        print("ABORT=EDITOR_NOT_EMPTY")
        return

    try:
        editor.set_focus()
        send_keys(EXPECTED, pause=0.08)
        time.sleep(0.7)

        actual = get_value(editor)

        # Yalnızca beklenen metnin son karakteri eksikse
        # eksik karakteri tamamla.
        if actual == EXPECTED[:-1]:
            print("FINAL_CHARACTER_MISSING=1")
            send_keys("I", pause=0.1)
            time.sleep(0.7)
            actual = get_value(editor)

        print(f"VALUE_AFTER={actual!r}")

        if actual != EXPECTED:
            print("INPUT_VERIFIED=0")
            print("ABORT=TEXT_MISMATCH")
            return

        print("INPUT_VERIFIED=1")

    except Exception as exc:
        print("INPUT_ERROR=", repr(exc))
        return

    inspect_controls(window)

    print("\nENTER_PRESSED=0")
    print("CLICK_PERFORMED=0")
    print("INVOKE_PERFORMED=0")
    print("MESSAGE_SENT=0")


if __name__ == "__main__":
    main()
