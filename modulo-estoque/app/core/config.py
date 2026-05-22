from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    CORE_URL: str = "http://localhost:8000"
    CORE_VERIFY_PATH: str = "/auth/verify"
    CORE_VERIFY_TIMEOUT_SECONDS: float = 5.0
    FRONTEND_URL: str = "http://localhost:3000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
