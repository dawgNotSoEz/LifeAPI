"""Local-only X11 collector. Run in the foreground as the desktop user."""

import logging
import os
import shutil
import sqlite3
import subprocess
import time
from importlib import import_module
from pathlib import Path

core = import_module("apps.windows-agent.collector")


def command(*args: str) -> str:
    return subprocess.check_output(
        args, timeout=0.7, text=True, stderr=subprocess.DEVNULL
    ).strip()


def observe() -> tuple[str | None, int]:
    if (
        command("loginctl", "show-session", "self", "-p", "LockedHint", "--value")
        != "no"
    ):
        return None, 0
    pid = command("xdotool", "getactivewindow", "getwindowpid")
    if not pid.isdecimal():
        return None, 0
    process = Path("/proc") / pid
    if process.stat().st_uid != os.getuid():
        return None, 0
    return (process / "exe").readlink().name, int(command("xprintidle"))


class Journal:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        with db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY, "
                "app TEXT NOT NULL, start_ms INTEGER NOT NULL, end_ms INTEGER NOT NULL,"
                "reason TEXT, CHECK(end_ms >= start_ms))"
            )
            db.execute("UPDATE sessions SET reason='recovered' WHERE reason IS NULL")
        self.active: str | None = None
        self.last = 0

    def record(self, now: int, app: str | None, reason: str) -> None:
        if app == self.active and (not app or now - self.last < 5000):
            return
        with self.db:
            if self.active:
                end = now if 0 <= now - self.last <= 10000 else self.last
                self.db.execute(
                    "UPDATE sessions SET end_ms=?, reason=? WHERE reason IS NULL",
                    (end, None if app == self.active else reason),
                )
            if app and app != self.active:
                self.db.execute(
                    "INSERT INTO sessions(app,start_ms,end_ms) VALUES(?,?,?)",
                    (app, now, now),
                )
        self.active, self.last = app, now


def main() -> None:
    import fcntl

    if os.getuid() == 0 or os.getenv("XDG_SESSION_TYPE") != "x11":
        raise SystemExit("Run as a regular user in a native X11 desktop session.")
    for tool in ("xdotool", "xprintidle", "loginctl"):
        if not shutil.which(tool):
            raise SystemExit(f"Missing {tool}")
    os.umask(0o077)
    root = Path.home() / ".local/share/LifeAPI"
    root.mkdir(parents=True, exist_ok=True)
    with (root / "monitor.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        policy = core.Policy.load(root / "policy.json")
        policy.excluded.extend(["keepassxc", "keepass", "1password", "bitwarden"])
        db = sqlite3.connect(root / "activity.sqlite3")
        journal = Journal(db)
        engine = core.Collector(policy, journal.record)
        print("Monitoring locally. Ctrl+C stops recording.")
        failed = False
        try:
            while True:
                now = time.time_ns() // 1_000_000
                try:
                    engine.tick(now, time.monotonic(), observe)
                    failed = False
                except (OSError, subprocess.SubprocessError, ValueError):
                    journal.record(now, None, "unavailable")
                    if not failed:
                        logging.getLogger(__name__).warning(
                            "Cannot sample. Check X11 and loginctl access."
                        )
                    failed = True
                time.sleep(1)
        except KeyboardInterrupt:
            journal.record(time.time_ns() // 1_000_000, None, "exit")
        finally:
            db.close()


if __name__ == "__main__":
    main()
