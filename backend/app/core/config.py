from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Production VCP SEPA Screener"
    environment: str = "local"
    database_url: str = "sqlite:///./vcp.db"
    redis_url: str = "redis://localhost:6379/0"
    api_cors_origins: str = "http://localhost:3000"
    scoring_rs_weight: float = Field(default=0.35, ge=0, le=1)
    scoring_trend_weight: float = Field(default=0.25, ge=0, le=1)
    scoring_vcp_weight: float = Field(default=0.25, ge=0, le=1)
    scoring_fundamental_weight: float = Field(default=0.15, ge=0, le=1)
    alert_email_from: str = "alerts@example.com"
    alert_telegram_bot_token: str = ""
    alert_webhook_secret: str = "change-me"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.api_cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
