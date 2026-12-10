from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings."""

    app_name: str = "Cycle Timer App"
    database_url: str = "sqlite:///cycle_timer.db"
    secret_key: str
    registration_code: str

    class Config:
        env_file = ".env"

settings = Settings()