from contextlib import closing
from importlib import import_module
from pathlib import Path
from secrets import token_urlsafe
from uuid import uuid4

import httpx
import pytest

sync = import_module("apps.windows-agent.sync")
Store = import_module("apps.windows-agent.store").Store


def test_wrong_identity_never_reports_health(tmp_path: Path) -> None:
    store = Store(tmp_path / "activity.db", "UTC")
    key = sync.Credential(token=token_urlsafe(), user_id=uuid4(), device_id=uuid4())

    def unexpected(request: httpx.Request) -> httpx.Response:
        pytest.fail("Heartbeat sent for a different collector")

    with (
        closing(store.db),
        httpx.Client(
            base_url="https://fixture.test/", transport=httpx.MockTransport(unexpected)
        ) as client,
        pytest.raises(ValueError, match="Wrong device credential"),
    ):
        sync.upload(store.db, client, key)


def test_rotation_preserves_unrelated_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    crypto = pytest.importorskip("win32crypt")
    store = Store(tmp_path / "activity.db", "UTC")
    path = tmp_path / "device.dpapi"
    other = tmp_path / "device.new"
    other.write_bytes(b"keep")
    token = token_urlsafe()
    monkeypatch.setattr(sync, "getpass", lambda _: token_urlsafe())

    def respond(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/rotate-token"):
            return httpx.Response(
                200,
                json={
                    "device_id": store.device,
                    "user_id": str(uuid4()),
                    "token": token,
                },
            )
        return httpx.Response(200, json={"token": token_urlsafe()})

    with (
        closing(store.db),
        httpx.Client(
            base_url="https://fixture.test/", transport=httpx.MockTransport(respond)
        ) as client,
    ):
        sync.pair(store.db, client, path, True)
        assert other.read_bytes() == b"keep"
        saved = path.read_bytes()
        assert token.encode() not in saved
        _, plain = crypto.CryptUnprotectData(
            saved, str(client.base_url).encode(), None, None, 1
        )
        assert (
            sync.Credential.model_validate_json(plain).token.get_secret_value() == token
        )
        before = set(tmp_path.iterdir())

        def fail(*args: object) -> None:
            raise PermissionError("busy")

        monkeypatch.setattr(sync.os, "replace", fail)
        with pytest.raises(PermissionError):
            sync.pair(store.db, client, path, True)
        assert set(tmp_path.iterdir()) == before
        assert path.read_bytes() == saved
