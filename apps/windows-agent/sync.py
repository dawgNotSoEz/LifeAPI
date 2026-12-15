import argparse
import os
import random
import sqlite3
import time
from getpass import getpass
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

import httpx
from pydantic import BaseModel, HttpUrl, SecretStr

from packages.events import Event


class Credential(BaseModel):
    token: SecretStr
    user_id: UUID
    device_id: UUID


def endpoint(url: str) -> str:
    target = HttpUrl(url)
    if target.username or target.password or target.query or target.fragment:
        raise ValueError("Expected an API base URL without credentials or query")
    if target.scheme != "https" and target.host not in {"127.0.0.1", "[::1]"}:
        raise ValueError("HTTPS required outside loopback")
    return str(target).rstrip("/")


def upload(db: sqlite3.Connection, client: httpx.Client, auth: Credential) -> int:
    identity = db.execute("SELECT device FROM identity WHERE id=1").fetchone()
    if identity is None or identity[0] != str(auth.device_id):
        raise ValueError("Wrong device credential")
    headers = {"Authorization": "Bearer " + auth.token.get_secret_value()}
    batch = []
    for (body,) in db.execute(
        "SELECT body FROM outbox WHERE sent=0 ORDER BY seq LIMIT 100"
    ):
        event = Event.model_validate_json(body)
        if event.device_id != auth.device_id:
            raise ValueError("Wrong device credential")
        event.user_id = auth.user_id
        batch.append(event.model_dump(mode="json"))
    if not batch:
        client.post("collectors/heartbeat", headers=headers).raise_for_status()
        return 0
    reply = client.post("events/batch", headers=headers, json={"events": batch})
    reply.raise_for_status()
    expected = [item["event_id"] for item in batch]
    if reply.json()["acknowledged"] != expected:
        raise ValueError("Incomplete acknowledgment")
    with db:
        db.executemany(
            "UPDATE outbox SET sent=1,acknowledged_at=unixepoch() WHERE event_id=?",
            [(key,) for key in expected],
        )
    return len(expected)


def pair(
    db: sqlite3.Connection,
    client: httpx.Client,
    path: Path,
    rotate: bool,
    *,
    password: str | None = None,
) -> None:
    import win32crypt

    device = db.execute("SELECT device FROM identity").fetchone()[0]
    login = client.post(
        "auth/login",
        json={
            "password": password
            if password is not None
            else getpass("Owner password: ")
        },
    )
    login.raise_for_status()
    headers = {"Authorization": "Bearer " + login.json()["token"]}
    try:
        response = (
            client.post(f"devices/{device}/rotate-token", headers=headers)
            if rotate
            else client.post(
                "devices/pair",
                headers=headers,
                json={"device_id": device, "name": "Windows", "platform": "windows"},
            )
        )
        response.raise_for_status()
        key = Credential.model_validate(response.json())
        if str(key.device_id) != device:
            raise ValueError("Unexpected device")
        encrypted = win32crypt.CryptProtectData(
            response.content, "LifeAPI", str(client.base_url).encode(), None, None, 1
        )
        with TemporaryDirectory(dir=path.parent) as staging:
            temp = Path(staging) / "device.dpapi"
            with temp.open("xb") as out:
                out.write(encrypted)
                out.flush()
                os.fsync(out.fileno())
            os.replace(temp, path)
    finally:
        client.post("auth/logout", headers=headers).raise_for_status()


def main() -> None:
    import win32crypt

    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument(
        "--data", type=Path, default=Path(os.environ["LOCALAPPDATA"]) / "LifeAPI"
    )
    parser.add_argument(
        "--action", choices=["pair", "rotate", "once", "watch"], default="once"
    )
    args = parser.parse_args()
    path = args.data / "device.dpapi"
    db = sqlite3.connect(
        (args.data / "activity.sqlite3").resolve().as_uri() + "?mode=rw", uri=True
    )
    try:
        with httpx.Client(
            base_url=endpoint(args.url) + "/", timeout=15, trust_env=False
        ) as client:
            if args.action in ("pair", "rotate"):
                pair(db, client, path, args.action == "rotate")
                return
            _, data = win32crypt.CryptUnprotectData(
                path.read_bytes(), str(client.base_url).encode(), None, None, 1
            )
            auth = Credential.model_validate_json(data)
            delay = 5
            while True:
                try:
                    count = upload(db, client, auth)
                except httpx.HTTPError as exc:
                    if isinstance(
                        exc, httpx.HTTPStatusError
                    ) and exc.response.status_code in (401, 403):
                        raise SystemExit(
                            "Device unauthorized. Rotate or pair before retrying."
                        ) from exc
                    if args.action != "watch":
                        raise
                    print(f"Sync failed ({type(exc).__name__}). Queue retained.")
                    time.sleep(random.uniform(delay * 0.8, delay))
                    delay = min(900, delay * 2)
                    continue
                if args.action != "watch":
                    print(f"Acknowledged {count} events")
                    return
                delay = 5
                time.sleep(1 if count == 100 else 45)
    finally:
        db.close()


if __name__ == "__main__":
    main()
