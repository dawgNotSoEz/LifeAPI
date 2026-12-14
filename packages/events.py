import json
from datetime import timedelta
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    StrictInt,
    field_validator,
)

EventType = Literal[
    "app.foreground.started",
    "app.foreground.ended",
    "app.session.checkpoint",
    "app.session.completed",
    "device.idle.started",
    "device.idle.ended",
    "device.locked",
    "device.unlocked",
    "device.sleep",
    "device.wake",
    "device.shutdown",
    "device.boot",
    "screen.on",
    "screen.off",
    "browser.tab.activated",
    "browser.navigation",
    "browser.session.completed",
    "scroll.batch",
    "notification.batch",
    "focus.started",
    "focus.ended",
    "intent.recorded",
    "collector.heartbeat",
    "collector.gap.detected",
]
Label = Annotated[str, Field(min_length=1, max_length=256, pattern=r"\S")]
Count = Annotated[StrictInt, Field(ge=0, le=9007199254740991)]


class Event(BaseModel):
    model_config = ConfigDict(
        extra="forbid", allow_inf_nan=False, hide_input_in_errors=True
    )
    event_id: UUID
    schema_version: Literal[1]
    user_id: UUID
    device_id: UUID
    collector_id: Label
    platform: Literal["windows", "android", "browser"]
    event_type: EventType
    occurred_at: AwareDatetime
    session_id: UUID | None = None
    sequence_number: Count
    application_id: Label | None = None
    duration_ms: Count | None = None
    timezone: Label
    metadata: dict[str, JsonValue] = Field(default_factory=dict)
    quality_flags: list[Label] = Field(default_factory=list)
    source_version: Label

    @field_validator("schema_version", mode="before")
    @classmethod
    def integer_version(cls, value: object) -> int:
        if type(value) is not int:
            raise ValueError("Expected integer version")
        return value

    @field_validator("occurred_at", "received_at", check_fields=False)
    @classmethod
    def utc(cls, value: AwareDatetime) -> AwareDatetime:
        if value.utcoffset() != timedelta(0):
            raise ValueError("Expected UTC")
        return value

    @field_validator("timezone")
    @classmethod
    def known_zone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError("Unknown IANA timezone") from exc
        return value


class ReceivedEvent(Event):
    received_at: AwareDatetime


def schemas() -> dict[Path, str]:
    folder = Path(__file__).parent / "event-schemas"
    return {
        folder / f"{model.__name__}.v1.json": json.dumps(
            model.model_json_schema(), indent=2
        )
        + "\n"
        for model in (Event, ReceivedEvent)
    }


if __name__ == "__main__":
    for path, content in schemas().items():
        path.write_text(content, encoding="utf-8", newline="\n")
