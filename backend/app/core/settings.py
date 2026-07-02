from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Business Email Assistant Backend"
    app_version: str = "0.1.0"
    debug: bool = True

    DATABASE_URL: str = "postgresql+psycopg://postgres:password@localhost:5432/ai_business_email"
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 30
    algorithm: str = "HS256"

    base_url: str = "https://your-domain.vercel.app"
    gmail_client_id: str = ""
    gmail_client_secret: str = ""
    gmail_redirect_uri: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def model_post_init(self, __context):
        if not self.gmail_redirect_uri:
            self.gmail_redirect_uri = f"{self.base_url.rstrip('/')}/gmail/callback"


settings = Settings()