"""Per-user native PostgreSQL for the Windows host."""

import hashlib
import hmac
import os
import secrets
import socket
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import BinaryIO

import psycopg
from psycopg import sql
from sqlalchemy import URL, Engine, create_engine


class Database:
    def __init__(self, root: Path, binaries: Path) -> None:
        self.root = root.resolve() / "postgres"
        self.bin = binaries.resolve()
        self.data = self.root / "data"
        self._lock: BinaryIO | None = None
        self._engine: Engine | None = None
        self._owned = False

    def _run(self, tool: str, *args: str, check: bool = True) -> int:
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PG")}
        env["PATH"] = str(self.bin) + os.pathsep + env["PATH"]
        with (self.root / "bootstrap.log").open("ab") as log:
            result = subprocess.run(
                [str(self.bin / f"{tool}.exe"), *args],
                check=False,
                cwd=self.root,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=log if check else subprocess.DEVNULL,
                stderr=log,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        if check and result.returncode:
            raise RuntimeError(
                f"{tool} failed. Check {self.root / 'bootstrap.log'} and server.log"
            )
        return result.returncode

    def _ctl(self, *args: str, check: bool = True) -> int:
        return self._run("pg_ctl", "-D", str(self.data), *args, check=check)

    @property
    def running(self) -> bool:
        return self._owned and self._ctl("status", check=False) == 0

    def _credentials(self) -> tuple[str, str]:
        import win32crypt

        path = self.root / "cluster.dpapi"
        label = "LifeAPI PostgreSQL"
        if not path.exists():
            if self.data.exists():
                raise RuntimeError(
                    "Restore the original cluster.dpapi before starting PostgreSQL"
                )
            encrypted = win32crypt.CryptProtectData(
                secrets.token_bytes(32), label, None, None, None, 1
            )
            with TemporaryDirectory(dir=self.root) as temp:
                stage = Path(temp) / "key"
                with stage.open("xb") as out:
                    out.write(encrypted)
                    out.flush()
                    os.fsync(out.fileno())
                stage.rename(path)
        actual, seed = win32crypt.CryptUnprotectData(
            path.read_bytes(), None, None, None, 1
        )
        if actual != label or len(seed) != 32:
            raise RuntimeError("Unexpected database credential")
        return (
            hmac.new(seed, b"admin", hashlib.sha256).hexdigest(),
            hmac.new(seed, b"app", hashlib.sha256).hexdigest(),
        )

    def _init(self, admin: str) -> None:
        with TemporaryDirectory(dir=self.root) as temp:
            stage = Path(temp) / "cluster"
            with TemporaryDirectory() as private:
                key = Path(private) / "bootstrap"
                key.write_text(admin + "\n", encoding="ascii")
                self._run(
                    "initdb",
                    "-D",
                    str(stage),
                    "-U",
                    "postgres",
                    "-A",
                    "scram-sha-256",
                    f"--pwfile={key}",
                    "--no-locale",
                    "-E",
                    "UTF8",
                )
            stage.rename(self.data)

    def start(self) -> Engine:
        import msvcrt

        if self._engine is not None and self.running:
            return self._engine
        self.stop()
        self.root.mkdir(parents=True, exist_ok=True)
        lock = (self.root / "host.lock").open("a+b")
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            lock.close()
            raise RuntimeError("Another host owns this database") from exc
        self._lock = lock
        try:
            admin, password = self._credentials()
            if not self.data.exists():
                self._init(admin)
            if self._ctl("status", check=False) == 0:
                # A previous host may have exited while PostgreSQL stayed up.
                port = int((self.data / "postmaster.pid").read_text().splitlines()[3])
            else:
                with socket.socket() as sock:
                    sock.bind(("127.0.0.1", 0))
                    port = sock.getsockname()[1]
                options = f"-h 127.0.0.1 -p {port} -B 16MB -N 12"
                self._owned = True
                self._ctl(
                    "-w", "-l", str(self.root / "server.log"), "-o", options, "start"
                )
            with psycopg.connect(
                host="127.0.0.1",
                port=port,
                user="postgres",
                dbname="postgres",
                password=admin,
                connect_timeout=5,
                autocommit=True,
            ) as conn:
                location = conn.execute("SHOW data_directory").fetchone()
                if not location or not self.data.samefile(location[0]):
                    raise RuntimeError("Unexpected PostgreSQL data directory")
                self._owned = True
                if not conn.execute(
                    "SELECT 1 FROM pg_roles WHERE rolname='lifeapi'"
                ).fetchone():
                    verifier = conn.pgconn.encrypt_password(
                        password.encode(), b"lifeapi", b"scram-sha-256"
                    )
                    conn.execute(
                        sql.SQL(
                            "CREATE ROLE lifeapi LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD {}"
                        ).format(sql.Literal(verifier.decode()))
                    )
                if not conn.execute(
                    "SELECT 1 FROM pg_database WHERE datname='lifeapi'"
                ).fetchone():
                    conn.execute("CREATE DATABASE lifeapi OWNER lifeapi")
            url = URL.create(
                "postgresql+psycopg",
                username="lifeapi",
                password=password,
                host="127.0.0.1",
                port=port,
                database="lifeapi",
            )
            self._engine = create_engine(
                url,
                pool_pre_ping=True,
                pool_size=2,
                max_overflow=2,
                hide_parameters=True,
            )
            with self._engine.connect() as db:
                if db.exec_driver_sql("SHOW is_superuser").scalar_one() != "off":
                    raise RuntimeError("Expected unprivileged application user")
            return self._engine
        except BaseException:
            self.stop()
            raise

    def stop(self) -> None:
        if self._engine is not None:
            self._engine.dispose()
            self._engine = None
        if self.running:
            self._ctl("-m", "fast", "-w", "stop")
        self._owned = False
        if self._lock:
            self._lock.close()
            self._lock = None
