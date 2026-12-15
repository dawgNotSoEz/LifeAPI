"""Open the desktop viewer independently of the collector's tracking state."""

import logging
import os
import subprocess
import sys
from pathlib import Path

import pywintypes
import win32con as c
import win32gui as gui

TITLE = "LifeAPI · Activity on this PC"
OPEN_VIEWER = 100


def open_viewer(pending: subprocess.Popen | None = None) -> subprocess.Popen | None:
    try:
        hwnd = gui.FindWindow("TkTopLevel", TITLE)
        if hwnd:
            if gui.IsIconic(hwnd):
                gui.ShowWindow(hwnd, c.SW_RESTORE)
            gui.SetForegroundWindow(hwnd)
            return None
        if pending is not None and pending.poll() is None:
            return pending
        env = os.environ.copy()
        command = [sys.executable]
        if getattr(sys, "frozen", False):
            env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
            if Path(sys.executable).name.casefold() != "lifeapi-desktop.exe":
                command.append("--viewer")
        else:
            command.extend(["-m", "apps.desktop.view"])
        return subprocess.Popen(
            command, env=env, creationflags=subprocess.CREATE_NO_WINDOW
        )
    except (OSError, pywintypes.error) as exc:
        logging.getLogger(__name__).error("Cannot open viewer (%s)", type(exc).__name__)
        return pending
