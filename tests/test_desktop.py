import sqlite3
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
