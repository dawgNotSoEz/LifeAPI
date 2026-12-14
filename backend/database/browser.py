from sqlalchemy import Column, DateTime, ForeignKey, MetaData, String, Table

from backend.database.schema_v1 import devices, events

browser = Table(
    "browser_sessions",
    MetaData(),
    Column("event", ForeignKey(events.c.id), primary_key=True),
    Column("desktop", ForeignKey(devices.c.id), nullable=False, index=True),
    Column("domain", String(253), nullable=False),
    Column("started", DateTime(timezone=True), nullable=False),
    Column("ended", DateTime(timezone=True), nullable=False),
)
