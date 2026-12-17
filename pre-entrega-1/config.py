from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    llm_provider: str = "mock"
    openai_api_key: SecretStr | None = None
    openai_base_url: str | None = Field(
        default=None, validation_alias="LLM_OPENAI_BASE_URL"
    )
    openai_model: str = Field(
        default="gpt-6-luna", validation_alias="LLM_OPENAI_MODEL"
    )
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = Field(
        default="claude-haiku-5-5", validation_alias="LLM_ANTHROPIC_MODEL"
    )


settings = Settings()
