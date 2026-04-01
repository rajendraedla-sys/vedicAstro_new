"""
Conversation Handler

Manages multi-turn conversations for Jyotish consultations:
- Conversation state management
- Message history tracking
- Context window management
- Follow-up question handling
- Session persistence
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import uuid
import json
import logging

from .llm_client import (
    BaseLLMClient, Message, MessageRole, LLMResponse,
    create_mock_client
)
from .prompts import PromptBuilder, JYOTISH_EXPERT_SYSTEM_PROMPT


logger = logging.getLogger(__name__)


class ConversationStatus(Enum):
    """Status of a conversation."""
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ERROR = "error"


class TurnType(Enum):
    """Type of conversation turn."""
    CHART_INPUT = "chart_input"
    PREDICTION = "prediction"
    FOLLOWUP = "followup"
    CLARIFICATION = "clarification"
    RESEARCH = "research"
    GENERAL = "general"


@dataclass
class ConversationTurn:
    """A single turn in the conversation."""
    turn_id: str
    turn_type: TurnType
    user_message: str
    assistant_message: str
    timestamp: datetime
    metadata: Dict = field(default_factory=dict)

    def to_messages(self) -> List[Message]:
        """Convert turn to messages."""
        return [
            Message(role=MessageRole.USER, content=self.user_message),
            Message(role=MessageRole.ASSISTANT, content=self.assistant_message)
        ]


@dataclass
class ConversationContext:
    """Context for the conversation."""
    chart_data: Optional[Dict] = None
    current_topic: Optional[str] = None
    last_prediction: Optional[str] = None
    key_factors: List[str] = field(default_factory=list)
    user_preferences: Dict = field(default_factory=dict)


@dataclass
class ConversationState:
    """Complete state of a conversation."""
    session_id: str
    status: ConversationStatus
    turns: List[ConversationTurn]
    context: ConversationContext
    created_at: datetime
    updated_at: datetime
    metadata: Dict = field(default_factory=dict)

    @property
    def turn_count(self) -> int:
        return len(self.turns)

    @property
    def has_chart(self) -> bool:
        return self.context.chart_data is not None

    def add_turn(self, turn: ConversationTurn) -> None:
        """Add a turn to the conversation."""
        self.turns.append(turn)
        self.updated_at = datetime.now(timezone.utc)

    def get_recent_turns(self, n: int = 5) -> List[ConversationTurn]:
        """Get the n most recent turns."""
        return self.turns[-n:] if self.turns else []

    def to_dict(self) -> Dict:
        """Serialize to dictionary."""
        return {
            "session_id": self.session_id,
            "status": self.status.value,
            "turn_count": self.turn_count,
            "has_chart": self.has_chart,
            "current_topic": self.context.current_topic,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


class ConversationManager:
    """
    Manages conversation state and history.
    """

    def __init__(
        self,
        max_history_tokens: int = 4000,
        max_turns: int = 50
    ):
        """
        Initialize conversation manager.

        Args:
            max_history_tokens: Max tokens to keep in context
            max_turns: Max turns to store
        """
        self.max_history_tokens = max_history_tokens
        self.max_turns = max_turns
        self._sessions: Dict[str, ConversationState] = {}

    def create_session(
        self,
        chart_data: Optional[Dict] = None,
        metadata: Optional[Dict] = None
    ) -> ConversationState:
        """
        Create a new conversation session.

        Args:
            chart_data: Optional initial chart data
            metadata: Optional session metadata

        Returns:
            New ConversationState
        """
        session_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)

        context = ConversationContext(chart_data=chart_data)

        state = ConversationState(
            session_id=session_id,
            status=ConversationStatus.ACTIVE,
            turns=[],
            context=context,
            created_at=now,
            updated_at=now,
            metadata=metadata or {}
        )

        self._sessions[session_id] = state
        logger.info(f"Created conversation session: {session_id}")

        return state

    def get_session(self, session_id: str) -> Optional[ConversationState]:
        """Get a session by ID."""
        return self._sessions.get(session_id)

    def update_chart(
        self,
        session_id: str,
        chart_data: Dict
    ) -> bool:
        """
        Update chart data for a session.

        Args:
            session_id: Session ID
            chart_data: New chart data

        Returns:
            True if updated successfully
        """
        session = self._sessions.get(session_id)
        if session is None:
            return False

        session.context.chart_data = chart_data
        session.updated_at = datetime.now(timezone.utc)
        return True

    def add_turn(
        self,
        session_id: str,
        user_message: str,
        assistant_message: str,
        turn_type: TurnType = TurnType.GENERAL,
        metadata: Optional[Dict] = None
    ) -> Optional[ConversationTurn]:
        """
        Add a turn to a session.

        Args:
            session_id: Session ID
            user_message: User's message
            assistant_message: Assistant's response
            turn_type: Type of turn
            metadata: Optional turn metadata

        Returns:
            The new turn, or None if session not found
        """
        session = self._sessions.get(session_id)
        if session is None:
            return None

        turn = ConversationTurn(
            turn_id=str(uuid.uuid4()),
            turn_type=turn_type,
            user_message=user_message,
            assistant_message=assistant_message,
            timestamp=datetime.now(timezone.utc),
            metadata=metadata or {}
        )

        session.add_turn(turn)

        # Trim old turns if needed
        if len(session.turns) > self.max_turns:
            session.turns = session.turns[-self.max_turns:]

        return turn

    def get_context_messages(
        self,
        session_id: str,
        include_system: bool = True
    ) -> List[Message]:
        """
        Get messages for LLM context.

        Args:
            session_id: Session ID
            include_system: Whether to include system prompt

        Returns:
            List of messages for LLM
        """
        session = self._sessions.get(session_id)
        if session is None:
            return []

        messages = []

        # Add system prompt
        if include_system:
            messages.append(Message(
                role=MessageRole.SYSTEM,
                content=JYOTISH_EXPERT_SYSTEM_PROMPT
            ))

        # Add chart context if available
        if session.context.chart_data:
            chart_context = self._format_chart_context(session.context.chart_data)
            messages.append(Message(
                role=MessageRole.SYSTEM,
                content=f"Current chart context:\n{chart_context}"
            ))

        # Add conversation history
        for turn in self._get_trimmed_history(session):
            messages.extend(turn.to_messages())

        return messages

    def _get_trimmed_history(
        self,
        session: ConversationState
    ) -> List[ConversationTurn]:
        """Get history trimmed to fit token limit."""
        turns = session.turns.copy()
        total_tokens = 0

        selected_turns = []
        for turn in reversed(turns):
            turn_tokens = self._estimate_turn_tokens(turn)
            if total_tokens + turn_tokens > self.max_history_tokens:
                break
            selected_turns.insert(0, turn)
            total_tokens += turn_tokens

        return selected_turns

    def _estimate_turn_tokens(self, turn: ConversationTurn) -> int:
        """Estimate tokens in a turn."""
        text = turn.user_message + turn.assistant_message
        return len(text) // 4

    def _format_chart_context(self, chart_data: Dict) -> str:
        """Format chart data for context."""
        lines = []

        lines.append(f"Lagna: {chart_data.get('lagna', 'Unknown')}")

        if "planets" in chart_data:
            lines.append("\nPlanetary Positions:")
            for planet, data in chart_data["planets"].items():
                sign = data.get("sign", "")
                house = data.get("house", "")
                lines.append(f"  {planet}: {sign} (House {house})")

        if "yogas" in chart_data:
            yogas = chart_data["yogas"]
            if yogas:
                lines.append(f"\nYogas: {', '.join(y.get('name', '') for y in yogas[:5])}")

        if "dasha" in chart_data:
            dasha = chart_data["dasha"]
            lines.append(f"\nCurrent Dasha: {dasha.get('current_mahadasha', 'Unknown')}")

        return "\n".join(lines)

    def end_session(self, session_id: str) -> bool:
        """End a session."""
        session = self._sessions.get(session_id)
        if session is None:
            return False

        session.status = ConversationStatus.COMPLETED
        session.updated_at = datetime.now(timezone.utc)
        return True

    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False

    def list_sessions(self) -> List[Dict]:
        """List all active sessions."""
        return [
            session.to_dict()
            for session in self._sessions.values()
            if session.status == ConversationStatus.ACTIVE
        ]


class ConversationHandler:
    """
    Handles conversation flow with LLM integration.
    """

    def __init__(
        self,
        llm_client: Optional[BaseLLMClient] = None,
        prompt_builder: Optional[PromptBuilder] = None
    ):
        """
        Initialize conversation handler.

        Args:
            llm_client: LLM client for responses
            prompt_builder: Prompt builder for formatting
        """
        self.llm_client = llm_client or create_mock_client()
        self.prompt_builder = prompt_builder or PromptBuilder()
        self.manager = ConversationManager()

    def start_conversation(
        self,
        chart_data: Optional[Dict] = None
    ) -> ConversationState:
        """
        Start a new conversation.

        Args:
            chart_data: Optional initial chart data

        Returns:
            New conversation state
        """
        return self.manager.create_session(chart_data)

    def process_message(
        self,
        session_id: str,
        user_message: str
    ) -> Optional[str]:
        """
        Process a user message and generate response.

        Args:
            session_id: Session ID
            user_message: User's message

        Returns:
            Assistant's response, or None if session not found
        """
        session = self.manager.get_session(session_id)
        if session is None:
            return None

        # Classify message type
        turn_type = self._classify_message(user_message, session)

        # Get context messages
        messages = self.manager.get_context_messages(session_id)

        # Add current user message
        messages.append(Message(
            role=MessageRole.USER,
            content=user_message
        ))

        # Generate response
        try:
            response = self.llm_client.complete(messages)
            assistant_message = response.content
        except Exception as e:
            logger.error(f"LLM error: {e}")
            assistant_message = "I apologize, but I encountered an error processing your request. Please try again."

        # Add turn to history
        self.manager.add_turn(
            session_id=session_id,
            user_message=user_message,
            assistant_message=assistant_message,
            turn_type=turn_type
        )

        return assistant_message

    def process_prediction_request(
        self,
        session_id: str,
        topic: str
    ) -> Optional[str]:
        """
        Process a prediction request.

        Args:
            session_id: Session ID
            topic: Prediction topic

        Returns:
            Prediction response
        """
        session = self.manager.get_session(session_id)
        if session is None or not session.has_chart:
            return "Please provide chart data before requesting a prediction."

        # Build prediction prompt
        prompt = self.prompt_builder.build_prediction_prompt(
            topic=topic,
            chart_data=session.context.chart_data
        )

        # Get context and add prediction prompt
        messages = self.manager.get_context_messages(session_id)
        messages.append(Message(
            role=MessageRole.USER,
            content=prompt
        ))

        # Generate response
        try:
            response = self.llm_client.complete(messages)
            assistant_message = response.content

            # Update context
            session.context.current_topic = topic
            session.context.last_prediction = assistant_message

        except Exception as e:
            logger.error(f"Prediction error: {e}")
            assistant_message = f"I encountered an error generating the {topic} prediction. Please try again."

        # Add turn
        self.manager.add_turn(
            session_id=session_id,
            user_message=f"Generate {topic} prediction",
            assistant_message=assistant_message,
            turn_type=TurnType.PREDICTION,
            metadata={"topic": topic}
        )

        return assistant_message

    def update_chart(
        self,
        session_id: str,
        chart_data: Dict
    ) -> str:
        """
        Update chart data for a session.

        Args:
            session_id: Session ID
            chart_data: New chart data

        Returns:
            Confirmation message
        """
        if self.manager.update_chart(session_id, chart_data):
            lagna = chart_data.get("lagna", "Unknown")
            return f"Chart updated successfully. Lagna: {lagna}. You can now request predictions."
        else:
            return "Session not found. Please start a new conversation."

    def _classify_message(
        self,
        message: str,
        session: ConversationState
    ) -> TurnType:
        """Classify the type of user message."""
        message_lower = message.lower()

        # Check for prediction keywords
        prediction_keywords = ["predict", "forecast", "analysis", "reading"]
        if any(kw in message_lower for kw in prediction_keywords):
            return TurnType.PREDICTION

        # Check for chart input
        if "chart" in message_lower or "birth" in message_lower:
            return TurnType.CHART_INPUT

        # Check for follow-up
        if session.turn_count > 0:
            followup_indicators = ["why", "how", "what about", "more about", "explain"]
            if any(ind in message_lower for ind in followup_indicators):
                return TurnType.FOLLOWUP

        # Check for research
        if "meaning" in message_lower or "what is" in message_lower:
            return TurnType.RESEARCH

        return TurnType.GENERAL

    def get_session_summary(self, session_id: str) -> Optional[Dict]:
        """Get summary of a session."""
        session = self.manager.get_session(session_id)
        if session is None:
            return None

        return {
            "session_id": session.session_id,
            "status": session.status.value,
            "turn_count": session.turn_count,
            "has_chart": session.has_chart,
            "current_topic": session.context.current_topic,
            "created_at": session.created_at.isoformat(),
            "duration_minutes": (
                datetime.now(timezone.utc) - session.created_at
            ).total_seconds() / 60
        }

    def end_conversation(self, session_id: str) -> bool:
        """End a conversation session."""
        return self.manager.end_session(session_id)


def create_conversation_handler(
    llm_client: Optional[BaseLLMClient] = None
) -> ConversationHandler:
    """Create a conversation handler instance."""
    return ConversationHandler(llm_client)
