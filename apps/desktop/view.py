"""Read local desktop totals without pairing or starting a server."""

import os
import sqlite3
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


def main() -> None:
    import tkinter as tk
    from tkinter import ttk

    base = (
        Path(os.environ["LOCALAPPDATA"])
        if os.name == "nt"
        else Path.home() / ".local/share"
    )
    path = base / "LifeAPI/activity.sqlite3"
    window = tk.Tk()
    window.title("LifeAPI · Activity on this PC")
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
        now = datetime.now()
        day = selected or now.date()
        label.configure(text=day.isoformat())
        forward.configure(state="normal" if day < now.date() else "disabled")
        grid.delete(*grid.get_children())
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

    poll()
    window.mainloop()


if __name__ == "__main__":
    main()
