from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "TaskFlow API"
    secret_key: str = "local-only-change-me"
    environment: str = "development"
    access_token_expire_minutes: int = 60
    database_url: str = "postgresql+psycopg://taskflow:taskflow@db:5432/taskflow"
    redis_url: str = "redis://redis:6379/0"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def validate_secret(self):
        if self.environment.lower() in {"production", "prod"} and (
            len(self.secret_key) < 32 or self.secret_key == "local-only-change-me"
        ):
            raise ValueError("SECRET_KEY must be at least 32 characters in production")
        return self

settings = Settings()
