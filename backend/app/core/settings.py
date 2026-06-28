from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Business Email Assistant Backend"
    app_version: str = "0.1.0"
    debug: bool = True

    DATABASE_URL: str = "postgresql+psycopg://postgres:password@localhost:5432/ai_business_email"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()