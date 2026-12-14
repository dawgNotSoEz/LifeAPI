from sqlalchemy import Column, ForeignKey, MetaData, String, Table, Text

from backend.database.schema_v1 import users

schema = MetaData()
goals = Table(
    "goals",
    schema,
    Column("id", String, primary_key=True),
    Column("owner", ForeignKey(users.c.id), nullable=False),
    Column("body", Text, nullable=False),
)
weights = Table(
    "productivity_weights",
    schema,
    Column("owner", ForeignKey(users.c.id), primary_key=True),
    Column("body", Text, nullable=False),
)
