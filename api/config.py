"""
API Configuration

Environment-based settings for the API server.
"""

from typing import List, Optional
from dataclasses import dataclass, field
import os


@dataclass
class APIConfig:
    """API configuration settings."""

    # Server settings
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    reload: bool = False

    # API settings
    api_version: str = "v1"
    api_title: str = "JyotishAI API"
    api_description: str = "Vedic Astrology Prediction API"

    # CORS settings
    cors_origins: List[str] = field(default_factory=lambda: ["*"])
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = field(default_factory=lambda: ["*"])
    cors_allow_headers: List[str] = field(default_factory=lambda: ["*"])

    # Cache settings
    cache_enabled: bool = True
    cache_ttl_seconds: int = 3600  # 1 hour
    cache_max_size: int = 1000

    # Rate limiting
    rate_limit_enabled: bool = True
    rate_limit_requests: int = 100
    rate_limit_window_seconds: int = 60

    # External services
    tavily_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None

    # Logging
    log_level: str = "INFO"
    log_requests: bool = True

    @classmethod
    def from_env(cls) -> "APIConfig":
        """Load configuration from environment variables."""
        return cls(
            host=os.environ.get("API_HOST", "0.0.0.0"),
            port=int(os.environ.get("API_PORT", "8000")),
            debug=os.environ.get("API_DEBUG", "false").lower() == "true",
            reload=os.environ.get("API_RELOAD", "false").lower() == "true",
            api_version=os.environ.get("API_VERSION", "v1"),
            cors_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
            cache_enabled=os.environ.get("CACHE_ENABLED", "true").lower() == "true",
            cache_ttl_seconds=int(os.environ.get("CACHE_TTL", "3600")),
            tavily_api_key=os.environ.get("TAVILY_API_KEY"),
            openai_api_key=os.environ.get("OPENAI_API_KEY"),
            log_level=os.environ.get("LOG_LEVEL", "INFO"),
            log_requests=os.environ.get("LOG_REQUESTS", "true").lower() == "true"
        )


# Global config instance
_config: Optional[APIConfig] = None


def get_config() -> APIConfig:
    """Get the global config instance."""
    global _config
    if _config is None:
        _config = APIConfig.from_env()
    return _config


def set_config(config: APIConfig) -> None:
    """Set the global config instance."""
    global _config
    _config = config
