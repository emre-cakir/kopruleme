
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import psutil
from pywinauto import Desktop

REPORT = REPORT_DIR / "p2_0_7_chatgpt_last_response.txt"
ROLE_MARKERS = {"ChatGPT dedi:", "Şunu söylediniz:"}
EXCLUDED = {
    "Son yanıt",
    "ChatGPT hata yapabilir. Önemli bilgileri kontrol edin."
}

lines = []
targets = []

for w in Desktop(backend="uia").windows(visible_only=True):
    try:
        name = psutil.Process(w.process_id()).name().casefold()
        if name in {"chat", "chat.exe", "chatgpt", "chatgpt.exe"}:
            targets.append(w)
    except Exception:
        pass

lines.append(f"WINDOW_COUNT={len(targets)}")

if len(targets) == 1:
    w = targets[0]
    scrolls = []

    for e in w.descendants():
        try:
            info = e.element_info
            if (
                info.control_type == "Group"
                and "thread-scroll-container" in (info.class_name or "")
            ):
                scrolls.append(e)
        except Exception:
            pass

    lines.append(f"SCROLL_COUNT={len(scrolls)}")

    if len(scrolls) == 1:
        children = scrolls[0].children()
        markers = []

        for i, child in enumerate(children):
            try:
                info = child.element_info
                if info.control_type == "Text" and info.name.strip() in ROLE_MARKERS:
                    markers.append((i, info.name.strip()))
            except Exception:
                pass

        lines.append(f"ROLE_MARKERS={len(markers)}")

        if markers:
            last_index, last_role = markers[-1]
            lines.append(f"LAST_ROLE={last_role!r}")
            response = []

            for child in children[last_index + 1:]:
                try:
                    info = child.element_info
                    if info.control_type == "Text":
                        value = (info.name or "").strip()

                        if value in ROLE_MARKERS:
                            break

                        if value and value not in EXCLUDED:
                            response.append(value)

                except Exception:
                    pass

            result = "\n".join(response).strip()
            lines.append(f"RESPONSE_LENGTH={len(result)}")
            lines.append(f"RESPONSE_BEGIN={result[:2000]!r}")
            lines.append(
                "RESULT=READ_COMPLETE" if result else "RESULT=EMPTY"
            )

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"REPORT_CREATED={REPORT}")
