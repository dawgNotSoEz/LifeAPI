from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import Connection, select

from backend.database.classification import categories, rules
from backend.database.schema_v1 import activity, devices, events
from intelligence.reconciliation.metrics import CATEGORIES, VERSION, Interval, summarize
from packages.events import Event


class Correction(BaseModel):
    category: str = Field(min_length=1, max_length=50, pattern=r"\S")
    app: str | None = Field(default=None, min_length=1, max_length=256, pattern=r"\S")


def classifications(db: Connection, uid: str) -> dict:
    custom = db.scalars(select(categories.c.name).where(categories.c.owner == uid))
    labels = list(CATEGORIES) + list(custom)
    applied = {
        row.app: {
            "category": row.category,
            "source": row.source,
            "version": row.version,
            "confidence": row.confidence,
        }
        for row in db.execute(select(rules).where(rules.c.owner == uid))
    }
    return {"categories": labels, "rules": applied}


def correct(db: Connection, uid: str, data: Correction) -> dict:
    category = data.category.strip()
    if category not in classifications(db, uid)["categories"]:
        db.execute(categories.insert().values(owner=uid, name=category))
    if data.app:
        app = data.app.strip().casefold()
        db.execute(rules.delete().where(rules.c.owner == uid, rules.c.app == app))
        db.execute(
            rules.insert().values(
                owner=uid,
                app=app,
                category=category,
                source="owner",
                confidence=1.0,
                version=VERSION,
            )
        )
    return classifications(db, uid)


def ms(value: datetime) -> int:
    return round(
        (value if value.tzinfo else value.replace(tzinfo=UTC)).timestamp() * 1000
    )


def intervals(
    db: Connection, uid: str, start: datetime, end: datetime, device: UUID | None = None
) -> list[Interval]:
    mapping = classifications(db, uid)["rules"]
    query = (
        select(activity, events.c.body, events.c.clock_uncertain)
        .select_from(activity)
        .join(devices, devices.c.id == activity.c.device)
        .join(events, events.c.id == activity.c.event)
        .where(
            devices.c.owner == uid, activity.c.started < end, activity.c.ended > start
        )
    )
    if device:
        query = query.where(activity.c.device == str(device))
    return [
        Interval(
            ms(r.started),
            ms(r.ended),
            r.device,
            r.app,
            mapping.get(r.app.casefold(), {}).get("category", "Unknown"),
            r.clock_uncertain
            or bool(r.body and Event.model_validate_json(r.body).quality_flags),
        )
        for r in db.execute(query)
    ]


def report(
    db: Connection, uid: str, start: datetime, end: datetime, device: UUID | None
) -> dict:
    start, end = start.astimezone(UTC), end.astimezone(UTC)
    if not 0 < (end - start).total_seconds() <= 366 * 86400:
        raise HTTPException(422, "Choose up to 366 days")
    previous = start - (end - start)
    rows = intervals(db, uid, previous, end, device)
    return {
        "current": summarize(rows, ms(start), ms(end)),
        "previous": summarize(rows, ms(previous), ms(start)),
        **classifications(db, uid),
    }
