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
        deletion = {"before": "1970-01-01T00:00:05Z"}
        preview = client.post("privacy/delete", headers=headers, json=deletion).json()
        assert preview == {"raw": 2, "sessions": 2, "websites": 0, "applied": False}
        assert (
            client.post("privacy/delete", headers=device, json=deletion).status_code
            == 401
        )
        assert len(client.get("events", headers=headers).json()) == 2
        assert client.post(
            "privacy/delete", headers=headers, json=deletion | {"confirm": True}
        ).json()["applied"]
        assert send(batch) == 200
        assert not client.get("events", headers=headers).json()
        assert not client.get("activity/sessions", headers=headers).json()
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


def test_mobile_replay_and_filter() -> None:
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    migrate(engine)
    password = token_urlsafe()
    uid = bootstrap(engine, password)
    phone = str(uuid4())
    with TestClient(create_app(engine), base_url="http://testserver/api/v1/") as client:
        login = client.post("auth/login", json={"password": password}).json()
        owner = {"Authorization": "Bearer " + login["token"]}
        key = client.post(
            "devices/pair",
            headers=owner,
            json={"device_id": phone, "platform": "android", "name": "phone"},
        ).json()
        headers = {"Authorization": "Bearer " + key["token"]}
        rows = []
        for seq, kind in enumerate(
            ["app.session.completed", "screen.off", "collector.gap.detected"], 1
        ):
            item = {
                "event_id": str(uuid4()),
                "device_id": phone,
                "user_id": uid,
                "collector_id": "android",
                "platform": "android",
                "event_type": kind,
                "sequence_number": seq,
                "schema_version": 1,
                "occurred_at": "2026-12-14T00:00:10Z",
                "timezone": "Asia/Kolkata",
                "source_version": "0.1.0",
            }
            if seq == 1:
                item.update(
                    session_id=item["event_id"],
                    application_id="example.reader",
                    duration_ms=30000,
                )
            rows.append(item)
        for _ in range(2):
            assert client.post(
                "events/batch", headers=headers, json={"events": rows}
            ).json()["acknowledged"] == [item["event_id"] for item in rows]
        params = {
            "device": phone,
            "start": "2026-12-13T23:59:00Z",
            "end": "2026-12-14T00:00:00Z",
        }
        result = client.get("activity/sessions", headers=owner, params=params).json()
        assert len(result) == 1 and result[0]["app"] == "example.reader"
        params["device"] = str(uuid4())
        assert (
            client.get("activity/sessions", headers=owner, params=params).json() == []
        )
        assert len(client.get("events", headers=owner).json()) == 3
        scroll = rows[0] | {
            "event_id": str(uuid4()),
            "event_type": "scroll.batch",
            "metadata": {"count": 120},
            "sequence_number": 4,
        }
        bad = scroll | {"metadata": {"count": 120, "text": "forbidden"}}
        assert (
            client.post(
                "events/batch", headers=headers, json={"events": [bad]}
            ).status_code
            == 422
        )
        assert (
            client.post(
                "events/batch", headers=headers, json={"events": [scroll]}
            ).status_code
            == 200
        )
        assert (
            client.post(
                "analytics/classification",
                headers=owner,
                json={"app": "example.reader", "category": "Passive consumption"},
            ).status_code
            == 200
        )
        params = {"start": "2026-12-13T23:00:00Z", "end": "2026-12-14T00:30:00Z"}
        result = client.get(
            "analytics/consumption", headers=owner, params=params
        ).json()["items"][0]
        assert result["scroll_count"] == 120 and result["reclaimable_ms"] == 0
        assert (
            client.post(
                "analytics/feedback",
                headers=owner,
                json={"session": result["id"], "label": "unplanned"},
            ).status_code
            == 200
        )
        assert (
            client.get("analytics/consumption", headers=owner, params=params).json()[
                "items"
            ][0]["reclaimable_ms"]
            == 7500
        )
    engine.dispose()


def test_firefox_enrichment() -> None:
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    migrate(engine)
    password = token_urlsafe()
    uid = bootstrap(engine, password)
    desktop, extension = str(uuid4()), str(uuid4())
    with TestClient(create_app(engine), base_url="http://testserver/api/v1/") as client:
        login = client.post("auth/login", json={"password": password}).json()
        owner = {"Authorization": "Bearer " + login["token"]}

        def pair(key: str, platform: str) -> dict:
            config = client.post(
                "devices/pair",
                headers=owner,
                json={"device_id": key, "platform": platform, "name": platform},
            ).json()
            return {"Authorization": "Bearer " + config["token"]}

        windows = pair(desktop, "windows")
        browser = pair(extension, "browser")
        row = {
            "event_id": str(uuid4()),
            "device_id": extension,
            "user_id": uid,
            "collector_id": "firefox",
            "platform": "browser",
            "event_type": "browser.session.completed",
            "sequence_number": 1,
            "schema_version": 1,
            "occurred_at": "2026-12-14T00:30:00Z",
            "timezone": "UTC",
            "source_version": "0.1.0",
            "duration_ms": 1200000,
            "metadata": {"domain": "example.org", "desktop": desktop},
        }
        bad = row | {"metadata": {"domain": "example.org/path", "desktop": desktop}}
        assert (
            client.post(
                "events/batch", headers=browser, json={"events": [bad]}
            ).status_code
            == 422
        )
        for _ in range(2):
            assert (
                client.post(
                    "events/batch", headers=browser, json={"events": [row]}
                ).status_code
                == 200
            )
        assert client.get("activity/websites", headers=owner).json() == []
        parent = row | {
            "event_id": str(uuid4()),
            "session_id": str(uuid4()),
            "device_id": desktop,
            "platform": "windows",
            "collector_id": "windows",
            "application_id": "firefox.exe",
            "metadata": {},
            "event_type": "app.session.completed",
            "duration_ms": 900000,
        }
        assert (
            client.post(
                "events/batch", headers=windows, json={"events": [parent]}
            ).status_code
            == 200
        )
        children = client.get("activity/websites", headers=owner).json()
        assert len(children) == 1 and children[0]["parent"] == parent["session_id"]
        assert children[0]["started"] == "2026-12-14T00:15:00Z"
        for filters in (
            {"device": extension},
            {"end": "2026-12-14T00:15:00Z"},
            {"start": "2026-12-14T06:00:00+05:30"},
        ):
            assert (
                client.get("activity/websites", headers=owner, params=filters).json()
                == []
            )
        assert (
            client.get(
                "activity/websites",
                headers=owner,
                params={"device": desktop, "start": "2026-12-14T00:16:00Z"},
            ).json()
            == children
        )
        assert (
            client.get(
                "activity/websites",
                headers=owner,
                params={"start": row["occurred_at"], "end": row["occurred_at"]},
            ).status_code
            == 422
        )
        assert len(client.get("activity/sessions", headers=owner).json()) == 1
    engine.dispose()
