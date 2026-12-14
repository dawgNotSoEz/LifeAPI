from sqlalchemy import Column, DateTime, ForeignKey, Integer, MetaData, String, Table

from backend.database.schema_v1 import users

audit = Table(
    "privacy_audit",
    MetaData(),
    Column("id", String, primary_key=True),
    Column("owner", ForeignKey(users.c.id), nullable=False),
    Column("operation", String, nullable=False),
    Column("affected", Integer, nullable=False),
    Column("at", DateTime(timezone=True), nullable=False),
)
