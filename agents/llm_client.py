"""
LLM Client Abstraction

Provides a unified interface for different LLM providers:
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude)
- Local/Mock for testing

Supports streaming, token counting, and cost tracking.
"""

from typing import (
    Dict, List, Optional, Any, Generator,
    AsyncGenerator, Union, Callable
)
from dataclasses import dataclass, field
from datetime import datetime, timezone
from abc import ABC, abstractmethod
from enum import Enum
import logging
import os

logger = logging.getLogger(__name__)


class LLMProvider(Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    LOCAL = "local"
    MOCK = "mock"


class MessageRole(Enum):
    """Message roles in conversation."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    FUNCTION = "function"


@dataclass
class Message:
    """A message in a conversation."""
    role: MessageRole
    content: str
    name: Optional[str] = None
    function_call: Optional[Dict] = None
    timestamp: Optional[datetime] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now(timezone.utc)

    def to_dict(self) -> Dict:
        """Convert to dict for API calls."""
        d = {"role": self.role.value, "content": self.content}
        if self.name:
            d["name"] = self.name
        if self.function_call:
            d["function_call"] = self.function_call
        return d


@dataclass
class LLMResponse:
    """Response from LLM."""
    content: str
    model: str
    provider: LLMProvider
    usage: Dict[str, int]
    finish_reason: str
    latency_ms: float
    raw_response: Optional[Any] = None

    @property
    def prompt_tokens(self) -> int:
        return self.usage.get("prompt_tokens", 0)

    @property
    def completion_tokens(self) -> int:
        return self.usage.get("completion_tokens", 0)

    @property
    def total_tokens(self) -> int:
        return self.usage.get("total_tokens", 0)


@dataclass
class StreamChunk:
    """A chunk from streaming response."""
    content: str
    is_final: bool
    finish_reason: Optional[str] = None


@dataclass
class LLMConfig:
    """Configuration for LLM client."""
    provider: LLMProvider = LLMProvider.OPENAI
    model: str = "gpt-4"
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2000
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    timeout: int = 60
    retry_count: int = 3
    retry_delay: float = 1.0

    @classmethod
    def from_env(cls, provider: LLMProvider = LLMProvider.OPENAI) -> "LLMConfig":
        """Create config from environment variables."""
        if provider == LLMProvider.OPENAI:
            return cls(
                provider=provider,
                model=os.environ.get("OPENAI_MODEL", "gpt-4"),
                api_key=os.environ.get("OPENAI_API_KEY"),
                temperature=float(os.environ.get("LLM_TEMPERATURE", "0.7")),
                max_tokens=int(os.environ.get("LLM_MAX_TOKENS", "2000"))
            )
        elif provider == LLMProvider.ANTHROPIC:
            return cls(
                provider=provider,
                model=os.environ.get("ANTHROPIC_MODEL", "claude-3-sonnet-20240229"),
                api_key=os.environ.get("ANTHROPIC_API_KEY"),
                temperature=float(os.environ.get("LLM_TEMPERATURE", "0.7")),
                max_tokens=int(os.environ.get("LLM_MAX_TOKENS", "2000"))
            )
        else:
            return cls(provider=provider)


class BaseLLMClient(ABC):
    """Base class for LLM clients."""

    def __init__(self, config: LLMConfig):
        """Initialize client with config."""
        self.config = config
        self.total_tokens_used = 0
        self.total_cost = 0.0
        self.request_count = 0

    @abstractmethod
    def complete(
        self,
        messages: List[Message],
        **kwargs
    ) -> LLMResponse:
        """Generate a completion from messages."""
        pass

    @abstractmethod
    def stream(
        self,
        messages: List[Message],
        **kwargs
    ) -> Generator[StreamChunk, None, None]:
        """Stream a completion from messages."""
        pass

    @abstractmethod
    async def acomplete(
        self,
        messages: List[Message],
        **kwargs
    ) -> LLMResponse:
        """Async completion from messages."""
        pass

    @abstractmethod
    async def astream(
        self,
        messages: List[Message],
        **kwargs
    ) -> AsyncGenerator[StreamChunk, None]:
        """Async stream completion from messages."""
        pass

    def count_tokens(self, text: str) -> int:
        """Estimate token count for text."""
        # Rough estimate: ~4 chars per token
        return len(text) // 4

    def estimate_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        """Estimate cost based on token usage."""
        # Default pricing (override in subclasses)
        prompt_cost = prompt_tokens * 0.00003  # $0.03 per 1K
        completion_cost = completion_tokens * 0.00006  # $0.06 per 1K
        return prompt_cost + completion_cost

    def get_stats(self) -> Dict:
        """Get usage statistics."""
        return {
            "total_tokens_used": self.total_tokens_used,
            "total_cost": round(self.total_cost, 4),
            "request_count": self.request_count,
            "provider": self.config.provider.value,
            "model": self.config.model
        }


class OpenAIClient(BaseLLMClient):
    """OpenAI API client."""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.client = None

        try:
            from openai import OpenAI
            if config.api_key:
                self.client = OpenAI(api_key=config.api_key)
        except ImportError:
            logger.warning("OpenAI package not installed")

    def complete(
        self,
        messages: List[Message],
        **kwargs
    ) -> LLMResponse:
        """Generate completion using OpenAI API."""
        if not self.client:
            raise RuntimeError("OpenAI client not initialized")

        import time
        start_time = time.time()

        message_dicts = [m.to_dict() for m in messages]

        response = self.client.chat.completions.create(
            model=kwargs.get("model", self.config.model),
            messages=message_dicts,
            temperature=kwargs.get("temperature", self.config.temperature),
            max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
            top_p=kwargs.get("top_p", self.config.top_p),
            frequency_penalty=kwargs.get("frequency_penalty", self.config.frequency_penalty),
            presence_penalty=kwargs.get("presence_penalty", self.config.presence_penalty)
        )

        latency_ms = (time.time() - start_time) * 1000

        usage = {
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens
        }

        self.total_tokens_used += usage["total_tokens"]
        self.total_cost += self.estimate_cost(
            usage["prompt_tokens"],
            usage["completion_tokens"]
        )
        self.request_count += 1

        return LLMResponse(
            content=response.choices[0].message.content,
            model=response.model,
            provider=LLMProvider.OPENAI,
            usage=usage,
            finish_reason=response.choices[0].finish_reason,
            latency_ms=latency_ms,
            raw_response=response
        )

    def stream(
        self,
        messages: List[Message],
        **kwargs
    ) -> Generator[StreamChunk, None, None]:
        """Stream completion using OpenAI API."""
        if not self.client:
            raise RuntimeError("OpenAI client not initialized")

        message_dicts = [m.to_dict() for m in messages]

        stream = self.client.chat.completions.create(
            model=kwargs.get("model", self.config.model),
            messages=message_dicts,
            temperature=kwargs.get("temperature", self.config.temperature),
            max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
            stream=True
        )

        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield StreamChunk(
                    content=chunk.choices[0].delta.content,
                    is_final=False
                )

            if chunk.choices[0].finish_reason:
                yield StreamChunk(
                    content="",
                    is_final=True,
                    finish_reason=chunk.choices[0].finish_reason
                )

    async def acomplete(
        self,
        messages: List[Message],
        **kwargs
    ) -> LLMResponse:
        """Async completion using OpenAI API."""
        # For now, run sync version
        # In production, use AsyncOpenAI
        return self.complete(messages, **kwargs)

    async def astream(
        self,
        messages: List[Message],
        **kwargs
    ) -> AsyncGenerator[StreamChunk, None]:
        """Async stream using OpenAI API."""
        for chunk in self.stream(messages, **kwargs):
            yield chunk


class AnthropicClient(BaseLLMClient):
    """Anthropic API client."""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.client = None

        try:
            from anthropic import Anthropic
            if config.api_key:
                self.client = Anthropic(api_key=config.api_key)
        except ImportError:
            logger.warning("Anthropic package not installed")

    def _convert_messages(self, messages: List[Message]) -> tuple:
        """Convert messages to Anthropic format."""
        system_prompt = ""
        conversation = []

        for msg in messages:
            if msg.role == MessageRole.SYSTEM:
                system_prompt = msg.content
            else:
                conversation.append({
                    "role": "user" if msg.role == MessageRole.USER else "assistant",
                    "content": msg.content
                })

        return system_prompt, conversation

    def complete(
        self,
        messages: List[Message],
        **kwargs
    ) -> LLMResponse:
        """Generate completion using Anthropic API."""
        if not self.client:
            raise RuntimeError("Anthropic client not initialized")

        import time
        start_time = time.time()

        system_prompt, conversation = self._convert_messages(messages)

        response = self.client.messages.create(
            model=kwargs.get("model", self.config.model),
            max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
            system=system_prompt,
            messages=conversation,
            temperature=kwargs.get("temperature", self.config.temperature)
        )

        latency_ms = (time.time() - start_time) * 1000

        usage = {
            "prompt_tokens": response.usage.input_tokens,
            "completion_tokens": response.usage.output_tokens,
            "total_tokens": response.usage.input_tokens + response.usage.output_tokens
        }

        self.total_tokens_used += usage["total_tokens"]
        self.request_count += 1

        return LLMResponse(
            content=response.content[0].text,
            model=response.model,
            provider=LLMProvider.ANTHROPIC,
            usage=usage,
            finish_reason=response.stop_reason,
            latency_ms=latency_ms,
            raw_response=response
        )

    def stream(
        self,
        messages: List[Message],
        **kwargs
    ) -> Generator[StreamChunk, None, None]:
        """Stream completion using Anthropic API."""
        if not self.client:
            raise RuntimeError("Anthropic client not initialized")

        system_prompt, conversation = self._convert_messages(messages)

        with self.client.messages.stream(
            model=kwargs.get("model", self.config.model),
            max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
            system=system_prompt,
            messages=conversation
        ) as stream:
            for text in stream.text_stream:
                yield StreamChunk(content=text, is_final=False)

            yield StreamChunk(content="", is_final=True, finish_reason="end_turn")

    async def acomplete(
        self,
        messages: List[Message],
        **kwargs
    ) -> LLMResponse:
        """Async completion using Anthropic API."""
        return self.complete(messages, **kwargs)

    async def astream(
        self,
        messages: List[Message],
        **kwargs
    ) -> AsyncGenerator[StreamChunk, None]:
        """Async stream using Anthropic API."""
        for chunk in self.stream(messages, **kwargs):
            yield chunk


class MockLLMClient(BaseLLMClient):
    """Mock LLM client for testing."""

    def __init__(
        self,
        config: LLMConfig,
        responses: Optional[List[str]] = None
    ):
        super().__init__(config)
        self.responses = responses or [
            "This is a mock response for testing purposes."
        ]
        self.response_index = 0
        self.call_history: List[List[Message]] = []

    def complete(
        self,
        messages: List[Message],
        **kwargs
    ) -> LLMResponse:
        """Return mock response."""
        self.call_history.append(messages)

        response_text = self.responses[self.response_index % len(self.responses)]
        self.response_index += 1

        # Estimate tokens
        prompt_text = " ".join(m.content for m in messages)
        prompt_tokens = self.count_tokens(prompt_text)
        completion_tokens = self.count_tokens(response_text)

        self.total_tokens_used += prompt_tokens + completion_tokens
        self.request_count += 1

        return LLMResponse(
            content=response_text,
            model="mock-model",
            provider=LLMProvider.MOCK,
            usage={
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens
            },
            finish_reason="stop",
            latency_ms=10.0
        )

    def stream(
        self,
        messages: List[Message],
        **kwargs
    ) -> Generator[StreamChunk, None, None]:
        """Stream mock response word by word."""
        response = self.complete(messages, **kwargs)

        words = response.content.split()
        for i, word in enumerate(words):
            yield StreamChunk(
                content=word + " ",
                is_final=i == len(words) - 1
            )

        yield StreamChunk(content="", is_final=True, finish_reason="stop")

    async def acomplete(
        self,
        messages: List[Message],
        **kwargs
    ) -> LLMResponse:
        """Async mock completion."""
        return self.complete(messages, **kwargs)

    async def astream(
        self,
        messages: List[Message],
        **kwargs
    ) -> AsyncGenerator[StreamChunk, None]:
        """Async mock stream."""
        for chunk in self.stream(messages, **kwargs):
            yield chunk

    def set_responses(self, responses: List[str]) -> None:
        """Set mock responses."""
        self.responses = responses
        self.response_index = 0


def create_llm_client(
    provider: Union[str, LLMProvider] = LLMProvider.OPENAI,
    config: Optional[LLMConfig] = None,
    **kwargs
) -> BaseLLMClient:
    """
    Create an LLM client for the specified provider.

    Args:
        provider: LLM provider (openai, anthropic, mock)
        config: Optional LLMConfig
        **kwargs: Additional config overrides

    Returns:
        LLM client instance
    """
    if isinstance(provider, str):
        provider = LLMProvider(provider)

    if config is None:
        config = LLMConfig.from_env(provider)

    # Apply kwargs overrides
    for key, value in kwargs.items():
        if hasattr(config, key):
            setattr(config, key, value)

    if provider == LLMProvider.OPENAI:
        return OpenAIClient(config)
    elif provider == LLMProvider.ANTHROPIC:
        return AnthropicClient(config)
    elif provider in [LLMProvider.MOCK, LLMProvider.LOCAL]:
        return MockLLMClient(config)
    else:
        raise ValueError(f"Unsupported provider: {provider}")


def create_mock_client(responses: Optional[List[str]] = None) -> MockLLMClient:
    """Create a mock client for testing."""
    config = LLMConfig(provider=LLMProvider.MOCK)
    return MockLLMClient(config, responses)
