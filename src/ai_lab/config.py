from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI Lab"
    api_base_url: str = "https://example.com"
    api_timeout: float = Field(default=10.0, gt=0)
    max_retries: int = Field(default=3, ge=0, le=5)


settings = Settings()
