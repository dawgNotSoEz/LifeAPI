from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from intelligence.reconciliation.metrics import Interval


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    id: UUID | None = None
    title: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    priority: int = Field(default=3, ge=1, le=5)
    apps: list[str] = Field(max_length=50)
    start: AwareDatetime
    deadline: AwareDatetime
    target_minutes: int = Field(ge=1, le=525600)
    kind: Literal["goal", "focus", "rest"] = "goal"
    status: Literal["active", "archived", "completed"] = "active"

    @model_validator(mode="after")
    def validate_plan(self) -> "Plan":
        self.start = self.start.astimezone(UTC)
        self.deadline = self.deadline.astimezone(UTC)
        if (
            not timedelta(minutes=self.target_minutes)
            <= self.deadline - self.start
            <= timedelta(days=366)
        ):
            raise ValueError("Target must fit inside schedule")
        self.apps = list(dict.fromkeys(x.casefold() for x in self.apps if x))
        if self.kind != "rest" and not self.apps:
            raise ValueError("Explicit app selection required")
        return self


class Weights(BaseModel):
    values: tuple[int, int, int, int] = (40, 25, 20, 15)

    @model_validator(mode="after")
    def valid(self) -> "Weights":
        if min(self.values) < 0 or sum(self.values) != 100:
            raise ValueError("Weights must total 100")
        return self


def assess(plan: Plan, rows: list[Interval], now: datetime, weights: Weights) -> dict:
    start = int(plan.start.timestamp() * 1000)
    end = int(min(now, plan.deadline).timestamp() * 1000)
    changes = {}
    for r in rows:
        left, right = max(start, r.start), min(end, r.end)
        if left >= right or r.estimated:
            continue
        index = int(r.app.casefold() not in plan.apps)
        changes.setdefault(left, [0, 0])[index] += 1
        changes.setdefault(right, [0, 0])[index] -= 1
    matched = other = unclear = longest = streak = 0
    previous = start
    counts = [0, 0]
    recoveries = []
    break_at = None
    for t, update in sorted(changes.items()):
        delta = t - previous
        if all(counts):
            unclear += delta
            streak = 0
            break_at = None
        elif counts[0]:
            if break_at is not None:
                recoveries.append(previous - break_at)
                break_at = None
            matched += delta
            streak += delta
            longest = max(longest, streak)
        elif counts[1]:
            if streak:
                break_at = previous
            other += delta
            streak = 0
        else:
            streak = 0
            break_at = None
        counts = [x + y for x, y in zip(counts, update, strict=True)]
        previous = t
    target = plan.target_minutes * 60000
    observed = matched + other
    components = {
        "completion": min(1, matched / target) if observed else None,
        "focus": min(1, longest / min(target, 1500000)) if observed else None,
        "intent": matched / observed if observed else None,
        "recovery": max(0, 1 - sum(recoveries) / len(recoveries) / 900000)
        if recoveries
        else None,
    }
    if plan.kind == "rest":
        components = dict.fromkeys(components)
    available = [
        (v, w)
        for v, w in zip(components.values(), weights.values, strict=True)
        if v is not None and w
    ]
    score = (
        round(100 * sum(v * w for v, w in available) / sum(w for _, w in available))
        if available
        else None
    )
    return {
        "matched_ms": matched,
        "other_ms": other,
        "ambiguous_ms": unclear,
        "unobserved_ms": max(0, end - start - observed - unclear),
        "remaining_ms": max(0, target - matched),
        "score": score,
        "components": {
            k: round(v * 100) if v is not None else None for k, v in components.items()
        },
    }
