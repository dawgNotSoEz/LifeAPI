import json
from importlib import import_module
from pathlib import Path
from secrets import token_urlsafe
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from backend.api.main import create_app
from backend.authentication.owner import bootstrap
from backend.database.connect import migrate

Store = import_module("apps.windows-agent.store").Store
sync = import_module("apps.windows-agent.sync")


def test_sync(tmp_path: Path) -> None:
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    migrate(engine)
    migrate(engine)
    password = token_urlsafe()
    uid = bootstrap(engine, password)
    store = Store(tmp_path / "test.db", "UTC")
    store.record(0, "app", "switch")
    store.record(1000, "second", "switch")
    store.record(3000, None, "idle")
    with TestClient(create_app(engine), base_url="http://testserver/api/v1/") as client:
        assert client.post("auth/login", json={"password": "wrong"}).status_code == 401
        login = client.post("auth/login", json={"password": password}).json()
        headers = {"Authorization": "Bearer " + login["token"]}
        result = client.post(
            "devices/pair",
            headers=headers,
            json={"device_id": store.device, "platform": "windows", "name": "test"},
        )
        key = sync.Credential.model_validate(result.json())
        device = {"Authorization": "Bearer " + key.token.get_secret_value()}
        assert client.get("events", headers=device).status_code == 401
        assert client.post("collectors/heartbeat", headers=headers).status_code == 401
        batch = [
            json.loads(row[0]) | {"user_id": uid}
            for row in store.db.execute("SELECT body FROM outbox ORDER BY seq DESC")
        ]

        def send(items: list) -> int:
            return client.post(
                "events/batch", headers=device, json={"events": items}
            ).status_code

        assert send([batch[0], batch[1] | {"device_id": str(uuid4())}]) == 403
        assert client.get("events", headers=headers).json() == []
        assert send([batch[0], batch[1] | {"duration_ms": None}]) == 422
        assert client.get("activity/sessions", headers=headers).json() == []
        assert send(batch) == 200
        assert store.summary(0)[1] == 2
        assert sync.upload(store.db, client, key) == 2
        assert sync.upload(store.db, client, key) == 0
        assert store.summary(0)[1] == 0
        assert send([batch[0] | {"duration_ms": 999}]) == 409
        assert len(client.get("events", headers=headers).json()) == 2
        assert len(client.get("activity/sessions", headers=headers).json()) == 2
        assert client.get("devices", headers=headers).json()[0]["last_seen"]
        path = "devices/" + store.device
        new = client.post(path + "/rotate-token", headers=headers).json()
        assert send(batch) == 401
        assert client.delete(path, headers=headers).status_code == 200
        assert (
            client.post(
                "collectors/heartbeat",
                headers={"Authorization": "Bearer " + new["token"]},
            ).status_code
            == 401
        )
        updated = client.post("auth/refresh", headers=headers).json()
        assert client.get("devices", headers=headers).status_code == 401
        assert (
            client.post(
                "auth/logout", headers={"Authorization": "Bearer " + updated["token"]}
            ).status_code
            == 200
        )
    store.db.close()
    engine.dispose()


@pytest.mark.parametrize(
    "url",
    [
        "http://example.org",
        "https://user:pass@example.org",
        "http://127.0.0.1@remote.test",
    ],
)
def test_transport(url: str) -> None:
    with pytest.raises(ValueError):
        sync.endpoint(url)
