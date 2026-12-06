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

        for index in (296, 297):
            element = children[index]
            info = element.element_info

            print(f"\nTARGET_INDEX={index}")
            print(f"TEXT={(info.name or '')[:150]!r}")

            current = element

            for level in range(1, 9):
                try:
                    current = current.parent()
                    if current is None:
                        break

                    pi = current.element_info

                    print(
                        f"PARENT_{level}: "
                        f"TYPE={pi.control_type!r} "
                        f"NAME={(pi.name or '')[:100]!r} "
                        f"CLASS={(pi.class_name or '')[:220]!r}"
                    )
                except Exception as exc:
                    print(f"PARENT_ERROR={type(exc).__name__}")
                    break

        break

    except Exception as exc:
        print(f"ERROR={type(exc).__name__}: {exc}")
