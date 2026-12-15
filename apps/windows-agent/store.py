import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4

from packages.events import Event


class Store:
    def __init__(self, path: Path, zone: str, *, checkpoint_ms: int = 5000) -> None:
        self.zone = zone
        self.checkpoint_ms = checkpoint_ms
        self.db = sqlite3.connect(path, timeout=3)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            self.db.executescript(
                Path(__file__).with_name("migration_001.sql").read_text()
            )
        if version <= 1:
            self.db.executescript(
                Path(__file__).with_name("migration_002.sql").read_text()
            )
        elif version != 2:
            raise RuntimeError("Unsupported local database version")
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO identity VALUES(1,?,?)",
                (str(uuid4()), str(uuid4())),
            )
        self.owner, self.device = self.db.execute(
            "SELECT owner,device FROM identity"
        ).fetchone()
        self.current = self.db.execute(
            "SELECT id,app,start_ms,end_ms FROM sessions WHERE reason IS NULL"
        ).fetchone()
        if self.current:
            self.record(self.current[3], None, "recovered")

    def record(self, now: int, app: str | None, reason: str) -> None:
        current = self.current
        if current and current[1] == app:
            if now - current[3] >= self.checkpoint_ms:
                with self.db:
                    self.db.execute(
                        "UPDATE sessions SET end_ms=? WHERE id=?", (now, current[0])
                    )
                self.current = (*current[:3], now)
            return
        if not current and not app:
            return
        with self.db:
            if current:
                sid, name, start, last = current
                end = max(last, now) if now - last <= 10000 else last
                if end != now:
                    reason = "gap"
                self.db.execute(
                    "UPDATE sessions SET end_ms=?,reason=? WHERE id=?",
                    (end, reason, sid),
                )
                seq = self.db.execute(
                    "SELECT COALESCE((SELECT seq FROM sqlite_sequence WHERE name='outbox'),0)+1"
                ).fetchone()[0]
                event = Event(
                    event_id=uuid4(),
                    schema_version=1,
                    user_id=UUID(self.owner),
                    device_id=UUID(self.device),
                    collector_id="windows",
                    platform="windows",
                    event_type="app.session.completed",
                    occurred_at=datetime.fromtimestamp(end / 1000, UTC),
                    session_id=UUID(sid),
                    sequence_number=seq,
                    application_id=name,
                    duration_ms=end - start,
                    timezone=self.zone,
                    metadata={"end_reason": reason},
                    quality_flags=[reason] if reason in ("recovered", "gap") else [],
                    source_version="0.1.0",
                )
                self.db.execute(
                    "INSERT INTO outbox(seq,event_id,session_id,body) VALUES(?,?,?,?)",
                    (seq, str(event.event_id), sid, event.model_dump_json()),
                )
            next_session = None
            if app:
                next_session = (str(uuid4()), app, now, now)
                self.db.execute(
                    "INSERT INTO sessions(id,app,start_ms,end_ms) VALUES(?,?,?,?)",
                    next_session,
                )
        self.current = next_session

    def export(self, path: Path) -> None:
        with path.open("x", encoding="utf-8") as out:
            for (body,) in self.db.execute("SELECT body FROM outbox ORDER BY seq"):
                out.write(body + "\n")

    def summary(self, midnight: int) -> tuple[int, int]:
        duration = self.db.execute(
            "SELECT COALESCE(SUM(end_ms-max(start_ms,?)),0) FROM sessions WHERE end_ms>?",
            (midnight, midnight),
        ).fetchone()[0]
        count = self.db.execute("SELECT COUNT(*) FROM outbox WHERE sent=0").fetchone()[
            0
        ]
        return duration // 60000, count
