from pathlib import Path
from secrets import token_urlsafe

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True
    )
    postgres_password: SecretStr = Field(min_length=24)
    postgres_port: int = Field(default=5432, ge=1, le=65535)
    lifeapi_database: str = Field(
        default="lifeapi", pattern=r"^lifeapi(_restore_[a-f0-9]{16})?$"
    )


def initialize() -> Settings:
    try:
        with Path(".env").open("x", encoding="utf-8") as file:
            file.write(f"POSTGRES_PASSWORD={token_urlsafe(32)}\nPOSTGRES_PORT=5432\n")
    except FileExistsError:
        pass
    return Settings()


if __name__ == "__main__":
    initialize()
