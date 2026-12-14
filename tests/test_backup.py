import sys
from io import BytesIO
from pathlib import Path
from secrets import token_urlsafe

import pytest
from cryptography.exceptions import InvalidTag

from scripts.maintenance.backup import SIZE, backup, decrypt, encrypt, restore, verify


def test_backup_authenticated_stream() -> None:
    original = b"private record" * (SIZE // 8)
    password = token_urlsafe()
    out = BytesIO()
    encrypt(BytesIO(original), out, password)
    archive = out.getvalue()
    assert b"private record" not in archive
    assert verify(BytesIO(archive), password) == len(original)
    assert b"".join(decrypt(BytesIO(archive), password)) == original
    for invalid in [archive[:-1], archive + b"x", archive[:44] + b"x" + archive[46:]]:
        with pytest.raises((ValueError, InvalidTag)):
            verify(BytesIO(invalid), password)
    with pytest.raises(InvalidTag):
        list(decrypt(BytesIO(archive), token_urlsafe()))


def test_inflated_final_length_rejected_before_createdb(tmp_path: Path) -> None:
    password = token_urlsafe()
    out = BytesIO()
    encrypt(BytesIO(b"snapshot"), out, password)
    archive = out.getvalue()
    # The final authenticated empty block has a 16-byte tag and no payload.
    path = tmp_path / "damaged.lifeapi"
    path.write_bytes(archive[:-20] + (17).to_bytes(4, "big") + archive[-16:])
    with pytest.raises(ValueError, match="Truncated"):
        restore(path, password, ["must-never-start"])


def test_backup_publication(tmp_path: Path) -> None:
    password = token_urlsafe()
    artifact = tmp_path / "archive.lifeapi"
    with pytest.raises(RuntimeError, match="Dump failed"):
        backup(artifact, password, [sys.executable, "-c", "print('partial');exit(2)"])
    assert not list(tmp_path.iterdir())
    database = "lifeapi_restore_0123456789abcdef"
    prefix = [sys.executable, "-c", "import sys;print('|'.join(sys.argv[1:]))"]
    backup(artifact, password, prefix, database)
    with artifact.open("rb") as archive:
        command = b"".join(decrypt(archive, password)).decode().strip().split("|")
    assert command[-1] == database
    assert "--exclude-table-data=public.auth_sessions" in command
    assert "--exclude-table-data=public.device_credentials" in command
    with pytest.raises(FileExistsError):
        backup(artifact, password, prefix)
    with pytest.raises(InvalidTag):
        restore(artifact, token_urlsafe(), ["must-never-start"])


def test_empty_successful_dump_is_not_published(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Empty"):
        backup(
            tmp_path / "empty.lifeapi", token_urlsafe(), [sys.executable, "-c", "pass"]
        )
    assert not list(tmp_path.iterdir())


def test_database_selection(monkeypatch: pytest.MonkeyPatch) -> None:
    from pydantic import ValidationError

    from backend.database.connect import connect

    monkeypatch.setenv("POSTGRES_PASSWORD", token_urlsafe())
    monkeypatch.setenv("LIFEAPI_DATABASE", "lifeapi_restore_0123456789abcdef")
    engine = connect()
    assert engine.url.database == "lifeapi_restore_0123456789abcdef"
    engine.dispose()
    monkeypatch.setenv("LIFEAPI_DATABASE", "--file=unexpected")
    with pytest.raises(ValidationError):
        connect()
