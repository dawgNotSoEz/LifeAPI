"""Check production dashboard sign-out against a disposable local API."""

import os
import secrets
import socket
import subprocess
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn
from fastapi import Request, Response
from sqlalchemy import create_engine, func, select
from starlette.middleware.base import RequestResponseEndpoint

from backend.api.main import create_app
from backend.authentication.owner import bootstrap
from backend.database.connect import migrate
from backend.database.schema_v1 import sessions


def check(dashboard: Path = Path("apps/dashboard")) -> None:
    with TemporaryDirectory() as folder, socket.socket() as sock:
        engine = create_engine(f"sqlite:///{Path(folder) / 'auth.db'}")
        password = secrets.token_urlsafe()
        migrate(engine)
        bootstrap(engine, password)
        app = create_app(engine)
        attempts = 0

        @app.middleware("http")
        async def outage(
            request: Request, call_next: RequestResponseEndpoint
        ) -> Response:
            nonlocal attempts
            if request.url.path == "/api/v1/auth/logout":
                attempts += 1
                if attempts == 2:
                    return Response(status_code=503)
            return await call_next(request)

        sock.bind(("127.0.0.1", 0))
        api = f"http://127.0.0.1:{sock.getsockname()[1]}/api/v1"
        server = uvicorn.Server(
            uvicorn.Config(app, access_log=False, log_level="warning")
        )
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock.dup()]})
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            else:
                raise RuntimeError("Disposable API did not start")
            subprocess.run(
                ["node", str(Path("apps/dashboard/tests/auth.mjs").resolve())],
                cwd=dashboard,
                env={
                    **os.environ,
                    "LIFEAPI_API_URL": api,
                    "NEXT_TELEMETRY_DISABLED": "1",
                },
                input=password,
                text=True,
                check=True,
                timeout=60,
            )
            if attempts != 2:
                raise RuntimeError("Missing sign-out requests")
            with engine.connect() as db:
                if db.scalar(select(func.count()).select_from(sessions)) != 1:
                    raise RuntimeError("Expected only the unrevoked outage session")
        finally:
            server.should_exit = True
            thread.join()
            engine.dispose()


if __name__ == "__main__":
    check()
