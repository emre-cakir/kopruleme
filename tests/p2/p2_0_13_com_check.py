import comtypes.client
import inspect

try:
    module = comtypes.client.GetModule("UIAutomationCore.dll")
    print("MODULE_LOADED=1")
    print("MODULE_NAME=", module.__name__)

    names = [
        name for name in dir(module)
        if "Automation" in name or "TreeWalker" in name
    ]

    for name in names[:40]:
        print("SYMBOL=", name)

except Exception as exc:
    print("MODULE_ERROR=", type(exc).__name__, str(exc))

try:
    import comtypes.gen.UIAutomationClient as UIA

    print("\nGENERATED_MODULE=1")

    for name in dir(UIA):
        if name in (
            "CUIAutomation",
            "IUIAutomation",
            "IUIAutomationTreeWalker",
            "CLSID_CUIAutomation"
        ):
            print("FOUND=", name, repr(getattr(UIA, name)))

except Exception as exc:
    print("GENERATED_MODULE_ERROR=", type(exc).__name__, str(exc))
