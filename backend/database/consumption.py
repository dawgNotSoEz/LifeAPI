from sqlalchemy import Column, ForeignKey, MetaData, String, Table, Text

from backend.database.schema_v1 import activity, users

schema = MetaData()
preferences = Table(
    "consumption_preferences",
    schema,
    Column("owner", ForeignKey(users.c.id), primary_key=True),
    Column("body", Text, nullable=False),
)
feedback = Table(
    "consumption_feedback",
    schema,
    Column("session", ForeignKey(activity.c.id), primary_key=True),
    Column("label", String, nullable=False),
)
