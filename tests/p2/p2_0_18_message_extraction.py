
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
import comtypes.client
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_18_message_extraction.txt"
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

def short(value, limit=180):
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
    visited = 0

    while stack and visited < MAX_NODES:
        element = stack.pop()
        visited += 1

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
    if not roots:
        raise RuntimeError("TRANSCRIPT_ROOT_MISSING")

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
            "child_pos": child_pos,
            "depth": 0 if parent == -1 else nodes[parent]["depth"] + 1,
            "children": children
        })

        stack.extend(
            (child, index, pos)
            for pos, child in reversed(list(enumerate(children)))
        )

    # Her düğümün kendi alt ağacının bittiği indeksi.
    subtree_end = {}

    for i, node in enumerate(nodes):
        end = i + 1
        while end < len(nodes) and nodes[end]["depth"] > node["depth"]:
            end += 1
        subtree_end[i] = end

    roles = []

    for i, node in enumerate(nodes):
        element = node["element"]
        name = str(prop(element, "CurrentName")).strip()

        if name in ("Şunu söylediniz:", "ChatGPT dedi:"):
            roles.append((i, name, node["parent"], node["child_pos"]))

    lines.append(f"TRANSCRIPT_NODES={len(nodes)}")
    lines.append(f"ROLE_MARKERS={len(roles)}")

    for role_index, role_name, parent, position in roles:
        lines.append("")
        lines.append(
            f"ROLE index={role_index} "
            f"NAME={role_name!r} "
            f"PARENT={parent} "
            f"POSITION={position}"
        )

        candidates = [
            i for i, node in enumerate(nodes)
            if node["parent"] == parent
            and node["child_pos"] == position + 1
        ]

        if not candidates:
            lines.append("BODY_FOUND=0")
            continue

        body_index = candidates[0]
        body = nodes[body_index]["element"]

        lines.append("BODY_FOUND=1")
        lines.append(f"BODY_INDEX={body_index}")
        lines.append(f"BODY_TYPE={prop(body, 'CurrentControlType')}")
        lines.append(f"BODY_CLASS={short(prop(body, 'CurrentClassName'), 220)!r}")
        lines.append(f"BODY_CHILDREN={len(nodes[body_index]['children'])}")

        end = subtree_end[body_index]
        text_parts = []

        for j in range(body_index, end):
            item = nodes[j]["element"]

            if prop(item, "CurrentControlType") == 50020:
                value = str(prop(item, "CurrentName"))
                if value:
                    text_parts.append(value)

        extracted = "".join(text_parts)

        lines.append(f"TEXT_NODE_COUNT={len(text_parts)}")
        lines.append(f"EXTRACTED_LENGTH={len(extracted)}")
        lines.append(f"EXTRACTED_PREVIEW={short(extracted, 500)!r}")

    lines.append("")
    lines.append("RESULT=COMPLETE")

except Exception as exc:
    lines.append(f"ERROR={type(exc).__name__}: {exc}")
    lines.append("RESULT=FAILED")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
print(f"REPORT_CREATED={REPORT}")
