"""
Agent Orchestrator

Orchestrates complex Jyotish queries through:
- Query intent classification
- Multi-step reasoning chains
- Tool/function integration
- Research + Prediction pipelines
- Error recovery strategies
"""

from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import logging
import json

from .llm_client import (
    BaseLLMClient, Message, MessageRole, LLMResponse,
    create_mock_client
)
from .prompts import PromptBuilder
from .conversation import ConversationHandler, ConversationState


logger = logging.getLogger(__name__)


class QueryIntent(Enum):
    """Classified intent of a user query."""
    PREDICTION = "prediction"
    RESEARCH = "research"
    COMPARISON = "comparison"
    TIMING = "timing"
    EXPLANATION = "explanation"
    CLARIFICATION = "clarification"
    CHART_INPUT = "chart_input"
    GENERAL_CHAT = "general_chat"
    UNKNOWN = "unknown"


class ActionType(Enum):
    """Types of actions the agent can take."""
    GENERATE_PREDICTION = "generate_prediction"
    SEARCH_CLASSICAL = "search_classical"
    COMPARE_CHARTS = "compare_charts"
    ANALYZE_TIMING = "analyze_timing"
    EXPLAIN_CONCEPT = "explain_concept"
    ASK_CLARIFICATION = "ask_clarification"
    PROVIDE_RESPONSE = "provide_response"


@dataclass
class QueryAnalysis:
    """Analysis of a user query."""
    original_query: str
    intent: QueryIntent
    topic: Optional[str] = None
    entities: Dict = field(default_factory=dict)
    requires_chart: bool = False
    confidence: float = 0.0


@dataclass
class AgentAction:
    """An action to be executed."""
    action_type: ActionType
    parameters: Dict
    priority: int = 0
    depends_on: Optional[str] = None


@dataclass
class ActionResult:
    """Result of an action execution."""
    action_type: ActionType
    success: bool
    data: Any
    error: Optional[str] = None
    execution_time_ms: float = 0


@dataclass
class OrchestratorResponse:
    """Complete response from the orchestrator."""
    query: str
    intent: QueryIntent
    actions_taken: List[ActionResult]
    final_response: str
    sources_used: List[str]
    confidence: float
    metadata: Dict = field(default_factory=dict)


class IntentClassifier:
    """Classifies user query intent."""

    def __init__(self):
        """Initialize intent classifier."""
        # Keywords for each intent
        self.intent_keywords = {
            QueryIntent.PREDICTION: [
                "predict", "forecast", "future", "will", "going to",
                "prospects", "outlook", "analysis"
            ],
            QueryIntent.RESEARCH: [
                "what is", "explain", "meaning of", "define", "describe",
                "tell me about", "information on"
            ],
            QueryIntent.COMPARISON: [
                "compare", "similar to", "like", "match", "famous chart",
                "historical"
            ],
            QueryIntent.TIMING: [
                "when", "timing", "period", "dasha", "transit",
                "favorable time", "best time"
            ],
            QueryIntent.EXPLANATION: [
                "why", "how does", "reason", "because", "understand",
                "clarify"
            ],
            QueryIntent.CHART_INPUT: [
                "my chart", "birth details", "born on", "birth time",
                "ascendant is", "lagna is"
            ]
        }

        # Topic keywords
        self.topic_keywords = {
            "career": ["career", "job", "work", "profession", "business", "10th house"],
            "relationship": ["relationship", "marriage", "spouse", "partner", "love", "7th house"],
            "wealth": ["wealth", "money", "finance", "income", "prosperity", "2nd house"],
            "health": ["health", "illness", "vitality", "body", "6th house"],
            "education": ["education", "study", "learning", "school", "university"],
            "spiritual": ["spiritual", "moksha", "enlightenment", "meditation"],
            "children": ["children", "offspring", "pregnancy", "5th house"],
            "travel": ["travel", "foreign", "abroad", "relocation", "9th house"]
        }

    def classify(self, query: str) -> QueryAnalysis:
        """
        Classify a user query.

        Args:
            query: User's query text

        Returns:
            QueryAnalysis with intent and extracted info
        """
        query_lower = query.lower()

        # Detect intent
        intent = QueryIntent.UNKNOWN
        max_matches = 0

        for intent_type, keywords in self.intent_keywords.items():
            matches = sum(1 for kw in keywords if kw in query_lower)
            if matches > max_matches:
                max_matches = matches
                intent = intent_type

        # Default to general chat if no strong signal
        if max_matches == 0:
            intent = QueryIntent.GENERAL_CHAT

        # Extract topic
        topic = None
        for topic_name, keywords in self.topic_keywords.items():
            if any(kw in query_lower for kw in keywords):
                topic = topic_name
                break

        # Determine if chart is required
        requires_chart = intent in [
            QueryIntent.PREDICTION,
            QueryIntent.TIMING,
            QueryIntent.COMPARISON
        ]

        # Calculate confidence
        confidence = min(0.9, 0.3 + (max_matches * 0.2))

        return QueryAnalysis(
            original_query=query,
            intent=intent,
            topic=topic,
            entities=self._extract_entities(query),
            requires_chart=requires_chart,
            confidence=confidence
        )

    def _extract_entities(self, query: str) -> Dict:
        """Extract entities from query."""
        entities = {}
        query_lower = query.lower()

        # Extract planets mentioned
        planets = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
        mentioned_planets = [p for p in planets if p in query_lower]
        if mentioned_planets:
            entities["planets"] = mentioned_planets

        # Extract signs mentioned
        signs = ["aries", "taurus", "gemini", "cancer", "leo", "virgo",
                 "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces"]
        mentioned_signs = [s for s in signs if s in query_lower]
        if mentioned_signs:
            entities["signs"] = mentioned_signs

        # Extract houses mentioned
        import re
        house_matches = re.findall(r'(\d+)(?:st|nd|rd|th)?\s*house', query_lower)
        if house_matches:
            entities["houses"] = [int(h) for h in house_matches]

        return entities


class ActionPlanner:
    """Plans actions based on query analysis."""

    def __init__(self):
        """Initialize action planner."""
        self.action_templates = {
            QueryIntent.PREDICTION: [
                AgentAction(
                    action_type=ActionType.GENERATE_PREDICTION,
                    parameters={"include_timing": True},
                    priority=1
                )
            ],
            QueryIntent.RESEARCH: [
                AgentAction(
                    action_type=ActionType.SEARCH_CLASSICAL,
                    parameters={"max_results": 5},
                    priority=1
                ),
                AgentAction(
                    action_type=ActionType.EXPLAIN_CONCEPT,
                    parameters={},
                    priority=2
                )
            ],
            QueryIntent.COMPARISON: [
                AgentAction(
                    action_type=ActionType.COMPARE_CHARTS,
                    parameters={"max_matches": 5},
                    priority=1
                )
            ],
            QueryIntent.TIMING: [
                AgentAction(
                    action_type=ActionType.ANALYZE_TIMING,
                    parameters={},
                    priority=1
                )
            ],
            QueryIntent.EXPLANATION: [
                AgentAction(
                    action_type=ActionType.EXPLAIN_CONCEPT,
                    parameters={},
                    priority=1
                )
            ]
        }

    def plan(
        self,
        analysis: QueryAnalysis,
        has_chart: bool = False
    ) -> List[AgentAction]:
        """
        Create action plan for query.

        Args:
            analysis: Query analysis
            has_chart: Whether chart data is available

        Returns:
            List of actions to execute
        """
        actions = []

        # Check if chart is required but not available
        if analysis.requires_chart and not has_chart:
            actions.append(AgentAction(
                action_type=ActionType.ASK_CLARIFICATION,
                parameters={
                    "message": "Please provide your birth chart details to proceed with this analysis."
                },
                priority=0
            ))
            return actions

        # Get template actions for intent
        template_actions = self.action_templates.get(analysis.intent, [])

        for template in template_actions:
            action = AgentAction(
                action_type=template.action_type,
                parameters={
                    **template.parameters,
                    "topic": analysis.topic,
                    "query": analysis.original_query,
                    "entities": analysis.entities
                },
                priority=template.priority
            )
            actions.append(action)

        # Default to providing a response if no specific actions
        if not actions:
            actions.append(AgentAction(
                action_type=ActionType.PROVIDE_RESPONSE,
                parameters={"query": analysis.original_query},
                priority=1
            ))

        # Sort by priority
        actions.sort(key=lambda a: a.priority)

        return actions


class ActionExecutor:
    """Executes planned actions."""

    def __init__(
        self,
        llm_client: Optional[BaseLLMClient] = None,
        prompt_builder: Optional[PromptBuilder] = None
    ):
        """
        Initialize action executor.

        Args:
            llm_client: LLM client for generation
            prompt_builder: Prompt builder
        """
        self.llm_client = llm_client or create_mock_client()
        self.prompt_builder = prompt_builder or PromptBuilder()

        # Action handlers
        self._handlers: Dict[ActionType, Callable] = {
            ActionType.GENERATE_PREDICTION: self._handle_prediction,
            ActionType.SEARCH_CLASSICAL: self._handle_search,
            ActionType.COMPARE_CHARTS: self._handle_comparison,
            ActionType.ANALYZE_TIMING: self._handle_timing,
            ActionType.EXPLAIN_CONCEPT: self._handle_explanation,
            ActionType.ASK_CLARIFICATION: self._handle_clarification,
            ActionType.PROVIDE_RESPONSE: self._handle_response
        }

    def execute(
        self,
        action: AgentAction,
        context: Dict
    ) -> ActionResult:
        """
        Execute an action.

        Args:
            action: Action to execute
            context: Execution context (chart data, etc.)

        Returns:
            ActionResult
        """
        import time
        start_time = time.time()

        handler = self._handlers.get(action.action_type)
        if handler is None:
            return ActionResult(
                action_type=action.action_type,
                success=False,
                data=None,
                error=f"No handler for action: {action.action_type}"
            )

        try:
            result_data = handler(action.parameters, context)
            execution_time = (time.time() - start_time) * 1000

            return ActionResult(
                action_type=action.action_type,
                success=True,
                data=result_data,
                execution_time_ms=execution_time
            )

        except Exception as e:
            logger.error(f"Action execution error: {e}")
            return ActionResult(
                action_type=action.action_type,
                success=False,
                data=None,
                error=str(e)
            )

    def _handle_prediction(self, params: Dict, context: Dict) -> str:
        """Handle prediction generation."""
        chart_data = context.get("chart_data", {})
        topic = params.get("topic", "general")

        prompt = self.prompt_builder.build_prediction_prompt(
            topic=topic,
            chart_data=chart_data
        )

        messages = [
            Message(
                role=MessageRole.SYSTEM,
                content=self.prompt_builder.get_system_prompt("prediction")
            ),
            Message(role=MessageRole.USER, content=prompt)
        ]

        response = self.llm_client.complete(messages)
        return response.content

    def _handle_search(self, params: Dict, context: Dict) -> Dict:
        """Handle classical text search."""
        query = params.get("query", "")
        topic = params.get("topic")

        # Import search functionality
        try:
            from backend.classical_texts import ClassicalTextsKB
            kb = ClassicalTextsKB()
            results = kb.search_by_keyword(query, category=topic)
            return {"results": results[:params.get("max_results", 5)]}
        except ImportError:
            return {"results": [], "error": "Classical texts KB not available"}

    def _handle_comparison(self, params: Dict, context: Dict) -> Dict:
        """Handle chart comparison."""
        chart_data = context.get("chart_data", {})

        try:
            from backend.research_integration import ResearchIntegration
            integration = ResearchIntegration()
            comparisons = integration.compare_with_famous(chart_data)
            return {
                "comparisons": [
                    {
                        "name": c.famous_chart_name,
                        "similarities": c.similarities,
                        "relevance": c.relevance_score
                    }
                    for c in comparisons[:params.get("max_matches", 5)]
                ]
            }
        except ImportError:
            return {"comparisons": [], "error": "Research integration not available"}

    def _handle_timing(self, params: Dict, context: Dict) -> str:
        """Handle timing analysis."""
        chart_data = context.get("chart_data", {})

        prompt = self.prompt_builder.build_prediction_prompt(
            topic="timing",
            chart_data=chart_data
        )

        messages = [
            Message(
                role=MessageRole.SYSTEM,
                content=self.prompt_builder.get_system_prompt("prediction")
            ),
            Message(role=MessageRole.USER, content=prompt)
        ]

        response = self.llm_client.complete(messages)
        return response.content

    def _handle_explanation(self, params: Dict, context: Dict) -> str:
        """Handle concept explanation."""
        query = params.get("query", "")
        entities = params.get("entities", {})

        # Build explanation prompt
        prompt = f"Please explain the following Jyotish concept or query:\n\n{query}"

        if entities.get("planets"):
            prompt += f"\n\nRelevant planets: {', '.join(entities['planets'])}"
        if entities.get("signs"):
            prompt += f"\n\nRelevant signs: {', '.join(entities['signs'])}"

        messages = [
            Message(
                role=MessageRole.SYSTEM,
                content=self.prompt_builder.get_system_prompt("research")
            ),
            Message(role=MessageRole.USER, content=prompt)
        ]

        response = self.llm_client.complete(messages)
        return response.content

    def _handle_clarification(self, params: Dict, context: Dict) -> str:
        """Handle clarification request."""
        return params.get("message", "Could you please provide more details?")

    def _handle_response(self, params: Dict, context: Dict) -> str:
        """Handle general response."""
        query = params.get("query", "")

        messages = [
            Message(
                role=MessageRole.SYSTEM,
                content=self.prompt_builder.get_system_prompt("expert")
            ),
            Message(role=MessageRole.USER, content=query)
        ]

        response = self.llm_client.complete(messages)
        return response.content


class AgentOrchestrator:
    """
    Main orchestrator for Jyotish agent.

    Coordinates query understanding, planning, and execution.
    """

    def __init__(
        self,
        llm_client: Optional[BaseLLMClient] = None
    ):
        """
        Initialize orchestrator.

        Args:
            llm_client: LLM client for generation
        """
        self.llm_client = llm_client or create_mock_client()
        self.classifier = IntentClassifier()
        self.planner = ActionPlanner()
        self.executor = ActionExecutor(llm_client)
        self.conversation_handler = ConversationHandler(llm_client)

    def process_query(
        self,
        query: str,
        chart_data: Optional[Dict] = None,
        session_id: Optional[str] = None
    ) -> OrchestratorResponse:
        """
        Process a user query end-to-end.

        Args:
            query: User's query
            chart_data: Optional chart data
            session_id: Optional session for context

        Returns:
            OrchestratorResponse with results
        """
        # 1. Classify intent
        analysis = self.classifier.classify(query)
        logger.info(f"Classified intent: {analysis.intent.value}, topic: {analysis.topic}")

        # 2. Plan actions
        has_chart = chart_data is not None
        actions = self.planner.plan(analysis, has_chart)
        logger.info(f"Planned {len(actions)} actions")

        # 3. Execute actions
        context = {
            "chart_data": chart_data or {},
            "session_id": session_id
        }

        results = []
        sources = []

        for action in actions:
            result = self.executor.execute(action, context)
            results.append(result)

            if result.success:
                sources.append(action.action_type.value)

        # 4. Synthesize final response
        final_response = self._synthesize_response(analysis, results)

        # 5. Calculate confidence
        successful = sum(1 for r in results if r.success)
        confidence = successful / len(results) if results else 0.5

        return OrchestratorResponse(
            query=query,
            intent=analysis.intent,
            actions_taken=results,
            final_response=final_response,
            sources_used=sources,
            confidence=confidence,
            metadata={
                "topic": analysis.topic,
                "entities": analysis.entities
            }
        )

    def _synthesize_response(
        self,
        analysis: QueryAnalysis,
        results: List[ActionResult]
    ) -> str:
        """Synthesize final response from action results."""
        responses = []

        for result in results:
            if result.success and result.data:
                if isinstance(result.data, str):
                    responses.append(result.data)
                elif isinstance(result.data, dict):
                    # Format dict results
                    if "results" in result.data:
                        items = result.data["results"]
                        if items:
                            responses.append(
                                f"Found {len(items)} relevant references."
                            )
                    if "comparisons" in result.data:
                        comps = result.data["comparisons"]
                        if comps:
                            names = [c["name"] for c in comps[:3]]
                            responses.append(
                                f"Similar charts: {', '.join(names)}"
                            )

        if not responses:
            return "I apologize, but I couldn't process your request. Please try rephrasing or provide more details."

        return "\n\n".join(responses)

    def start_session(
        self,
        chart_data: Optional[Dict] = None
    ) -> str:
        """Start a new conversation session."""
        state = self.conversation_handler.start_conversation(chart_data)
        return state.session_id

    def process_in_session(
        self,
        session_id: str,
        query: str
    ) -> OrchestratorResponse:
        """Process query within an existing session."""
        session = self.conversation_handler.manager.get_session(session_id)
        chart_data = session.context.chart_data if session else None

        return self.process_query(query, chart_data, session_id)


def create_orchestrator(
    llm_client: Optional[BaseLLMClient] = None
) -> AgentOrchestrator:
    """Create an orchestrator instance."""
    return AgentOrchestrator(llm_client)


def process_jyotish_query(
    query: str,
    chart_data: Optional[Dict] = None
) -> OrchestratorResponse:
    """
    Convenience function to process a Jyotish query.

    Args:
        query: User's query
        chart_data: Optional chart data

    Returns:
        OrchestratorResponse
    """
    orchestrator = AgentOrchestrator()
    return orchestrator.process_query(query, chart_data)
