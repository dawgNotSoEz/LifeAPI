from pathlib import Path
from typing import get_args
from uuid import UUID

import pytest
from pydantic import ValidationError

from packages.configuration.setup import Settings, initialize
from packages.events import Event, EventType, ReceivedEvent, schemas


@pytest.fixture
def payload() -> dict[str, object]:
    return {
        "event_id": UUID(int=1),
        "user_id": UUID(int=2),
        "device_id": UUID(int=3),
        "schema_version": 1,
        "collector_id": "test",
        "platform": "windows",
        "event_type": "device.boot",
        "occurred_at": "2026-01-01T00:00:00Z",
        "sequence_number": 0,
        "timezone": "Asia/Kolkata",
        "source_version": "1.0",
    }


def test_contract(payload: dict[str, object]) -> None:
    assert len(get_args(EventType)) == 24
    for kind in get_args(EventType):
        event = Event.model_validate(payload | {"event_type": kind})
        assert Event.model_validate_json(event.model_dump_json()) == event
    for path, content in schemas().items():
        assert path.read_text(encoding="utf-8") == content


@pytest.mark.parametrize(
    "key,value",
    [
        ("schema_version", 2),
        ("schema_version", True),
        ("platform", "unknown"),
        ("event_type", "unknown"),
        ("occurred_at", "2026-01-01T00:00:00"),
        ("occurred_at", "2026-01-01T00:00:00+05:30"),
        ("timezone", "Unknown/Place"),
        ("duration_ms", -1),
        ("sequence_number", True),
        ("collector_id", " "),
        ("event_id", "invalid"),
        ("metadata", []),
        ("received_at", "2026-01-01T00:00:00Z"),
    ],
)
def test_invalid(payload: dict[str, object], key: str, value: object) -> None:
    with pytest.raises(ValidationError):
        Event.model_validate(payload | {key: value})


def test_server_timestamp(payload: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        ReceivedEvent.model_validate(payload)
    ReceivedEvent.model_validate(payload | {"received_at": "2026-01-01T00:00:01Z"})


def test_configuration(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    monkeypatch.delenv("POSTGRES_PORT", raising=False)
    settings = initialize()
    assert settings == initialize()
    assert settings.postgres_password.get_secret_value() not in repr(settings)
    monkeypatch.setenv("POSTGRES_PORT", "65536")
    with pytest.raises(ValidationError):
        Settings()
    monkeypatch.delenv("POSTGRES_PORT")
    monkeypatch.setenv("POSTGRES_PASSWORD", "short")
    with pytest.raises(ValidationError):
        Settings()
