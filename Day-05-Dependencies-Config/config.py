from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "GenAI Gateway"
    environment: str = "development"
    default_model: str = "gpt-4o-mini"
    use_mock_llm: bool = True
    support_email: str = "team@example.com"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()

