from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Preferences(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    reduction: float = Field(default=0.25, ge=0, le=1)
    reminders: bool = False
    cooldown_minutes: int = Field(default=120, ge=15, le=1440)
    weights: tuple[int, int, int, int, int, int] = (25, 25, 15, 15, 10, 10)

    @model_validator(mode="after")
    def valid_weights(self) -> "Preferences":
        if min(self.weights) < 0 or sum(self.weights) != 100:
            raise ValueError("Nonnegative weights must sum to 100")
        return self


def evaluate(
    minutes: float,
    scrolls: int | None,
    reopens: int,
    rapid: int,
    feedback: Literal["intentional", "unplanned"] | None,
    prefs: Preferences,
    interrupted: bool | None = None,
    overrun: float | None = None,
) -> dict:
    features = {
        "duration": min(minutes / 45, 1),
        "scrolls": min(scrolls / 120, 1) if scrolls is not None else None,
        "reopens": min(reopens / 4, 1),
        "interrupted": float(interrupted) if interrupted is not None else None,
        "overrun": overrun,
        "rapid": min(rapid / 6, 1),
    }
    observed = {
        k: round(v * w, 2)
        for (k, v), w in zip(features.items(), prefs.weights, strict=True)
        if v is not None and w > 0
    }
    coverage = sum(
        w
        for v, w in zip(features.values(), prefs.weights, strict=True)
        if v is not None
    )
    supported = sum(v > 0 for v in observed.values()) >= 2
    score = round(sum(observed.values())) if supported else None
    label = "Unknown"
    if feedback == "intentional":
        label = "Intentional"
        score = None
    elif score is not None:
        label = (
            "High-risk pattern"
            if score >= 70
            else "Potential doomscrolling"
            if score >= 45
            else "Passive consumption"
            if score >= 25
            else "Low risk"
        )
    return {
        "score": score,
        "label": label,
        "coverage": coverage,
        "evidence": observed,
        "missing": [name for name, v in features.items() if v is None],
        "feedback": feedback,
        "reclaimable_ms": round(minutes * 60000 * prefs.reduction)
        if feedback == "unplanned"
        else 0,
        "suggest_break": bool(
            prefs.reminders and score is not None and score >= 45 and coverage >= 60
        ),
    }
