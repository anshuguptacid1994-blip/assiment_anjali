import os
from functools import lru_cache
from pydantic import BaseModel


class Settings(BaseModel):
    database_url: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://grants_user:grants_pass@localhost:5432/grants_db")
    db_schema: str = os.getenv("DB_SCHEMA", "grants_svc")


@lru_cache
def get_settings() -> Settings:
    return Settings()
