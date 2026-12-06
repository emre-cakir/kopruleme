
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
import comtypes.client
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_19_role_parent.txt"
TARGET_NAMES = {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}
MAX_NODES = 10000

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

def short(value, limit=130):
    return str(value).replace("\r", " ").replace("\n", " ")[:limit]

lines = []

try:
    windows = []

    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            if psutil.Process(w.process_id()).name().casefold() in TARGET_NAMES:
                windows.append(w)
        except Exception:
            pass

    if len(windows) != 1:
        raise RuntimeError(f"WINDOW_NOT_UNIQUE: {len(windows)}")

    comtypes.client.GetModule("UIAutomationCore.dll")
    import comtypes.gen.UIAutomationClient as UIA

    automation = comtypes.client.CreateObject(UIA.CUIAutomation)
    root = automation.ElementFromHandle(windows[0].handle)
    walker = automation.RawViewWalker

    stack = [root]
    scroll = None

    while stack:
        element = stack.pop()

        if "thread-scroll-container" in str(prop(element, "CurrentClassName")):
            scroll = element
            break

        try:
            stack.extend(reversed(children_of(element, walker)))
        except Exception:
            pass

    if scroll is None:
        raise RuntimeError("SCROLL_NOT_FOUND")

    roots = children_of(scroll, walker)
    nodes = []
    stack = [(roots[0], -1, 0)]

    while stack and len(nodes) < MAX_NODES:
        element, parent, child_pos = stack.pop()
        index = len(nodes)

        try:
            children = children_of(element, walker)
        except Exception:
            children = []

        nodes.append({
            "element": element,
            "parent": parent,
            "position": child_pos,
            "depth": 0 if parent == -1 else nodes[parent]["depth"] + 1,
            "children": children
        })

        stack.extend(
            (child, index, pos)
            for pos, child in reversed(list(enumerate(children)))
        )

    roles = []

    for i, node in enumerate(nodes):
        name = str(prop(node["element"], "CurrentName")).strip()

        if name in ("Şunu söylediniz:", "ChatGPT dedi:"):
            roles.append((i, name, node["parent"]))

    lines.append(f"NODE_COUNT={len(nodes)}")
    lines.append(f"ROLE_COUNT={len(roles)}")

    for i, name, parent_index in roles[-10:]:
        lines.append("")
        lines.append(f"ROLE_INDEX={i} ROLE={name!r}")
        lines.append(f"ROLE_PARENT_INDEX={parent_index}")

        if parent_index < 0:
            continue

        parent = nodes[parent_index]
        pe = parent["element"]

        lines.append(f"PARENT_DEPTH={parent['depth']}")
        lines.append(f"PARENT_TYPE={prop(pe, 'CurrentControlType')}")
        lines.append(f"PARENT_CLASS={short(prop(pe, 'CurrentClassName'), 220)!r}")
        lines.append(f"PARENT_NAME={short(prop(pe, 'CurrentName'))!r}")
        lines.append(f"PARENT_CHILD_COUNT={len(parent['children'])}")

        for pos, child in enumerate(parent["children"]):
            child_type = prop(child, "CurrentControlType")
            child_name = short(prop(child, "CurrentName"), 100)
            child_class = short(prop(child, "CurrentClassName"), 120)

            lines.append(
                f"  SIBLING_{pos}: TYPE={child_type} "
                f"CLASS={child_class!r} NAME={child_name!r}"
            )

    lines.append("")
    lines.append("RESULT=COMPLETE")

except Exception as exc:
    lines.append(f"ERROR={type(exc).__name__}: {exc}")
    lines.append("RESULT=FAILED")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
print(f"REPORT_CREATED={REPORT}")
