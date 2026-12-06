import psutil
import comtypes.client
from pywinauto import Desktop

def children(e, w):
    out = []
    c = w.GetFirstChildElement(e)
    while c:
        out.append(c)
        c = w.GetNextSiblingElement(c)
    return out

def prop(e, name):
    try:
        return getattr(e, name)
    except Exception:
        return ""

try:
    windows = [
        w for w in Desktop(backend="uia").windows(visible_only=True)
        if psutil.Process(w.process_id()).name().casefold()
        in {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}
    ]

    if len(windows) != 1:
        raise RuntimeError(f"WINDOW_COUNT={len(windows)}")

    comtypes.client.GetModule("UIAutomationCore.dll")
    import comtypes.gen.UIAutomationClient as UIA

    automation = comtypes.client.CreateObject(UIA.CUIAutomation)
    root = automation.ElementFromHandle(windows[0].handle)
    walker = automation.RawViewWalker

    stack = [root]
    scroll = None

    while stack:
        e = stack.pop()
        if "thread-scroll-container" in str(prop(e, "CurrentClassName")):
            scroll = e
            break
        try:
            stack.extend(reversed(children(e, walker)))
        except Exception:
            pass

    if scroll is None:
        raise RuntimeError("SCROLL_NOT_FOUND")

    roots = children(scroll, walker)
    nodes = []
    stack = [(roots[0], -1)]

    while stack and len(nodes) < 10000:
        e, parent = stack.pop()
        idx = len(nodes)
        try:
            kids = children(e, walker)
        except Exception:
            kids = []
        nodes.append({"e": e, "parent": parent})
        stack.extend((c, idx) for c in reversed(kids))

    bodies = []

    for node in nodes:
        e = node["e"]
        if "relative shrink-0" not in str(prop(e, "CurrentClassName")):
            continue
        siblings = [
            n["e"] for n in nodes
            if n["parent"] == nodes.index(node)
        ]
        for i, child in enumerate(siblings[:-1]):
            if str(prop(child, "CurrentName")).strip() == "ChatGPT dedi:":
                body = siblings[i + 1]
                if "PortalBoundary" in str(prop(body, "CurrentClassName")):
                    bodies.append(body)

    if not bodies:
        raise RuntimeError("ASSISTANT_BODY_NOT_FOUND")

    text_nodes = []
    stack = [bodies[-1]]

    while stack and len(text_nodes) < 5000:
        e = stack.pop()
        if prop(e, "CurrentControlType") == 50020:
            value = str(prop(e, "CurrentName"))
            if value:
                text_nodes.append(e)
        try:
            stack.extend(reversed(children(e, walker)))
        except Exception:
            pass

    print(f"TEXT_NODE_COUNT={len(text_nodes)}")
    print("FIRST_10_NODE_ANCESTORS")

    for i, e in enumerate(text_nodes[:10]):
        parent = walker.GetParentElement(e)
        chain = []

        for depth in range(4):
            if not parent:
                break
            cls = str(prop(parent, "CurrentClassName"))
            name = str(prop(parent, "CurrentName"))
            chain.append(f"{cls[:65]} [{name[:35]}]")
            parent = walker.GetParentElement(parent)

        print(f"\nNODE_{i}={str(prop(e, 'CurrentName'))[:100]!r}")
        for depth, item in enumerate(chain):
            print(f"  PARENT_{depth}={item}")

    print("\nRESULT=COMPLETE")

except Exception as exc:
    print(f"ERROR={type(exc).__name__}: {exc}")
    print("RESULT=FAILED")
