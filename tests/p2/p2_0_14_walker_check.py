
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "tests" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

import comtypes.client

REPORT = REPORT_DIR / "p2_0_14_walker_check.txt"
lines = []

try:
    comtypes.client.GetModule("UIAutomationCore.dll")
    import comtypes.gen.UIAutomationClient as UIA

    automation = comtypes.client.CreateObject(UIA.CUIAutomation)

    lines.append("AUTOMATION_CREATED=1")
    lines.append(f"AUTOMATION_TYPE={type(automation)}")

    for name in (
        "RawViewWalker",
        "ControlViewWalker",
        "ContentViewWalker"
    ):
        try:
            walker = getattr(automation, name)
            available = bool(walker)
            lines.append(f"{name}_AVAILABLE={int(available)}")
            lines.append(f"{name}_TYPE={type(walker)}")
        except Exception as exc:
            lines.append(
                f"{name}_ERROR={type(exc).__name__}: {exc}"
            )

    lines.append("RESULT=COMPLETE")

except Exception as exc:
    lines.append(f"ERROR={type(exc).__name__}: {exc}")
    lines.append("RESULT=FAILED")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
print(f"REPORT_CREATED={REPORT}")
