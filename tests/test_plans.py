from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe

import pytest
from pydantic import ValidationError
from sqlalchemy import create_engine

from backend.api.goals import configure_weights, progress, save
from backend.authentication.owner import bootstrap
from backend.database.connect import migrate
from intelligence.goals.plans import Plan, Weights, assess
from intelligence.reconciliation.metrics import Interval

START = datetime(1970, 1, 1, tzinfo=UTC)


def plan(kind: str = "goal") -> Plan:
    return Plan(
        title="Read",
        category="Learning",
        kind=kind,
        start=START,
        deadline=START + timedelta(hours=1),
        apps=["Reader"],
        target_minutes=30,
    )


def test_goal_time_union() -> None:
    rows = [
        Interval(0, 900000, "pc", "reader"),
        Interval(600000, 1800000, "phone", "reader"),
        Interval(1500000, 2000000, "pc", "mail"),
    ]
    data = assess(plan(), rows, START + timedelta(hours=1), Weights())
    assert data["matched_ms"] == 1500000
    assert data["ambiguous_ms"] == 300000
    assert data["other_ms"] == 200000
    assert data["unobserved_ms"] == 1600000
    assert data["components"]["recovery"] is None
    assert data["components"]["focus"] == 100


def test_rest_and_missing() -> None:
    for kind, rows in [("rest", [Interval(0, 3600000, "pc", "game")]), ("focus", [])]:
        assert (
            assess(plan(kind), rows, START + timedelta(hours=1), Weights())["score"]
            is None
        )
    with pytest.raises(ValidationError):
        Weights(values=(100, 100, 0, 0))
    with pytest.raises(ValidationError):
        Plan.model_validate(plan().model_dump() | {"target_minutes": 61})


def test_save_reopen_and_archive() -> None:
    engine = create_engine("sqlite://")
    migrate(engine)
    uid = bootstrap(engine, token_urlsafe())
    with engine.begin() as db:
        p = plan("focus")
        save(db, uid, p)
        configure_weights(db, uid, Weights(values=(100, 0, 0, 0)))
        now = START + timedelta(minutes=20)
        result = progress(db, uid, now)
        assert result["weights"][0] == 100
        assert result["items"][0]["progress"]["unobserved_ms"] == 1200000
        p.status = "completed"
        save(db, uid, p)
        assert progress(db, uid, now)["items"][0]["plan"]["status"] == "completed"
        p.status = "archived"
        save(db, uid, p)
        assert progress(db, uid, now)["items"] == []
    engine.dispose()
