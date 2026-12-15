import sys
from pathlib import Path

import pytest

from apps.host.postgres import Database

BIN = Path(".tools/postgres-16.16/bin")


@pytest.mark.skipif(
    sys.platform != "win32" or not (BIN / "pg_ctl.exe").exists(),
    reason="Native Windows PostgreSQL required",
)
def test_private_cluster(tmp_path: Path) -> None:
    root = tmp_path / "host with spaces"
    db = Database(root, BIN)
    try:
        engine = db.start()
        assert db.running and db.start() is engine
        assert engine.url.host == "127.0.0.1"
        with engine.begin() as conn:
            assert conn.exec_driver_sql(
                "SELECT current_user, current_database(), current_setting('is_superuser')"
            ).one() == ("lifeapi", "lifeapi", "off")
            conn.exec_driver_sql("CREATE TABLE probe (n int)")
            conn.exec_driver_sql("INSERT INTO probe VALUES (42)")
        with pytest.raises(RuntimeError, match="Another host"):
            Database(root, BIN).start()
        key = db.root / "cluster.dpapi"
        assert engine.url.password.encode() not in key.read_bytes()
        db.stop()
        db.stop()
        assert not db.running
        with db.start().connect() as conn:
            assert conn.exec_driver_sql("SELECT n FROM probe").scalar_one() == 42
        db.stop()
        key.rename(key.with_suffix(".saved"))
        with pytest.raises(RuntimeError, match="cluster.dpapi"):
            db.start()
        assert not key.exists()
    finally:
        db.stop()
