from sqlalchemy import (
    Column,
    Float,
    ForeignKey,
    MetaData,
    String,
    Table,
    UniqueConstraint,
)

from backend.database.schema_v1 import users

schema = MetaData()
categories = Table(
    "categories",
    schema,
    Column("owner", ForeignKey(users.c.id), primary_key=True),
    Column("name", String, primary_key=True),
)
rules = Table(
    "classification_rules",
    schema,
    Column("owner", ForeignKey(users.c.id), primary_key=True),
    Column("app", String, primary_key=True),
    Column("category", String, nullable=False),
    Column("source", String, nullable=False),
    Column("confidence", Float, nullable=False),
    Column("version", String, nullable=False),
    UniqueConstraint("owner", "app"),
)
