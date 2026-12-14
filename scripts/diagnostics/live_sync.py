"""Isolated end-to-end Windows desktop, HTTP and PostgreSQL check."""

import os
import socket
import sqlite3
import subprocess
import sys
import threading
import time
from importlib import import_module
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

import httpx
import uvicorn
from sqlalchemy import create_engine
from sqlalchemy.schema import CreateSchema, DropSchema

from backend.api.main import create_app
from backend.authentication.owner import bootstrap
from backend.database.connect import connect, migrate


def verify(folder: Path) -> None:
    root = connect()
    name = "smoke_" + uuid4().hex
    with root.begin() as db:
        db.execute(CreateSchema(name))
    engine = create_engine(
        root.url,
        connect_args={"options": f"-csearch_path={name}"},
        hide_parameters=True,
    )
    server = uvicorn.Server(
        uvicorn.Config(create_app(engine), log_level="warning", access_log=False)
    )
    thread = None
    try:
        migrate(engine)
        migrate(engine)
        password = token_urlsafe()
        bootstrap(engine, password)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            url = f"http://127.0.0.1:{sock.getsockname()[1]}/api/v1/"
            thread = threading.Thread(
                target=server.run, kwargs={"sockets": [sock.dup()]}, daemon=True
            )
            thread.start()
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "apps.windows-agent.agent",
                    "--seconds",
                    "5",
                    "--data",
                    str(folder),
                ],
                check=True,
                timeout=15,
            )
            sync = import_module("apps.windows-agent.sync")
            local = sqlite3.connect(folder / "activity.sqlite3")
            try:
                count = local.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
                if not count:
                    raise RuntimeError("Active foreground session needed")
                with httpx.Client(base_url=url, trust_env=False) as client:
                    with patch.object(sync, "getpass", return_value=password):
                        sync.pair(local, client, folder / "device.dpapi", False)
                    command = [
                        sys.executable,
                        "-m",
                        "apps.windows-agent.sync",
                        url,
                        "--data",
                        str(folder),
                    ]
                    subprocess.run(command, check=True, timeout=20)
                    with local:
                        local.execute("UPDATE outbox SET sent=0")
                    subprocess.run(command, check=True, timeout=20)
                    login = (
                        client.post("auth/login", json={"password": password})
                        .raise_for_status()
                        .json()
                    )
                    headers = {"Authorization": "Bearer " + login["token"]}
                    for route in ["events", "activity/sessions"]:
                        records = (
                            client.get(route, headers=headers).raise_for_status().json()
                        )
                        if len(records) != count:
                            raise RuntimeError("Duplicate or missing records")
                    if "--dashboard" in sys.argv:
                        subprocess.run(
                            ["node", "tests/live.mjs"],
                            cwd=Path(__file__).resolve().parents[2] / "apps/dashboard",
                            env={
                                **os.environ,
                                "LIFEAPI_API_URL": url,
                                "NEXT_TELEMETRY_DISABLED": "1",
                            },
                            input=password + "\n",
                            text=True,
                            check=True,
                            timeout=45,
                        )
                    print(
                        f"Verified {count} live sessions, DPAPI pairing, HTTP replay and PostgreSQL persistence"
                    )
            finally:
                local.close()
    finally:
        server.should_exit = True
        if thread:
            thread.join(timeout=5)
        engine.dispose()
        with root.begin() as db:
            db.execute(DropSchema(name, cascade=True))
        root.dispose()


if __name__ == "__main__":
    if os.name != "nt":
        raise SystemExit("Requires interactive Windows")
    with TemporaryDirectory() as directory:
        verify(Path(directory))
