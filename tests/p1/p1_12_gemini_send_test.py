import sys
import time
import psutil
from pywinauto import Desktop

TEST_TEXT = "DOBBY_P1_SEND_TEST"

sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")


def abort(reason):
    print(f"RESULT=ABORT")
    print(f"REASON={reason}")
    raise SystemExit(1)


def main():
    print("DOBBY P1.12 - GEMINI SINGLE SEND TEST")
    print("ONE MESSAGE ONLY")
    print("-" * 50)

    desktop = Desktop(backend="uia")
    windows = []

    for w in desktop.windows(visible_only=True):
        try:
            if psutil.Process(w.process_id()).name().casefold() in {"gemini", "gemini.exe"}:
                windows.append(w)
        except Exception:
            continue

    if len(windows) != 1:
        abort(f"GEMINI_WINDOW_COUNT_{len(windows)}")

    window = windows[0]
    print("WINDOW_FOUND=1")

    editors = [
        e for e in window.descendants(control_type="Edit")
        if "ql-editor" in e.element_info.class_name
    ]

    if len(editors) != 1:
        abort(f"EDITOR_COUNT_{len(editors)}")

    editor = editors[0]

    try:
        value_before = editor.iface_value.CurrentValue
    except Exception as exc:
        abort(f"EDITOR_VALUE_READ_FAILED_{type(exc).__name__}")

    print(f"EDITOR_VALUE_BEFORE={value_before!r}")

    allowed_empty_values = {
        "",
        "Gemini'a sorun\n",
        "Gemini'a sorun",
    }

    if value_before not in allowed_empty_values:
        abort("EDITOR_NOT_EMPTY")

    editor.set_focus()
    editor.type_keys(TEST_TEXT, with_spaces=True, set_foreground=True)
    time.sleep(0.5)

    try:
        value_after = editor.iface_value.CurrentValue
    except Exception as exc:
        abort(f"EDITOR_VALUE_VERIFY_FAILED_{type(exc).__name__}")

    print(f"EDITOR_VALUE_AFTER={value_after!r}")

    if value_after != TEST_TEXT:
        abort("INPUT_VERIFICATION_FAILED")

    print("INPUT_VERIFIED=1")

    wrappers = [
        c for c in window.descendants()
        if "trailing-actions-wrapper" in c.element_info.class_name
    ]

    if len(wrappers) != 1:
        abort(f"TRAILING_WRAPPER_COUNT_{len(wrappers)}")

    send_groups = [
        c for c in wrappers[0].descendants()
        if c.element_info.control_type == "Group"
        and "send-button" in c.element_info.class_name.split()
    ]

    if len(send_groups) != 1:
        abort(f"SEND_GROUP_COUNT_{len(send_groups)}")

    buttons = send_groups[0].descendants(control_type="Button")

    if len(buttons) != 1:
        abort(f"SEND_BUTTON_COUNT_{len(buttons)}")

    button = buttons[0]

    print(f"SEND_BUTTON_NAME={button.window_text()!r}")
    print(f"SEND_BUTTON_CLASS={button.element_info.class_name!r}")

    if not button.is_enabled():
        abort("SEND_BUTTON_DISABLED")

    try:
        invoke = button.iface_invoke
    except Exception as exc:
        abort(f"INVOKE_PATTERN_UNAVAILABLE_{type(exc).__name__}")

    print("PRE_SEND_CHECKS=PASS")
    print("SEND_ACTION=INVOKE")
    print("RETRY_POLICY=NEVER")

    # Tek ve kontrollü gönderim. Bu satırdan sonra tekrar denenmez.
    invoke.Invoke()

    print("INVOKE_RETURNED=1")
    time.sleep(1)

    try:
        value_final = editor.iface_value.CurrentValue
        print(f"EDITOR_VALUE_AFTER_SEND={value_final!r}")
        print(f"EDITOR_EMPTY_AFTER_SEND={int(value_final.strip() == '')}")
    except Exception:
        print("POST_SEND_EDITOR_READ=UNAVAILABLE")

    print("MESSAGE_SEND_ATTEMPTED=1")
    print("SECOND_SEND=0")
    print("RESULT=COMPLETED")


if __name__ == "__main__":
    main()