from collections.abc import Callable
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

Seconds = Annotated[int, Field(strict=True, ge=1, le=86400)]


class Policy(BaseModel):
    model_config = ConfigDict(extra="forbid")
    idle_seconds: Seconds = 120
    idle_overrides: dict[str, Seconds] = Field(default_factory=dict)
    alongside_include: list[str] = Field(
        default_factory=lambda: [
            "valorant-win64-shipping.exe",
            "chatgpt.exe",
            "discord.exe",
        ]
    )
    excluded: list[str] = Field(
        default_factory=lambda: [
            "keepass.exe",
            "keepassxc.exe",
            "1password.exe",
            "bitwarden.exe",
            "lockapp.exe",
            "logonui.exe",
        ]
    )

    @classmethod
    def load(cls, path: Path) -> "Policy":
        if not path.exists():
            with path.open("x", encoding="utf-8") as out:
                out.write(cls().model_dump_json(indent=2))
        return cls.model_validate_json(path.read_bytes())


class Collector:
    def __init__(
        self, policy: Policy, record: Callable[[int, str | None, str], None]
    ) -> None:
        self.policy = policy
        self.record = record
        self.blocks: set[str] = set()
        self.resume_at: float | None = None
        self.last: int | None = None

    def block(self, reason: str, enabled: bool, now: int) -> None:
        if enabled:
            self.blocks.add(reason)
            self.record(now, None, reason)
        else:
            self.blocks.discard(reason)

    def pause(self, now: int, until: float | None = None) -> None:
        self.resume_at = until
        self.block("paused", True, now)

    def tick(
        self, now: int, clock: float, observe: Callable[[], tuple[str | None, int]]
    ) -> None:
        if self.resume_at is not None and clock >= self.resume_at:
            self.resume_at = None
            self.blocks.discard("paused")
        if self.blocks:
            return
        if self.last is not None and not 0 <= now - self.last <= 5000:
            self.record(self.last, None, "gap")
        self.last = now
        app, idle = observe()
        if not app or app.casefold() in {x.casefold() for x in self.policy.excluded}:
            self.record(now, None, "unavailable")
            return
        threshold = next(
            (
                v
                for k, v in self.policy.idle_overrides.items()
                if k.casefold() == app.casefold()
            ),
            self.policy.idle_seconds,
        )
        if idle >= threshold * 1000:
            self.record(now, None, "idle")
        else:
            self.record(now, app.casefold(), "switch")
