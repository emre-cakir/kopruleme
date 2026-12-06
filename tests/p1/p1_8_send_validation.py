
import psutil
from pywinauto import Desktop
from pywinauto.keyboard import send_keys


TESTS = {
    "chatgpt": {
        "processes": {"chat", "chatgpt"},
        "class_keyword": "ProseMirror",
        "placeholder": "ChatGPT'ye sor\n",
        "text": "DOBBY_P1_8_SEND_VALIDATION_CHATGPT",
    },
    "gemini": {
        "processes": {"gemini"},
        "class_keyword": "ql-editor",
        "placeholder": "Gemini'a sorun\n",
        "text": "DOBBY_P1_8_SEND_VALIDATION_GEMINI",
    },
}

KEYWORDS = (
    "send", "submit", "gönder", "yolla",
    "arrow", "message", "mesaj"
)

MAX_CONTROLS = 120


def get_element(control):
    return control.element_info.element


def get_value(control):
    try:
        return control.iface_value.CurrentValue
    except Exception:
        try:
            return control.get_value()
        except Exception:
            return None


def get_rect(element):
    try:
        r = element.CurrentBoundingRectangle
        return (
            f"L={r.left},T={r.top},"
            f"R={r.right},B={r.bottom}"
        )
    except Exception:
        return "UNAVAILABLE"


def inspect_controls(window, app_name):
    print("\n--- CONTROL INSPECTION ---")

    total = 0

    for control_type in ("Button", "Custom", "Image"):
        try:
            controls = window.descendants(
                control_type=control_type
            )
        except Exception:
            continue

        for control in controls:
            if total >= MAX_CONTROLS:
                print("CONTROL_LIMIT_REACHED=1")
                return

            try:
                element = get_element(control)

                name = element.CurrentName or ""
                automation_id = (
                    element.CurrentAutomationId or ""
                )
                class_name = (
                    element.CurrentClassName or ""
                )

                metadata = (
                    name + " " + automation_id + " "
                    + class_name
                ).lower()

                # Tüm Button kontrolleri ve diğer
                # türlerde anahtar kelime eşleşmeleri.
                if (
                    control_type != "Button"
                    and not any(k in metadata for k in KEYWORDS)
                ):
                    continue

                total += 1

                print(f"\nTYPE={control_type}")
                print(f"NAME={name!r}")
                print(f"AUTOMATION_ID={automation_id!r}")
                print(f"CLASS={class_name!r}")
                print(
                    f"ENABLED={int(element.CurrentIsEnabled)}"
                )
                print(
                    f"OFFSCREEN={int(element.CurrentIsOffscreen)}"
                )
                print(f"RECTANGLE={get_rect(element)}")

                try:
                    invoke = bool(control.iface_invoke)
                except Exception:
                    invoke = False

                print(f"INVOKE_PATTERN={int(invoke)}")

            except Exception as exc:
                print("INSPECTION_ERROR=", repr(exc))

    print(f"CONTROLS_PRINTED={total}")


def inspect_application(app_name, config):
    print("\n" + "=" * 70)
    print(f"APPLICATION={app_name}")
    print("=" * 70)

    target_window = None

    for window in Desktop(backend="uia").windows(
        visible_only=True
    ):
        try:
            pid = window.process_id()
            process_name = (
                psutil.Process(pid).name()
                .lower()
                .removesuffix(".exe")
            )

            if process_name in config["processes"]:
                target_window = window
                print(f"WINDOW_PID={pid}")
                break

        except Exception:
            continue

    if target_window is None:
        print("WINDOW_FOUND=0")
        return

    editor = None

    for control in target_window.descendants(
        control_type="Edit"
    ):
        try:
            element = get_element(control)
            class_name = element.CurrentClassName or ""

            if config["class_keyword"] in class_name:
                editor = control
                break

        except Exception:
            continue

    if editor is None:
        print("EDITOR_FOUND=0")
        return

    print("EDITOR_FOUND=1")

    before = get_value(editor)
    print(f"EDITOR_VALUE_BEFORE={before!r}")

    # Güvenli başlangıç kontrolü.
    if before not in ("", None, config["placeholder"]):
        print("ABORT=EDITOR_NOT_EMPTY")
        return

    try:
        editor.set_focus()
        print("EDITOR_FOCUS_REQUESTED=1")

        send_keys(config["text"], pause=0.03)

    except Exception as exc:
        print("INPUT_ERROR=", repr(exc))
        return

    after = get_value(editor)

    print(f"EDITOR_VALUE_AFTER={after!r}")

    if after != config["text"]:
        print("INPUT_VERIFIED=0")
        print("ABORT=TEXT_VERIFICATION_FAILED")
        return

    print("INPUT_VERIFIED=1")

    # Yalnızca metadata incelemesi.
    inspect_controls(target_window, app_name)

    print("KEYBOARD_ENTER_PRESSED=0")
    print("CLICK_PERFORMED=0")
    print("INVOKE_PERFORMED=0")
    print("MESSAGE_SENT=0")


def main():
    print("DOBBY P1.8 - SEND VALIDATION")
    print("CONTROLLED DRAFT INPUT")
    print("NO MESSAGE WILL BE SENT")
    print("-" * 70)

    for app_name, config in TESTS.items():
        inspect_application(app_name, config)

    print("\n" + "=" * 70)
    print("P1.8 TEST FINISHED")
    print("MESSAGE_SENT=0")
    print("=" * 70)


if __name__ == "__main__":
    main()
