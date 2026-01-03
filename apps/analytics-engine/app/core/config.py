"""Configuration settings for Analytics Engine"""

from pathlib import Path
from functools import lru_cache

from pydantic_settings import BaseSettings
import yaml


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Server
    port: int = 8000
    debug: bool = False

    # Database
    turso_database_url: str = ""
    turso_auth_token: str = ""

    # Storage
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket_name: str = "iavoqado-files"

    # LLMs
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    # Internal (ignored by analytics-engine, used by api-gateway)
    analytics_engine_url: str = "http://localhost:8000"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # Ignore extra fields in .env


class ModelConfig:
    """LLM model configuration loaded from config/models.yaml"""

    def __init__(self):
        self._config = self._load_config()

    def _load_config(self) -> dict:
        config_path = Path(__file__).parent.parent.parent.parent.parent / "config" / "models.yaml"
        if config_path.exists():
            with open(config_path) as f:
                return yaml.safe_load(f)
        return self._default_config()

    def _default_config(self) -> dict:
        return {
            "tiers": {
                "simple": {
                    "provider": "openai",
                    "model": "gpt-5-mini",
                    "use_for": ["simple_sql", "lookup", "aggregation"],
                },
                "reasoning": {
                    "provider": "openai",
                    "model": "gpt-5.1",
                    "use_for": ["multi_step", "causal_analysis", "agent_planning", "entity_extraction"],
                },
                "embeddings": {
                    "provider": "openai",
                    "model": "text-embedding-3-small",
                    "dimensions": 1536,
                },
            },
            "defaults": {
                "discovery": "simple",
                "agent": "reasoning",
                "sql_generation": "simple",
                "synthesis": "reasoning",
            },
        }

    def get_tier(self, tier_name: str) -> dict:
        return self._config.get("tiers", {}).get(tier_name, {})

    def get_default_tier(self, task: str) -> str:
        return self._config.get("defaults", {}).get(task, "simple")

    def get_model_for_task(self, task: str) -> dict:
        tier_name = self.get_default_tier(task)
        return self.get_tier(tier_name)


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def get_model_config() -> ModelConfig:
    return ModelConfig()


settings = get_settings()
model_config = get_model_config()
