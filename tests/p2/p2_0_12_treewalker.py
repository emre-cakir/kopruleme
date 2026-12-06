
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
import comtypes.client
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_12_treewalker.txt"
TARGET_NAMES = {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}

def prop(element, name):
    try:
        return getattr(element, name)
    except Exception:
        return ""

def find_element(root, walker, target_class, max_nodes=10000):
    stack = [root]
    visited = 0

    while stack and visited < max_nodes:
        element = stack.pop()
        visited += 1

        if target_class in str(prop(element, "CurrentClassName")):
            return element, visited

        try:
            child = walker.GetFirstChildElement(element)
            siblings = []

            while child:
                siblings.append(child)
                child = walker.GetNextSiblingElement(child)

            stack.extend(reversed(siblings))
        except Exception:
            pass

    return None, visited

def inspect_tail(scroll, walker, limit=18):
    items = []

    try:
        child = walker.GetFirstChildElement(scroll)

        while child:
            items.append(child)
            child = walker.GetNextSiblingElement(child)
    except Exception:
        pass

    result = []

    for element in items[-limit:]:
        result.append((
            prop(element, "CurrentControlType"),
            prop(element, "CurrentClassName"),
            prop(element, "CurrentName")
        ))

    return len(items), result

lines = []

try:
    windows = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            if psutil.Process(w.process_id()).name().casefold() in TARGET_NAMES:
                windows.append(w)
        except Exception:
            pass

    lines.append(f"WINDOW_COUNT={len(windows)}")

    if len(windows) != 1:
        raise RuntimeError("CHATGPT_WINDOW_NOT_UNIQUE")

    automation = comtypes.client.CreateObject(
        "UIAutomationClient.CUIAutomation"
    )

    root = automation.ElementFromHandle(windows[0].handle)
    lines.append("UIAUTOMATION_CREATED=1")

    views = (
        ("RAW", automation.RawViewWalker),
        ("CONTROL", automation.ControlViewWalker),
        ("CONTENT", automation.ContentViewWalker)
    )

    for view_name, walker in views:
        lines.append(f"\nVIEW={view_name}")

        scroll, visited = find_element(
            root, walker, "thread-scroll-container"
        )

        lines.append(f"NODES_VISITED={visited}")
        lines.append(f"SCROLL_FOUND={int(scroll is not None)}")

        if scroll is None:
            continue

        total, tail = inspect_tail(scroll, walker)

        lines.append(f"DIRECT_CHILDREN={total}")

        for index, (ctype, cls, name) in enumerate(tail):
            value = str(name).replace("\n", " ")[:120]
            lines.append(
                f"TAIL_{index}: TYPE={ctype} CLASS={str(cls)[:100]!r} NAME={value!r}"
            )

    lines.append("\nRESULT=COMPLETE")

except Exception as exc:
    lines.append(f"ERROR={type(exc).__name__}: {exc}")
    lines.append("RESULT=FAILED")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"REPORT_CREATED={REPORT}")
