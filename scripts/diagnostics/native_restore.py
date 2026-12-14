"""Exercise recovery in a fresh loopback cluster without launching Docker."""

import argparse
import os
import secrets
import socket
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.diagnostics.restore import exercise


def fixture_command(args: list[str]) -> None:
    """Use file I/O for synthetic fixtures with Windows text-mode PostgreSQL tools."""
    with TemporaryDirectory() as temp:
        path = Path(temp) / "fixture.dump"
        if args[0] == "pg_dump":
            subprocess.run([*args[:-1], "-f", str(path), args[-1]], check=True)
            sys.stdout.buffer.write(path.read_bytes())
        elif args[0] == "pg_restore":
            path.write_bytes(sys.stdin.buffer.read())
            subprocess.run([*args, str(path)], check=True)
        else:
            subprocess.run(args, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("bin", type=Path)
    directory = parser.parse_args().bin.resolve(strict=True)
    for key in list(os.environ):
        if key.startswith("PG"):
            del os.environ[key]
    os.environ["PATH"] = str(directory) + os.pathsep + os.environ["PATH"]
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = str(listener.getsockname()[1])
    password = secrets.token_urlsafe(32)
    os.environ.update(PGHOST="127.0.0.1", PGPORT=port, PGPASSWORD=password)
    with TemporaryDirectory(prefix="lifeapi-pg-") as folder:
        data = str(Path(folder) / "data")
        key = Path(folder) / "bootstrap"
        key.write_text(password + "\n", encoding="ascii")
        subprocess.run(
            [
                "initdb",
                "-D",
                data,
                "-U",
                "lifeapi",
                "-A",
                "scram-sha-256",
                f"--pwfile={key}",
                "--no-locale",
                "-E",
                "UTF8",
            ],
            check=True,
        )
        key.unlink()
        ctl = ["pg_ctl", "-D", data, "-w"]
        options = f"-h 127.0.0.1 -p {port} -B 16MB -N 10"
        subprocess.run(
            [*ctl, "-l", str(Path(folder) / "server.log"), "-o", options, "start"],
            check=True,
        )
        try:
            subprocess.run(["createdb", "-U", "lifeapi", "lifeapi"], check=True)
            prefix = [
                sys.executable,
                "-m",
                "scripts.diagnostics.native_restore",
                "--fixture",
            ]
            exercise(prefix)
            from scripts.diagnostics.recovery_api import check

            check(prefix, Path(folder), port, password)
        finally:
            subprocess.run([*ctl, "-m", "fast", "stop"], check=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--fixture"]:
        fixture_command(sys.argv[2:])
    else:
        main()
