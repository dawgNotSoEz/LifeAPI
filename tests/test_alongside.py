from datetime import datetime, timedelta
from importlib import import_module
from pathlib import Path

from apps.desktop.metrics import activity
from apps.desktop.view import friendly_name
from scripts.maintenance.retention import prune

Store = import_module("apps.windows-agent.store").Store
Alongside = import_module("apps.windows-agent.alongside").Alongside
Policy = import_module("apps.windows-agent.collector").Policy


def test_simultaneous_activity(tmp_path: Path) -> None:
    path = tmp_path / "history.db"
    store = Store(path, "UTC", checkpoint_ms=900)
    tracker = Alongside(store.db)
    policy = Policy(excluded=["Secret.exe"])
    now = datetime(2026, 1, 3, 0, 0, 2)
    start = int(now.timestamp() * 1000) - 4000
    game = "valorant-win64-shipping.exe"
    for i in range(5):
        stamp = start + 1000 * i
        store.record(stamp, game, "switch")
        tracker.update(
            stamp,
            store.current[0],
            game,
            {
                game: (500, 10 + i, True),
                "discord.exe": (150, 0, True),
                "chatgpt.exe": (200, 0, True),
                "secret.exe": (500, i, True),
                "unused.exe": (900, 0, True),
                "render.exe": (900, i, True),
            },
            policy,
        )
    assert friendly_name(game) == "VALORANT"
    for day in (now.date(), now.date() - timedelta(days=1)):
        rows = {
            name: (primary, other) for name, primary, other in activity(path, day, now)
        }
        assert rows == {
            game: (2000, 0),
            "discord.exe": (0, 2000),
            "chatgpt.exe": (0, 2000),
            "render.exe": (0, 2000 if day == now.date() else 1000),
        }
    store.record(start + 4000, None, "exit")
    body = store.db.execute("SELECT body FROM outbox").fetchone()[0]
    assert "chatgpt" not in body and "discord" not in body
    with store.db:
        store.db.execute("UPDATE outbox SET sent=1,acknowledged_at=1")
    assert prune(store.db, apply=True) == 1
    assert store.db.execute("SELECT count(*) FROM companions").fetchone() == (0,)
    store.db.close()


def test_no_gaps_or_idle_memory_credit(tmp_path: Path) -> None:
    store = Store(tmp_path / "history.db", "UTC")
    tracker = Alongside(store.db)
    store.record(0, "game", "switch")
    sid = store.current[0]
    policy = Policy()
    for i in (0, 1000, 2000, 10000, 11000):
        tracker.update(
            i,
            sid,
            "game",
            {
                "chatgpt.exe": (10, 0, True),
                "discord.exe": (10, 0, False),
                "utility": (10000, 0, True),
            },
            policy,
        )
    assert store.db.execute(
        "SELECT app,start_ms,end_ms FROM companions ORDER BY start_ms"
    ).fetchall() == [("chatgpt.exe", 0, 2000), ("chatgpt.exe", 10000, 11000)]
    tracker.reset()
    assert not tracker.previous and not tracker.recent
    store.db.close()


def test_existing_database_and_focus_switch(tmp_path: Path) -> None:
    path = tmp_path / "history.db"
    store = Store(path, "UTC", checkpoint_ms=900)
    now = datetime(2026, 1, 1, 12)
    start = int(now.timestamp() * 1000) - 5000
    store.record(start, "msi center.exe", "switch")
    store.record(start + 1000, "editor.exe", "switch")
    assert activity(path, now.date(), now) == []
    tracker = Alongside(store.db)
    for i, app in enumerate(
        ["editor.exe", "editor.exe", "game.exe", "game.exe", "game.exe"], 1
    ):
        t = start + i * 1000
        store.record(t, app, "switch")
        tracker.update(
            t, store.current[0], app, {"editor.exe": (10, 0, False)}, Policy()
        )
    assert activity(path, now.date(), now) == [
        ("editor.exe", 2000, 2000),
        ("game.exe", 2000, 0),
    ]
    store.db.close()
