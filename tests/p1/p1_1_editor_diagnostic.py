
from pywinauto import Desktop
import psutil


TARGET_CLASS = "ProseMirror"
ALLOWED_NAMES = {"chat", "chatgpt"}


def main():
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

            if name not in ALLOWED_NAMES:
                continue

            for control in window.descendants(
                control_type="Edit"
            ):
                try:
                    if (
                        control.element_info.class_name
                        != TARGET_CLASS
                    ):
                        continue

                    print("TARGET_FOUND=1")

                    value = control.iface_value.CurrentValue

                    print(f"VALUE_TYPE={type(value).__name__}")
                    print(f"VALUE_IS_NONE={value is None}")
                    print(f"VALUE_REPR={repr(value)}")
                    print(f"VALUE_LENGTH={len(value) if value is not None else 'NONE'}")

                    print("NO_CHANGES_MADE=1")
                    return

                except Exception as exc:
                    print("CONTROL_ERROR=", repr(exc))

        except Exception:
            continue

    print("TARGET_FOUND=0")


if __name__ == "__main__":
    main()
