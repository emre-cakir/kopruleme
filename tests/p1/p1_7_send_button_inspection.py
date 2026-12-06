
import psutil
from pywinauto import Desktop


TARGETS = {
    "chatgpt": {"chat", "chatgpt"},
    "gemini": {"gemini"},
}

KEYWORDS = (
    "send", "submit", "gönder", "yolla",
    "arrow", "message", "mesaj"
)

MAX_BUTTONS_PER_APP = 100


def get_rect(element):
    try:
        rect = element.CurrentBoundingRectangle
        return (
            f"L={rect.left},T={rect.top},"
            f"R={rect.right},B={rect.bottom}"
        )
    except Exception:
        return "UNAVAILABLE"


def inspect_application(app_name, process_names):
    print("\n" + "=" * 65)
    print(f"APPLICATION={app_name}")
    print("=" * 65)

    found_window = False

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

            if process_name not in process_names:
                continue

            found_window = True
            print(f"WINDOW_PID={pid}")

            buttons = window.descendants(
                control_type="Button"
            )

            printed = 0

            for button in buttons:
                if printed >= MAX_BUTTONS_PER_APP:
                    print("BUTTON_LIMIT_REACHED=1")
                    break

                try:
                    element = button.element_info.element

                    name = element.CurrentName or ""
                    automation_id = (
                        element.CurrentAutomationId or ""
                    )
                    class_name = (
                        element.CurrentClassName or ""
                    )

                    metadata = (
                        name + " " +
                        automation_id + " " +
                        class_name
                    ).lower()

                    if not any(
                        keyword in metadata
                        for keyword in KEYWORDS
                    ):
                        continue

                    printed += 1

                    print(f"\nBUTTON_INDEX={printed}")
                    print(f"NAME={name!r}")
                    print(f"AUTOMATION_ID={automation_id!r}")
                    print(f"CLASS={class_name!r}")
                    print(
                        "ENABLED=",
                        element.CurrentIsEnabled
                    )
                    print(
                        "OFFSCREEN=",
                        element.CurrentIsOffscreen
                    )
                    print(
                        "RECTANGLE=",
                        get_rect(element)
                    )

                    try:
                        pattern = button.iface_invoke
                        invoke_available = bool(pattern)
                    except Exception:
                        invoke_available = False

                    print(
                        f"INVOKE_PATTERN_AVAILABLE="
                        f"{int(invoke_available)}"
                    )

                except Exception as exc:
                    print("BUTTON_INSPECTION_ERROR=", repr(exc))

            print(f"CANDIDATES_PRINTED={printed}")

        except Exception as exc:
            print("WINDOW_INSPECTION_ERROR=", repr(exc))

    if not found_window:
        print("APPLICATION_WINDOW_FOUND=0")

    print("ACTIONS_PERFORMED=0")
    print("MESSAGE_SENT=0")


def main():
    print("DOBBY P1.7 - SEND BUTTON INSPECTION")
    print("READ-ONLY MODE")
    print("NO CLICKS / NO INVOKE / NO KEYBOARD INPUT")

    for app_name, process_names in TARGETS.items():
        inspect_application(app_name, process_names)


if __name__ == "__main__":
    main()
