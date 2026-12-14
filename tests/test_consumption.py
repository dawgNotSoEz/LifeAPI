import pytest
from pydantic import ValidationError

from intelligence.doomscrolling.detector import Preferences, evaluate


def test_no_inference_from_duration_alone() -> None:
    result = evaluate(90, None, 0, 0, None, Preferences())
    assert result["coverage"] == 50
    assert result["score"] is None
    assert "scrolls" in result["missing"]
    assert result["reclaimable_ms"] == 0


def test_feedback_and_intervention() -> None:
    prefs = Preferences(reduction=0.2, reminders=True)
    report = evaluate(45, 120, 4, 6, "unplanned", prefs)
    assert report["score"] == 75 and report["coverage"] == 75
    assert report["suggest_break"]
    assert report["reclaimable_ms"] == 540000
    leisure = evaluate(45, 120, 4, 6, "intentional", prefs)
    assert leisure["score"] is None and not leisure["suggest_break"]
    assert leisure["reclaimable_ms"] == 0
    assert not evaluate(45, 120, 4, 6, None, Preferences())["suggest_break"]


def test_bounds_and_weights() -> None:
    with pytest.raises(ValidationError):
        Preferences(weights=(100, 0, 0, 0, -1, 1))
    with pytest.raises(ValidationError):
        Preferences(reduction=1.1)
    report = evaluate(90, 180, 12, 8, None, Preferences(), True, 1.0)
    assert report["coverage"] == report["score"] == 100
