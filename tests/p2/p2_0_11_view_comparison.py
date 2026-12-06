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

        for view_name, view in (
            ("RAW", "raw"),
            ("CONTROL", "control"),
            ("CONTENT", "content")
        ):
            try:
                elements = w.descendants(
                    control_type="Text",
                    depth=None
                )

                matches = []

                for e in elements:
                    try:
                        value = e.element_info.name or ""

                        for target in TARGETS:
                            if target in value:
                                matches.append((target, value))
                    except Exception:
                        pass

                print(
                    f"VIEW={view_name} "
                    f"MATCH_COUNT={len(matches)}"
                )

                for target, value in matches[:4]:
                    print(
                        f"TARGET={target!r} "
                        f"VALUE={value[:180]!r}"
                    )

            except Exception as exc:
                print(
                    f"VIEW={view_name} "
                    f"ERROR={type(exc).__name__}: {exc}"
                )

        break

    except Exception as exc:
        print(f"ERROR={type(exc).__name__}: {exc}")
