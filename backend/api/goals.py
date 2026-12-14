from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import Connection, select

from backend.api.analytics import intervals
from backend.database.goals import goals, weights
from intelligence.goals.plans import Plan, Weights, assess


def plans(db: Connection, uid: str) -> list[Plan]:
    return [
        Plan.model_validate_json(body)
        for body in db.scalars(select(goals.c.body).where(goals.c.owner == uid))
    ]


def save(db: Connection, uid: str, plan: Plan) -> dict:
    if plan.id:
        result = db.execute(
            goals.update()
            .where(goals.c.owner == uid, goals.c.id == str(plan.id))
            .values(body=plan.model_dump_json())
        )
        if not result.rowcount:
            raise HTTPException(404)
    else:
        plan.id = uuid4()
        db.execute(
            goals.insert().values(
                id=str(plan.id), owner=uid, body=plan.model_dump_json()
            )
        )
    return plan.model_dump()


def configure_weights(db: Connection, uid: str, options: Weights) -> None:
    db.execute(weights.delete().where(weights.c.owner == uid))
    db.execute(weights.insert().values(owner=uid, body=options.model_dump_json()))


def progress(db: Connection, uid: str, now: datetime | None = None) -> dict:
    from backend.api.consumption import findings

    now = now or datetime.now(UTC)
    raw = db.scalar(select(weights.c.body).where(weights.c.owner == uid))
    options = Weights.model_validate_json(raw) if raw else Weights()
    selected = sorted(
        (p for p in plans(db, uid) if p.status != "archived"),
        key=lambda p: (-p.priority, p.deadline),
    )
    available = 0
    if selected:
        review = findings(db, uid, now - timedelta(days=7), now, None)
        spans = sorted(
            (i["started"], i["started"] + i["duration_ms"])
            for i in review["items"]
            if i["feedback"] == "unplanned"
        )
        last = 0
        for a, b in spans:
            available += max(0, b - max(a, last))
            last = max(last, b)
        available = round(available * review["settings"]["reduction"])
    results = []
    for plan in selected:
        rows = (
            intervals(db, uid, plan.start, min(plan.deadline, now))
            if plan.start < now
            else []
        )
        data = assess(plan, rows, now, options)
        suggestion = 0
        if plan.kind != "rest" and plan.status == "active" and plan.deadline > now:
            suggestion = min(
                data["remaining_ms"],
                available,
                int((plan.deadline - max(plan.start, now)).total_seconds() * 1000),
            )
            available -= suggestion
        results.append(
            {"plan": plan.model_dump(), "progress": data, "suggestion_ms": suggestion}
        )
    return {"items": results, "weights": options.values}
