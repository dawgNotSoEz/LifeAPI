"""Exercise daily snapshots against a migrated, disposable PostgreSQL database."""

import secrets
import subprocess
from contextlib import closing
from datetime import UTC, datetime
from importlib import import_module
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import URL, create_engine

from backend.api.main import create_app
from backend.authentication.owner import bootstrap
from backend.database.connect import migrate
from scripts.maintenance.backup import restore
from scripts.maintenance.daily import snapshot


def check(prefix: list[str], root: Path, port: str, password: str) -> None:
    source = "lifeapi_restore_" + secrets.token_hex(8)
    subprocess.run(["createdb", "-U", "lifeapi", source], check=True)
    url = URL.create(
        "postgresql+psycopg",
        username="lifeapi",
        password=password,
        host="127.0.0.1",
        port=int(port),
        database=source,
    )
    store = import_module("apps.windows-agent.store").Store(root / "test.db", "UTC")
    sync = import_module("apps.windows-agent.sync")
    owner = secrets.token_urlsafe()
    secret = secrets.token_urlsafe()
    base = "http://testserver/api/v1/"

    def login(client: TestClient) -> dict[str, str]:
        reply = client.post("auth/login", json={"password": owner})
        reply.raise_for_status()
        return {"Authorization": "Bearer " + reply.json()["token"]}

    with closing(store.db):
        engine = create_engine(url, hide_parameters=True)
        try:
            migrate(engine)
            bootstrap(engine, owner)
            with TestClient(create_app(engine), base_url=base) as client:
                headers = login(client)
                reply = client.post(
                    "devices/pair",
                    headers=headers,
                    json={
                        "device_id": store.device,
                        "platform": "windows",
                        "name": "fixture",
                    },
                )
                reply.raise_for_status()
                key = sync.Credential.model_validate(reply.json())
                store.record(0, "editor", "switch")
                store.record(3000, None, "idle")
                if sync.upload(store.db, client, key) != 1:
                    raise RuntimeError("Missing source upload")
                original = client.get("activity/sessions", headers=headers)
                original.raise_for_status()
                if len(original.json()) != 1:
                    raise RuntimeError("Source activity missing")
        finally:
            engine.dispose()

        today = datetime.now(UTC).date()
        snapshot(root, secret, prefix, source, today)
        recovered = restore(root / source / f"daily-{today}.lifeapi", secret, prefix)
        engine = create_engine(url.set(database=recovered), hide_parameters=True)
        try:
            migrate(engine)
            with TestClient(create_app(engine), base_url=base) as client:
                if client.get("events", headers=headers).status_code != 401:
                    raise RuntimeError("Old owner session accepted")
                device = {"Authorization": "Bearer " + key.token.get_secret_value()}
                if (
                    client.post("collectors/heartbeat", headers=device).status_code
                    != 401
                ):
                    raise RuntimeError("Old device credential accepted")
                fresh = login(client)
                if (
                    client.get("activity/sessions", headers=fresh).json()
                    != original.json()
                ):
                    raise RuntimeError("Activity changed during recovery")
                rotation = client.post(
                    f"devices/{store.device}/rotate-token", headers=fresh
                )
                rotation.raise_for_status()
                renewed = sync.Credential.model_validate(rotation.json())
                # Model a collector that missed the original acknowledgment.
                with store.db:
                    store.db.execute("UPDATE outbox SET sent=0, acknowledged_at=NULL")
                if sync.upload(store.db, client, renewed) != 1:
                    raise RuntimeError("Restored server failed to acknowledge replay")
                store.record(5000, "reader", "switch")
                store.record(8000, None, "idle")
                if (
                    sync.upload(store.db, client, renewed) != 1
                    or len(client.get("activity/sessions", headers=fresh).json()) != 2
                ):
                    raise RuntimeError("Post-recovery synchronization failed")
        finally:
            engine.dispose()
    print("Verified daily snapshot, API recovery, credential rotation and fresh sync.")
