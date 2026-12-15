import runpy
import sys
from importlib import import_module
from pathlib import Path
from unittest.mock import Mock

import pytest

pytest.importorskip("win32gui")
viewer = import_module("apps.windows-agent.viewer")
agent = import_module("apps.windows-agent.agent")


@pytest.mark.parametrize("minimized", [True, False])
def test_existing_window(monkeypatch: pytest.MonkeyPatch, minimized: bool) -> None:
    gui = Mock()
    gui.FindWindow.return_value = 42
    gui.IsIconic.return_value = minimized
    launch = Mock()
    monkeypatch.setattr(viewer, "gui", gui)
    monkeypatch.setattr(viewer.subprocess, "Popen", launch)
    viewer.open_viewer()
    gui.FindWindow.assert_called_once_with(
        "TkTopLevel", "LifeAPI · Activity on this PC"
    )
    if minimized:
        gui.ShowWindow.assert_called_once_with(42, viewer.c.SW_RESTORE)
    else:
        gui.ShowWindow.assert_not_called()
    gui.SetForegroundWindow.assert_called_once_with(42)
    launch.assert_not_called()


@pytest.mark.parametrize(
    ("exe", "args"),
    [
        ("LifeAPI-Desktop.exe", []),
        ("LifeAPI-Desktop (1).exe", ["--viewer"]),
        ("LifeAPI.exe", ["--viewer"]),
        ("python.exe", ["-m", "apps.desktop.view"]),
    ],
)
def test_relaunch(monkeypatch: pytest.MonkeyPatch, exe: str, args: list[str]) -> None:
    launch = Mock()
    monkeypatch.setattr(viewer.gui, "FindWindow", lambda *_: 0)
    monkeypatch.setattr(viewer.subprocess, "Popen", launch)
    monkeypatch.setattr(sys, "executable", exe)
    monkeypatch.setattr(sys, "frozen", exe != "python.exe", raising=False)
    viewer.open_viewer()
    assert launch.call_args.args[0] == [exe, *args]
    if exe != "python.exe":
        assert launch.call_args.kwargs["env"]["PYINSTALLER_RESET_ENVIRONMENT"] == "1"


def test_tray_controls_preserve_pause(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    gui = Mock()
    gui.GetCursorPos.return_value = (0, 0)
    gui.TrackPopupMenu.return_value = viewer.OPEN_VIEWER
    launch = Mock()
    monkeypatch.setattr(agent, "gui", gui)
    monkeypatch.setattr(agent, "open_viewer", launch)
    tray = agent.Agent(tmp_path, True, 0)
    tray.hwnd = 42
    try:
        tray.dispatch(42, agent.TRAY, 0, agent.c.WM_LBUTTONUP)
        gui.CreatePopupMenu.assert_not_called()
        tray.dispatch(42, agent.TRAY, 0, agent.c.WM_RBUTTONUP)
        assert gui.AppendMenu.call_args_list[0].args[2:] == (
            viewer.OPEN_VIEWER,
            "Open LifeAPI",
        )
        assert launch.call_count == 2
        assert tray.engine.blocks == {"paused"}
    finally:
        tray.store.db.close()


def test_rapid_clicks_while_launching(monkeypatch: pytest.MonkeyPatch) -> None:
    launch = Mock()
    launch.return_value.poll.return_value = None
    monkeypatch.setattr(viewer.gui, "FindWindow", lambda *_: 0)
    monkeypatch.setattr(viewer.subprocess, "Popen", launch)
    pending = viewer.open_viewer()
    assert viewer.open_viewer(pending) is pending
    launch.assert_called_once()
    launch.return_value.poll.return_value = 0
    viewer.open_viewer(pending)
    assert launch.call_count == 2


@pytest.mark.parametrize("entry", ["tray", "desktop"])
def test_tray_entry_viewer(monkeypatch: pytest.MonkeyPatch, entry: str) -> None:
    view = import_module("apps.desktop.view")
    main = Mock()
    monkeypatch.setattr(view, "main", main)
    monkeypatch.setattr(sys, "argv", ["LifeAPI.exe", "--viewer"])
    runpy.run_module(f"scripts.deployment.{entry}", run_name="__main__")
    main.assert_called_once_with()
