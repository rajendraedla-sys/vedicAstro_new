import os
import logging
from pathlib import Path
from openai import OpenAI

logger = logging.getLogger(__name__)

# Load .env from project root if not already loaded
if not os.environ.get("DEEPSEEK_API_KEY"):
    _env_path = Path(__file__).parent.parent / ".env"
    if _env_path.exists():
        for _line in _env_path.read_text().splitlines():
            _line = _line.strip()
            if _line and not _line.startswith("#") and "=" in _line:
                _k, _v = _line.split("=", 1)
                os.environ.setdefault(_k.strip(), _v.strip())

# DeepSeek Configuration (Primary - reliable cloud LLM)
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-chat"  # or "deepseek-coder" for code tasks

# Local LLM Configuration (Fallback)
# Supports: llama.cpp, Ollama, vLLM, LocalAI
LOCAL_LLM_BASE_URL = os.environ.get("LOCAL_LLM_BASE_URL", "http://192.168.0.217:8080/v1")
LOCAL_LLM_MODEL = os.environ.get("LOCAL_LLM_MODEL", "qwen2.5-coder-32b-instruct-q3_k_m.gguf")

# Legacy environment variables (still supported)
AI_INTEGRATIONS_OPENAI_API_KEY = os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY")
AI_INTEGRATIONS_OPENAI_BASE_URL = os.environ.get("AI_INTEGRATIONS_OPENAI_BASE_URL")

# Which provider to use: "deepseek", "local", "openai", "auto"
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "deepseek")


def get_openai_client() -> OpenAI:
    """
    Get OpenAI-compatible client.

    Priority order based on LLM_PROVIDER:
    - "deepseek": Use DeepSeek API (default, reliable cloud)
    - "local": Use local LLM server
    - "openai": Use OpenAI API
    - "auto": Try DeepSeek first, fallback to local
    """
    provider = LLM_PROVIDER.lower()

    # Priority 1: AI_INTEGRATIONS (Replit-style) - always takes precedence
    if AI_INTEGRATIONS_OPENAI_BASE_URL and AI_INTEGRATIONS_OPENAI_API_KEY:
        logger.info("Using AI_INTEGRATIONS provider")
        return OpenAI(
            api_key=AI_INTEGRATIONS_OPENAI_API_KEY,
            base_url=AI_INTEGRATIONS_OPENAI_BASE_URL
        )

    # DeepSeek provider (default - reliable cloud LLM)
    if provider in ("deepseek", "auto"):
        if DEEPSEEK_API_KEY and DEEPSEEK_API_KEY != "sk-placeholder":
            logger.info("Using DeepSeek API")
            return OpenAI(
                api_key=DEEPSEEK_API_KEY,
                base_url=DEEPSEEK_BASE_URL
            )

    # Local LLM provider
    if provider in ("local", "auto"):
        if LOCAL_LLM_BASE_URL:
            logger.info(f"Using local LLM at {LOCAL_LLM_BASE_URL}")
            return OpenAI(
                api_key="local-llm",  # llama.cpp doesn't need real key
                base_url=LOCAL_LLM_BASE_URL
            )

    # OpenAI provider
    if provider == "openai":
        api_key = os.environ.get("OPENAI_API_KEY", "sk-placeholder")
        logger.info("Using OpenAI API")
        return OpenAI(api_key=api_key)

    # Default fallback to DeepSeek
    logger.info("Defaulting to DeepSeek API")
    return OpenAI(
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL
    )


# Model names - uses DeepSeek by default for reliable cloud inference
DEFAULT_MODEL = os.environ.get("LLM_MODEL", DEEPSEEK_MODEL)
FAST_MODEL = os.environ.get("LLM_FAST_MODEL", DEEPSEEK_MODEL)
