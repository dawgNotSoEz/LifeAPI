"""Names to omit from Windows activity, including older history."""

_EXCLUDED = frozenset(
    {
        "lifeapi",
        "lifeapidesktop",
        "lifeapiagent",
        "lifeapimonitor",
        "lifeapiviewer",
        "applicationframehost",
        "shellexperiencehost",
        "startmenuexperiencehost",
        "searchapp",
        "searchhost",
        "searchui",
        "textinputhost",
        "runtimebroker",
        "systemsettingsbroker",
        "sihost",
        "taskhostw",
        "dwm",
        "svchost",
        "lockapp",
        "logonui",
        "winlogon",
        "securityhealthsystray",
        "widgets",
        "widgetservice",
        "shelhost",
        "shellhost",
        "ctfmon",
        "conhost",
    }
)


def eligible(name: str) -> bool:
    key = "".join(ch for ch in name.casefold().removesuffix(".exe") if ch.isalnum())
    return (
        bool(key)
        and key not in _EXCLUDED
        and not key.startswith(
            (
                "lifeapidesktop",
                "msicenter",
                "msicentral",
                "tailscale",
                "razerchroma",
                "chromaservice",
            )
        )
    )
