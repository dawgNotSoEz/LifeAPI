import os
import secrets
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.maintenance.backup import backup, restore


def verify() -> None:
    name = "lifeapi-restore-check-" + secrets.token_hex(8)
    prefix = ["docker", "exec", "-i", name]
    subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "-d",
            "--name",
            name,
            "--network",
            "none",
            "--memory",
            "256m",
            "--cpus",
            "1",
            "-e",
            "POSTGRES_USER=lifeapi",
            "-e",
            "POSTGRES_PASSWORD",
            "postgres:16-alpine",
        ],
        check=True,
        env={**os.environ, "POSTGRES_PASSWORD": secrets.token_urlsafe()},
    )
    try:
        for _ in range(60):
            if (
                subprocess.run(
                    [*prefix, "pg_isready", "-U", "lifeapi", "-h", "127.0.0.1"],
                    capture_output=True,
                    check=False,
                ).returncode
                == 0
            ):
                break
            time.sleep(1)

        def query(database: str, sql: str) -> bytes:
            return subprocess.run(
                [
                    *prefix,
                    "psql",
                    "-U",
                    "lifeapi",
                    "-d",
                    database,
                    "-v",
                    "ON_ERROR_STOP=1",
                    "-Atc",
                    sql,
                ],
                check=True,
                capture_output=True,
            ).stdout.strip()

        query(
            "lifeapi",
            "CREATE TABLE probe (id integer PRIMARY KEY); INSERT INTO probe VALUES(1),(2);"
            "CREATE TABLE auth_sessions (id integer); INSERT INTO auth_sessions VALUES(1);"
            "CREATE TABLE device_credentials (id integer); INSERT INTO device_credentials VALUES(1);",
        )
        with TemporaryDirectory() as folder:
            path = Path(folder) / "database.lifeapi"
            secret = secrets.token_urlsafe()
            backup(path, secret, prefix)
            query("lifeapi", "INSERT INTO probe VALUES(3)")
            restored = restore(path, secret, prefix)
            if (
                query(restored, "SELECT count(*) FROM probe") != b"2"
                or query("lifeapi", "SELECT count(*) FROM probe") != b"3"
                or query(restored, "SELECT count(*) FROM auth_sessions") != b"0"
                or query(restored, "SELECT count(*) FROM device_credentials") != b"0"
            ):
                raise RuntimeError("Snapshot mismatch")
            query(restored, "INSERT INTO probe VALUES(4),(5)")
            second = Path(folder) / "restored.lifeapi"
            backup(second, secret, prefix, restored)
            replay = restore(second, secret, prefix)
            if query(replay, "SELECT count(*) FROM probe") != b"4":
                raise RuntimeError("Second backup read the wrong database")
            print(
                "Verified encrypted PostgreSQL restore in a separate database. Source intact."
            )
    finally:
        subprocess.run(["docker", "stop", name], check=True)


if __name__ == "__main__":
    verify()
