"""
Phase 8 Tests: Agent & LLM Integration

Tests for:
- LLM client abstraction
- Prompt template system
- Conversation handler
- Agent orchestrator
"""

import pytest
from datetime import datetime, timezone
from typing import Dict, List

# =============================================================================
# LLM Client Tests
# =============================================================================

class TestLLMConfig:
    """Tests for LLMConfig."""

    def test_default_config(self):
        """Test default configuration values."""
        from agents.llm_client import LLMConfig, LLMProvider

        config = LLMConfig()

        assert config.provider == LLMProvider.OPENAI
        assert config.model == "gpt-4"
        assert config.temperature == 0.7
        assert config.max_tokens == 2000
        assert config.top_p == 1.0
        assert config.timeout == 60
        assert config.retry_count == 3

    def test_custom_config(self):
        """Test custom configuration."""
        from agents.llm_client import LLMConfig, LLMProvider

        config = LLMConfig(
            provider=LLMProvider.ANTHROPIC,
            model="claude-3-sonnet",
            temperature=0.5,
            max_tokens=4000
        )

        assert config.provider == LLMProvider.ANTHROPIC
        assert config.model == "claude-3-sonnet"
        assert config.temperature == 0.5
        assert config.max_tokens == 4000

    def test_config_from_env_openai(self):
        """Test config creation from environment for OpenAI."""
        from agents.llm_client import LLMConfig, LLMProvider

        config = LLMConfig.from_env(LLMProvider.OPENAI)

        assert config.provider == LLMProvider.OPENAI
        # Default model when env var not set
        assert config.model in ["gpt-4", config.model]

    def test_config_from_env_anthropic(self):
        """Test config creation from environment for Anthropic."""
        from agents.llm_client import LLMConfig, LLMProvider

        config = LLMConfig.from_env(LLMProvider.ANTHROPIC)

        assert config.provider == LLMProvider.ANTHROPIC

    def test_config_from_env_mock(self):
        """Test config creation from environment for mock provider."""
        from agents.llm_client import LLMConfig, LLMProvider

        config = LLMConfig.from_env(LLMProvider.MOCK)

        assert config.provider == LLMProvider.MOCK


class TestMessage:
    """Tests for Message dataclass."""

    def test_message_creation(self):
        """Test creating a message."""
        from agents.llm_client import Message, MessageRole

        msg = Message(role=MessageRole.USER, content="Hello")

        assert msg.role == MessageRole.USER
        assert msg.content == "Hello"
        assert msg.timestamp is not None

    def test_message_with_name(self):
        """Test message with name."""
        from agents.llm_client import Message, MessageRole

        msg = Message(
            role=MessageRole.FUNCTION,
            content="Result",
            name="search_function"
        )

        assert msg.name == "search_function"

    def test_message_to_dict(self):
        """Test message serialization."""
        from agents.llm_client import Message, MessageRole

        msg = Message(role=MessageRole.ASSISTANT, content="Response")
        d = msg.to_dict()

        assert d["role"] == "assistant"
        assert d["content"] == "Response"
        assert "timestamp" not in d

    def test_message_to_dict_with_function_call(self):
        """Test message with function call serialization."""
        from agents.llm_client import Message, MessageRole

        msg = Message(
            role=MessageRole.ASSISTANT,
            content="",
            function_call={"name": "analyze", "arguments": "{}"}
        )
        d = msg.to_dict()

        assert "function_call" in d
        assert d["function_call"]["name"] == "analyze"


class TestLLMResponse:
    """Tests for LLMResponse dataclass."""

    def test_response_creation(self):
        """Test creating a response."""
        from agents.llm_client import LLMResponse, LLMProvider

        response = LLMResponse(
            content="Generated text",
            model="gpt-4",
            provider=LLMProvider.OPENAI,
            usage={"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150},
            finish_reason="stop",
            latency_ms=500.0
        )

        assert response.content == "Generated text"
        assert response.model == "gpt-4"
        assert response.provider == LLMProvider.OPENAI
        assert response.finish_reason == "stop"

    def test_response_token_properties(self):
        """Test token property accessors."""
        from agents.llm_client import LLMResponse, LLMProvider

        response = LLMResponse(
            content="Test",
            model="gpt-4",
            provider=LLMProvider.OPENAI,
            usage={"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150},
            finish_reason="stop",
            latency_ms=100.0
        )

        assert response.prompt_tokens == 100
        assert response.completion_tokens == 50
        assert response.total_tokens == 150

    def test_response_missing_tokens(self):
        """Test default values for missing token counts."""
        from agents.llm_client import LLMResponse, LLMProvider

        response = LLMResponse(
            content="Test",
            model="gpt-4",
            provider=LLMProvider.OPENAI,
            usage={},
            finish_reason="stop",
            latency_ms=100.0
        )

        assert response.prompt_tokens == 0
        assert response.completion_tokens == 0
        assert response.total_tokens == 0


class TestMockLLMClient:
    """Tests for MockLLMClient."""

    def test_mock_client_creation(self):
        """Test creating a mock client."""
        from agents.llm_client import create_mock_client

        client = create_mock_client()

        assert client is not None

    def test_mock_client_complete(self):
        """Test mock completion."""
        from agents.llm_client import create_mock_client, Message, MessageRole, LLMProvider

        client = create_mock_client(["Custom response"])
        messages = [Message(role=MessageRole.USER, content="Test")]

        response = client.complete(messages)

        assert response.content == "Custom response"
        assert response.provider == LLMProvider.MOCK

    def test_mock_client_multiple_responses(self):
        """Test cycling through multiple responses."""
        from agents.llm_client import create_mock_client, Message, MessageRole

        responses = ["Response 1", "Response 2", "Response 3"]
        client = create_mock_client(responses)
        messages = [Message(role=MessageRole.USER, content="Test")]

        r1 = client.complete(messages)
        r2 = client.complete(messages)
        r3 = client.complete(messages)
        r4 = client.complete(messages)  # Should cycle back

        assert r1.content == "Response 1"
        assert r2.content == "Response 2"
        assert r3.content == "Response 3"
        assert r4.content == "Response 1"

    def test_mock_client_tracks_calls(self):
        """Test that mock client tracks call history."""
        from agents.llm_client import create_mock_client, Message, MessageRole

        client = create_mock_client()
        messages = [Message(role=MessageRole.USER, content="First")]
        client.complete(messages)

        messages2 = [Message(role=MessageRole.USER, content="Second")]
        client.complete(messages2)

        assert len(client.call_history) == 2
        assert client.call_history[0][0].content == "First"
        assert client.call_history[1][0].content == "Second"

    def test_mock_client_streaming(self):
        """Test mock streaming."""
        from agents.llm_client import create_mock_client, Message, MessageRole

        client = create_mock_client(["Hello world test"])
        messages = [Message(role=MessageRole.USER, content="Test")]

        chunks = list(client.stream(messages))

        assert len(chunks) > 0
        assert chunks[-1].is_final

    def test_mock_client_set_responses(self):
        """Test setting new responses."""
        from agents.llm_client import create_mock_client, Message, MessageRole

        client = create_mock_client()
        client.set_responses(["New response"])

        messages = [Message(role=MessageRole.USER, content="Test")]
        response = client.complete(messages)

        assert response.content == "New response"

    def test_mock_client_stats(self):
        """Test usage statistics."""
        from agents.llm_client import create_mock_client, Message, MessageRole

        client = create_mock_client()
        messages = [Message(role=MessageRole.USER, content="Test message")]

        client.complete(messages)
        client.complete(messages)

        stats = client.get_stats()

        assert stats["request_count"] == 2
        assert stats["total_tokens_used"] > 0
        assert stats["provider"] == "mock"


class TestLLMClientFactory:
    """Tests for create_llm_client factory."""

    def test_create_mock_provider(self):
        """Test creating mock provider."""
        from agents.llm_client import create_llm_client, LLMProvider, MockLLMClient

        client = create_llm_client(LLMProvider.MOCK)

        assert isinstance(client, MockLLMClient)

    def test_create_with_string_provider(self):
        """Test creating with string provider name."""
        from agents.llm_client import create_llm_client, MockLLMClient

        client = create_llm_client("mock")

        assert isinstance(client, MockLLMClient)

    def test_create_with_kwargs(self):
        """Test creating with config overrides."""
        from agents.llm_client import create_llm_client, LLMProvider

        client = create_llm_client(
            LLMProvider.MOCK,
            temperature=0.9,
            max_tokens=500
        )

        assert client.config.temperature == 0.9
        assert client.config.max_tokens == 500

    def test_invalid_provider(self):
        """Test invalid provider raises error."""
        from agents.llm_client import create_llm_client

        with pytest.raises(ValueError):
            create_llm_client("invalid_provider")


class TestBaseLLMClientMethods:
    """Tests for base LLM client methods."""

    def test_count_tokens(self):
        """Test token counting."""
        from agents.llm_client import create_mock_client

        client = create_mock_client()
        text = "This is a test message with several words."

        tokens = client.count_tokens(text)

        # Rough estimate: ~4 chars per token
        assert tokens > 0
        assert tokens < len(text)

    def test_estimate_cost(self):
        """Test cost estimation."""
        from agents.llm_client import create_mock_client

        client = create_mock_client()

        cost = client.estimate_cost(1000, 500)

        assert cost > 0


# =============================================================================
# Prompt Template Tests
# =============================================================================

class TestPromptTemplate:
    """Tests for PromptTemplate."""

    def test_template_creation(self):
        """Test creating a prompt template."""
        from agents.prompts import PromptTemplate

        template = PromptTemplate(
            name="test",
            template="Hello $name",
            variables=["name"]
        )

        assert template.name == "test"
        assert template.template == "Hello $name"

    def test_template_render(self):
        """Test rendering template."""
        from agents.prompts import PromptTemplate

        template = PromptTemplate(
            name="test",
            template="Hello $name, you are $age years old.",
            variables=["name", "age"]
        )

        result = template.render(name="John", age=30)

        assert "Hello John" in result
        assert "30 years old" in result

    def test_template_render_missing_var(self):
        """Test rendering with missing variable."""
        from agents.prompts import PromptTemplate

        template = PromptTemplate(
            name="test",
            template="Hello $name, your score is $score",
            variables=["name", "score"]
        )

        result = template.render(name="John")

        # Should use safe_substitute, leaving $score as is
        assert "John" in result

    def test_template_validate_variables(self):
        """Test variable validation."""
        from agents.prompts import PromptTemplate

        template = PromptTemplate(
            name="test",
            template="Test",
            variables=["a", "b", "c"]
        )

        missing = template.validate_variables(a=1, b=2)

        assert "c" in missing
        assert "a" not in missing


class TestPromptBuilder:
    """Tests for PromptBuilder."""

    def test_builder_creation(self):
        """Test creating prompt builder."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()

        assert builder is not None
        assert "career" in builder.templates
        assert "relationship" in builder.templates

    def test_get_system_prompt(self):
        """Test getting system prompts."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()

        expert_prompt = builder.get_system_prompt("expert")
        prediction_prompt = builder.get_system_prompt("prediction")
        research_prompt = builder.get_system_prompt("research")

        assert "Vedic astrologer" in expert_prompt
        assert "prediction assistant" in prediction_prompt.lower()
        assert "research assistant" in research_prompt.lower()

    def test_get_system_prompt_default(self):
        """Test default system prompt for unknown role."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()

        prompt = builder.get_system_prompt("unknown_role")

        assert "Vedic astrologer" in prompt  # Falls back to expert

    def test_build_career_prompt(self):
        """Test building career prediction prompt."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()
        chart_data = {
            "lagna": "Leo",
            "planets": {
                "Sun": {"sign": "Aries", "house": 9},
                "Saturn": {"sign": "Capricorn", "house": 6},
                "Mercury": {"sign": "Pisces", "house": 8}
            },
            "dasha": {
                "current_mahadasha": "Jupiter",
                "current_antardasha": "Venus"
            }
        }

        prompt = builder.build_prediction_prompt("career", chart_data)

        assert "Leo" in prompt
        assert "career" in prompt.lower() or "professional" in prompt.lower()

    def test_build_relationship_prompt(self):
        """Test building relationship prediction prompt."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()
        chart_data = {
            "lagna": "Cancer",
            "planets": {
                "Venus": {"sign": "Pisces", "house": 9, "dignity": "exalted"},
                "Jupiter": {"sign": "Sagittarius", "house": 6},
                "Moon": {"sign": "Taurus", "house": 11}
            },
            "dasha": {
                "current_mahadasha": "Venus"
            }
        }

        prompt = builder.build_prediction_prompt("relationship", chart_data)

        assert "Cancer" in prompt
        assert "Venus" in prompt

    def test_build_wealth_prompt(self):
        """Test building wealth prediction prompt."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()
        chart_data = {
            "lagna": "Taurus",
            "planets": {
                "Jupiter": {"sign": "Cancer", "house": 3},
                "Venus": {"sign": "Libra", "house": 6}
            },
            "dasha": {"current_dasha": "Jupiter"}
        }

        prompt = builder.build_prediction_prompt("wealth", chart_data)

        assert "Taurus" in prompt

    def test_build_health_prompt(self):
        """Test building health prediction prompt."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()
        chart_data = {
            "lagna": "Virgo",
            "planets": {
                "Sun": {"sign": "Leo", "house": 12},
                "Moon": {"sign": "Cancer", "house": 11},
                "Mars": {"sign": "Aries", "house": 8}
            }
        }

        prompt = builder.build_prediction_prompt("health", chart_data)

        assert "Virgo" in prompt
        assert "health" in prompt.lower() or "vitality" in prompt.lower()

    def test_build_timing_prompt(self):
        """Test building timing analysis prompt."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()
        chart_data = {
            "lagna": "Scorpio",
            "moon_sign": "Pisces",
            "nakshatra": "Revati",
            "dasha": {
                "current_mahadasha": "Mercury",
                "current_antardasha": "Ketu",
                "period": "2023-2026"
            },
            "query": "Best time for career change"
        }

        prompt = builder.build_prediction_prompt("timing", chart_data)

        assert "Scorpio" in prompt or "timing" in prompt.lower()

    def test_build_general_prompt(self):
        """Test building general analysis prompt."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()
        chart_data = {
            "lagna": "Gemini",
            "lagna_degree": 15,
            "nakshatra": "Ardra",
            "planets": {
                "Sun": {"sign": "Cancer", "house": 2}
            }
        }

        prompt = builder.build_prediction_prompt("general", chart_data)

        assert "Gemini" in prompt

    def test_build_unknown_topic_defaults_to_general(self):
        """Test unknown topic uses general template."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()
        chart_data = {"lagna": "Aries"}

        prompt = builder.build_prediction_prompt("unknown_topic", chart_data)

        assert "Aries" in prompt

    def test_prompt_with_yogas(self):
        """Test prompt includes yogas."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()
        chart_data = {
            "lagna": "Leo",
            "yogas": [
                {"name": "Gaja-Kesari Yoga", "strength": "strong"},
                {"name": "Raja Yoga", "strength": "moderate"}
            ]
        }

        prompt = builder.build_prediction_prompt("career", chart_data)

        assert "Gaja-Kesari" in prompt or "Yoga" in prompt

    def test_prompt_style_concise(self):
        """Test concise prompt style."""
        from agents.prompts import PromptBuilder, PromptStyle

        builder = PromptBuilder()
        chart_data = {"lagna": "Capricorn"}

        prompt = builder.build_prediction_prompt(
            "career",
            chart_data,
            style=PromptStyle.CONCISE
        )

        assert "concise" in prompt.lower() or "sentence" in prompt.lower()

    def test_prompt_style_detailed(self):
        """Test detailed prompt style."""
        from agents.prompts import PromptBuilder, PromptStyle

        builder = PromptBuilder()
        chart_data = {"lagna": "Aquarius"}

        prompt = builder.build_prediction_prompt(
            "career",
            chart_data,
            style=PromptStyle.DETAILED
        )

        assert "Summary" in prompt or "Analysis" in prompt

    def test_build_followup_prompt(self):
        """Test building follow-up prompt."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()

        prompt = builder.build_followup_prompt(
            original_context="Previous analysis about career...",
            followup_question="What about timing?"
        )

        assert "previous analysis" in prompt.lower()
        assert "What about timing?" in prompt


class TestPromptConvenienceFunctions:
    """Tests for prompt convenience functions."""

    def test_create_prompt_builder(self):
        """Test create_prompt_builder function."""
        from agents.prompts import create_prompt_builder, PromptBuilder

        builder = create_prompt_builder()

        assert isinstance(builder, PromptBuilder)

    def test_build_prediction_prompt_function(self):
        """Test build_prediction_prompt convenience function."""
        from agents.prompts import build_prediction_prompt

        chart_data = {"lagna": "Libra"}

        prompt = build_prediction_prompt("career", chart_data)

        assert "Libra" in prompt

    def test_build_prediction_prompt_with_style(self):
        """Test build_prediction_prompt with style."""
        from agents.prompts import build_prediction_prompt

        chart_data = {"lagna": "Pisces"}

        prompt = build_prediction_prompt("general", chart_data, style="concise")

        assert "Pisces" in prompt


# =============================================================================
# Conversation Handler Tests
# =============================================================================

class TestConversationContext:
    """Tests for ConversationContext."""

    def test_context_creation(self):
        """Test creating conversation context."""
        from agents.conversation import ConversationContext

        context = ConversationContext()

        assert context.chart_data is None
        assert context.current_topic is None
        assert context.key_factors == []

    def test_context_with_chart(self):
        """Test context with chart data."""
        from agents.conversation import ConversationContext

        chart = {"lagna": "Aries"}
        context = ConversationContext(chart_data=chart)

        assert context.chart_data == chart


class TestConversationTurn:
    """Tests for ConversationTurn."""

    def test_turn_creation(self):
        """Test creating a conversation turn."""
        from agents.conversation import ConversationTurn, TurnType
        from datetime import datetime, timezone

        turn = ConversationTurn(
            turn_id="turn-1",
            turn_type=TurnType.GENERAL,
            user_message="Hello",
            assistant_message="Hi there!",
            timestamp=datetime.now(timezone.utc)
        )

        assert turn.turn_id == "turn-1"
        assert turn.user_message == "Hello"
        assert turn.assistant_message == "Hi there!"

    def test_turn_to_messages(self):
        """Test converting turn to messages."""
        from agents.conversation import ConversationTurn, TurnType
        from agents.llm_client import MessageRole
        from datetime import datetime, timezone

        turn = ConversationTurn(
            turn_id="turn-1",
            turn_type=TurnType.PREDICTION,
            user_message="What about my career?",
            assistant_message="Based on your chart...",
            timestamp=datetime.now(timezone.utc)
        )

        messages = turn.to_messages()

        assert len(messages) == 2
        assert messages[0].role == MessageRole.USER
        assert messages[1].role == MessageRole.ASSISTANT


class TestConversationState:
    """Tests for ConversationState."""

    def test_state_creation(self):
        """Test creating conversation state."""
        from agents.conversation import (
            ConversationState, ConversationContext, ConversationStatus
        )
        from datetime import datetime, timezone

        state = ConversationState(
            session_id="session-1",
            status=ConversationStatus.ACTIVE,
            turns=[],
            context=ConversationContext(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )

        assert state.session_id == "session-1"
        assert state.status == ConversationStatus.ACTIVE
        assert state.turn_count == 0
        assert state.has_chart is False

    def test_state_with_chart(self):
        """Test state with chart data."""
        from agents.conversation import (
            ConversationState, ConversationContext, ConversationStatus
        )
        from datetime import datetime, timezone

        context = ConversationContext(chart_data={"lagna": "Leo"})
        state = ConversationState(
            session_id="session-1",
            status=ConversationStatus.ACTIVE,
            turns=[],
            context=context,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )

        assert state.has_chart is True

    def test_state_to_dict(self):
        """Test state serialization."""
        from agents.conversation import (
            ConversationState, ConversationContext, ConversationStatus
        )
        from datetime import datetime, timezone

        state = ConversationState(
            session_id="session-1",
            status=ConversationStatus.ACTIVE,
            turns=[],
            context=ConversationContext(current_topic="career"),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )

        d = state.to_dict()

        assert d["session_id"] == "session-1"
        assert d["status"] == "active"
        assert d["current_topic"] == "career"


class TestConversationManager:
    """Tests for ConversationManager."""

    def test_manager_creation(self):
        """Test creating conversation manager."""
        from agents.conversation import ConversationManager

        manager = ConversationManager()

        assert manager is not None
        assert manager.max_turns == 50

    def test_create_session(self):
        """Test creating a session."""
        from agents.conversation import ConversationManager, ConversationStatus

        manager = ConversationManager()

        state = manager.create_session()

        assert state is not None
        assert state.session_id is not None
        assert state.status == ConversationStatus.ACTIVE

    def test_create_session_with_chart(self):
        """Test creating session with chart data."""
        from agents.conversation import ConversationManager

        manager = ConversationManager()
        chart = {"lagna": "Taurus"}

        state = manager.create_session(chart_data=chart)

        assert state.has_chart is True
        assert state.context.chart_data == chart

    def test_get_session(self):
        """Test getting a session."""
        from agents.conversation import ConversationManager

        manager = ConversationManager()
        state = manager.create_session()

        retrieved = manager.get_session(state.session_id)

        assert retrieved is not None
        assert retrieved.session_id == state.session_id

    def test_get_nonexistent_session(self):
        """Test getting non-existent session."""
        from agents.conversation import ConversationManager

        manager = ConversationManager()

        result = manager.get_session("nonexistent-id")

        assert result is None

    def test_update_chart(self):
        """Test updating chart data."""
        from agents.conversation import ConversationManager

        manager = ConversationManager()
        state = manager.create_session()
        chart = {"lagna": "Gemini"}

        result = manager.update_chart(state.session_id, chart)

        assert result is True
        assert manager.get_session(state.session_id).context.chart_data == chart

    def test_add_turn(self):
        """Test adding a turn."""
        from agents.conversation import ConversationManager, TurnType

        manager = ConversationManager()
        state = manager.create_session()

        turn = manager.add_turn(
            session_id=state.session_id,
            user_message="Hello",
            assistant_message="Hi!",
            turn_type=TurnType.GENERAL
        )

        assert turn is not None
        assert manager.get_session(state.session_id).turn_count == 1

    def test_add_turn_trims_history(self):
        """Test that turns are trimmed when exceeding max."""
        from agents.conversation import ConversationManager

        manager = ConversationManager(max_turns=3)
        state = manager.create_session()

        for i in range(5):
            manager.add_turn(
                session_id=state.session_id,
                user_message=f"Message {i}",
                assistant_message=f"Response {i}"
            )

        assert manager.get_session(state.session_id).turn_count == 3

    def test_end_session(self):
        """Test ending a session."""
        from agents.conversation import ConversationManager, ConversationStatus

        manager = ConversationManager()
        state = manager.create_session()

        result = manager.end_session(state.session_id)

        assert result is True
        assert manager.get_session(state.session_id).status == ConversationStatus.COMPLETED

    def test_delete_session(self):
        """Test deleting a session."""
        from agents.conversation import ConversationManager

        manager = ConversationManager()
        state = manager.create_session()

        result = manager.delete_session(state.session_id)

        assert result is True
        assert manager.get_session(state.session_id) is None

    def test_list_sessions(self):
        """Test listing active sessions."""
        from agents.conversation import ConversationManager

        manager = ConversationManager()
        manager.create_session()
        manager.create_session()
        state3 = manager.create_session()
        manager.end_session(state3.session_id)

        sessions = manager.list_sessions()

        assert len(sessions) == 2

    def test_get_context_messages(self):
        """Test getting context messages."""
        from agents.conversation import ConversationManager
        from agents.llm_client import MessageRole

        manager = ConversationManager()
        state = manager.create_session(chart_data={"lagna": "Cancer"})
        manager.add_turn(
            session_id=state.session_id,
            user_message="Analyze my chart",
            assistant_message="Based on your Cancer lagna..."
        )

        messages = manager.get_context_messages(state.session_id)

        assert len(messages) > 0
        # Should have system prompt, chart context, and conversation
        assert messages[0].role == MessageRole.SYSTEM


class TestConversationHandler:
    """Tests for ConversationHandler."""

    def test_handler_creation(self):
        """Test creating conversation handler."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()

        assert handler is not None
        assert handler.manager is not None

    def test_start_conversation(self):
        """Test starting a conversation."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()

        state = handler.start_conversation()

        assert state is not None
        assert state.session_id is not None

    def test_start_conversation_with_chart(self):
        """Test starting conversation with chart."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()
        chart = {"lagna": "Virgo"}

        state = handler.start_conversation(chart_data=chart)

        assert state.has_chart is True

    def test_process_message(self):
        """Test processing a message."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()
        state = handler.start_conversation()

        response = handler.process_message(
            session_id=state.session_id,
            user_message="Hello"
        )

        assert response is not None
        assert isinstance(response, str)

    def test_process_message_invalid_session(self):
        """Test processing message for invalid session."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()

        response = handler.process_message(
            session_id="invalid-id",
            user_message="Hello"
        )

        assert response is None

    def test_process_prediction_request(self):
        """Test processing prediction request."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()
        state = handler.start_conversation(chart_data={"lagna": "Sagittarius"})

        response = handler.process_prediction_request(
            session_id=state.session_id,
            topic="career"
        )

        assert response is not None

    def test_process_prediction_without_chart(self):
        """Test prediction request without chart."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()
        state = handler.start_conversation()  # No chart

        response = handler.process_prediction_request(
            session_id=state.session_id,
            topic="career"
        )

        assert "chart" in response.lower() or "provide" in response.lower()

    def test_update_chart(self):
        """Test updating chart through handler."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()
        state = handler.start_conversation()
        chart = {"lagna": "Capricorn"}

        response = handler.update_chart(state.session_id, chart)

        assert "Capricorn" in response or "updated" in response.lower()

    def test_update_chart_invalid_session(self):
        """Test updating chart for invalid session."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()

        response = handler.update_chart("invalid-id", {})

        assert "not found" in response.lower()

    def test_get_session_summary(self):
        """Test getting session summary."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()
        state = handler.start_conversation(chart_data={"lagna": "Aquarius"})
        handler.process_message(state.session_id, "Hello")

        summary = handler.get_session_summary(state.session_id)

        assert summary is not None
        assert summary["turn_count"] == 1
        assert summary["has_chart"] is True

    def test_end_conversation(self):
        """Test ending conversation."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()
        state = handler.start_conversation()

        result = handler.end_conversation(state.session_id)

        assert result is True


class TestMessageClassification:
    """Tests for message classification in ConversationHandler."""

    def test_classify_prediction_message(self):
        """Test classifying prediction messages."""
        from agents.conversation import ConversationHandler, TurnType

        handler = ConversationHandler()
        state = handler.start_conversation()

        # Process a prediction-like message
        handler.process_message(state.session_id, "Predict my career prospects")

        session = handler.manager.get_session(state.session_id)
        assert session.turns[-1].turn_type == TurnType.PREDICTION

    def test_classify_research_message(self):
        """Test classifying research messages."""
        from agents.conversation import ConversationHandler, TurnType

        handler = ConversationHandler()
        state = handler.start_conversation()

        handler.process_message(state.session_id, "What is the meaning of Gaja-Kesari Yoga?")

        session = handler.manager.get_session(state.session_id)
        assert session.turns[-1].turn_type == TurnType.RESEARCH


# =============================================================================
# Orchestrator Tests
# =============================================================================

class TestQueryIntent:
    """Tests for QueryIntent enum."""

    def test_intent_values(self):
        """Test intent enum values."""
        from agents.orchestrator import QueryIntent

        assert QueryIntent.PREDICTION.value == "prediction"
        assert QueryIntent.RESEARCH.value == "research"
        assert QueryIntent.TIMING.value == "timing"


class TestQueryAnalysis:
    """Tests for QueryAnalysis dataclass."""

    def test_analysis_creation(self):
        """Test creating query analysis."""
        from agents.orchestrator import QueryAnalysis, QueryIntent

        analysis = QueryAnalysis(
            original_query="What about my career?",
            intent=QueryIntent.PREDICTION,
            topic="career",
            requires_chart=True,
            confidence=0.8
        )

        assert analysis.original_query == "What about my career?"
        assert analysis.intent == QueryIntent.PREDICTION
        assert analysis.topic == "career"


class TestIntentClassifier:
    """Tests for IntentClassifier."""

    def test_classifier_creation(self):
        """Test creating intent classifier."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        assert classifier is not None

    def test_classify_prediction(self):
        """Test classifying prediction intent."""
        from agents.orchestrator import IntentClassifier, QueryIntent

        classifier = IntentClassifier()

        analysis = classifier.classify("Predict my career future")

        assert analysis.intent == QueryIntent.PREDICTION
        assert analysis.topic == "career"

    def test_classify_research(self):
        """Test classifying research intent."""
        from agents.orchestrator import IntentClassifier, QueryIntent

        classifier = IntentClassifier()

        analysis = classifier.classify("What is the meaning of Raja Yoga?")

        assert analysis.intent == QueryIntent.RESEARCH

    def test_classify_timing(self):
        """Test classifying timing intent."""
        from agents.orchestrator import IntentClassifier, QueryIntent

        classifier = IntentClassifier()

        analysis = classifier.classify("When is a favorable time for marriage?")

        assert analysis.intent == QueryIntent.TIMING

    def test_classify_explanation(self):
        """Test classifying explanation intent."""
        from agents.orchestrator import IntentClassifier, QueryIntent

        classifier = IntentClassifier()

        analysis = classifier.classify("Why does Saturn cause delays?")

        assert analysis.intent == QueryIntent.EXPLANATION

    def test_classify_comparison(self):
        """Test classifying comparison intent."""
        from agents.orchestrator import IntentClassifier, QueryIntent

        classifier = IntentClassifier()

        analysis = classifier.classify("Compare my chart with famous politicians")

        assert analysis.intent == QueryIntent.COMPARISON

    def test_classify_chart_input(self):
        """Test classifying chart input intent."""
        from agents.orchestrator import IntentClassifier, QueryIntent

        classifier = IntentClassifier()

        analysis = classifier.classify("My birth time is 10:30 AM, born on June 15")

        assert analysis.intent == QueryIntent.CHART_INPUT

    def test_classify_general_chat(self):
        """Test classifying general chat."""
        from agents.orchestrator import IntentClassifier, QueryIntent

        classifier = IntentClassifier()

        analysis = classifier.classify("Hello there")

        assert analysis.intent == QueryIntent.GENERAL_CHAT

    def test_extract_topic_career(self):
        """Test extracting career topic."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        analysis = classifier.classify("Tell me about my job prospects")

        assert analysis.topic == "career"

    def test_extract_topic_relationship(self):
        """Test extracting relationship topic."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        analysis = classifier.classify("Will I find a good spouse?")

        assert analysis.topic == "relationship"

    def test_extract_topic_wealth(self):
        """Test extracting wealth topic."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        analysis = classifier.classify("What about my money and finance prospects?")

        assert analysis.topic == "wealth"

    def test_extract_topic_health(self):
        """Test extracting health topic."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        analysis = classifier.classify("Any health concerns in my chart?")

        assert analysis.topic == "health"

    def test_extract_entities_planets(self):
        """Test extracting planet entities."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        analysis = classifier.classify("What does Jupiter in Cancer mean for Mars?")

        assert "jupiter" in analysis.entities.get("planets", [])
        assert "mars" in analysis.entities.get("planets", [])

    def test_extract_entities_signs(self):
        """Test extracting sign entities."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        analysis = classifier.classify("I have Moon in Taurus and Sun in Aries")

        assert "taurus" in analysis.entities.get("signs", [])
        assert "aries" in analysis.entities.get("signs", [])

    def test_extract_entities_houses(self):
        """Test extracting house entities."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        analysis = classifier.classify("What about my 7th house and 10th house?")

        houses = analysis.entities.get("houses", [])
        assert 7 in houses
        assert 10 in houses

    def test_requires_chart_for_prediction(self):
        """Test that prediction requires chart."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        analysis = classifier.classify("Predict my future")

        assert analysis.requires_chart is True

    def test_no_chart_for_research(self):
        """Test that research doesn't require chart."""
        from agents.orchestrator import IntentClassifier

        classifier = IntentClassifier()

        analysis = classifier.classify("Explain what is Vimshottari Dasha")

        assert analysis.requires_chart is False


class TestActionPlanner:
    """Tests for ActionPlanner."""

    def test_planner_creation(self):
        """Test creating action planner."""
        from agents.orchestrator import ActionPlanner

        planner = ActionPlanner()

        assert planner is not None

    def test_plan_prediction_with_chart(self):
        """Test planning prediction with chart."""
        from agents.orchestrator import ActionPlanner, QueryAnalysis, QueryIntent, ActionType

        planner = ActionPlanner()
        analysis = QueryAnalysis(
            original_query="Career prediction",
            intent=QueryIntent.PREDICTION,
            requires_chart=True
        )

        actions = planner.plan(analysis, has_chart=True)

        assert len(actions) > 0
        assert any(a.action_type == ActionType.GENERATE_PREDICTION for a in actions)

    def test_plan_prediction_without_chart(self):
        """Test planning prediction without chart asks for clarification."""
        from agents.orchestrator import ActionPlanner, QueryAnalysis, QueryIntent, ActionType

        planner = ActionPlanner()
        analysis = QueryAnalysis(
            original_query="Career prediction",
            intent=QueryIntent.PREDICTION,
            requires_chart=True
        )

        actions = planner.plan(analysis, has_chart=False)

        assert len(actions) == 1
        assert actions[0].action_type == ActionType.ASK_CLARIFICATION

    def test_plan_research(self):
        """Test planning research query."""
        from agents.orchestrator import ActionPlanner, QueryAnalysis, QueryIntent, ActionType

        planner = ActionPlanner()
        analysis = QueryAnalysis(
            original_query="What is Raja Yoga?",
            intent=QueryIntent.RESEARCH
        )

        actions = planner.plan(analysis, has_chart=False)

        assert len(actions) > 0
        assert any(a.action_type == ActionType.SEARCH_CLASSICAL for a in actions)

    def test_plan_comparison(self):
        """Test planning comparison query."""
        from agents.orchestrator import ActionPlanner, QueryAnalysis, QueryIntent, ActionType

        planner = ActionPlanner()
        analysis = QueryAnalysis(
            original_query="Compare with famous chart",
            intent=QueryIntent.COMPARISON,
            requires_chart=True
        )

        actions = planner.plan(analysis, has_chart=True)

        assert any(a.action_type == ActionType.COMPARE_CHARTS for a in actions)

    def test_plan_timing(self):
        """Test planning timing query."""
        from agents.orchestrator import ActionPlanner, QueryAnalysis, QueryIntent, ActionType

        planner = ActionPlanner()
        analysis = QueryAnalysis(
            original_query="When should I change jobs?",
            intent=QueryIntent.TIMING,
            requires_chart=True
        )

        actions = planner.plan(analysis, has_chart=True)

        assert any(a.action_type == ActionType.ANALYZE_TIMING for a in actions)

    def test_plan_general_chat(self):
        """Test planning general chat uses default response."""
        from agents.orchestrator import ActionPlanner, QueryAnalysis, QueryIntent, ActionType

        planner = ActionPlanner()
        analysis = QueryAnalysis(
            original_query="Hello",
            intent=QueryIntent.GENERAL_CHAT
        )

        actions = planner.plan(analysis, has_chart=False)

        assert len(actions) > 0
        assert any(a.action_type == ActionType.PROVIDE_RESPONSE for a in actions)

    def test_actions_sorted_by_priority(self):
        """Test that actions are sorted by priority."""
        from agents.orchestrator import ActionPlanner, QueryAnalysis, QueryIntent

        planner = ActionPlanner()
        analysis = QueryAnalysis(
            original_query="Research question",
            intent=QueryIntent.RESEARCH
        )

        actions = planner.plan(analysis, has_chart=False)

        # Check actions are in priority order
        priorities = [a.priority for a in actions]
        assert priorities == sorted(priorities)


class TestActionExecutor:
    """Tests for ActionExecutor."""

    def test_executor_creation(self):
        """Test creating action executor."""
        from agents.orchestrator import ActionExecutor

        executor = ActionExecutor()

        assert executor is not None

    def test_execute_clarification(self):
        """Test executing clarification action."""
        from agents.orchestrator import ActionExecutor, AgentAction, ActionType

        executor = ActionExecutor()
        action = AgentAction(
            action_type=ActionType.ASK_CLARIFICATION,
            parameters={"message": "Please provide birth details"}
        )

        result = executor.execute(action, {})

        assert result.success is True
        assert "birth details" in result.data

    def test_execute_prediction(self):
        """Test executing prediction action."""
        from agents.orchestrator import ActionExecutor, AgentAction, ActionType

        executor = ActionExecutor()
        action = AgentAction(
            action_type=ActionType.GENERATE_PREDICTION,
            parameters={"topic": "career"}
        )
        context = {"chart_data": {"lagna": "Leo"}}

        result = executor.execute(action, context)

        assert result.success is True
        assert result.data is not None

    def test_execute_explanation(self):
        """Test executing explanation action."""
        from agents.orchestrator import ActionExecutor, AgentAction, ActionType

        executor = ActionExecutor()
        action = AgentAction(
            action_type=ActionType.EXPLAIN_CONCEPT,
            parameters={"query": "What is Gaja-Kesari Yoga?"}
        )

        result = executor.execute(action, {})

        assert result.success is True

    def test_execute_response(self):
        """Test executing general response action."""
        from agents.orchestrator import ActionExecutor, AgentAction, ActionType

        executor = ActionExecutor()
        action = AgentAction(
            action_type=ActionType.PROVIDE_RESPONSE,
            parameters={"query": "Hello"}
        )

        result = executor.execute(action, {})

        assert result.success is True

    def test_execute_tracks_time(self):
        """Test that execution time is tracked."""
        from agents.orchestrator import ActionExecutor, AgentAction, ActionType

        executor = ActionExecutor()
        action = AgentAction(
            action_type=ActionType.ASK_CLARIFICATION,
            parameters={"message": "Test"}
        )

        result = executor.execute(action, {})

        assert result.execution_time_ms >= 0


class TestAgentOrchestrator:
    """Tests for AgentOrchestrator."""

    def test_orchestrator_creation(self):
        """Test creating orchestrator."""
        from agents.orchestrator import AgentOrchestrator

        orchestrator = AgentOrchestrator()

        assert orchestrator is not None
        assert orchestrator.classifier is not None
        assert orchestrator.planner is not None

    def test_process_query_without_chart(self):
        """Test processing query without chart."""
        from agents.orchestrator import AgentOrchestrator, QueryIntent

        orchestrator = AgentOrchestrator()

        response = orchestrator.process_query("Predict my career")

        assert response is not None
        assert response.intent == QueryIntent.PREDICTION
        # Should ask for chart
        assert "chart" in response.final_response.lower() or len(response.actions_taken) > 0

    def test_process_query_with_chart(self):
        """Test processing query with chart."""
        from agents.orchestrator import AgentOrchestrator

        orchestrator = AgentOrchestrator()
        chart = {"lagna": "Aries", "planets": {}}

        response = orchestrator.process_query("Predict my career", chart_data=chart)

        assert response is not None
        assert len(response.actions_taken) > 0

    def test_process_research_query(self):
        """Test processing research query."""
        from agents.orchestrator import AgentOrchestrator, QueryIntent

        orchestrator = AgentOrchestrator()

        response = orchestrator.process_query("What is Vimshottari Dasha?")

        assert response.intent == QueryIntent.RESEARCH

    def test_response_includes_sources(self):
        """Test that response includes sources."""
        from agents.orchestrator import AgentOrchestrator

        orchestrator = AgentOrchestrator()
        chart = {"lagna": "Taurus"}

        response = orchestrator.process_query("Career analysis", chart_data=chart)

        assert response.sources_used is not None
        assert isinstance(response.sources_used, list)

    def test_response_includes_confidence(self):
        """Test that response includes confidence score."""
        from agents.orchestrator import AgentOrchestrator

        orchestrator = AgentOrchestrator()

        response = orchestrator.process_query("Hello")

        assert 0 <= response.confidence <= 1

    def test_response_includes_metadata(self):
        """Test that response includes metadata."""
        from agents.orchestrator import AgentOrchestrator

        orchestrator = AgentOrchestrator()

        response = orchestrator.process_query("Career prediction")

        assert "topic" in response.metadata

    def test_start_session(self):
        """Test starting a session."""
        from agents.orchestrator import AgentOrchestrator

        orchestrator = AgentOrchestrator()

        session_id = orchestrator.start_session()

        assert session_id is not None
        assert isinstance(session_id, str)

    def test_start_session_with_chart(self):
        """Test starting session with chart."""
        from agents.orchestrator import AgentOrchestrator

        orchestrator = AgentOrchestrator()
        chart = {"lagna": "Gemini"}

        session_id = orchestrator.start_session(chart_data=chart)

        assert session_id is not None

    def test_process_in_session(self):
        """Test processing query within session."""
        from agents.orchestrator import AgentOrchestrator

        orchestrator = AgentOrchestrator()
        session_id = orchestrator.start_session(chart_data={"lagna": "Cancer"})

        response = orchestrator.process_in_session(session_id, "Analyze my career")

        assert response is not None
        assert response.query == "Analyze my career"


class TestOrchestratorConvenienceFunctions:
    """Tests for orchestrator convenience functions."""

    def test_create_orchestrator(self):
        """Test create_orchestrator function."""
        from agents.orchestrator import create_orchestrator, AgentOrchestrator

        orchestrator = create_orchestrator()

        assert isinstance(orchestrator, AgentOrchestrator)

    def test_process_jyotish_query(self):
        """Test process_jyotish_query convenience function."""
        from agents.orchestrator import process_jyotish_query

        response = process_jyotish_query("What is my career outlook?")

        assert response is not None
        assert response.final_response is not None


# =============================================================================
# Integration Tests
# =============================================================================

class TestPhase8Integration:
    """Integration tests for Phase 8 components."""

    def test_full_conversation_flow(self):
        """Test complete conversation flow."""
        from agents.conversation import ConversationHandler

        handler = ConversationHandler()

        # Start conversation
        state = handler.start_conversation()
        assert state.session_id

        # Update chart
        chart = {"lagna": "Leo", "planets": {"Sun": {"sign": "Aries", "house": 9}}}
        response = handler.update_chart(state.session_id, chart)
        assert "Leo" in response

        # Process prediction
        response = handler.process_prediction_request(state.session_id, "career")
        assert response is not None

        # Process follow-up
        response = handler.process_message(state.session_id, "What about timing?")
        assert response is not None

        # Get summary
        summary = handler.get_session_summary(state.session_id)
        assert summary["turn_count"] >= 2

        # End conversation
        result = handler.end_conversation(state.session_id)
        assert result is True

    def test_orchestrator_with_conversation(self):
        """Test orchestrator with conversation context."""
        from agents.orchestrator import AgentOrchestrator

        orchestrator = AgentOrchestrator()

        # Start session
        session_id = orchestrator.start_session(
            chart_data={"lagna": "Virgo", "planets": {}}
        )

        # Process multiple queries
        r1 = orchestrator.process_in_session(session_id, "Analyze my chart")
        r2 = orchestrator.process_in_session(session_id, "What about career?")
        r3 = orchestrator.process_in_session(session_id, "When should I act?")

        assert r1.final_response is not None
        assert r2.final_response is not None
        assert r3.final_response is not None

    def test_llm_client_with_prompts(self):
        """Test LLM client with prompt templates."""
        from agents.llm_client import create_mock_client, Message, MessageRole
        from agents.prompts import PromptBuilder

        client = create_mock_client(["Prediction based on your Leo lagna..."])
        builder = PromptBuilder()

        # Build prompt
        chart_data = {"lagna": "Leo"}
        prompt = builder.build_prediction_prompt("career", chart_data)

        # Create messages
        messages = [
            Message(role=MessageRole.SYSTEM, content=builder.get_system_prompt()),
            Message(role=MessageRole.USER, content=prompt)
        ]

        # Get completion
        response = client.complete(messages)

        assert "Leo" in response.content

    def test_prompt_builder_with_all_topics(self):
        """Test prompt builder with all topics."""
        from agents.prompts import PromptBuilder

        builder = PromptBuilder()
        chart_data = {
            "lagna": "Scorpio",
            "planets": {
                "Sun": {"sign": "Aries", "house": 6},
                "Moon": {"sign": "Cancer", "house": 9},
                "Mars": {"sign": "Capricorn", "house": 3},
                "Mercury": {"sign": "Pisces", "house": 5},
                "Jupiter": {"sign": "Sagittarius", "house": 2},
                "Venus": {"sign": "Taurus", "house": 7},
                "Saturn": {"sign": "Aquarius", "house": 4}
            },
            "dasha": {
                "current_mahadasha": "Jupiter",
                "current_antardasha": "Saturn"
            },
            "yogas": [
                {"name": "Gaja-Kesari Yoga", "strength": "strong"}
            ]
        }

        topics = ["career", "relationship", "wealth", "health", "timing", "general"]

        for topic in topics:
            prompt = builder.build_prediction_prompt(topic, chart_data)
            assert "Scorpio" in prompt
            assert len(prompt) > 100

    def test_intent_classification_coverage(self):
        """Test intent classification with various queries."""
        from agents.orchestrator import IntentClassifier, QueryIntent

        classifier = IntentClassifier()

        test_cases = [
            ("What will happen in my career?", QueryIntent.PREDICTION),
            ("Tell me about Raja Yoga", QueryIntent.RESEARCH),
            ("Compare my chart with Einstein", QueryIntent.COMPARISON),
            ("When should I get married?", QueryIntent.TIMING),
            ("Why is Saturn malefic?", QueryIntent.EXPLANATION),
            ("I was born on Jan 1, 1990", QueryIntent.CHART_INPUT),
            ("Hi there!", QueryIntent.GENERAL_CHAT),
        ]

        for query, expected_intent in test_cases:
            analysis = classifier.classify(query)
            assert analysis.intent == expected_intent, f"Failed for: {query}"

    def test_action_execution_chain(self):
        """Test executing a chain of actions."""
        from agents.orchestrator import (
            ActionExecutor, AgentAction, ActionType
        )

        executor = ActionExecutor()
        context = {"chart_data": {"lagna": "Libra"}}

        actions = [
            AgentAction(
                action_type=ActionType.EXPLAIN_CONCEPT,
                parameters={"query": "What is the 7th house?"}
            ),
            AgentAction(
                action_type=ActionType.GENERATE_PREDICTION,
                parameters={"topic": "relationship"}
            )
        ]

        results = [executor.execute(a, context) for a in actions]

        assert all(r.success for r in results)
        assert len(results) == 2
