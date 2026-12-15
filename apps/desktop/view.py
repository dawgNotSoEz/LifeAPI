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


def friendly_name(raw: str) -> str:
    name = raw.replace("\\", "/").split("/")[-1]
    if name.lower().endswith(".exe"):
        name = name[:-4]
    known = {
        "code": "Visual Studio Code",
        "msedge": "Microsoft Edge",
        "chrome": "Google Chrome",
        "firefox": "Firefox",
        "explorer": "File Explorer",
        "winword": "Microsoft Word",
        "powershell": "PowerShell",
        "windowsterminal": "Windows Terminal",
        "chatgpt": "ChatGPT",
        "valorant-win64-shipping": "VALORANT",
        "discord": "Discord",
        "discordptb": "Discord PTB",
        "lifeapi": "LifeAPI",
        "pythonw": "Python",
    }
    return known.get(
        name.lower(), name.replace("_", " ").title() if name.islower() else name
    )


def clock(ms: int) -> str:
    minutes, seconds = divmod(ms // 1000, 60)
    return f"{minutes // 60}:{minutes % 60:02}:{seconds:02}"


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
    if os.name == "nt":
        window.iconbitmap(str(Path(__file__).with_name("lifeapi.ico")))
    window.geometry("890x650")
    window.minsize(680, 430)
    style = ttk.Style(window)
    style.theme_use("clam")
    bg, ink, accent = "#10111b", "#ecf4fa", "#73e1bf"
    window.configure(background=bg)
    style.configure(".", background=bg, foreground=ink, font=("Segoe UI", 10))
    style.configure(
        "TEntry", fieldbackground="#192735", foreground=ink, insertcolor=ink, padding=6
    )
    style.configure("TButton", background="#26283d", padding=7, borderwidth=0)
    style.map(
        "TButton",
        background=[("active", "#393d59")],
        foreground=[("disabled", "#97a7b6")],
    )
    violet, muted, panel = "#b9a7ff", "#a5adc7", "#191c2b"
    style.configure("Main.TButton", background="#6452c6", foreground="#ffffff")
    style.map(
        "Main.TButton", background=[("disabled", "#24263a"), ("active", "#7765d9")]
    )
    style.configure(
        "Vertical.TScrollbar", troughcolor=panel, background="#373950", arrowcolor=muted
    )
    header = ttk.Frame(window, padding=14)
    header.pack(fill="x")
    ttk.Label(
        header,
        text="LifeAPI   /   PC activity",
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

    start = ttk.Button(header, command=run, style="Main.TButton")

    def connect() -> None:
        from apps.desktop.connect import open_sync

        open_sync(window)

    if os.name == "nt":
        start.pack(side="right", pady=(12, 0))
        if getattr(sys, "frozen", False):
            ttk.Button(header, text="Connect to LifeOS", command=connect).pack(
                side="right", padx=6, pady=(12, 0)
            )
    selected: date | None = None
    controls = ttk.Frame(window, padding=(16, 2, 16, 12))
    controls.pack(fill="x")
    label = ttk.Label(controls, font=("Segoe UI", 13, "bold"))
    label.pack(side="left")
    ttk.Button(controls, text="Today", command=lambda: move(0)).pack(side="right")
    forward = ttk.Button(controls, text="Next", command=lambda: move(1))
    forward.pack(side="right", padx=5)
    ttk.Button(controls, text="Previous", command=lambda: move(-1)).pack(side="right")
    summary = ttk.Frame(window, padding=(16, 4, 16, 14))
    summary.pack(fill="x")

    def card(column: int, title: str, color: str) -> tk.Label:
        summary.columnconfigure(column, weight=1, uniform="cards")
        block = tk.Frame(summary, bg=panel, padx=16, pady=10)
        block.grid(
            row=0, column=column, sticky="nsew", padx=(0, 10 if column < 2 else 0)
        )
        tk.Label(block, text=title, fg=muted, bg=panel, font=("Segoe UI", 10)).pack(
            anchor="w"
        )
        value = tk.Label(block, fg=color, bg=panel, font=("Segoe UI", 16, "bold"))
        value.pack(anchor="w")
        return value

    total = card(0, "Focused time", violet)
    count = card(1, "Apps used", ink)
    companion_count = card(2, "Apps alongside", accent)
    footer = ttk.Label(
        window,
        padding=(16, 12),
        foreground=muted,
        text="Alongside estimates overlap from recent use and CPU activity. Only focused time counts toward the total.",
        wraplength=630,
    )
    footer.pack(side="bottom", anchor="w")
    table = ttk.Frame(window, padding=(16, 0))
    table.pack(fill="both", expand=True)
    bar = ttk.Scrollbar(table, orient="vertical")
    bar.pack(side="right", fill="y")
    headings = tk.Canvas(table, height=36, bg="#212438", highlightthickness=0)
    headings.pack(fill="x")
    grid = tk.Canvas(
        table, background=panel, highlightthickness=0, yscrollcommand=bar.set
    )
    grid.pack(fill="both", expand=True)
    bar.configure(command=grid.yview)
    grid.bind(
        "<MouseWheel>", lambda e: grid.yview_scroll(-1 if e.delta > 0 else 1, "units")
    )
    grid.bind("<Button-4>", lambda e: grid.yview_scroll(-1, "units"))
    grid.bind("<Button-5>", lambda e: grid.yview_scroll(1, "units"))
    rows: list[tuple[str, int, int]] = []
    message = ""
    from tkinter.font import Font

    regular = Font(family="Segoe UI", size=10, weight="bold")
    digits = Font(family="Consolas", size=11)
    row_height = max(48, regular.metrics("linespace") + 20)
    col = max(112, digits.measure("000:00:00") + 28)
    window.minsize(max(680, 2 * col + 360, header.winfo_reqwidth() + 20), 430)

    def draw(width: int) -> None:
        grid.delete("all")
        headings.delete("all")
        right = width - 18
        focus = right - col
        left = right - 2 * col
        for x, text, color in [
            (16, "#", muted),
            (60, "Application", ink),
            (focus, "Focused", violet),
            (right, "Alongside", accent),
        ]:
            headings.create_text(
                x,
                18,
                text=text,
                anchor="w" if x < 100 else "e",
                fill=color,
                font=regular,
            )
        grid.configure(scrollregion=(0, 0, width, max(len(rows), 1) * row_height))
        if not rows:
            grid.create_text(width // 2, 34, text=message, fill=muted, font=regular)
            return
        peak = max(1, max(max(item[1:]) for item in rows))
        bar_start = int(left * 0.63)
        for index, (app, ms, overlap) in enumerate(rows):
            y = index * row_height + row_height // 2
            grid.create_text(
                16, y, text=f"{index + 1:02d}", fill=muted, anchor="w", font=digits
            )
            name = friendly_name(app)[:100]
            while len(name) > 1 and regular.measure(name) > bar_start - 78:
                name = name.rstrip("…")[:-1] + "…"
            grid.create_text(60, y, text=name, fill=ink, anchor="w", font=regular)
            for value, color, top in [(ms, violet, y - 6), (overlap, accent, y + 2)]:
                grid.create_rectangle(
                    bar_start, top, left, top + 4, fill="#303249", outline=""
                )
                if value:
                    grid.create_rectangle(
                        bar_start,
                        top,
                        bar_start + max(1, (left - bar_start) * value / peak),
                        top + 4,
                        fill=color,
                        outline="",
                    )
            for x, value, color in [(focus, ms, ink), (right, overlap, accent)]:
                grid.create_text(
                    x,
                    y,
                    text=clock(value) if value else "—",
                    anchor="e",
                    font=digits,
                    fill=color if value else muted,
                )
            grid.create_line(
                12,
                (index + 1) * row_height - 1,
                right,
                (index + 1) * row_height - 1,
                fill="#262a40",
            )

    grid.bind("<Configure>", lambda event: draw(max(460, event.width)))

    def move(delta: int) -> None:
        nonlocal selected
        today = date.today()
        target = (selected or today) + timedelta(days=delta)
        selected = target if delta and target < today else None
        grid.yview_moveto(0)
        refresh()

    def refresh() -> None:
        update_monitor()
        now = datetime.now()
        day = selected or now.date()
        nonlocal rows, message
        label.configure(
            text=("Today   ·   " if day == now.date() else "")
            + day.strftime("%a, %d %b %Y")
        )
        forward.configure(state="normal" if day < now.date() else "disabled")
        current = []
        note = "No activity recorded for this date."
        if not self_check and path.exists():
            from apps.desktop.metrics import activity

            try:
                current = sorted(
                    activity(path, day, now), key=lambda r: (-r[1], -r[2], r[0])
                )
            except (sqlite3.Error, OSError):
                note = "Local history unavailable. Retrying…"
        elif not self_check:
            note = "Start monitoring to see your activity here."
        if rows != current or note != message:
            rows, message = current, note
            total.configure(text=clock(sum(row[1] for row in rows)))
            count.configure(text=str(len(rows)))
            companion_count.configure(text=str(sum(row[2] > 0 for row in rows)))
            draw(max(460, grid.winfo_width()))

    def poll() -> None:
        refresh()
        window.after(1000, poll)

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
