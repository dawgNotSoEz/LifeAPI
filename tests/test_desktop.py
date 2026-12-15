import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from apps.desktop import linux, view


def test_local_history(tmp_path: Path) -> None:
    path = tmp_path / "activity.sqlite3"
    db = sqlite3.connect(path)
    journal = linux.Journal(db)
    engine = linux.core.Collector(linux.core.Policy(idle_seconds=10), journal.record)
    for at in range(0, 9000, 1000):
        engine.tick(at, at / 1000, lambda: ("Editor", 0))
    engine.tick(9000, 9, lambda: ("Editor", 10000))
    engine.tick(11000, 11, lambda: ("Browser", 0))
    engine.tick(16000, 16, lambda: ("Browser", 0))
    linux.Journal(db)
    assert view.totals(path, 5000) == [("browser", 5000), ("editor", 4000)]
    assert db.execute("SELECT reason FROM sessions ORDER BY id").fetchall() == [
        ("idle",),
        ("recovered",),
    ]
    db.close()


def test_locked_skips_foreground(monkeypatch: pytest.MonkeyPatch) -> None:
    def locked(*args: str) -> str:
        assert args[0] == "loginctl"
        return "yes"

    monkeypatch.setattr(linux, "command", locked)
    assert linux.observe() == (None, 0)


def test_view_never_creates_database(tmp_path: Path) -> None:
    path = tmp_path / "missing"
    with pytest.raises(sqlite3.OperationalError):
        view.totals(path, 0)
    assert not path.exists()


def test_view_clips_history_at_midnight_and_now(tmp_path: Path) -> None:
    path = tmp_path / "history.db"
    midnight = datetime(2026, 1, 15)
    stamp = int(midnight.timestamp() * 1000)
    db = sqlite3.connect(path)
    linux.Journal(db)
    with db:
        db.executemany(
            "INSERT INTO sessions(app,start_ms,end_ms) VALUES(?,?,?)",
            [
                ("editor", stamp - 3000, stamp + 6000),
                ("late", stamp + 10000, stamp + 12000),
                ("zero", stamp + 1, stamp + 1),
            ],
        )
    db.close()
    now = midnight + timedelta(seconds=4)
    yesterday = midnight.date() - timedelta(days=1)
    assert view.day_totals(path, yesterday, now) == [("editor", 3000)]
    assert view.day_totals(path, now.date(), now) == [("editor", 4000)]
    assert view.day_totals(path, now.date() + timedelta(days=1), now) == []
