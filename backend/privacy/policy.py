from datetime import UTC, datetime, timedelta
from uuid import uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field
from sqlalchemy import Connection, select

from backend.database.audit import audit
from backend.database.browser import browser
from backend.database.consumption import feedback
from backend.database.schema_v1 import activity, devices, events
from packages.events import Event


class Policy(BaseModel):
    model_config = ConfigDict(extra="forbid")
    raw_days: int = Field(default=90, ge=1, le=3650)
    session_days: int = Field(default=730, ge=1, le=3650)
    scroll_days: int = Field(default=90, ge=1, le=3650)


class Erase(BaseModel):
    model_config = ConfigDict(extra="forbid")
    before: AwareDatetime
    confirm: bool = False


def log(db: Connection, uid: str, action: str, count: int = 1) -> None:
    db.execute(
        audit.insert().values(
            id=str(uuid4()),
            owner=uid,
            operation=action,
            affected=count,
            at=datetime.now(UTC),
        )
    )


def expire(
    db: Connection, uid: str, policy: Policy | Erase, apply: bool = False
) -> dict:
    now = datetime.now(UTC)
    if isinstance(policy, Erase):
        raw = scroll = derived = policy.before.astimezone(UTC)
    else:
        raw, scroll, derived = (
            now - timedelta(days=days)
            for days in (policy.raw_days, policy.scroll_days, policy.session_days)
        )
    owned = select(devices.c.id).where(devices.c.owner == uid)
    sessions = select(activity.c.id).where(
        activity.c.device.in_(owned), activity.c.ended <= derived
    )
    websites = select(browser.c.event).where(
        browser.c.desktop.in_(owned), browser.c.ended <= derived
    )
    result = {
        "raw": 0,
        "sessions": len(db.scalars(sessions).all()),
        "websites": len(db.scalars(websites).all()),
        "applied": apply,
    }
    if apply:
        db.execute(feedback.delete().where(feedback.c.session.in_(sessions)))
        db.execute(activity.delete().where(activity.c.id.in_(sessions)))
        db.execute(browser.delete().where(browser.c.event.in_(websites)))
    records = (
        select(events)
        .where(events.c.device.in_(owned), events.c.body != "")
        .execution_options(yield_per=250)
    )
    for row in db.execute(records):
        event = Event.model_validate_json(row.body)
        cutoff = scroll if event.event_type == "scroll.batch" else raw
        if event.occurred_at <= cutoff:
            result["raw"] += 1
            if apply:
                db.execute(
                    events.update()
                    .where(events.c.id == row.id)
                    .values(
                        body="",
                        clock_uncertain=row.clock_uncertain
                        or bool(event.quality_flags),
                    )
                )
    if apply:
        log(
            db,
            uid,
            "erase" if isinstance(policy, Erase) else "retention",
            result["raw"] + result["sessions"] + result["websites"],
        )
    return result
