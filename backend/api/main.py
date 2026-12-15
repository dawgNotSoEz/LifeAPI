from collections import deque
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe
from threading import Lock
from time import monotonic
from typing import Annotated, Literal
from uuid import UUID

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import AwareDatetime, BaseModel, Field, SecretStr
from sqlalchemy import Connection, Engine, select
from sqlalchemy.exc import IntegrityError

from backend.api.analytics import Correction, classifications, correct, report
from backend.api.consumption import ResponseLabel, configure, findings, record
from backend.api.goals import configure_weights, progress, save
from backend.api.reports import evidence
from backend.database.connect import connect
from backend.database.schema_v1 import (
    activity,
    credentials,
    devices,
    events,
    sessions,
    users,
)
from backend.privacy.policy import Erase, Policy, expire, log
from backend.sessions.browser import children, save_browser
from intelligence.doomscrolling.detector import Preferences
from intelligence.goals.plans import Plan, Weights
from intelligence.ollama.reports import ModelSettings, Question, render
from packages.events import Event

Auth = Annotated[str, Header(alias="Authorization")]


class Login(BaseModel):
    password: SecretStr = Field(max_length=512)


class Pair(BaseModel):
    device_id: UUID
    name: str = Field(min_length=1, max_length=80)
    platform: Literal["windows", "android", "browser"]


class Batch(BaseModel):
    events: list[Event] = Field(min_length=1, max_length=500)


def now() -> datetime:
    return datetime.now(UTC)


def digest(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def bearer(value: str) -> str:
    if not value.startswith("Bearer "):
        raise HTTPException(401)
    return digest(value[7:])


def owner(db: Connection, auth: str) -> str:
    uid = db.scalar(
        select(sessions.c.owner).where(
            sessions.c.digest == bearer(auth), sessions.c.expires > now()
        )
    )
    if not uid:
        raise HTTPException(401)
    return uid


def issue(db: Connection, uid: str) -> dict[str, str]:
    token = token_urlsafe(32)
    db.execute(
        sessions.insert().values(
            owner=uid, digest=digest(token), expires=now() + timedelta(hours=8)
        )
    )
    return {"token": token, "user_id": uid}


def identify(db: Connection, auth: str) -> dict:
    device = (
        db.execute(
            select(devices)
            .join(credentials)
            .where(credentials.c.digest == bearer(auth), devices.c.revoked.is_(False))
            .with_for_update()
        )
        .mappings()
        .first()
    )
    if not device:
        raise HTTPException(401)
    db.execute(
        devices.update().where(devices.c.id == device["id"]).values(last_seen=now())
    )
    return dict(device)


def ingest(db: Connection, device: dict, event: Event) -> None:
    if (
        str(event.device_id) != device["id"]
        or str(event.user_id) != device["owner"]
        or event.platform != device["platform"]
    ):
        raise HTTPException(403)
    key = str(event.event_id)
    if event.event_type == "scroll.batch":
        count = event.metadata.get("count")
        if (
            event.platform != "android"
            or not event.application_id
            or set(event.metadata) != {"count"}
            or type(count) is not int
            or not 1 <= count <= 100000
        ):
            raise HTTPException(422, "Invalid aggregate count")
    if (event.platform == "browser") != (
        event.event_type == "browser.session.completed"
    ):
        raise HTTPException(422, "Expected a domain-only browser session")
    body = event.model_dump_json()
    existing = db.scalar(select(events.c.body).where(events.c.id == key))
    if existing == "":
        if db.scalar(select(events.c.device).where(events.c.id == key)) != device["id"]:
            raise HTTPException(409)
        return
    if existing:
        if Event.model_validate_json(existing) != event:
            raise HTTPException(409, "Event ID reused")
        return
    received = now()
    db.execute(
        events.insert().values(
            id=key,
            device=device["id"],
            received_at=received,
            body=body,
            clock_uncertain=event.occurred_at > received + timedelta(minutes=5),
        )
    )
    if event.platform == "browser":
        save_browser(db, event)
    if event.event_type == "app.session.completed":
        if (
            event.duration_ms is None
            or not event.application_id
            or not event.session_id
        ):
            raise HTTPException(422, "Incomplete session")
        try:
            start = event.occurred_at - timedelta(milliseconds=event.duration_ms)
        except OverflowError as exc:
            raise HTTPException(422, "Invalid duration") from exc
        db.execute(
            activity.insert().values(
                id=str(event.session_id),
                device=device["id"],
                event=key,
                app=event.application_id,
                started=start,
                ended=event.occurred_at,
            )
        )


def create_app(engine: Engine | None = None) -> FastAPI:
    app = FastAPI(title="LifeAPI")
    pool = engine if engine is not None else connect()
    api = APIRouter(prefix="/api/v1")
    attempts: deque[float] = deque()
    guard = Lock()

    @app.middleware("http")
    async def limit(request: Request, call_next):
        if request.method == "POST":
            length = request.headers.get("content-length", "")
            if (
                not length.isdecimal()
                or len(length) > 8
                or int(length) > 1048576
                or "transfer-encoding" in request.headers
            ):
                return JSONResponse(
                    {"detail": "Provide Content-Length up to 1 MiB"}, 413
                )
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse({"detail": "Invalid request"}, 422)

    @api.post("/auth/login")
    def login(data: Login) -> dict:
        with guard:
            at = monotonic()
            while attempts and attempts[0] < at - 60:
                attempts.popleft()
            if len(attempts) >= 8:
                raise HTTPException(429)
            attempts.append(at)
        with pool.begin() as db:
            user = db.execute(select(users)).mappings().first()
            if not user:
                raise HTTPException(401)
            try:
                PasswordHasher().verify(
                    user["password_hash"], data.password.get_secret_value()
                )
            except VerifyMismatchError as exc:
                raise HTTPException(401) from exc
            log(db, user["id"], "login")
            return issue(db, user["id"])

    @api.post("/auth/logout")
    @api.post("/auth/refresh")
    def close_session(request: Request, authorization: Auth) -> dict:
        with pool.begin() as db:
            uid = owner(db, authorization)
            deleted = db.execute(
                sessions.delete().where(sessions.c.digest == bearer(authorization))
            )
            if not deleted.rowcount:
                raise HTTPException(401)
            return (
                issue(db, uid) if request.url.path.endswith("refresh") else {"ok": True}
            )

    @api.post("/devices/pair")
    def pair(data: Pair, authorization: Auth) -> dict:
        key = str(data.device_id)
        token = token_urlsafe(32)
        with pool.begin() as db:
            uid = owner(db, authorization)
            if db.scalar(select(devices.c.id).where(devices.c.id == key)):
                raise HTTPException(409, "Already paired")
            db.execute(
                devices.insert().values(
                    id=key,
                    owner=uid,
                    name=data.name,
                    platform=data.platform,
                    revoked=False,
                )
            )
            db.execute(credentials.insert().values(device=key, digest=digest(token)))
            log(db, uid, "pair")
        return {"token": token, "user_id": uid, "device_id": key}

    @api.get("/devices")
    @api.get("/collectors/status")
    @api.get("/sync/status")
    def status(authorization: Auth) -> list[dict]:
        with pool.begin() as db:
            return [
                dict(row)
                for row in db.execute(
                    select(devices).where(devices.c.owner == owner(db, authorization))
                ).mappings()
            ]

    @api.get("/devices/{key}")
    @api.delete("/devices/{key}")
    @api.post("/devices/{key}/rotate-token")
    def manage(request: Request, key: UUID, authorization: Auth) -> dict:
        with pool.begin() as db:
            uid = owner(db, authorization)
            match = (devices.c.id == str(key)) & (devices.c.owner == uid)
            row = (
                db.execute(select(devices).where(match).with_for_update())
                .mappings()
                .first()
            )
            if not row:
                raise HTTPException(404)
            if request.method == "GET":
                return dict(row)
            db.execute(credentials.delete().where(credentials.c.device == str(key)))
            revoked = request.method == "DELETE"
            log(db, uid, "revoke" if revoked else "rotate")
            db.execute(devices.update().where(match).values(revoked=revoked))
            if revoked:
                return {"revoked": True}
            token = token_urlsafe(32)
            db.execute(
                credentials.insert().values(device=str(key), digest=digest(token))
            )
            return {"token": token, "user_id": uid, "device_id": str(key)}

    @api.post("/collectors/heartbeat")
    def heartbeat(authorization: Auth) -> dict:
        with pool.begin() as db:
            identify(db, authorization)
        return {"ok": True}

    @api.post("/events/batch")
    def batch(data: Batch, authorization: Auth) -> dict:
        try:
            with pool.begin() as db:
                device = identify(db, authorization)
                for event in data.events:
                    ingest(db, device, event)
        except IntegrityError as exc:
            raise HTTPException(409, "Conflicting session or event") from exc
        return {"acknowledged": [str(e.event_id) for e in data.events]}

    @api.get("/activity/websites")
    def websites(
        authorization: Auth,
        offset: int = 0,
        limit: int = 100,
        start: AwareDatetime | None = None,
        end: AwareDatetime | None = None,
        device: UUID | None = None,
    ) -> list[dict]:
        if offset < 0 or not 1 <= limit <= 500 or (start and end and end <= start):
            raise HTTPException(422)
        with pool.begin() as db:
            return children(
                db, owner(db, authorization), offset, limit, start, end, device
            )

    @api.get("/activity/sessions")
    @api.get("/events")
    def records(
        request: Request,
        authorization: Auth,
        offset: int = 0,
        limit: int = 100,
        start: AwareDatetime | None = None,
        end: AwareDatetime | None = None,
        device: UUID | None = None,
    ) -> list[dict]:
        if offset < 0 or not 1 <= limit <= 500:
            raise HTTPException(422)
        table = events if request.url.path.endswith("events") else activity
        order = events.c.received_at if table is events else activity.c.ended
        with pool.begin() as db:
            query = (
                select(table)
                .select_from(table)
                .join(devices, table.c.device == devices.c.id)
                .where(devices.c.owner == owner(db, authorization))
                .order_by(order.desc(), table.c.id)
                .limit(limit)
                .offset(offset)
            )
            if start and end and end <= start:
                raise HTTPException(422)
            if start:
                query = query.where(order > start)
            if end:
                query = query.where(
                    (events.c.received_at if table is events else activity.c.started)
                    < end
                )
            if device:
                query = query.where(table.c.device == str(device))
            if table is activity:
                query = query.join(events, activity.c.event == events.c.id).add_columns(
                    events.c.body, events.c.clock_uncertain
                )
                results = []
                for row in db.execute(query).mappings():
                    item = dict(row)
                    raw = item.pop("body")
                    item["estimated"] = item.pop("clock_uncertain") or bool(
                        raw and Event.model_validate_json(raw).quality_flags
                    )
                    for field in ("started", "ended"):
                        if item[field].tzinfo is None:
                            item[field] = item[field].replace(tzinfo=UTC)
                    results.append(item)
                return results
            return [
                dict(row)
                for row in db.execute(query.where(events.c.body != "")).mappings()
            ]

    @api.get("/analytics/attention")
    def attention(
        authorization: Auth,
        start: AwareDatetime,
        end: AwareDatetime,
        device: UUID | None = None,
    ) -> dict:
        with pool.begin() as db:
            return report(db, owner(db, authorization), start, end, device)

    @api.get("/analytics/classification")
    def mapping(authorization: Auth) -> dict:
        with pool.begin() as db:
            return classifications(db, owner(db, authorization))

    @api.post("/analytics/classification")
    def classify(authorization: Auth, data: Correction) -> dict:
        with pool.begin() as db:
            return correct(db, owner(db, authorization), data)

    @api.get("/analytics/consumption")
    def consumption(
        authorization: Auth,
        start: AwareDatetime,
        end: AwareDatetime,
        device: UUID | None = None,
    ) -> dict:
        with pool.begin() as db:
            return findings(db, owner(db, authorization), start, end, device)

    @api.post("/analytics/preferences")
    def settings(authorization: Auth, data: Preferences) -> dict:
        with pool.begin() as db:
            configure(db, owner(db, authorization), data)
        return {"ok": True}

    @api.post("/analytics/feedback")
    def respond(authorization: Auth, data: ResponseLabel) -> dict:
        with pool.begin() as db:
            record(db, owner(db, authorization), data)
        return {"ok": True}

    @api.get("/goals")
    def goal_progress(authorization: Auth) -> dict:
        with pool.begin() as db:
            return progress(db, owner(db, authorization))

    @api.post("/goals")
    def set_goal(authorization: Auth, data: Plan) -> dict:
        with pool.begin() as db:
            return save(db, owner(db, authorization), data)

    @api.post("/goals/weights")
    def goal_weights(authorization: Auth, data: Weights) -> dict:
        with pool.begin() as db:
            configure_weights(db, owner(db, authorization), data)
        return {"ok": True}

    @api.post("/intelligence/report")
    def intelligence(authorization: Auth, data: Question) -> dict:
        with pool.begin() as db:
            context = evidence(db, owner(db, authorization), data)
        return render(data, **context, config=ModelSettings())

    @api.post("/privacy/delete")
    def erase(authorization: Auth, data: Erase) -> dict:
        with pool.begin() as db:
            return expire(db, owner(db, authorization), data, data.confirm)

    @api.post("/privacy/retention")
    def retain(authorization: Auth, data: Policy, apply: bool = False) -> dict:
        with pool.begin() as db:
            return expire(db, owner(db, authorization), data, apply)

    app.include_router(api)
    return app
