from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Fonte de dados do dashboard
    meta_mode: Literal["mock", "graph"] = "mock"

    # Backend do agente de IA: tools locais (mock) ou servidor meta-ads-mcp
    agent_backend: Literal["local", "mcp"] = "local"

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-opus-4-8"

    # Credenciais Meta (modo graph / mcp)
    meta_access_token: str = ""
    meta_ad_account_id: str = ""
    meta_api_version: str = "v23.0"
    pipeboard_api_token: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
