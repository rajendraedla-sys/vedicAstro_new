"""
JyotishAI Configuration Management

Unified configuration for all system components:
- API settings
- LLM provider settings
- Database/storage settings
- Feature flags
- Logging configuration
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import os
import json
import logging

logger = logging.getLogger(__name__)


class Environment(Enum):
    """Application environment."""
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"


class LLMProviderType(Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    MOCK = "mock"


@dataclass
class LLMConfig:
    """LLM provider configuration."""
    provider: LLMProviderType = LLMProviderType.MOCK
    model: str = "gpt-4"
    api_key: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2000
    timeout: int = 60

    @classmethod
    def from_env(cls) -> "LLMConfig":
        """Load LLM config from environment."""
        provider_str = os.environ.get("LLM_PROVIDER", "mock").lower()
        try:
            provider = LLMProviderType(provider_str)
        except ValueError:
            provider = LLMProviderType.MOCK

        # Get API key based on provider
        api_key = None
        if provider == LLMProviderType.OPENAI:
            api_key = os.environ.get("OPENAI_API_KEY")
        elif provider == LLMProviderType.ANTHROPIC:
            api_key = os.environ.get("ANTHROPIC_API_KEY")

        return cls(
            provider=provider,
            model=os.environ.get("LLM_MODEL", "gpt-4"),
            api_key=api_key,
            temperature=float(os.environ.get("LLM_TEMPERATURE", "0.7")),
            max_tokens=int(os.environ.get("LLM_MAX_TOKENS", "2000")),
            timeout=int(os.environ.get("LLM_TIMEOUT", "60"))
        )


@dataclass
class APIConfig:
    """API server configuration."""
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    reload: bool = False
    api_version: str = "v1"
    api_title: str = "JyotishAI API"
    cors_origins: List[str] = field(default_factory=lambda: ["*"])
    rate_limit_enabled: bool = True
    rate_limit_requests: int = 100
    rate_limit_window_seconds: int = 60

    @classmethod
    def from_env(cls) -> "APIConfig":
        """Load API config from environment."""
        return cls(
            host=os.environ.get("API_HOST", "0.0.0.0"),
            port=int(os.environ.get("API_PORT", "8000")),
            debug=os.environ.get("API_DEBUG", "false").lower() == "true",
            reload=os.environ.get("API_RELOAD", "false").lower() == "true",
            api_version=os.environ.get("API_VERSION", "v1"),
            cors_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
            rate_limit_enabled=os.environ.get("RATE_LIMIT_ENABLED", "true").lower() == "true",
            rate_limit_requests=int(os.environ.get("RATE_LIMIT_REQUESTS", "100")),
            rate_limit_window_seconds=int(os.environ.get("RATE_LIMIT_WINDOW", "60"))
        )


@dataclass
class CacheConfig:
    """Cache configuration."""
    enabled: bool = True
    ttl_seconds: int = 3600
    max_size: int = 1000
    backend: str = "memory"  # memory, redis

    @classmethod
    def from_env(cls) -> "CacheConfig":
        """Load cache config from environment."""
        return cls(
            enabled=os.environ.get("CACHE_ENABLED", "true").lower() == "true",
            ttl_seconds=int(os.environ.get("CACHE_TTL", "3600")),
            max_size=int(os.environ.get("CACHE_MAX_SIZE", "1000")),
            backend=os.environ.get("CACHE_BACKEND", "memory")
        )


@dataclass
class ResearchConfig:
    """Research/RAG configuration."""
    tavily_api_key: Optional[str] = None
    tavily_enabled: bool = False
    classical_texts_enabled: bool = True
    famous_charts_enabled: bool = True
    max_search_results: int = 5
    embedding_model: str = "default"

    @classmethod
    def from_env(cls) -> "ResearchConfig":
        """Load research config from environment."""
        tavily_key = os.environ.get("TAVILY_API_KEY")
        return cls(
            tavily_api_key=tavily_key,
            tavily_enabled=tavily_key is not None,
            classical_texts_enabled=os.environ.get("CLASSICAL_TEXTS_ENABLED", "true").lower() == "true",
            famous_charts_enabled=os.environ.get("FAMOUS_CHARTS_ENABLED", "true").lower() == "true",
            max_search_results=int(os.environ.get("MAX_SEARCH_RESULTS", "5")),
            embedding_model=os.environ.get("EMBEDDING_MODEL", "default")
        )


@dataclass
class LoggingConfig:
    """Logging configuration."""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_requests: bool = True
    log_file: Optional[str] = None

    @classmethod
    def from_env(cls) -> "LoggingConfig":
        """Load logging config from environment."""
        return cls(
            level=os.environ.get("LOG_LEVEL", "INFO"),
            log_requests=os.environ.get("LOG_REQUESTS", "true").lower() == "true",
            log_file=os.environ.get("LOG_FILE")
        )


@dataclass
class FeatureFlags:
    """Feature flags for enabling/disabling functionality."""
    enable_streaming: bool = True
    enable_web_search: bool = False
    enable_chart_comparison: bool = True
    enable_dasha_predictions: bool = True
    enable_yoga_analysis: bool = True
    enable_divisional_charts: bool = True
    enable_ashtakavarga: bool = True

    @classmethod
    def from_env(cls) -> "FeatureFlags":
        """Load feature flags from environment."""
        return cls(
            enable_streaming=os.environ.get("FEATURE_STREAMING", "true").lower() == "true",
            enable_web_search=os.environ.get("FEATURE_WEB_SEARCH", "false").lower() == "true",
            enable_chart_comparison=os.environ.get("FEATURE_CHART_COMPARISON", "true").lower() == "true",
            enable_dasha_predictions=os.environ.get("FEATURE_DASHA", "true").lower() == "true",
            enable_yoga_analysis=os.environ.get("FEATURE_YOGA", "true").lower() == "true",
            enable_divisional_charts=os.environ.get("FEATURE_DIVISIONAL", "true").lower() == "true",
            enable_ashtakavarga=os.environ.get("FEATURE_ASHTAKAVARGA", "true").lower() == "true"
        )


@dataclass
class JyotishAIConfig:
    """Main configuration container for JyotishAI."""
    environment: Environment = Environment.DEVELOPMENT
    llm: LLMConfig = field(default_factory=LLMConfig)
    api: APIConfig = field(default_factory=APIConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    research: ResearchConfig = field(default_factory=ResearchConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    features: FeatureFlags = field(default_factory=FeatureFlags)

    @classmethod
    def from_env(cls) -> "JyotishAIConfig":
        """Load complete configuration from environment."""
        env_str = os.environ.get("JYOTISH_ENV", "development").lower()
        try:
            environment = Environment(env_str)
        except ValueError:
            environment = Environment.DEVELOPMENT

        return cls(
            environment=environment,
            llm=LLMConfig.from_env(),
            api=APIConfig.from_env(),
            cache=CacheConfig.from_env(),
            research=ResearchConfig.from_env(),
            logging=LoggingConfig.from_env(),
            features=FeatureFlags.from_env()
        )

    @classmethod
    def from_file(cls, path: str) -> "JyotishAIConfig":
        """Load configuration from JSON file."""
        with open(path, 'r') as f:
            data = json.load(f)

        return cls(
            environment=Environment(data.get("environment", "development")),
            llm=LLMConfig(**data.get("llm", {})),
            api=APIConfig(**data.get("api", {})),
            cache=CacheConfig(**data.get("cache", {})),
            research=ResearchConfig(**data.get("research", {})),
            logging=LoggingConfig(**data.get("logging", {})),
            features=FeatureFlags(**data.get("features", {}))
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return {
            "environment": self.environment.value,
            "llm": {
                "provider": self.llm.provider.value,
                "model": self.llm.model,
                "temperature": self.llm.temperature,
                "max_tokens": self.llm.max_tokens
            },
            "api": {
                "host": self.api.host,
                "port": self.api.port,
                "debug": self.api.debug,
                "api_version": self.api.api_version
            },
            "cache": {
                "enabled": self.cache.enabled,
                "ttl_seconds": self.cache.ttl_seconds,
                "max_size": self.cache.max_size
            },
            "research": {
                "tavily_enabled": self.research.tavily_enabled,
                "classical_texts_enabled": self.research.classical_texts_enabled,
                "famous_charts_enabled": self.research.famous_charts_enabled
            },
            "features": {
                "streaming": self.features.enable_streaming,
                "web_search": self.features.enable_web_search,
                "chart_comparison": self.features.enable_chart_comparison,
                "yoga_analysis": self.features.enable_yoga_analysis
            }
        }

    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == Environment.PRODUCTION

    def is_development(self) -> bool:
        """Check if running in development."""
        return self.environment == Environment.DEVELOPMENT


# Global configuration instance
_config: Optional[JyotishAIConfig] = None


def get_config() -> JyotishAIConfig:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = JyotishAIConfig.from_env()
    return _config


def set_config(config: JyotishAIConfig) -> None:
    """Set the global configuration instance."""
    global _config
    _config = config


def reset_config() -> None:
    """Reset configuration to reload from environment."""
    global _config
    _config = None


def setup_logging(config: Optional[LoggingConfig] = None) -> None:
    """Setup logging based on configuration."""
    if config is None:
        config = get_config().logging

    level = getattr(logging, config.level.upper(), logging.INFO)

    handlers = [logging.StreamHandler()]
    if config.log_file:
        handlers.append(logging.FileHandler(config.log_file))

    logging.basicConfig(
        level=level,
        format=config.format,
        handlers=handlers
    )
