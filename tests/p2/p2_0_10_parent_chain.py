import psutil
from pywinauto import Desktop

TARGETS = (
    "Bir sonraki hedefimiz, mesajın gerçek gövdesini",
    "Bu kez rapor dosyası bile oluşturmuyoruz."
)

for w in Desktop(backend="uia").windows(visible_only=True):
    try:
        name = psutil.Process(w.process_id()).name().casefold()
        if name not in {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}:
            continue

        found = []

        for e in w.descendants():
            try:
                info = e.element_info
                value = info.name or ""

                if info.control_type == "Text":
                    for target in TARGETS:
                        if target in value:
                            found.append((target, e))
            except Exception:
                pass

        print(f"TARGET_COUNT={len(found)}")

        for target, element in found:
            print(f"\nTARGET={target!r}")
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
                        f"CLASS={(pi.class_name or '')[:180]!r}"
                    )
                except Exception as exc:
                    print(f"PARENT_ERROR={type(exc).__name__}: {exc}")
                    break

        break

    except Exception as exc:
        print(f"ERROR={type(exc).__name__}: {exc}")
