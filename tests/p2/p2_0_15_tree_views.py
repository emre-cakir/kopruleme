
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
import comtypes.client
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_15_tree_views.txt"
TARGET_NAMES = {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}
MAX_NODES = 12000
TAIL_COUNT = 24

def read_prop(element, name):
    try:
        return getattr(element, name)
    except Exception:
        return ""

def children_of(element, walker):
    result = []
    child = walker.GetFirstChildElement(element)

    while child:
        result.append(child)
        child = walker.GetNextSiblingElement(child)

    return result

def find_scroll(root, walker):
    stack = [root]
    visited = 0

    while stack and visited < MAX_NODES:
        element = stack.pop()
        visited += 1

        cls = str(read_prop(element, "CurrentClassName"))

        if "thread-scroll-container" in cls:
            return element, visited

        try:
            stack.extend(reversed(children_of(element, walker)))
        except Exception:
            pass

    return None, visited

lines = []

try:
    windows = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            process = psutil.Process(w.process_id()).name().casefold()
            if process in TARGET_NAMES:
                windows.append(w)
        except Exception:
            pass

    lines.append(f"WINDOW_COUNT={len(windows)}")

    if len(windows) != 1:
        raise RuntimeError("CHATGPT_WINDOW_NOT_UNIQUE")

    comtypes.client.GetModule("UIAutomationCore.dll")
    import comtypes.gen.UIAutomationClient as UIA

    automation = comtypes.client.CreateObject(UIA.CUIAutomation)
    root = automation.ElementFromHandle(windows[0].handle)

    views = (
        ("RAW", automation.RawViewWalker),
        ("CONTROL", automation.ControlViewWalker),
        ("CONTENT", automation.ContentViewWalker)
    )

    for view_name, walker in views:
        lines.append(f"\nVIEW={view_name}")

        try:
            scroll, visited = find_scroll(root, walker)

            lines.append(f"NODES_VISITED={visited}")
            lines.append(f"SCROLL_FOUND={int(scroll is not None)}")

            if scroll is None:
                continue

            children = children_of(scroll, walker)
            lines.append(f"DIRECT_CHILDREN={len(children)}")

            for i, element in enumerate(children[-TAIL_COUNT:]):
                ctype = read_prop(element, "CurrentControlType")
                cls = str(read_prop(element, "CurrentClassName"))
                name = str(read_prop(element, "CurrentName"))
                name = name.replace("\n", " ").replace("\r", " ")

                lines.append(
                    f"TAIL_{i}: TYPE={ctype} "
                    f"CLASS={cls[:90]!r} "
                    f"NAME={name[:130]!r}"
                )

        except Exception as exc:
            lines.append(
                f"VIEW_ERROR={type(exc).__name__}: {exc}"
            )

    lines.append("\nRESULT=COMPLETE")

except Exception as exc:
    lines.append(f"ERROR={type(exc).__name__}: {exc}")
    lines.append("RESULT=FAILED")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
print(f"\nREPORT_CREATED={REPORT}")
