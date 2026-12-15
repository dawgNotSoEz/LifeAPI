import sys
from contextlib import closing
from importlib import import_module
from pathlib import Path
from secrets import token_urlsafe

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from backend.api.main import create_app
from backend.authentication.owner import bootstrap
from backend.database.connect import migrate


@pytest.mark.skipif(sys.platform != "win32", reason="Windows DPAPI")
def test_desktop_pair_and_reconnect(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("win32crypt")
    from apps.desktop import connect

    engine = create_engine(f"sqlite:///{tmp_path / 'server.db'}")
    migrate(engine)
    password = token_urlsafe()
    bootstrap(engine, password)
    app = create_app(engine)
    url = "https://testserver/api/v1"
    store = import_module("apps.windows-agent.store").Store(
        tmp_path / "activity.sqlite3", "UTC"
    )
    monkeypatch.setattr(
        connect.httpx,
        "Client",
        lambda **kwargs: TestClient(app, base_url=kwargs["base_url"]),
    )
    try:
        with closing(store.db):
            store.record(0, "firefox.exe", "switch")
            store.record(3000, None, "idle")
            assert connect.transfer(tmp_path, url, password, False) == 1
            assert connect.transfer(tmp_path, url, "", False) == 0
            store.record(4000, "editor.exe", "switch")
            store.record(5000, None, "idle")
            assert connect.transfer(tmp_path, url, "", False) == 1
            assert connect.transfer(tmp_path, url, password, True) == 0
            assert store.summary(0)[1] == 0
    finally:
        engine.dispose()
