from getpass import getpass
from uuid import uuid4

from argon2 import PasswordHasher
from sqlalchemy import Engine, select

from backend.database.connect import connect
from backend.database.schema_v1 import users


def bootstrap(engine: Engine, password: str) -> str:
    if len(password) < 14:
        raise ValueError("Use at least 14 characters")
    uid = str(uuid4())
    with engine.begin() as db:
        if db.scalar(select(users.c.id)):
            raise RuntimeError("Owner already initialized")
        db.execute(
            users.insert().values(
                id=uid, name="owner", password_hash=PasswordHasher().hash(password)
            )
        )
    return uid


if __name__ == "__main__":
    bootstrap(connect(), getpass("New owner password: "))
