import argparse
import ctypes
import logging
import os
import sqlite3
import time
from datetime import datetime
from pathlib import Path

import psutil
import pywintypes
import win32api
import win32con as c
import win32event
import win32gui as gui
import win32process
import win32ts
from tzlocal import get_localzone_name

from .alongside import Alongside
from .collector import Collector, Policy
from .store import Store
from .viewer import OPEN_VIEWER, open_viewer
from .windows import eligible, sample, shell_window

TRAY = c.WM_APP + 1
WTS_CHANGE = 0x2B1


def now_ms() -> int:
    return time.time_ns() // 1000000


def observe() -> tuple[str | None, int]:
    idle = (win32api.GetTickCount() - win32api.GetLastInputInfo()) & 0xFFFFFFFF
    hwnd = gui.GetForegroundWindow()
    if hwnd:
        try:
            if shell_window(hwnd):
                return None, idle
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            name = psutil.Process(pid).name()
            if eligible(name) and hwnd == gui.GetForegroundWindow():
                return name, idle
        except (psutil.NoSuchProcess, psutil.AccessDenied, pywintypes.error):
            pass
    return None, idle


class Agent:
    def __init__(self, root: Path, paused: bool, seconds: int) -> None:
        self.root = root
        self.policy = root / "policy.json"
        policy = Policy.load(self.policy)
        self.store = Store(
            root / "activity.sqlite3", get_localzone_name(), checkpoint_ms=900
        )
        self.companions = Alongside(self.store.db)
        self.foreground = 0
        self.next_scan = 0.0
        self.engine = Collector(policy, self.store.record)
        if paused or (root / "paused").exists():
            self.engine.pause(now_ms())
        self.stop_at = time.monotonic() + seconds if seconds else None
        self.restart = gui.RegisterWindowMessage("TaskbarCreated")
        self.failed = False

    def tick(self) -> None:
        clock = time.monotonic()
        due = clock >= self.next_scan
        if self.engine.blocks:
            self.companions.reset()
            self.foreground = 0
        else:
            hwnd = gui.GetForegroundWindow()
            if not due and hwnd == self.foreground:
                return
            self.foreground = hwnd
        now = now_ms()
        self.engine.tick(now, clock, observe)
        if due:
            self.next_scan = clock + 0.9
        current = self.store.current
        if self.engine.blocks or not current:
            self.companions.reset()
        elif due:
            self.companions.update(
                now, current[0], current[1], sample(), self.engine.policy
            )

    def tray(self, action: int) -> None:
        state = "Paused" if self.engine.blocks else "Tracking"
        icon = gui.LoadIcon(0, c.IDI_WARNING) if self.engine.blocks else self.icon
        gui.Shell_NotifyIcon(
            action,
            (
                self.hwnd,
                1,
                gui.NIF_ICON | gui.NIF_MESSAGE | gui.NIF_TIP,
                TRAY,
                icon,
                f"LifeAPI - {state}",
            ),
        )

    def show_viewer(self) -> None:
        self._viewer_process = open_viewer(getattr(self, "_viewer_process", None))

    def menu(self) -> None:
        midnight = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        mins, pending = self.store.summary(int(midnight.timestamp() * 1000))
        menu = gui.CreatePopupMenu()
        try:
            gui.AppendMenu(menu, c.MF_STRING, OPEN_VIEWER, "Open LifeAPI")
            gui.AppendMenu(
                menu,
                c.MF_GRAYED,
                0,
                f"Focused today: {mins} min | Pending: {pending}",
            )
            for i, title in enumerate(
                [
                    "Resume tracking",
                    "Pause",
                    "Pause 15 min",
                    "Pause 30 min",
                    "Pause 1 hour",
                    "Private mode",
                    "Edit exclusions",
                    "Reload settings",
                    "Export completed sessions",
                    "Open local folder",
                    "Exit",
                ],
                1,
            ):
                gui.AppendMenu(menu, c.MF_STRING, i, title)
            x, y = gui.GetCursorPos()
            gui.SetForegroundWindow(self.hwnd)
            cmd = gui.TrackPopupMenu(
                menu, c.TPM_RETURNCMD | c.TPM_RIGHTBUTTON, x, y, 0, self.hwnd, None
            )
            gui.PostMessage(self.hwnd, c.WM_NULL, 0, 0)
        finally:
            gui.DestroyMenu(menu)
        if cmd == OPEN_VIEWER:
            self.show_viewer()
            return
        marker = self.root / "paused"
        if cmd == 1:
            self.engine.policy = Policy.load(self.policy)
            marker.unlink(missing_ok=True)
            self.engine.resume_at = None
            self.engine.blocks.difference_update({"paused", "private", "error"})
        elif cmd in (2, 3, 4, 5, 6):
            marker.touch()
            if cmd == 6:
                self.engine.block("private", True, now_ms())
            else:
                delay = {3: 900, 4: 1800, 5: 3600}.get(cmd)
                self.engine.pause(now_ms(), time.monotonic() + delay if delay else None)
        elif cmd == 7:
            os.startfile(str(self.policy), "open")
        elif cmd == 8:
            self.engine.policy = Policy.load(self.policy)
        elif cmd == 9:
            self.store.export(self.root / f"export-{now_ms()}.jsonl")
        elif cmd == 10:
            os.startfile(str(self.root))
        elif cmd == 11:
            gui.DestroyWindow(self.hwnd)
            return
        self.tray(gui.NIM_MODIFY)

    def dispatch(self, hwnd: int, msg: int, w: int, l: int) -> int:
        try:
            if msg == c.WM_DESTROY:
                gui.PostQuitMessage(0)
            elif msg == c.WM_TIMER:
                if self.stop_at and time.monotonic() >= self.stop_at:
                    gui.DestroyWindow(hwnd)
                else:
                    timed = self.engine.resume_at is not None
                    self.tick()
                    if (
                        timed
                        and self.engine.resume_at is None
                        and not self.engine.blocks
                    ):
                        (self.root / "paused").unlink(missing_ok=True)
                        self.tray(gui.NIM_MODIFY)
            elif msg == WTS_CHANGE and w in (7, 8):
                self.engine.block("locked", w == 7, now_ms())
            elif msg == c.WM_POWERBROADCAST:
                if w in (4, 7, 18):
                    self.engine.block("sleep", w == 4, now_ms())
                return 1
            elif msg == c.WM_QUERYENDSESSION:
                self.engine.block("shutdown", True, now_ms())
                return 1
            elif msg == c.WM_ENDSESSION:
                self.engine.block("shutdown", bool(w), now_ms())
            elif msg == TRAY and l == c.WM_LBUTTONUP:
                self.show_viewer()
            elif msg == TRAY and l == c.WM_RBUTTONUP:
                self.menu()
            elif msg == self.restart:
                self.tray(gui.NIM_ADD)
            else:
                return gui.DefWindowProc(hwnd, msg, w, l)
        except (
            OSError,
            sqlite3.Error,
            ValueError,
            pywintypes.error,
            psutil.Error,
        ) as exc:
            self.failed = True
            self.engine.blocks.add("error")
            (self.root / "paused").touch()
            logging.getLogger(__name__).error(
                "Tracking paused after %s on message %d", type(exc).__name__, msg
            )
            try:
                self.tray(gui.NIM_MODIFY)
            except pywintypes.error:
                gui.PostQuitMessage(1)
        return 0

    def run(self) -> None:
        wc = gui.WNDCLASS()
        wc.hInstance = win32api.GetModuleHandle(None)
        wc.lpszClassName = "LifeAPICollector"
        wc.lpfnWndProc = self.dispatch
        gui.RegisterClass(wc)
        self.hwnd = gui.CreateWindow(
            wc.lpszClassName, "LifeAPI", 0, 0, 0, 0, 0, 0, 0, wc.hInstance, None
        )
        self.icon = gui.LoadImage(
            0,
            str(Path(__file__).parent.parent / "desktop" / "lifeapi.ico"),
            c.IMAGE_ICON,
            0,
            0,
            c.LR_LOADFROMFILE | c.LR_DEFAULTSIZE,
        )
        win32ts.WTSRegisterSessionNotification(self.hwnd, 0)
        self.tray(gui.NIM_ADD)
        timer = ctypes.windll.user32.SetTimer
        timer.argtypes = [
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.c_uint,
            ctypes.c_void_p,
        ]
        if not timer(self.hwnd, 1, 250, None):
            raise ctypes.WinError()
        try:
            gui.PumpMessages()
        finally:
            gui.Shell_NotifyIcon(gui.NIM_DELETE, (self.hwnd, 1))
            gui.DestroyIcon(self.icon)
            if not self.failed:
                self.store.record(now_ms(), None, "exit")
            self.store.db.close()
        if self.failed:
            raise RuntimeError("Check local diagnostic log")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data", type=Path, default=Path(os.environ["LOCALAPPDATA"]) / "LifeAPI"
    )
    parser.add_argument("--paused", action="store_true")
    parser.add_argument("--seconds", type=int, default=0)
    args = parser.parse_args()
    args.data.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=args.data / "agent.log", format="%(asctime)s %(message)s"
    )
    mutex = win32event.CreateMutex(None, False, r"Local\LifeAPICollector")
    if win32api.GetLastError() == 183:
        raise SystemExit("Collector already running")
    try:
        Agent(args.data, args.paused, args.seconds).run()
    finally:
        mutex.Close()


if __name__ == "__main__":
    main()
