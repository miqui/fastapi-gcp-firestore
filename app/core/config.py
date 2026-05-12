from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="fastapi-gcp-firestore", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    google_cloud_project: str | None = Field(default=None, alias="GOOGLE_CLOUD_PROJECT")
    firestore_database: str = Field(default="fastapi-uuid-db", alias="FIRESTORE_DATABASE")
    firestore_collection: str = Field(default="records", alias="FIRESTORE_COLLECTION")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
