"""Read local desktop totals without pairing or starting a server."""

import os
import sqlite3
from datetime import datetime
from pathlib import Path


def totals(path: Path, since: int) -> list[tuple[str, int]]:
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        return db.execute(
            "SELECT app, SUM(end_ms-max(start_ms,?)) AS duration FROM sessions "
            "WHERE end_ms>? GROUP BY app ORDER BY duration DESC, app",
            (since, since),
        ).fetchall()
    finally:
        db.close()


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
    window.title("LifeAPI · Today on this PC")
    grid = ttk.Treeview(window, columns=("app", "time"), show="headings")
    grid.heading("app", text="Application")
    grid.heading("time", text="Active time (h:mm:ss)")
    grid.pack(fill="both", expand=True)
    status = ttk.Label(window, padding=10)
    status.pack()

    def refresh() -> None:
        midnight = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        grid.delete(*grid.get_children())
        try:
            rows = totals(path, int(midnight.timestamp() * 1000))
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
                else "No sessions today"
            )
        except sqlite3.Error:
            status.configure(text="History unavailable. Check the monitor and retry.")
        window.after(5000, refresh)

    refresh()
    window.mainloop()


if __name__ == "__main__":
    main()
