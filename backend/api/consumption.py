from collections import defaultdict, deque
from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy import Connection, select

from backend.api.analytics import classifications, ms
from backend.api.goals import plans
from backend.database.consumption import feedback, preferences
from backend.database.schema_v1 import activity, devices, events
from intelligence.doomscrolling.detector import Preferences, evaluate
from packages.events import Event


class ResponseLabel(BaseModel):
    session: UUID
    label: Literal["intentional", "unplanned", "clear"]


def record(db: Connection, uid: str, item: ResponseLabel) -> None:
    key = str(item.session)
    if not db.scalar(
        select(activity.c.id)
        .join(devices)
        .where(activity.c.id == key, devices.c.owner == uid)
    ):
        raise HTTPException(404)
    db.execute(feedback.delete().where(feedback.c.session == key))
    if item.label != "clear":
        db.execute(feedback.insert().values(session=key, label=item.label))


def configure(db: Connection, uid: str, settings: Preferences) -> None:
    db.execute(preferences.delete().where(preferences.c.owner == uid))
    db.execute(preferences.insert().values(owner=uid, body=settings.model_dump_json()))


def findings(
    db: Connection, uid: str, start: datetime, end: datetime, device: UUID | None
) -> dict:
    start, end = start.astimezone(UTC), end.astimezone(UTC)
    if not timedelta(0) < end - start <= timedelta(days=366):
        raise HTTPException(422)
    config = db.scalar(select(preferences.c.body).where(preferences.c.owner == uid))
    prefs = Preferences.model_validate_json(config) if config else Preferences()
    rules = classifications(db, uid)["rules"]
    query = (
        select(activity, feedback.c.label)
        .select_from(activity)
        .join(devices, devices.c.id == activity.c.device)
        .outerjoin(feedback, feedback.c.session == activity.c.id)
        .where(
            devices.c.owner == uid,
            activity.c.ended > start - timedelta(hours=1),
            activity.c.started < end,
        )
        .order_by(activity.c.started)
    )
    if device:
        query = query.where(activity.c.device == str(device))
    scrolls = defaultdict(list)
    for body in db.scalars(
        select(events.c.body)
        .join(devices)
        .where(
            devices.c.owner == uid,
            devices.c.platform == "android",
            events.c.body.contains('"event_type":"scroll.batch"'),
        )
    ):
        event = Event.model_validate_json(body)
        if start <= event.occurred_at < end:
            scrolls[str(event.device_id), event.application_id].append(
                (ms(event.occurred_at), event.metadata["count"])
            )
    schedules = [p for p in plans(db, uid) if p.status != "archived"]
    recent = defaultdict(deque)
    rapid = defaultdict(deque)
    items = []
    for row in db.execute(query):
        key = (row.device, row.app)
        left, right = ms(row.started), ms(row.ended)
        history = recent[key]
        transitions = rapid[row.device]
        while history and history[0] < left - 3600000:
            history.popleft()
        while transitions and transitions[0] < left - 600000:
            transitions.popleft()
        if rules.get(row.app.casefold(), {}).get("category") in (
            "Passive consumption",
            "Potential doomscrolling",
        ) and right > ms(start):
            a, b = max(ms(start), left), min(ms(end), right)
            counts = [n for t, n in scrolls[key] if a < t <= b]
            planned = [p for p in schedules if ms(p.start) < b and ms(p.deadline) > a]
            intended = [p for p in planned if row.app.casefold() in p.apps]
            interruption = (
                any(
                    p.kind == "focus" and row.app.casefold() not in p.apps
                    for p in planned
                )
                if planned
                else None
            )
            overrun = max(
                (
                    min(1, max(0, (b - ms(p.deadline)) / (p.target_minutes * 60000)))
                    for p in intended
                ),
                default=None,
            )
            label = row.label
            if label is None and any(
                p.kind == "rest" and ms(p.start) <= a and ms(p.deadline) >= b
                for p in planned
            ):
                label = "intentional"
            result = evaluate(
                (b - a) / 60000,
                sum(counts) if counts else None,
                len(history),
                len(transitions),
                label,
                prefs,
                interruption,
                overrun,
            )
            items.append(
                {
                    "id": row.id,
                    "app": row.app,
                    "started": a,
                    "duration_ms": b - a,
                    "reopens": len(history),
                    "scroll_count": sum(counts) if counts else None,
                    **result,
                }
            )
        if right - left < 30000:
            transitions.append(left)
        history.append(left)
    return {"settings": prefs.model_dump(), "items": list(reversed(items))}
