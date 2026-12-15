"""Local activity split into exclusive foreground and overlapping companion time."""

import sqlite3
from contextlib import closing
from datetime import date, datetime, time, timedelta
from pathlib import Path

from .filters import eligible


def activity(path: Path, selected: date, now: datetime) -> list[tuple[str, int, int]]:
    midnight = datetime.combine(selected, time.min)
    start = int(midnight.timestamp() * 1000)
    end = int(min(now, midnight + timedelta(days=1)).timestamp() * 1000)
    if start >= end:
        return []
    with closing(
        sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=0.2)
    ) as db:
        db.execute("BEGIN")
        focus = dict(
            db.execute(
                "SELECT app, SUM(min(end_ms,?)-max(start_ms,?)) FROM sessions "
                "WHERE end_ms>? AND start_ms<? AND end_ms>start_ms GROUP BY app",
                (end, start, start, end),
            )
        )
        other: dict[str, int] = {}
        if db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='companions'"
        ).fetchone():
            other = dict(
                db.execute(
                    "SELECT c.app,SUM(max(0,min(c.end_ms,s.end_ms,?)-max(c.start_ms,s.start_ms,?))) AS duration "
                    "FROM companions c JOIN sessions s ON s.id=c.parent "
                    "WHERE c.end_ms>? AND c.start_ms<? GROUP BY c.app HAVING duration>0",
                    (end, start, start, end),
                )
            )
        return sorted(
            (
                (name, focus.get(name, 0), other.get(name, 0))
                for name in focus.keys() | other.keys()
                if not name.casefold().endswith(".exe") or eligible(name)
            ),
            key=lambda row: (-row[1] - row[2], row[0]),
        )
