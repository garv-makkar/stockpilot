from typing import Literal, Self

from pydantic import Field, HttpUrl, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Provider = Literal["demo", "ollama", "openai"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="STOCKPILOT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        str_strip_whitespace=True,
        hide_input_in_errors=True,
    )

    provider: Provider = "demo"
    temperature: float = Field(default=0.2, ge=0, le=2)
    timeout_seconds: float = Field(default=120, gt=0, le=600)
    ollama_model: str = Field(default="qwen3.5:9b", min_length=1)
    ollama_base_url: HttpUrl = HttpUrl("http://127.0.0.1:11434")
    openai_model: str = ""
    openai_base_url: HttpUrl = HttpUrl("https://api.openai.com/v1")
    openai_api_key: SecretStr | None = None

    @model_validator(mode="after")
    def check_hosted_credentials(self) -> Self:
        if self.provider == "openai":
            if not self.openai_model:
                raise ValueError("Set STOCKPILOT_OPENAI_MODEL for the openai provider.")
            if not self.openai_api_key or not self.openai_api_key.get_secret_value().strip():
                raise ValueError("Set STOCKPILOT_OPENAI_API_KEY for the openai provider.")
        return self

    @property
    def model_name(self) -> str:
        match self.provider:
            case "ollama":
                return self.ollama_model
            case "openai":
                return self.openai_model
            case "demo":
                return "demo-scripted"
