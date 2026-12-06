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
    stack = [roots[0]]

    while stack and len(nodes) < 10000:
        e = stack.pop()
        try:
            kids = children(e, walker)
        except Exception:
            kids = []
        nodes.append((e, kids))
        stack.extend(reversed(kids))

    bodies = []

    for e, kids in nodes:
        if "relative shrink-0" not in str(prop(e, "CurrentClassName")):
            continue
        for i, child in enumerate(kids[:-1]):
            if str(prop(child, "CurrentName")).strip() == "ChatGPT dedi:":
                body = kids[i + 1]
                if "PortalBoundary" in str(prop(body, "CurrentClassName")):
                    bodies.append(body)

    if not bodies:
        raise RuntimeError("ASSISTANT_BODY_NOT_FOUND")

    texts = []
    stack = [bodies[-1]]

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

    issues = []

    for i in range(len(texts) - 1):
        left = texts[i]
        right = texts[i + 1]

        if left and right and not left[-1].isspace() and not right[0].isspace():
            issues.append((i, left[-70:], right[:70]))

    print(f"TEXT_NODES={len(texts)}")
    print(f"BOUNDARY_ISSUES={len(issues)}")

    for i, left, right in issues[:12]:
        print(f"\nBOUNDARY_{i}")
        print(f"LEFT={left!r}")
        print(f"RIGHT={right!r}")

    print("\nRESULT=COMPLETE")

except Exception as exc:
    print(f"ERROR={type(exc).__name__}: {exc}")
    print("RESULT=FAILED")
