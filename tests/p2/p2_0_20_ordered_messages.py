
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
import comtypes.client
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_20_ordered_messages.txt"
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

def short(value, limit=350):
    return str(value).replace("\r", " ").replace("\n", " ")[:limit]

def collect_text(element, walker, limit=10000):
    parts = []
    stack = [element]
    visited = 0

    while stack and visited < limit:
        current = stack.pop()
        visited += 1

        if prop(current, "CurrentControlType") == 50020:
            value = str(prop(current, "CurrentName"))
            if value:
                parts.append(value)

        try:
            stack.extend(reversed(children_of(current, walker)))
        except Exception:
            pass

    return "".join(parts), visited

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
        element, parent, position = stack.pop()
        index = len(nodes)

        try:
            children = children_of(element, walker)
        except Exception:
            children = []

        nodes.append({
            "element": element,
            "parent": parent,
            "position": position,
            "children": children
        })

        stack.extend(
            (child, index, pos)
            for pos, child in reversed(list(enumerate(children)))
        )

    messages = []

    for parent_index, parent_node in enumerate(nodes):
        parent = parent_node["element"]
        parent_class = str(prop(parent, "CurrentClassName"))

        if "relative shrink-0" not in parent_class:
            continue

        siblings = parent_node["children"]

        for pos, sibling in enumerate(siblings):
            role = str(prop(sibling, "CurrentName")).strip()

            if role not in ("Şunu söylediniz:", "ChatGPT dedi:"):
                continue

            if pos + 1 >= len(siblings):
                continue

            body = siblings[pos + 1]
            body_class = str(prop(body, "CurrentClassName"))

            if role == "Şunu söylediniz:":
                if "bg-user-message" not in body_class:
                    continue
                role_type = "USER"

            else:
                if "PortalBoundary" not in body_class:
                    continue
                role_type = "ASSISTANT"

            text, text_nodes = collect_text(body, walker)

            messages.append({
                "role": role_type,
                "body_class": body_class,
                "text": text,
                "text_nodes": text_nodes,
                "parent_index": parent_index,
                "position": pos
            })

    lines.append(f"TRANSCRIPT_NODES={len(nodes)}")
    lines.append(f"EXTRACTED_MESSAGES={len(messages)}")

    for i, message in enumerate(messages):
        lines.append("")
        lines.append(
            f"MESSAGE_{i}: ROLE={message['role']} "
            f"PARENT={message['parent_index']} "
            f"POSITION={message['position']}"
        )
        lines.append(f"TEXT_NODES={message['text_nodes']}")
        lines.append(f"TEXT_LENGTH={len(message['text'])}")
        lines.append(f"BODY_CLASS={short(message['body_class'], 180)!r}")
        lines.append(f"PREVIEW={short(message['text'])!r}")

    assistants = [
        (i, message)
        for i, message in enumerate(messages)
        if message["role"] == "ASSISTANT"
    ]

    lines.append("")
    lines.append(f"ASSISTANT_MESSAGE_COUNT={len(assistants)}")

    if assistants:
        last_index, last_message = assistants[-1]
        lines.append(f"LAST_ASSISTANT_INDEX={last_index}")
        lines.append(f"LAST_ASSISTANT_LENGTH={len(last_message['text'])}")
        lines.append(f"LAST_ASSISTANT_TEXT={last_message['text']!r}")

    lines.append("")
    lines.append("RESULT=COMPLETE")

except Exception as exc:
    lines.append(f"ERROR={type(exc).__name__}: {exc}")
    lines.append("RESULT=FAILED")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
print(f"REPORT_CREATED={REPORT}")
