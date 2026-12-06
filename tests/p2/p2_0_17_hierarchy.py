
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
import comtypes.client
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_17_hierarchy.txt"
TARGET_NAMES = {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}
MAX_NODES = 5000
MAX_GROUPS = 250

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

def short(value, limit=110):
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

    lines.append(f"WINDOW_COUNT={len(windows)}")

    if len(windows) != 1:
        raise RuntimeError("WINDOW_NOT_UNIQUE")

    comtypes.client.GetModule("UIAutomationCore.dll")
    import comtypes.gen.UIAutomationClient as UIA

    automation = comtypes.client.CreateObject(UIA.CUIAutomation)
    root = automation.ElementFromHandle(windows[0].handle)
    walker = automation.RawViewWalker

    stack = [(root, 0)]
    scroll = None
    visited = 0

    while stack and visited < MAX_NODES:
        element, depth = stack.pop()
        visited += 1

        cls = str(prop(element, "CurrentClassName"))

        if "thread-scroll-container" in cls:
            scroll = element
            break

        try:
            stack.extend(
                (child, depth + 1)
                for child in reversed(children_of(element, walker))
            )
        except Exception:
            pass

    lines.append(f"SEARCH_VISITED={visited}")
    lines.append(f"SCROLL_FOUND={int(scroll is not None)}")

    if scroll is None:
        raise RuntimeError("SCROLL_CONTAINER_NOT_FOUND")

    roots = children_of(scroll, walker)
    lines.append(f"ROOT_CHILDREN={len(roots)}")

    transcript = roots[0]
    stack = [(transcript, 0, -1)]
    nodes = []

    while stack and len(nodes) < MAX_NODES:
        element, depth, parent_index = stack.pop()
        index = len(nodes)

        try:
            children = children_of(element, walker)
        except Exception:
            children = []

        nodes.append({
            "element": element,
            "depth": depth,
            "parent": parent_index,
            "children": children
        })

        stack.extend(
            (child, depth + 1, index)
            for child in reversed(children)
        )

    lines.append(f"TRANSCRIPT_NODES={len(nodes)}")

    group_count = 0

    for i, node in enumerate(nodes):
        element = node["element"]
        control_type = prop(element, "CurrentControlType")

        if control_type != 50026:
            continue

        group_count += 1

        if group_count > MAX_GROUPS:
            continue

        children = node["children"]

        child_info = []

        for child in children[:4]:
            child_info.append(
                f"{prop(child, 'CurrentControlType')}:"
                f"{short(prop(child, 'CurrentClassName'), 65)}:"
                f"{short(prop(child, 'CurrentName'), 55)}"
            )

        lines.append(
            f"GROUP index={i} "
            f"PARENT={node['parent']} "
            f"DEPTH={node['depth']} "
            f"CHILDREN={len(children)} "
            f"CLASS={short(prop(element, 'CurrentClassName'), 180)!r} "
            f"NAME={short(prop(element, 'CurrentName'), 100)!r}"
        )

        for j, info in enumerate(child_info):
            lines.append(f"  CHILD_{j}={info!r}")

    lines.append(f"TOTAL_GROUPS={group_count}")

    lines.append("KEYWORD_NODES_BEGIN")

    keywords = (
        "message", "markdown", "response", "assistant",
        "user", "conversation", "turn", "author"
    )

    for i, node in enumerate(nodes):
        element = node["element"]
        cls = str(prop(element, "CurrentClassName")).casefold()

        if any(word in cls for word in keywords):
            lines.append(
                f"KEYWORD index={i} "
                f"PARENT={node['parent']} "
                f"DEPTH={node['depth']} "
                f"TYPE={prop(element, 'CurrentControlType')} "
                f"CLASS={short(prop(element, 'CurrentClassName'), 180)!r} "
                f"NAME={short(prop(element, 'CurrentName'), 100)!r}"
            )

    lines.append("KEYWORD_NODES_END")
    lines.append("RESULT=COMPLETE")

except Exception as exc:
    lines.append(f"ERROR={type(exc).__name__}: {exc}")
    lines.append("RESULT=FAILED")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
print(f"REPORT_CREATED={REPORT}")
