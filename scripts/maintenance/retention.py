"""Preview by default. Only completed acknowledged local sessions are eligible."""

import argparse
import os
import sqlite3
from pathlib import Path


def prune(db: sqlite3.Connection, days: int = 7, apply: bool = False) -> int:
    if days < 1:
        raise ValueError("At least one day of retention required")
    eligible = (
        " FROM outbox o JOIN sessions s ON s.id=o.session_id "
        "WHERE o.sent=1 AND o.acknowledged_at<=? AND s.reason IS NOT NULL"
    )
    cutoff = db.execute("SELECT unixepoch()").fetchone()[0] - days * 86400
    if not apply:
        return db.execute("SELECT count(*)" + eligible, (cutoff,)).fetchone()[0]
    removed = 0
    with db:
        db.execute("BEGIN IMMEDIATE")
        cursor = 0
        while True:
            batch = db.execute(
                "SELECT o.seq,o.session_id"
                + eligible
                + " AND o.seq>? ORDER BY o.seq LIMIT 256",
                (cutoff, cursor),
            ).fetchall()
            if not batch:
                break
            cursor = batch[-1][0]
            rows = [(sid,) for _, sid in batch]
            db.executemany("DELETE FROM outbox WHERE session_id=? AND sent=1", rows)
            db.executemany(
                "DELETE FROM sessions WHERE id=? AND reason IS NOT NULL", rows
            )
            removed += len(rows)
    return removed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    path = Path(os.environ["LOCALAPPDATA"]) / "LifeAPI" / "activity.sqlite3"
    mode = "rw" if args.apply else "ro"
    database = sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True)
    database.execute("PRAGMA foreign_keys=ON")
    try:
        count = prune(database, args.days, args.apply)
        print("Removed" if args.apply else "Eligible", count)
    finally:
        database.close()
