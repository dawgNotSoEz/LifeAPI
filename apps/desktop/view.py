"""Read local desktop totals without pairing or starting a server."""

import os
import sqlite3
import subprocess
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path


def totals(path: Path, since: int, until: int = 2**63 - 1) -> list[tuple[str, int]]:
    if since >= until:
        return []
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        return db.execute(
            "SELECT app, SUM(min(end_ms,?)-max(start_ms,?)) AS duration FROM sessions "
            "WHERE end_ms>? AND start_ms<? AND end_ms>start_ms "
            "GROUP BY app ORDER BY duration DESC, app",
            (until, since, since, until),
        ).fetchall()
    finally:
        db.close()


def day_totals(path: Path, selected: date, now: datetime) -> list[tuple[str, int]]:
    start = datetime.combine(selected, time.min)
    end = min(start + timedelta(days=1), now)
    return totals(path, int(start.timestamp() * 1000), int(end.timestamp() * 1000))


def tray_running() -> bool:
    import ctypes

    find = ctypes.windll.user32.FindWindowW
    find.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
    find.restype = ctypes.c_void_p
    return bool(find("LifeAPICollector", "LifeAPI"))


def launch_monitor() -> subprocess.Popen:
    args = [sys.executable]
    env = os.environ.copy()
    if getattr(sys, "frozen", False):
        env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    else:
        args.extend(["-m", "scripts.deployment.desktop"])
    return subprocess.Popen(
        [*args, "--monitor"], env=env, creationflags=subprocess.CREATE_NO_WINDOW
    )


def main(self_check: bool = False) -> None:
    import tkinter as tk
    from tkinter import ttk

    base = (
        Path(os.environ["LOCALAPPDATA"])
        if os.name == "nt"
        else Path.home() / ".local/share"
    )
    path = base / "LifeAPI/activity.sqlite3"
    window = tk.Tk()
    if self_check:
        window.withdraw()
    window.title("LifeAPI · Activity on this PC")
    window.geometry("620x490")
    window.minsize(540, 350)
    style = ttk.Style(window)
    style.theme_use("clam")
    bg, ink, accent = "#101923", "#ecf4fa", "#73e1bf"
    window.configure(background=bg)
    style.configure(".", background=bg, foreground=ink, font=("Segoe UI", 10))
    style.configure(
        "TEntry", fieldbackground="#192735", foreground=ink, insertcolor=ink, padding=6
    )
    style.configure("TButton", background="#273b4e", padding=7, borderwidth=0)
    style.map(
        "TButton",
        background=[("active", "#335068")],
        foreground=[("disabled", "#97a7b6")],
    )
    style.configure(
        "Treeview",
        background="#192735",
        fieldbackground="#192735",
        rowheight=29,
        borderwidth=0,
    )
    style.configure("Treeview.Heading", background="#273b4e", padding=7)
    style.map("Treeview.Heading", background=[("active", "#335068")])
    header = ttk.Frame(window, padding=14)
    header.pack(fill="x")
    ttk.Label(
        header,
        text="LifeAPI  ·  PC activity",
        font=("Segoe UI", 16, "bold"),
        foreground=accent,
    ).pack(anchor="w")
    monitor = ttk.Label(header)
    monitor.pack(side="left", pady=(12, 0))
    process: subprocess.Popen | None = None
    failed = False

    def update_monitor() -> None:
        if os.name != "nt":
            monitor.configure(
                text="Local history · Start the X11 collector separately."
            )
            return
        running = tray_running()
        paused = (path.parent / "paused").exists()
        pending = process is not None and process.poll() is None
        start.configure(
            state="disabled" if running or pending else "normal",
            text="Open paused tray" if paused else "Start monitoring",
        )
        if running:
            message = (
                "Paused · Resume tracking from the tray."
                if paused
                else "Tray running · Pause or exit from the tray."
            )
        elif pending:
            message = "Starting the tray…"
        elif failed or (process is not None and process.returncode):
            message = "Start failed · Check LifeAPI/agent.log."
        else:
            message = (
                "Stopped · Tracking stays paused on launch."
                if paused
                else "Stopped · Local history only."
            )
        monitor.configure(text=message)

    def run() -> None:
        nonlocal process, failed
        if self_check or tray_running() or (process and process.poll() is None):
            return
        try:
            process = launch_monitor()
            failed = False
        except OSError:
            failed = True
        update_monitor()

    start = ttk.Button(header, command=run)

    def connect() -> None:
        from apps.desktop.connect import open_sync

        open_sync(window)

    if os.name == "nt":
        start.pack(side="right", pady=(12, 0))
        if getattr(sys, "frozen", False):
            ttk.Button(window, text="Connect to LifeOS", command=connect).pack(
                fill="x", padx=14
            )
    selected: date | None = None
    controls = ttk.Frame(window, padding=8)
    controls.pack(fill="x")
    label = ttk.Label(controls, anchor="center")
    ttk.Button(controls, text="Previous", command=lambda: move(-1)).pack(side="left")
    ttk.Button(controls, text="Today", command=lambda: move(0)).pack(side="right")
    forward = ttk.Button(controls, text="Next", command=lambda: move(1))
    forward.pack(side="right")
    label.pack(fill="x", expand=True)
    grid = ttk.Treeview(window, columns=("app", "time"), show="headings")
    grid.heading("app", text="Application")
    grid.heading("time", text="Active time (h:mm:ss)")
    grid.pack(fill="both", expand=True)
    status = ttk.Label(window, padding=10)
    status.pack()

    def move(delta: int) -> None:
        nonlocal selected
        today = date.today()
        target = (selected or today) + timedelta(days=delta)
        selected = target if delta and target < today else None
        refresh()

    def refresh() -> None:
        update_monitor()
        now = datetime.now()
        day = selected or now.date()
        label.configure(text=day.isoformat())
        forward.configure(state="normal" if day < now.date() else "disabled")
        grid.delete(*grid.get_children())
        if self_check:
            return
        if not path.exists():
            status.configure(
                text="No local history yet. Start monitoring to record activity."
            )
            return
        try:
            rows = day_totals(path, day, now)
            for app, duration in rows:
                minutes, seconds = divmod(duration // 1000, 60)
                grid.insert(
                    "",
                    "end",
                    values=(app, f"{minutes // 60}:{minutes % 60:02}:{seconds:02}"),
                )
            status.configure(
                text="Local history · updates every 5 seconds"
                if rows
                else "No sessions for this date"
            )
        except sqlite3.Error:
            status.configure(text="History unavailable. Check the monitor and retry.")

    def poll() -> None:
        refresh()
        window.after(5000, poll)

    if self_check:
        try:
            if os.name == "nt" and getattr(sys, "frozen", False):
                connect()
                for widget in window.winfo_children():
                    if isinstance(widget, tk.Toplevel):
                        widget.destroy()
            refresh()
            move(-1)
            move(0)
            window.update_idletasks()
            if not forward.instate(["disabled"]) or not monitor.cget("text"):
                raise RuntimeError("Desktop controls did not initialize")
        finally:
            window.destroy()
        return
    poll()
    window.mainloop()


if __name__ == "__main__":
    main()
