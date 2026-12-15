"""Estimate companion time separately from exclusive foreground sessions."""

import sqlite3

from .collector import Policy

Sample = dict[str, tuple[int, float, bool]]


class Alongside:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db
        # Additive local extension. Earlier collectors can still open the database.
        db.executescript("""
            CREATE TABLE IF NOT EXISTS companions(
              parent TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
              app TEXT NOT NULL, start_ms INTEGER NOT NULL, end_ms INTEGER NOT NULL,
              CHECK(end_ms >= start_ms), PRIMARY KEY(parent, app, start_ms)
            );
            CREATE INDEX IF NOT EXISTS companions_end ON companions(end_ms);
        """)
        self.recent: dict[str, int] = {}
        self.previous: Sample = {}
        self.last = 0
        self.open: dict[str, int] = {}
        self.parent = ""

    def reset(self) -> None:
        self.recent.clear()
        self.previous.clear()
        self.open.clear()
        self.parent = ""

    def update(
        self, now: int, parent: str, focus: str, sample: Sample, policy: Policy
    ) -> None:
        elapsed = now - self.last
        if not 0 < elapsed <= 5000:
            self.reset()
        self.last = now
        if parent != self.parent:
            self.open.clear()
            self.parent = parent
        excluded = {app.casefold() for app in policy.excluded}
        pinned = {app.casefold() for app in policy.alongside_include}
        current = {k: v for k, v in sample.items() if k not in excluded}
        self.recent = {
            k: t for k, t in self.recent.items() if k in current and now - t <= 600_000
        }
        self.recent[focus] = now
        active: dict[str, int] = {}
        for app, (rss, cpu, visible) in current.items():
            if app == focus or rss <= 0:
                continue
            previous = self.previous.get(app)
            age = now - self.recent.get(app, now - 600_001)
            # CPU seconds are cumulative across windows for each application.
            busy = previous is not None and cpu - previous[1] >= elapsed * 0.02 / 1000
            if (
                (app in pinned and (visible or busy))
                or age <= 120_000
                or (busy and (visible or age <= 600_000))
            ):
                active[app] = self.open.get(app, now)
        self.previous = current
        self.open = active
        if active:
            with self.db:
                self.db.executemany(
                    "INSERT INTO companions(parent,app,start_ms,end_ms) VALUES(?,?,?,?) "
                    "ON CONFLICT(parent,app,start_ms) DO UPDATE SET end_ms=excluded.end_ms",
                    [(parent, app, start, now) for app, start in active.items()],
                )
