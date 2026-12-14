"""Authenticated streaming archives. Always restore to a new database."""

import argparse
import os
import secrets
import subprocess
from collections.abc import Iterator
from getpass import getpass
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import BinaryIO

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

from packages.configuration.setup import Settings

MAGIC = b"LifeAPI-B1"
SIZE = 1024 * 1024


def cipher(password: str, salt: bytes) -> AESGCM:
    if len(password) < 16:
        raise ValueError("Use a separate passphrase with at least 16 characters")
    return AESGCM(
        Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(password.encode())
    )


def encrypt(source: BinaryIO, out: BinaryIO, password: str) -> None:
    salt = secrets.token_bytes(16)
    key = cipher(password, salt)
    out.write(MAGIC + salt)
    index = 0
    while True:
        block = source.read(SIZE)
        data = key.encrypt(index.to_bytes(12, "big"), block, MAGIC)
        out.write(len(data).to_bytes(4, "big") + data)
        if not block:
            return
        index += 1


def decrypt(source: BinaryIO, password: str) -> Iterator[bytes]:
    if source.read(len(MAGIC)) != MAGIC:
        raise ValueError("Invalid archive")
    salt = source.read(16)
    if len(salt) != 16:
        raise ValueError("Truncated archive salt")
    key = cipher(password, salt)
    index = 0
    while True:
        header = source.read(4)
        if len(header) != 4:
            raise ValueError("Truncated archive length")
        count = int.from_bytes(header, "big")
        if not 16 <= count <= SIZE + 16:
            raise ValueError("Truncated or invalid archive")
        ciphertext = source.read(count)
        if len(ciphertext) != count:
            raise ValueError("Truncated archive block")
        block = key.decrypt(index.to_bytes(12, "big"), ciphertext, MAGIC)
        if not block:
            if source.read(1):
                raise ValueError("Unexpected trailing data")
            return
        yield block
        index += 1


def verify(archive: BinaryIO, password: str) -> int:
    """Authenticate the complete stream without writing plaintext or starting SQL."""
    size = sum(len(chunk) for chunk in decrypt(archive, password))
    if size == 0:
        raise ValueError("Empty database dump")
    return size


def backup(
    path: Path, password: str, prefix: list[str], database: str = "lifeapi"
) -> None:
    if path.exists():
        raise FileExistsError(path)
    with NamedTemporaryFile(dir=path.parent, delete_on_close=False) as out:
        dump(out, password, prefix, database)
        out.flush()
        os.fsync(out.fileno())
        out.close()
        with open(out.name, "rb") as archive:
            verify(archive, password)
        os.link(out.name, path)


def dump(out: BinaryIO, password: str, prefix: list[str], database: str) -> None:
    with (
        subprocess.Popen(
            [
                *prefix,
                "pg_dump",
                "-U",
                "lifeapi",
                "-Fc",
                "--no-owner",
                "--no-acl",
                "--exclude-table-data=public.auth_sessions",
                "--exclude-table-data=public.device_credentials",
                database,
            ],
            stdout=subprocess.PIPE,
        ) as proc,
    ):
        if proc.stdout is None:
            raise RuntimeError("Missing pg_dump output")
        encrypt(proc.stdout, out, password)
        if proc.wait():
            raise RuntimeError("Dump failed. Discard incomplete archive.")


def restore(path: Path, password: str, prefix: list[str]) -> str:
    target = "lifeapi_restore_" + secrets.token_hex(8)
    with path.open("rb") as archive:
        verify(archive, password)
        archive.seek(0)
        subprocess.run([*prefix, "createdb", "-U", "lifeapi", target], check=True)
        with subprocess.Popen(
            [
                *prefix,
                "pg_restore",
                "-U",
                "lifeapi",
                "--no-owner",
                "--no-acl",
                "--single-transaction",
                "-d",
                target,
            ],
            stdin=subprocess.PIPE,
        ) as proc:
            if proc.stdin is None:
                raise RuntimeError("Missing restore input")
            for chunk in decrypt(archive, password):
                proc.stdin.write(chunk)
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(
                    f"Restore failed in {target}. Original database unchanged."
                )
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("backup", "verify", "restore"))
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    secret = getpass("Backup passphrase: ")
    command = ["docker", "compose", "exec", "-T", "postgres"]
    if args.operation == "verify":
        try:
            with args.file.open("rb") as source:
                size = verify(source, secret)
        except (InvalidTag, ValueError, OSError) as exc:
            raise SystemExit(
                "Verification failed. Check the file, passphrase and archive integrity."
            ) from exc
        print(f"Archive authenticated ({size} dump bytes). Restore not attempted.")
    elif args.operation == "backup":
        if secret != getpass("Confirm passphrase: "):
            raise SystemExit("Passphrases differ")
        backup(args.file, secret, command, Settings().lifeapi_database)
    else:
        print("Restored separately to", restore(args.file, secret, command))
