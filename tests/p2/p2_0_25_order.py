import psutil, comtypes.client
from pywinauto import Desktop

def prop(e, n):
    try: return getattr(e, n)
    except Exception: return ""

def children(e, w):
    out, c = [], w.GetFirstChildElement(e)
    while c:
        out.append(c)
        c = w.GetNextSiblingElement(c)
    return out

try:
    wins = [w for w in Desktop(backend="uia").windows(visible_only=True)
            if psutil.Process(w.process_id()).name().casefold()
            in {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}]
    if len(wins) != 1: raise RuntimeError(f"WINDOW_COUNT={len(wins)}")

    comtypes.client.GetModule("UIAutomationCore.dll")
    import comtypes.gen.UIAutomationClient as UIA
    au = comtypes.client.CreateObject(UIA.CUIAutomation)
    walker = au.RawViewWalker
    root = au.ElementFromHandle(wins[0].handle)

    stack, scroll = [root], None
    while stack:
        e = stack.pop()
        if "thread-scroll-container" in str(prop(e, "CurrentClassName")):
            scroll = e
            break
        try: stack.extend(reversed(children(e, walker)))
        except Exception: pass
    if scroll is None: raise RuntimeError("SCROLL_NOT_FOUND")

    nodes, stack = [], [(children(scroll, walker)[0], -1)]
    while stack and len(nodes) < 10000:
        e, parent = stack.pop()
        idx = len(nodes)
        try: kids = children(e, walker)
        except Exception: kids = []
        nodes.append((e, parent, kids))
        stack.extend((c, idx) for c in reversed(kids))

    bodies = []
    for e, parent, kids in nodes:
        if "relative shrink-0" not in str(prop(e, "CurrentClassName")):
            continue
        for i, child in enumerate(kids[:-1]):
            if str(prop(child, "CurrentName")).strip() == "ChatGPT dedi:":
                body = kids[i + 1]
                if "PortalBoundary" in str(prop(body, "CurrentClassName")):
                    bodies.append(body)

    if not bodies: raise RuntimeError("ASSISTANT_BODY_NOT_FOUND")

    body = bodies[-1]
    stack, count = [body], 0
    print("LAST_ASSISTANT_TOP_LEVEL_STRUCTURE")
    while stack and count < 20:
        e = stack.pop()
        cls = str(prop(e, "CurrentClassName"))
        name = str(prop(e, "CurrentName")).replace("\n", "\\n")
        ctype = prop(e, "CurrentControlType")
        if cls or name:
            print(f"{count}: TYPE={ctype} CLASS={cls[:75]!r} NAME={name[:90]!r}")
            count += 1
        try: stack.extend(reversed(children(e, walker)))
        except Exception: pass

    print(f"DISPLAYED_NODES={count}")
    print("RESULT=COMPLETE")
except Exception as exc:
    print(f"ERROR={type(exc).__name__}: {exc}")
    print("RESULT=FAILED")
