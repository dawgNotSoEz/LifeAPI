from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import URL, Engine, create_engine

from packages.configuration.setup import Settings


def connect() -> Engine:
    config = Settings()
    return create_engine(
        URL.create(
            "postgresql+psycopg",
            username="lifeapi",
            password=config.postgres_password.get_secret_value(),
            host="127.0.0.1",
            port=config.postgres_port,
            database=config.lifeapi_database,
        ),
        hide_parameters=True,
        pool_pre_ping=True,
        pool_size=2,
        max_overflow=2,
    )


def migrate(engine: Engine) -> None:
    config = Config()
    config.set_main_option("script_location", str(Path(__file__).parent / "migrations"))
    with engine.begin() as db:
        config.attributes["connection"] = db
        command.upgrade(config, "head")


if __name__ == "__main__":
    migrate(connect())
