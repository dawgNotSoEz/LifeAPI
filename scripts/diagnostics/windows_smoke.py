"""Opt-in interactive Windows verification. No executable names leave the temporary folder."""

import sqlite3
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import psutil


def verify(root: Path) -> None:
    command = [sys.executable, "-m", "apps.windows-agent.agent", "--data", str(root)]
    database = root / "activity.sqlite3"
    with subprocess.Popen([*command, "--seconds", "25"]) as process:
        proc = psutil.Process(process.pid)
        try:
            time.sleep(2)
            proc = next(iter(proc.children()), proc)
            proc.cpu_percent()
            time.sleep(7)
            print(
                f"Sample CPU {proc.cpu_percent()}% of one core, RSS {proc.memory_info().rss / 2**20:.1f} MiB"
            )
            db = sqlite3.connect(database)
            try:
                row = db.execute(
                    "SELECT id,start_ms,end_ms FROM sessions WHERE reason IS NULL"
                ).fetchone()
            finally:
                db.close()
            if not row or row[2] <= row[1]:
                raise RuntimeError(
                    "No checkpoint observed. Repeat during active desktop use."
                )
        finally:
            if process.poll() is None:
                proc.kill()
            process.wait(timeout=5)
    subprocess.run([*command, "--paused", "--seconds", "2"], check=True, timeout=10)
    db = sqlite3.connect(database)
    try:
        found = db.execute(
            "SELECT end_ms,reason FROM sessions WHERE id=?", (row[0],)
        ).fetchone()
        if found != (row[2], "recovered") or db.execute(
            "SELECT COUNT(*) FROM outbox WHERE session_id=?", (row[0],)
        ).fetchone() != (1,):
            raise RuntimeError("Recovery failed")
        if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise RuntimeError("Integrity check failed")
        print(
            "Verified native foreground checkpoint, forced exit, recovery, outbox and integrity."
        )
    finally:
        db.close()


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        verify(Path(folder))
