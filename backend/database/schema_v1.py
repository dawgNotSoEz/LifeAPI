"""Frozen initial schema. Subsequent changes belong in new migrations."""

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    MetaData,
    String,
    Table,
    Text,
    UniqueConstraint,
)

schema = MetaData()
timestamp = DateTime(timezone=True)

users = Table(
    "users",
    schema,
    Column("id", String, primary_key=True),
    Column("name", String, nullable=False, unique=True),
    Column("password_hash", String, nullable=False),
)
sessions = Table(
    "auth_sessions",
    schema,
    Column("digest", String, primary_key=True),
    Column("owner", ForeignKey("users.id"), nullable=False),
    Column("expires", timestamp, nullable=False),
)
devices = Table(
    "devices",
    schema,
    Column("id", String, primary_key=True),
    Column("owner", ForeignKey("users.id"), nullable=False),
    Column("name", String, nullable=False),
    Column("platform", String, nullable=False),
    Column("last_seen", timestamp),
    Column("revoked", Boolean, nullable=False),
)
credentials = Table(
    "device_credentials",
    schema,
    Column("device", ForeignKey("devices.id"), primary_key=True),
    Column("digest", String, unique=True, nullable=False),
)
events = Table(
    "raw_events",
    schema,
    Column("id", String, primary_key=True),
    Column("device", ForeignKey("devices.id"), nullable=False),
    Column("received_at", timestamp, nullable=False),
    Column("body", Text, nullable=False),
    Column("clock_uncertain", Boolean, nullable=False),
)
activity = Table(
    "activity_sessions",
    schema,
    Column("id", String, primary_key=True),
    Column("device", ForeignKey("devices.id"), nullable=False),
    Column("event", ForeignKey("raw_events.id"), nullable=False, unique=True),
    Column("app", String, nullable=False),
    Column("started", timestamp, nullable=False),
    Column("ended", timestamp, nullable=False),
    UniqueConstraint("device", "id"),
)
Index("activity_device_ended", activity.c.device, activity.c.ended)
