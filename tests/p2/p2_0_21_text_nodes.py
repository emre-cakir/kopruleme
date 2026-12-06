import psutil
import comtypes.client
from pywinauto import Desktop

def children(e, w):
    result = []
    c = w.GetFirstChildElement(e)
    while c:
        result.append(c)
        c = w.GetNextSiblingElement(c)
    return result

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
        index = len(nodes)
        try:
            kids = children(e, walker)
        except Exception:
            kids = []
        nodes.append({"element": e, "children": kids})
        stack.extend((c, index) for c in reversed(kids))

    bodies = []

    for node in nodes:
        e = node["element"]
        if "relative shrink-0" not in str(prop(e, "CurrentClassName")):
            continue

        siblings = node["children"]

        for i, sibling in enumerate(siblings[:-1]):
            if str(prop(sibling, "CurrentName")).strip() != "ChatGPT dedi:":
                continue

            body = siblings[i + 1]
            if "PortalBoundary" in str(prop(body, "CurrentClassName")):
                bodies.append(body)

    if not bodies:
        raise RuntimeError("ASSISTANT_BODY_NOT_FOUND")

    body = bodies[-1]

    try:
        pattern = body.GetCurrentPattern(UIA.UIA_TextPatternId)
        print(f"BODY_TEXTPATTERN={int(bool(pattern))}")
    except Exception:
        print("BODY_TEXTPATTERN=ERROR")

    texts = []
    stack = [body]

    while stack and len(texts) < 5000:
        e = stack.pop()

        if prop(e, "CurrentControlType") == 50020:
            value = str(prop(e, "CurrentName"))
            if value:
                texts.append(value)

        try:
            stack.extend(reversed(children(e, walker)))
        except Exception:
            pass

    print(f"ASSISTANT_MESSAGES={len(bodies)}")
    print(f"TEXT_NODE_COUNT={len(texts)}")
    print("\nFIRST_5:")
    for i, value in enumerate(texts[:5]):
        print(f"{i}: {value[:180]!r}")

    print("\nLAST_5:")
    for i, value in enumerate(texts[-5:]):
        print(f"{len(texts)-5+i}: {value[:180]!r}")

    print("\nRESULT=COMPLETE")

except Exception as exc:
    print(f"ERROR={type(exc).__name__}: {exc}")
    print("RESULT=FAILED")
