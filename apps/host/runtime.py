"""One loopback origin for LifeOS and collector traffic."""

import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx
import uvicorn
from fastapi import FastAPI, Request, Response
from sqlalchemy import select
from starlette.middleware.trustedhost import TrustedHostMiddleware

from apps.host.postgres import Database
from backend.api.main import create_app
from backend.authentication.owner import bootstrap
from backend.database.connect import migrate
from backend.database.schema_v1 import users


class HostError(RuntimeError):
    pass


def reserve(port: int) -> socket.socket:
    sock = socket.socket()
    try:
        if os.name == "nt":
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        sock.bind(("127.0.0.1", port))
        return sock
    except BaseException:
        sock.close()
        raise


def bind(port: int, preferred: int) -> socket.socket:
    chosen = port or preferred
    if not 1024 <= chosen <= 65535 or chosen in {
        1719,
        1720,
        1723,
        2049,
        3659,
        4045,
        4190,
        5060,
        5061,
        6000,
        6566,
        6697,
        10080,
        *range(6665, 6670),
    }:
        raise HostError("Choose a browser-compatible port from 1024 to 65535.")
    try:
        return reserve(chosen)
    except OSError as exc:
        if port:
            raise HostError(
                f"Port {port} is unavailable. Choose Auto or a different port."
            ) from exc
        return reserve(0)


def mount_dashboard(app: FastAPI, internal: str) -> None:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])

    @app.api_route(
        "/{path:path}",
        methods=["GET", "HEAD", "POST", "DELETE"],
        include_in_schema=False,
    )
    async def dashboard(request: Request, path: str) -> Response:
        if path.startswith("api/v1") or (
            request.method in {"POST", "DELETE"} and not path.startswith("api/")
        ):
            return Response(status_code=404)
        headers = {
            k: v
            for k, v in request.headers.items()
            if k
            in {
                "host",
                "origin",
                "cookie",
                "content-type",
                "accept",
                "rsc",
                "next-router-state-tree",
                "next-router-prefetch",
                "next-url",
            }
        }
        headers["x-forwarded-proto"] = "http"
        url = httpx.URL(internal).copy_with(
            raw_path=request.scope["raw_path"]
            + (
                b"?" + request.scope["query_string"]
                if request.scope["query_string"]
                else b""
            )
        )
        try:
            async with httpx.AsyncClient(trust_env=False, timeout=65) as client:
                reply = await client.request(
                    request.method, url, headers=headers, content=await request.body()
                )
        except httpx.HTTPError:
            return Response(status_code=503)
        return Response(
            reply.content,
            reply.status_code,
            headers={
                k: v
                for k, v in reply.headers.items()
                if k
                in {
                    "content-type",
                    "set-cookie",
                    "vary",
                    "content-security-policy",
                    "referrer-policy",
                    "x-frame-options",
                    "x-content-type-options",
                }
            },
        )


class Host:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or Path(os.environ["LOCALAPPDATA"]) / "LifeAPI" / "host"
        self.marker = self.root / "port.txt"
        base = Path(
            getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2] / ".tools")
        )
        self.dashboard = base / "host-dashboard"
        self.db = Database(self.root, base / "postgres-16.16" / "bin")
        self.api_url = ""
        self.node: subprocess.Popen | None = None
        self.server: uvicorn.Server | None = None
        self.thread: threading.Thread | None = None
        self.sock: socket.socket | None = None
        self.lock = threading.RLock()

    @property
    def initialized(self) -> bool:
        return self.marker.is_file()

    @property
    def running(self) -> bool:
        return bool(
            self.thread
            and self.thread.is_alive()
            and self.node
            and self.node.poll() is None
        )

    def start(self, password: str, port: int) -> str:
        with self.lock:
            if self.thread:
                raise HostError("Stop the existing host before restarting.")
            stage = "opening the local port"
            try:
                self.root.mkdir(parents=True, exist_ok=True)
                preferred = int(self.marker.read_text()) if self.initialized else 3210
                self.sock = bind(port, preferred)
                actual = self.sock.getsockname()[1]
                origin = f"http://127.0.0.1:{actual}"
                self.api_url = origin + "/api/v1"
                stage = "opening PostgreSQL. Close any other copy of LifeAPI Host"
                engine = self.db.start()
                stage = "preparing the account"
                migrate(engine)
                with engine.connect() as conn:
                    owner = conn.scalar(select(users.c.id))
                if not owner:
                    if self.initialized or not 14 <= len(password) <= 512:
                        raise HostError(
                            "Owner setup requires a password of 14 to 512 characters."
                        )
                    bootstrap(engine, password)
                tmp = self.marker.with_suffix(".tmp")
                tmp.write_text(str(actual))
                tmp.replace(self.marker)
                stage = "starting LifeOS"
                with reserve(0) as temp:
                    private = temp.getsockname()[1]
                internal = f"http://127.0.0.1:{private}"
                env = {
                    k: v
                    for k, v in os.environ.items()
                    if k.upper()
                    in {
                        "SYSTEMROOT",
                        "WINDIR",
                        "TEMP",
                        "TMP",
                        "LOCALAPPDATA",
                        "USERPROFILE",
                    }
                }
                env.update(
                    HOSTNAME="127.0.0.1",
                    PORT=str(private),
                    LIFEAPI_API_URL=self.api_url,
                    NEXT_TELEMETRY_DISABLED="1",
                    NODE_ENV="production",
                )
                self.node = subprocess.Popen(
                    [str(self.dashboard / "node.exe"), "server.js"],
                    cwd=self.dashboard,
                    env=env,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                app = create_app(engine)
                mount_dashboard(app, internal)
                self.server = uvicorn.Server(
                    uvicorn.Config(
                        app,
                        log_config=None,
                        access_log=False,
                        ws="none",
                        http="h11",
                        loop="asyncio",
                        proxy_headers=False,
                        timeout_graceful_shutdown=5,
                    )
                )
                self.thread = threading.Thread(
                    target=self.server.run, kwargs={"sockets": [self.sock]}, daemon=True
                )
                self.thread.start()
                deadline = time.monotonic() + 35
                with httpx.Client(trust_env=False, timeout=2) as client:
                    while self.running and time.monotonic() < deadline:
                        if self.server.started:
                            try:
                                if client.get(origin).status_code == 200:
                                    threading.Thread(
                                        target=self._watch,
                                        args=(self.thread,),
                                        daemon=True,
                                    ).start()
                                    return origin
                            except httpx.TransportError:
                                pass
                        time.sleep(0.2)
                raise HostError(
                    "LifeOS failed to start. Check the installation and try again."
                )
            except Exception as exc:
                self.stop()
                if isinstance(exc, HostError):
                    raise
                raise HostError(
                    f"Failed while {stage}. Check folder permissions and retry."
                ) from exc

    def _watch(self, thread: threading.Thread) -> None:
        while True:
            time.sleep(5)
            with self.lock:
                if thread is not self.thread:
                    return
                if not self.running or not self.db.running:
                    self.stop()
                    return

    def stop(self) -> None:
        with self.lock:
            try:
                if self.server:
                    self.server.should_exit = True
                if self.thread and self.thread.is_alive():
                    self.thread.join(10)
                if self.sock:
                    self.sock.close()
                if self.node and self.node.poll() is None:
                    self.node.terminate()
                    self.node.wait(timeout=10)
            except (OSError, subprocess.TimeoutExpired) as exc:
                raise HostError("Could not stop LifeOS. Try Stop again.") from exc
            finally:
                try:
                    self.db.stop()
                except Exception as exc:
                    raise HostError(
                        "Database shutdown failed. Check postgres/server.log."
                    ) from exc
            self.server = self.thread = self.sock = self.node = None
            self.api_url = ""
