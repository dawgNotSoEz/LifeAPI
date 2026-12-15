import re
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import Connection, and_, select

from backend.database.browser import browser
from backend.database.schema_v1 import activity, devices
from packages.events import Event


def save_browser(db: Connection, event: Event) -> None:
    domain = event.metadata.get("domain")
    try:
        desktop = str(UUID(str(event.metadata.get("desktop"))))
    except ValueError as exc:
        raise HTTPException(422, "Missing desktop") from exc
    if (
        not isinstance(domain, str)
        or len(domain) > 253
        or not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)*", domain)
        or set(event.metadata) != {"domain", "desktop"}
        or event.duration_ms is None
        or not 0 < event.duration_ms <= 86400000
    ):
        raise HTTPException(422, "Invalid browser interval")
    if not db.scalar(
        select(devices.c.id).where(
            devices.c.owner == str(event.user_id),
            devices.c.platform == "windows",
            devices.c.id == desktop,
        )
    ):
        raise HTTPException(403)
    db.execute(
        browser.insert().values(
            event=str(event.event_id),
            domain=domain,
            desktop=desktop,
            started=event.occurred_at - timedelta(milliseconds=event.duration_ms),
            ended=event.occurred_at,
        )
    )


def children(
    db: Connection,
    uid: str,
    offset: int,
    limit: int,
    start: datetime | None = None,
    end: datetime | None = None,
    device: UUID | None = None,
) -> list[dict]:
    query = (
        select(
            activity.c.id,
            activity.c.device,
            activity.c.started,
            activity.c.ended,
            browser.c.domain,
            browser.c.started.label("start"),
            browser.c.ended.label("end"),
        )
        .select_from(activity)
        .join(devices, devices.c.id == activity.c.device)
        .join(
            browser,
            and_(
                browser.c.desktop == activity.c.device,
                browser.c.started < activity.c.ended,
                browser.c.ended > activity.c.started,
            ),
        )
        .where(devices.c.owner == uid, activity.c.app == "firefox.exe")
        .order_by(
            activity.c.ended.desc(),
            browser.c.ended.desc(),
            activity.c.id,
            browser.c.event,
        )
        .offset(offset)
        .limit(limit)
    )
    if start:
        boundary = start.astimezone(UTC)
        query = query.where(browser.c.ended > boundary, activity.c.ended > boundary)
    if end:
        boundary = end.astimezone(UTC)
        query = query.where(browser.c.started < boundary, activity.c.started < boundary)
    if device:
        query = query.where(activity.c.device == str(device))
    return [
        {
            "parent": r.id,
            "device": r.device,
            "domain": r.domain,
            "started": max(r.start, r.started).astimezone(UTC)
            if r.start.tzinfo
            else max(r.start, r.started).replace(tzinfo=UTC),
            "ended": min(r.end, r.ended).astimezone(UTC)
            if r.end.tzinfo
            else min(r.end, r.ended).replace(tzinfo=UTC),
        }
        for r in db.execute(query)
    ]
