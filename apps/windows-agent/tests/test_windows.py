import sys
from importlib import import_module
from types import SimpleNamespace

import pytest

if sys.platform != "win32":
    pytest.skip("Win32 window enumeration", allow_module_level=True)

w = import_module("apps.windows-agent.windows")


def test_native_windows() -> None:
    rows = w.sample()
    assert all(w.eligible(name) and name == name.casefold() for name in rows)
    assert all(
        rss >= 0 and cpu >= 0 and isinstance(flag, bool)
        for rss, cpu, flag in rows.values()
    )


def test_utilities() -> None:
    assert w.eligible("Explorer.EXE")
    assert w.eligible("Firefox.exe")
    for name in [
        "MSI.Center.exe",
        "MSI Center Service.exe",
        "tailscale-ipn.exe",
        "Razer Chroma App.exe",
        "ShellExperienceHost.exe",
        "LifeAPI.exe",
    ]:
        assert not w.eligible(name)


def test_only_unique_main_owners(monkeypatch: pytest.MonkeyPatch) -> None:
    def enumerate_windows(callback, owners):
        for hwnd in range(1, 12):
            callback(hwnd, owners)

    monkeypatch.setattr(w.gui, "EnumWindows", enumerate_windows)
    monkeypatch.setattr(w.gui, "IsWindowVisible", lambda h: h != 1)
    monkeypatch.setattr(w.gui, "GetWindow", lambda h, _: h == 2)
    monkeypatch.setattr(
        w.gui, "GetWindowLong", lambda h, _: w.c.WS_EX_TOOLWINDOW if h == 3 else 0
    )
    monkeypatch.setattr(
        w.gui, "GetClassName", lambda h: "Shell_TrayWnd" if h == 4 else "App"
    )
    monkeypatch.setattr(w, "_cloaked", lambda h: h == 5)
    monkeypatch.setattr(w.gui, "IsIconic", lambda h: h != 7)
    monkeypatch.setattr(
        w.win32process, "GetWindowThreadProcessId", lambda h: (0, 6 if h == 7 else h)
    )
    seen = []

    def process(pid: int):
        seen.append(pid)
        if pid == 11:
            raise w.psutil.AccessDenied(pid)
        return SimpleNamespace(
            name=lambda: {
                6: "App.exe",
                8: "APP.EXE",
                9: "Mini.exe",
                10: "tailscale.exe",
            }[pid],
            memory_info=lambda: SimpleNamespace(rss=100),
            cpu_times=lambda: SimpleNamespace(user=1.0, system=0.25),
        )

    monkeypatch.setattr(w.psutil, "Process", process)
    assert w.sample() == {"app.exe": (200, 2.5, True), "mini.exe": (100, 1.25, False)}
    assert seen == [6, 8, 9, 10, 11]
