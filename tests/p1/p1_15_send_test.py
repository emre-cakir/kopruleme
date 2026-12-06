
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import time
import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p1_15_send_report.txt"
TEST_TEXT = "DOBBY_P1_SEND_TEST"

def run():
    out = []
    windows = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            if psutil.Process(w.process_id()).name().casefold() in {"gemini", "gemini.exe"}:
                windows.append(w)
        except Exception:
            pass

    out.append(f"WINDOW_COUNT={len(windows)}")
    if len(windows) != 1:
        out.append("RESULT=ABORT_WINDOW_COUNT")
        return out

    w = windows[0]
    editors = [
        e for e in w.descendants(control_type="Edit")
        if "ql-editor" in e.element_info.class_name
    ]

    out.append(f"EDITOR_COUNT={len(editors)}")
    if len(editors) != 1:
        out.append("RESULT=ABORT_EDITOR_COUNT")
        return out

    editor = editors[0]
    before = editor.iface_value.CurrentValue
    out.append(f"VALUE_BEFORE={before!r}")

    if before.strip() != "Gemini'a sorun":
        out.append("RESULT=ABORT_EDITOR_NOT_EMPTY")
        return out

    editor.set_focus()
    time.sleep(0.5)

    if not w.is_active():
        out.append("RESULT=ABORT_WINDOW_NOT_ACTIVE")
        return out

    editor.type_keys(TEST_TEXT, with_spaces=True)
    time.sleep(0.7)

    value = editor.iface_value.CurrentValue
    out.append(f"VALUE_AFTER={value!r}")

    if TEST_TEXT not in value:
        out.append("RESULT=ABORT_INPUT_NOT_VERIFIED")
        return out

    wrappers = [
        c for c in w.descendants(control_type="Group")
        if "trailing-actions-wrapper" in c.element_info.class_name
    ]

    out.append(f"WRAPPER_COUNT={len(wrappers)}")
    if len(wrappers) != 1:
        out.append("RESULT=ABORT_WRAPPER_COUNT")
        return out

    groups = [
        c for c in wrappers[0].descendants(control_type="Group")
        if "send-button" in c.element_info.class_name.split()
    ]

    out.append(f"SEND_GROUP_COUNT={len(groups)}")
    if len(groups) != 1:
        out.append("RESULT=ABORT_SEND_GROUP_COUNT")
        return out

    buttons = groups[0].descendants(control_type="Button")
    buttons = [
        b for b in buttons
        if b.element_info.name == "Mesaj gönder"
    ]

    out.append(f"SEND_BUTTON_COUNT={len(buttons)}")
    if len(buttons) != 1:
        out.append("RESULT=ABORT_SEND_BUTTON_COUNT")
        return out

    button = buttons[0]
    out.append(f"BUTTON_ENABLED={button.is_enabled()}")
    out.append(f"BUTTON_VISIBLE={not button.is_offscreen()}")

    if not button.is_enabled() or button.is_offscreen():
        out.append("RESULT=ABORT_BUTTON_STATE")
        return out

    invoke = button.iface_invoke
    out.append("INVOKE_PATTERN=1")

    out.append("SEND_ATTEMPTED=1")
    invoke.Invoke()
    time.sleep(2)

    after = editor.iface_value.CurrentValue
    out.append(f"VALUE_AFTER_SEND={after!r}")
    out.append("AUTOMATIC_RETRY=0")
    out.append("RESULT=SEND_ACTION_RETURNED")

    return out

try:
    result = run()
except Exception as exc:
    result = [
        f"ERROR={type(exc).__name__}: {exc}",
        "SEND_OUTCOME=MAY_BE_UNCERTAIN",
        "AUTOMATIC_RETRY=0"
    ]

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(result) + "\n")
