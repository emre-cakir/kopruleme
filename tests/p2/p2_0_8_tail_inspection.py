import psutil
from pywinauto import Desktop

for w in Desktop(backend="uia").windows(visible_only=True):
    try:
        name = psutil.Process(w.process_id()).name().casefold()
        if name not in {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}:
            continue

        scroll = [
            e for e in w.descendants()
            if e.element_info.control_type == "Group"
            and "thread-scroll-container" in (e.element_info.class_name or "")
        ][0]

        children = scroll.children()

        for i in range(max(0, len(children) - 30), len(children)):
            try:
                info = children[i].element_info
                value = (info.name or "").replace("\n", " ")[:140]
                print(f"{i}: {info.control_type} | {value!r}")
            except Exception:
                pass

        break
    except Exception as exc:
        print(f"ERROR={type(exc).__name__}: {exc}")
