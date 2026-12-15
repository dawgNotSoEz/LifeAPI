"""Main-window owners only. No window captions, command lines or child traversal."""

import ctypes
import os
from ctypes import wintypes

import psutil
import pywintypes
import win32con as c
import win32gui as gui
import win32process

from apps.desktop.filters import eligible

_attribute = ctypes.WinDLL("dwmapi").DwmGetWindowAttribute
_attribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
_attribute.restype = ctypes.c_long
_CLOAKED = 14
_SHELL = frozenset(
    {
        "progman",
        "workerw",
        "shell_traywnd",
        "shell_secondarytraywnd",
        "notifyiconoverflowwindow",
    }
)


def _cloaked(hwnd: int) -> bool:
    value = wintypes.DWORD()
    result = _attribute(hwnd, _CLOAKED, ctypes.byref(value), ctypes.sizeof(value))
    return result != 0 or bool(value.value)


def shell_window(hwnd: int) -> bool:
    return gui.GetClassName(hwnd).casefold() in _SHELL


def _collect(hwnd: int, owners: dict[int, bool]) -> None:
    try:
        if not gui.IsWindowVisible(hwnd) or gui.GetWindow(hwnd, c.GW_OWNER):
            return
        if gui.GetWindowLong(hwnd, c.GWL_EXSTYLE) & (
            c.WS_EX_TOOLWINDOW | c.WS_EX_NOACTIVATE
        ):
            return
        if shell_window(hwnd) or _cloaked(hwnd):
            return
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        if pid and pid != os.getpid():
            owners[pid] = owners.get(pid, False) or not gui.IsIconic(hwnd)
    except pywintypes.error:
        # A window can disappear between enumeration and reading its flags.
        return


def sample() -> dict[str, tuple[int, float, bool]]:
    """Sum each owner PID once, including minimized windows in the totals."""
    owners: dict[int, bool] = {}
    gui.EnumWindows(_collect, owners)
    totals: dict[str, tuple[int, float, bool]] = {}
    for pid, visible in owners.items():
        try:
            process = psutil.Process(pid)
            name = process.name().casefold()
            if not eligible(name):
                continue
            memory = process.memory_info().rss
            cpu = process.cpu_times()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
        rss, seconds, active = totals.get(name, (0, 0.0, False))
        totals[name] = (
            rss + memory,
            seconds + cpu.user + cpu.system,
            active or visible,
        )
    return totals
