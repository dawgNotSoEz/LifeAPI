"""One scheduled Windows snapshot. No background daemon or Docker startup."""

import argparse
import os
import re
from datetime import UTC, date, datetime, timedelta
from getpass import getpass
from pathlib import Path

from packages.configuration.setup import Settings
from scripts.maintenance.backup import backup, verify


def initialize(path: Path, password: str) -> None:
    import win32crypt

    if len(password) < 16:
        raise ValueError("Use at least 16 characters")
    protected = win32crypt.CryptProtectData(
        password.encode(), "LifeAPI daily backup", None, None, None, 1
    )
    with path.open("xb") as output:
        output.write(protected)


def unlock(path: Path) -> str:
    import win32crypt

    label, data = win32crypt.CryptUnprotectData(path.read_bytes(), None, None, None, 1)
    if label != "LifeAPI daily backup":
        raise ValueError("Unexpected credential type")
    return data.decode()


def snapshot(
    root: Path,
    password: str,
    prefix: list[str],
    database: str,
    today: date,
    days: int = 30,
    prune: bool = False,
) -> int:
    if not 1 <= days <= 3650:
        raise ValueError("Retention must be 1 to 3650 days")
    if not re.fullmatch(r"lifeapi(_restore_[a-f0-9]{16})?", database):
        raise ValueError("Unexpected database")
    folder = root / database
    if folder.is_symlink() or folder.is_junction():
        raise ValueError("Unexpected backup directory link")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"daily-{today}.lifeapi"
    if target.is_symlink():
        raise ValueError("Unexpected archive link")
    if target.exists():
        with target.open("rb") as source:
            verify(source, password)
    else:
        backup(target, password, prefix, database)
    count = 0
    for path in folder.glob("daily-????-??-??.lifeapi"):
        if path.is_symlink() or not path.is_file():
            continue
        try:
            stamp = date.fromisoformat(path.stem[6:])
        except ValueError:
            continue
        if path.name != f"daily-{stamp}.lifeapi" or stamp > today - timedelta(
            days=days
        ):
            continue
        if prune:
            with path.open("rb") as source:
                verify(source, password)
            path.unlink()
        count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--initialize", action="store_true")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--prune", action="store_true")
    args = parser.parse_args()
    root = Path(os.environ["LOCALAPPDATA"]) / "LifeAPI" / "backups"
    root.mkdir(parents=True, exist_ok=True)
    key = root / "daily.dpapi"
    if args.initialize:
        password = getpass("Backup passphrase (keep an offline copy): ")
        if password != getpass("Confirm passphrase: "):
            raise SystemExit("Passphrases differ")
        initialize(key, password)
        return
    count = snapshot(
        root,
        unlock(key),
        ["docker", "compose", "exec", "-T", "postgres"],
        Settings().lifeapi_database,
        datetime.now(UTC).date(),
        args.days,
        args.prune,
    )
    print("Daily archive verified.", "Removed" if args.prune else "Eligible", count)


if __name__ == "__main__":
    main()
