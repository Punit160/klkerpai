"""Application configuration and settings"""

import os
from functools import lru_cache
from enum import Enum
from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import Optional


class LaravelMode(str, Enum):
    """Laravel integration mode"""
    MOCK = "mock"
    REAL = "real"


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Application
    app_name: str = "KLK Chatbot"
    version: str = "0.1.0"
    environment: str = os.getenv("ENVIRONMENT", "development")
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # Server
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8001"))

    # OpenAI
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4")
    openai_temperature: float = float(os.getenv("OPENAI_TEMPERATURE", "0.3"))
    openai_max_tokens: int = int(os.getenv("OPENAI_MAX_TOKENS", "1000"))

    # LLM Service
    llm_request_timeout: int = int(os.getenv("LLM_REQUEST_TIMEOUT", "30"))
    llm_max_retries: int = int(os.getenv("LLM_MAX_RETRIES", "3"))

    # Laravel Backend
    laravel_mode: LaravelMode = LaravelMode(os.getenv("LARAVEL_MODE", "mock").lower())
    laravel_api_url: str = os.getenv("LARAVEL_API_URL", "http://localhost:8000")
    laravel_api_token: str = os.getenv("LARAVEL_API_TOKEN", "")

    # Schema Configuration
    schema_cache_ttl: int = int(os.getenv("SCHEMA_CACHE_TTL", "600"))
    max_tables_per_query: int = int(os.getenv("MAX_TABLES_PER_QUERY", "5"))

    # Rate Limiting
    rate_limit_per_minute: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"))

    # Security
    allowed_origins: list = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

    model_config = ConfigDict(env_file=".env", case_sensitive=False)


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


async def get_laravel_client():
    """
    Factory function to create appropriate Laravel client
    
    Returns:
        MockLaravelClient if LARAVEL_MODE=mock
        RealLaravelClient if LARAVEL_MODE=real
    """
    from app.integrations.laravel_client import MockLaravelClient, RealLaravelClient
    
    settings = get_settings()
    
    if settings.laravel_mode == LaravelMode.MOCK:
        return MockLaravelClient()
    else:
        return RealLaravelClient(
            base_url=settings.laravel_api_url,
            api_token=settings.laravel_api_token
        )

