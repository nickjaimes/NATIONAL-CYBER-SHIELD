from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NCS_", env_file=".env", extra="ignore")
    env: str = "dev"
    log_level: str = "INFO"
    api_host: str = "0.0.0.0"
    api_port: int = 8080
    vault_path: str = "./data/vault"
    twin_path: str = "./data/twin"
    db_url: str = "sqlite+aiosqlite:///./data/ncs.db"
    redis_url: str = "redis://localhost:6379/0"
    fed_aggregator: str = "http://localhost:8090"
    jwt_secret: str = "dev-secret"
    novelty_threshold: float = 0.55
    auto_execute_max_risk: float = 0.35

@lru_cache
def get_settings() -> Settings:
    return Settings()
