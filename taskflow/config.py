from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "TaskFlow API"
    secret_key: str = "CHANGE_THIS_SECRET_IN_PRODUCTION"
    access_token_expire_minutes: int = 60
    database_url: str = "postgresql+psycopg://taskflow:taskflow@db:5432/taskflow"
    redis_url: str = "redis://redis:6379/0"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
