
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
import comtypes.client
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_16_raw_structure.txt"
TARGET_NAMES = {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}
MAX_NODES = 5000

def children_of(element, walker):
    result = []
    child = walker.GetFirstChildElement(element)

    while child:
        result.append(child)
        child = walker.GetNextSiblingElement(child)

    return result

def prop(element, name):
    try:
        return getattr(element, name)
    except Exception:
        return ""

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
        raise RuntimeError("WINDOW_NOT_UNIQUE")

    comtypes.client.GetModule("UIAutomationCore.dll")
    import comtypes.gen.UIAutomationClient as UIA

    automation = comtypes.client.CreateObject(UIA.CUIAutomation)
    root = automation.ElementFromHandle(windows[0].handle)
    walker = automation.RawViewWalker

    stack = [root]
    scroll = None
    visited = 0

    while stack and visited < MAX_NODES:
        element = stack.pop()
        visited += 1

        cls = str(prop(element, "CurrentClassName"))

        if "thread-scroll-container" in cls:
            scroll = element
            break

        try:
            stack.extend(reversed(children_of(element, walker)))
        except Exception:
            pass

    lines.append(f"NODES_VISITED={visited}")
    lines.append(f"SCROLL_FOUND={int(scroll is not None)}")

    if scroll is not None:
        roots = children_of(scroll, walker)
        lines.append(f"RAW_ROOT_CHILDREN={len(roots)}")

        for i, element in enumerate(roots):
            lines.append(
                f"ROOT_{i}: TYPE={prop(element, 'CurrentControlType')} "
                f"CLASS={str(prop(element, 'CurrentClassName'))[:140]!r} "
                f"NAME={str(prop(element, 'CurrentName'))[:100]!r}"
            )

        if roots:
            stack = [(roots[0], 0)]
            nodes = []

            while stack and len(nodes) < MAX_NODES:
                element, depth = stack.pop()
                nodes.append((element, depth))

                try:
                    children = children_of(element, walker)
                    stack.extend(
                        (child, depth + 1)
                        for child in reversed(children)
                    )
                except Exception:
                    pass

            lines.append(f"TRANSCRIPT_NODES={len(nodes)}")

            for i, (element, depth) in enumerate(nodes[-70:]):
                lines.append(
                    f"NODE_{i}: DEPTH={depth} "
                    f"TYPE={prop(element, 'CurrentControlType')} "
                    f"CLASS={str(prop(element, 'CurrentClassName'))[:140]!r} "
                    f"NAME={str(prop(element, 'CurrentName'))[:100]!r} "
                    f"AUTO_ID={str(prop(element, 'CurrentAutomationId'))[:70]!r}"
                )

    lines.append("RESULT=COMPLETE")

except Exception as exc:
    lines.append(f"ERROR={type(exc).__name__}: {exc}")
    lines.append("RESULT=FAILED")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
print(f"REPORT_CREATED={REPORT}")
