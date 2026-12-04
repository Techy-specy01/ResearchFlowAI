from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LLM
    llm_provider: str = Field(default="openai", validation_alias="LLM_PROVIDER")
    openai_api_key: str | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    anthropic_api_key: str | None = Field(default=None, validation_alias="ANTHROPIC_API_KEY")
    gemini_api_key: str | None = Field(default=None, validation_alias="GEMINI_API_KEY")

    # Search
    tavily_api_key: str | None = Field(default=None, validation_alias="TAVILY_API_KEY")

    # Database
    database_url: str = Field(
        default="sqlite+aiosqlite:///./researchflow.db",
        validation_alias="DATABASE_URL",
    )

    # Integrations
    gmail_credentials_path: str | None = Field(default=None, validation_alias="GMAIL_CREDENTIALS_PATH")
    gmail_token_path: str | None = Field(default=None, validation_alias="GMAIL_TOKEN_PATH")
    slack_bot_token: str | None = Field(default=None, validation_alias="SLACK_BOT_TOKEN")
    google_sheets_credentials_path: str | None = Field(default=None, validation_alias="GOOGLE_SHEETS_CREDENTIALS_PATH")
    google_sheets_token_path: str | None = Field(default=None, validation_alias="GOOGLE_SHEETS_TOKEN_PATH")

    # App
    app_name: str = Field(default="ResearchFlow AI", validation_alias="APP_NAME")
    app_version: str = Field(default="0.1.0", validation_alias="APP_VERSION")
    debug: bool = Field(default=True, validation_alias="DEBUG")
    max_retries: int = Field(default=3, validation_alias="MAX_RETRIES")
    research_output_dir: str = Field(default="generated_reports", validation_alias="RESEARCH_OUTPUT_DIR")

    @field_validator("debug", mode="before")
    @classmethod
    def _coerce_debug(cls, v):
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            return v.strip().lower() in ("1", "true", "yes", "on")
        return True

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
