# JyotishAI Agents Package
# LLM integration and conversational agents for Vedic astrology

"""
Phase 8: Agent & LLM Integration

This package provides:
- LLM client abstraction (OpenAI, Anthropic, Mock)
- Prompt template system for Jyotish predictions
- Conversation state management
- Agent orchestration with intent classification
"""

# LLM Client
from .llm_client import (
    LLMProvider,
    MessageRole,
    Message,
    LLMResponse,
    StreamChunk,
    LLMConfig,
    BaseLLMClient,
    OpenAIClient,
    AnthropicClient,
    MockLLMClient,
    create_llm_client,
    create_mock_client
)

# Prompts
from .prompts import (
    PromptStyle,
    PromptTemplate,
    PromptBuilder,
    JYOTISH_EXPERT_SYSTEM_PROMPT,
    PREDICTION_ASSISTANT_PROMPT,
    RESEARCH_ASSISTANT_PROMPT,
    create_prompt_builder,
    build_prediction_prompt
)

# Conversation
from .conversation import (
    ConversationStatus,
    TurnType,
    ConversationTurn,
    ConversationContext,
    ConversationState,
    ConversationManager,
    ConversationHandler,
    create_conversation_handler
)

# Orchestrator
from .orchestrator import (
    QueryIntent,
    ActionType,
    QueryAnalysis,
    AgentAction,
    ActionResult,
    OrchestratorResponse,
    IntentClassifier,
    ActionPlanner,
    ActionExecutor,
    AgentOrchestrator,
    create_orchestrator,
    process_jyotish_query
)

__all__ = [
    # LLM Client
    "LLMProvider",
    "MessageRole",
    "Message",
    "LLMResponse",
    "StreamChunk",
    "LLMConfig",
    "BaseLLMClient",
    "OpenAIClient",
    "AnthropicClient",
    "MockLLMClient",
    "create_llm_client",
    "create_mock_client",
    # Prompts
    "PromptStyle",
    "PromptTemplate",
    "PromptBuilder",
    "JYOTISH_EXPERT_SYSTEM_PROMPT",
    "PREDICTION_ASSISTANT_PROMPT",
    "RESEARCH_ASSISTANT_PROMPT",
    "create_prompt_builder",
    "build_prediction_prompt",
    # Conversation
    "ConversationStatus",
    "TurnType",
    "ConversationTurn",
    "ConversationContext",
    "ConversationState",
    "ConversationManager",
    "ConversationHandler",
    "create_conversation_handler",
    # Orchestrator
    "QueryIntent",
    "ActionType",
    "QueryAnalysis",
    "AgentAction",
    "ActionResult",
    "OrchestratorResponse",
    "IntentClassifier",
    "ActionPlanner",
    "ActionExecutor",
    "AgentOrchestrator",
    "create_orchestrator",
    "process_jyotish_query"
]
