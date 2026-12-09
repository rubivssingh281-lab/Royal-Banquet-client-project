from pydantic_settings import BaseSettings, SettingsConfigDict
import os


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    APP_NAME: str = "The Royal Banquet Palace"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DATABASE_URL: str = "sqlite:///./royal_banquet.db"
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    @property
    def is_production(self) -> bool:
        return not self.DEBUG and os.getenv("CI", "false") == "true"
    def get_settings(self) -> Settings:
        settings = Settings()
        # Override with environment variables if set
        if os.getenv("DATABASE_URL"):
            settings.DATABASE_URL = os.getenv("DATABASE_URL")
        if os.getenv("SECRET_KEY"):
            settings.SECRET_KEY = os.getenv("SECRET_KEY")
        return settings