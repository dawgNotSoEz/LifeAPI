"""Preview by default. Only completed acknowledged local sessions are eligible."""

import argparse
import os
import sqlite3
from pathlib import Path


def prune(db: sqlite3.Connection, days: int = 7, apply: bool = False) -> int:
    if days < 1:
        raise ValueError("At least one day of retention required")
    with db:
        db.execute("BEGIN IMMEDIATE")
        rows = db.execute(
            "SELECT session_id FROM outbox WHERE sent=1 AND acknowledged_at<=unixepoch()-?",
            (days * 86400,),
        ).fetchall()
        if apply:
            db.executemany("DELETE FROM outbox WHERE session_id=? AND sent=1", rows)
            db.executemany(
                "DELETE FROM sessions WHERE id=? AND reason IS NOT NULL", rows
            )
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    path = Path(os.environ["LOCALAPPDATA"]) / "LifeAPI" / "activity.sqlite3"
    database = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)
    try:
        count = prune(database, args.days, args.apply)
        print("Removed" if args.apply else "Eligible", count)
    finally:
        database.close()
