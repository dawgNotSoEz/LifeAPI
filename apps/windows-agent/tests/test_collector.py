import sqlite3
from importlib import import_module
from pathlib import Path

import pytest

from packages.events import Event

module = import_module("apps.windows-agent.collector")
Store = import_module("apps.windows-agent.store").Store


def test_recovery(tmp_path: Path) -> None:
    file = tmp_path / "activity.db"
    store = Store(file, "UTC")
    for ts in range(0, 12500, 1000):
        store.record(ts, "editor.exe", "switch")
    store.db.close()
    for _ in range(2):
        store = Store(file, "UTC")
        assert store.summary(0) == (0, 1)
        store.db.close()
    store = Store(file, "UTC")
    path = tmp_path / "export"
    store.export(path)
    event = Event.model_validate_json(path.read_text())
    assert event.duration_ms == 10000
    assert event.quality_flags == ["recovered"]
    with pytest.raises(FileExistsError):
        store.export(path)
    store.db.close()


def test_privacy_and_idle(tmp_path: Path) -> None:
    store = Store(tmp_path / "activity.db", "UTC")
    engine = module.Collector(
        module.Policy(excluded=["Secret.EXE"], idle_overrides={"reader.exe": 300}),
        store.record,
    )
    engine.tick(0, 0, lambda: ("reader.exe", 125000))
    engine.tick(1000, 1, lambda: ("reader.exe", 300000))
    engine.tick(2000, 2, lambda: ("secret.exe", 0))
    engine.tick(3000, 3, lambda: ("app.exe", 0))
    engine.tick(4000, 4, lambda: ("music.exe", 0))
    engine.pause(4500, 8)
    engine.block("locked", True, 4600)
    engine.tick(8500, 8.5, lambda: pytest.fail("read while locked"))
    engine.block("locked", False, 9000)
    engine.block("private", True, 9001)
    engine.tick(9500, 9.5, lambda: pytest.fail("read in private mode"))
    engine.block("private", False, 10000)
    engine.tick(10000, 10, lambda: ("app.exe", 0))
    engine.block("sleep", True, 11000)
    engine.tick(70000, 70, lambda: pytest.fail("read while sleeping"))
    assert store.db.execute(
        "SELECT app,reason,end_ms-start_ms FROM sessions ORDER BY start_ms"
    ).fetchall() == [
        ("reader.exe", "idle", 1000),
        ("app.exe", "switch", 1000),
        ("music.exe", "paused", 500),
        ("app.exe", "sleep", 1000),
    ]
    assert "secret" not in "".join(store.db.iterdump()).lower()
    store.db.close()


def test_gap_and_midnight(tmp_path: Path) -> None:
    store = Store(tmp_path / "activity.db", "UTC")
    engine = module.Collector(module.Policy(), store.record)
    for ts in [0, 1000, 90000, *range(91000, 181000, 1000)]:
        engine.tick(ts, ts / 1000, lambda: ("app.exe", 0))
    engine.tick(181000, 181, lambda: (None, 0))
    assert store.summary(120000) == (1, 2)
    assert store.db.execute(
        "SELECT end_ms FROM sessions WHERE reason='gap'"
    ).fetchone() == (1000,)
    store.db.close()


def test_atomic_switch(tmp_path: Path) -> None:
    store = Store(tmp_path / "activity.db", "UTC")
    store.record(0, "first", "switch")
    store.db.execute(
        "CREATE TRIGGER crash BEFORE INSERT ON outbox BEGIN SELECT RAISE(ABORT,'fail'); END"
    )
    with pytest.raises(sqlite3.IntegrityError):
        store.record(1000, "second", "switch")
    assert store.db.execute("SELECT app,reason FROM sessions").fetchall() == [
        ("first", None)
    ]
    store.db.close()


def test_acknowledged_retention(tmp_path: Path) -> None:
    from scripts.maintenance.retention import prune

    store = Store(tmp_path / "test.db", "UTC")
    store.record(0, "first", "switch")
    store.record(1000, None, "idle")
    with store.db:
        store.db.execute("UPDATE outbox SET sent=1,acknowledged_at=1")
    assert prune(store.db) == 1
    assert store.db.execute("SELECT count(*) FROM sessions").fetchone() == (1,)
    assert prune(store.db, apply=True) == 1
    store.record(2000, "second", "switch")
    store.record(3000, None, "idle")
    assert store.db.execute("SELECT seq FROM outbox").fetchone() == (2,)
    assert prune(store.db, apply=True) == 0
    store.db.close()


def test_retention_readonly_and_atomic_batches(tmp_path: Path) -> None:
    from scripts.maintenance.retention import prune

    path = tmp_path / "history.db"
    db = Store(path, "UTC").db
    with db:
        db.executemany(
            "INSERT INTO sessions VALUES(?, 'editor', 0, 1, ?)",
            [(str(i), "idle") for i in range(300)] + [("active", None)],
        )
        db.execute(
            "INSERT INTO outbox(event_id,session_id,body,sent,acknowledged_at) "
            "SELECT id,id,'{}',1,1 FROM sessions"
        )
    preview = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0)
    try:
        db.execute("BEGIN IMMEDIATE")
        assert prune(preview) == 300
    finally:
        db.rollback()
        preview.close()
    db.execute(
        "CREATE TRIGGER fail_late BEFORE DELETE ON sessions "
        "WHEN (SELECT count(*) FROM sessions) < 20 "
        "BEGIN SELECT RAISE(ABORT,'late failure'); END"
    )
    with pytest.raises(sqlite3.IntegrityError, match="late failure"):
        prune(db, apply=True)
    assert prune(db) == 300
    db.execute("DROP TRIGGER fail_late")
    assert prune(db, apply=True) == 300
    assert db.execute("SELECT session_id FROM outbox").fetchall() == [("active",)]
    assert db.execute("SELECT id FROM sessions").fetchall() == [("active",)]
    db.close()
