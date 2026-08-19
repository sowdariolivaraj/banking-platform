"""
Application configuration.
Loads settings from environment variables (or a .env file) using pydantic-settings.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    APP_NAME: str = "Smart Banking & Financial Management System"
    ENV: str = "development"
    DEBUG: bool = True

    # --- Database ---
    # Example: postgresql+psycopg2://user:password@localhost:5432/banking_db
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/banking_db"

    # --- Security / JWT ---
    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION"  # override via env var in real deployments
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # --- Fraud detection thresholds (simple rule-based starting point) ---
    FRAUD_LARGE_TXN_AMOUNT: float = 200000.0       # flag single transactions above this
    FRAUD_VELOCITY_WINDOW_MINUTES: int = 10        # window to check rapid-fire transactions
    FRAUD_VELOCITY_MAX_COUNT: int = 5              # max transactions allowed in that window

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
