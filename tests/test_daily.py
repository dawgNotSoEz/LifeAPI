import sys
from datetime import date
from pathlib import Path
from secrets import token_urlsafe

import pytest
from cryptography.exceptions import InvalidTag

from scripts.maintenance.daily import initialize, snapshot, unlock


def test_daily(tmp_path: Path) -> None:
    password = token_urlsafe()
    prefix = [sys.executable, "-c", "print('test dump')"]
    first = date(2026, 1, 1)
    today = date(2026, 1, 31)
    folder = tmp_path / "lifeapi"
    old = folder / "daily-2026-01-01.lifeapi"
    assert snapshot(tmp_path, password, prefix, "lifeapi", first) == 0
    manual = folder / "personal.lifeapi"
    manual.write_bytes(old.read_bytes())
    with pytest.raises(RuntimeError, match="Dump failed"):
        snapshot(
            tmp_path,
            password,
            [sys.executable, "-c", "exit(1)"],
            "lifeapi",
            today,
            prune=True,
        )
    assert old.exists()
    assert snapshot(tmp_path, password, prefix, "lifeapi", today) == 1
    assert old.exists()
    with pytest.raises(InvalidTag):
        snapshot(tmp_path, token_urlsafe(), [], "lifeapi", today, prune=True)
    assert old.exists()
    assert snapshot(tmp_path, password, [], "lifeapi", today, days=31) == 0
    assert snapshot(tmp_path, password, [], "lifeapi", today, prune=True) == 1
    assert not old.exists()
    assert manual.exists()
    assert (folder / "daily-2026-01-31.lifeapi").exists()


def test_daily_credentials(tmp_path: Path) -> None:
    pytest.importorskip("win32crypt")
    key = tmp_path / "secret.dpapi"
    password = token_urlsafe()
    initialize(key, password)
    assert password.encode() not in key.read_bytes()
    with pytest.raises(FileExistsError):
        initialize(key, token_urlsafe())
    assert unlock(key) == password
