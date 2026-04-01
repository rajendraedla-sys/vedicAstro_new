"""
JyotishAI - Main Application

Complete Vedic astrology prediction system integrating:
- Chart calculations (planetary positions, houses, aspects)
- Yoga detection (classical combinations)
- Divisional charts (D9, D10, etc.)
- Dasha calculations (Vimshottari)
- Research & RAG (classical texts, famous charts)
- Prediction engine (topic-specific analysis)
- LLM-powered conversations
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import logging

from config import (
    JyotishAIConfig, get_config, setup_logging,
    LLMProviderType
)

# Backend imports - using actual module structure
from backend.chart_service import compute_chart
from backend.prediction_engine import (
    PredictionEngine, PredictionRequest, PredictionTopic,
    PredictionResponse, ChartAnalyzer
)
from backend.explanation_generator import ExplanationGenerator
from backend.response_formatter import ResponseFormatter, OutputFormat
from backend.classical_texts import ClassicalTextsKB
from backend.ashtakavarga import compute_bhinnashtakavarga, compute_sarvashtakavarga, compute_full_ashtakavarga

# Research imports - with fallback
try:
    from backend.famous_charts import FamousChartsDB
except ImportError:
    FamousChartsDB = None

try:
    from backend.research_brief import ResearchBriefGenerator
except ImportError:
    ResearchBriefGenerator = None

# Agent imports
from agents.llm_client import create_llm_client, create_mock_client, LLMProvider
from agents.prompts import PromptBuilder
from agents.conversation import ConversationHandler
from agents.orchestrator import AgentOrchestrator, process_jyotish_query


logger = logging.getLogger(__name__)


@dataclass
class BirthData:
    """Birth data for chart calculation."""
    year: int
    month: int
    day: int
    hour: int
    minute: int
    second: int = 0
    latitude: float = 0.0
    longitude: float = 0.0
    timezone: float = 0.0
    place: str = ""
    name: Optional[str] = None

    def to_date_string(self) -> str:
        """Convert to date string format."""
        return f"{self.year}-{self.month:02d}-{self.day:02d}"

    def to_time_string(self) -> str:
        """Convert to time string format."""
        return f"{self.hour:02d}:{self.minute:02d}"

    def to_place_string(self) -> str:
        """Convert to place string or coordinates."""
        if self.place:
            return self.place
        return f"{self.latitude},{self.longitude}"


@dataclass
class ChartData:
    """Wrapper for chart data dictionary."""
    data: Dict

    @property
    def lagna(self) -> str:
        return self.data.get("lagna", "Unknown")

    @property
    def planets(self) -> Dict:
        return self.data.get("planets", {})

    @property
    def houses(self) -> Dict:
        return self.data.get("houses", {})

    def to_dict(self) -> Dict:
        return self.data


@dataclass
class AnalysisResult:
    """Complete analysis result."""
    chart: Dict
    yogas: List[Dict]
    divisional_charts: Dict[str, Dict]
    dasha: Dict
    ashtakavarga: Dict
    predictions: Dict[str, Any]
    research_context: Dict
    metadata: Dict = field(default_factory=dict)


class JyotishAI:
    """
    Main JyotishAI application class.

    Provides a unified interface for all Vedic astrology operations.
    """

    def __init__(self, config: Optional[JyotishAIConfig] = None):
        """
        Initialize JyotishAI application.

        Args:
            config: Optional configuration (uses global config if not provided)
        """
        self.config = config or get_config()
        setup_logging(self.config.logging)

        # Initialize components
        self._init_research()
        self._init_prediction()
        self._init_agents()

        logger.info(f"JyotishAI initialized in {self.config.environment.value} mode")

    def _init_research(self):
        """Initialize research components."""
        self.classical_kb = ClassicalTextsKB()
        self.famous_charts_db = FamousChartsDB() if FamousChartsDB else None
        self.research_brief = ResearchBriefGenerator() if ResearchBriefGenerator else None

    def _init_prediction(self):
        """Initialize prediction components."""
        self.prediction_engine = PredictionEngine()
        self.explanation_generator = ExplanationGenerator()
        self.response_formatter = ResponseFormatter()
        self.chart_analyzer = ChartAnalyzer()

    def _init_agents(self):
        """Initialize agent components."""
        # Create LLM client based on config
        if self.config.llm.provider == LLMProviderType.MOCK:
            self.llm_client = create_mock_client()
        else:
            self.llm_client = create_llm_client(
                provider=self.config.llm.provider.value,
                api_key=self.config.llm.api_key,
                model=self.config.llm.model,
                temperature=self.config.llm.temperature,
                max_tokens=self.config.llm.max_tokens
            )

        self.prompt_builder = PromptBuilder()
        self.conversation_handler = ConversationHandler(self.llm_client)
        self.orchestrator = AgentOrchestrator(self.llm_client)

    # =========================================================================
    # Chart Calculation Methods
    # =========================================================================

    def calculate_chart(self, birth_data: BirthData) -> ChartData:
        """
        Calculate complete birth chart.

        Args:
            birth_data: Birth details

        Returns:
            ChartData object wrapping the chart dictionary
        """
        chart_dict = compute_chart(
            dob=birth_data.to_date_string(),
            tob=birth_data.to_time_string(),
            pob=birth_data.to_place_string()
        )
        logger.info(f"Calculated chart with lagna: {chart_dict.get('lagna', 'Unknown')}")
        return ChartData(data=chart_dict)

    def get_chart_data(self, birth_data: BirthData) -> Dict:
        """
        Get chart data as dictionary.

        Args:
            birth_data: Birth details

        Returns:
            Chart data dictionary
        """
        chart = self.calculate_chart(birth_data)
        return chart.to_dict()

    # =========================================================================
    # Yoga Analysis Methods
    # =========================================================================

    def detect_yogas(self, chart: ChartData) -> List[Dict]:
        """
        Detect yogas in the chart.

        Args:
            chart: Calculated chart

        Returns:
            List of detected yogas
        """
        chart_data = chart.to_dict() if isinstance(chart, ChartData) else chart

        # Yogas are already computed in chart_service.compute_chart
        yogas = chart_data.get("yogas", [])
        logger.info(f"Detected {len(yogas)} yogas")
        return yogas

    # =========================================================================
    # Divisional Chart Methods
    # =========================================================================

    def calculate_divisional_charts(
        self,
        chart: ChartData,
        divisions: Optional[List[int]] = None
    ) -> Dict[str, Dict]:
        """
        Calculate divisional charts.

        Args:
            chart: Birth chart
            divisions: List of divisions (default: [9, 10, 12])

        Returns:
            Dictionary of divisional charts
        """
        if not self.config.features.enable_divisional_charts:
            return {}

        chart_data = chart.to_dict() if isinstance(chart, ChartData) else chart

        # Get divisional data if available in chart
        divisional = chart_data.get("divisional_charts", {})
        if divisional:
            return divisional

        # Otherwise return what we have
        return {
            "D9": chart_data.get("navamsa", {}),
            "D10": chart_data.get("dashamsa", {})
        }

    # =========================================================================
    # Dasha Methods
    # =========================================================================

    def calculate_dasha(self, chart: ChartData) -> Dict:
        """
        Calculate Vimshottari Dasha.

        Args:
            chart: Birth chart

        Returns:
            Dasha information
        """
        chart_data = chart.to_dict() if isinstance(chart, ChartData) else chart

        # Get dasha from chart data
        dasha = chart_data.get("dasha", {})

        return {
            "current_mahadasha": dasha.get("mahadasha", dasha.get("current_mahadasha", "Unknown")),
            "current_antardasha": dasha.get("antardasha", dasha.get("current_antardasha", "Unknown")),
            "balance": dasha.get("balance"),
            "periods": dasha.get("periods", [])
        }

    # =========================================================================
    # Ashtakavarga Methods
    # =========================================================================

    def calculate_ashtakavarga(self, chart: ChartData) -> Dict:
        """
        Calculate Ashtakavarga.

        Args:
            chart: Birth chart

        Returns:
            Ashtakavarga data
        """
        if not self.config.features.enable_ashtakavarga:
            return {}

        chart_data = chart.to_dict() if isinstance(chart, ChartData) else chart
        planets = chart_data.get("planets", {})
        lagna = chart_data.get("lagna", "Aries")

        try:
            return compute_full_ashtakavarga(planets, lagna)
        except Exception as e:
            logger.warning(f"Ashtakavarga calculation failed: {e}")
            return {}

    # =========================================================================
    # Complete Analysis
    # =========================================================================

    def analyze(
        self,
        birth_data: BirthData,
        topics: Optional[List[str]] = None,
        include_research: bool = True
    ) -> AnalysisResult:
        """
        Perform complete chart analysis.

        Args:
            birth_data: Birth details
            topics: Prediction topics (default: ["general"])
            include_research: Whether to include research context

        Returns:
            Complete AnalysisResult
        """
        if topics is None:
            topics = ["general"]

        # Calculate chart
        chart = self.calculate_chart(birth_data)
        chart_data = chart.to_dict()

        # Detect yogas
        yogas = self.detect_yogas(chart)
        chart_data["yogas"] = yogas

        # Calculate divisional charts
        divisional = {}
        if self.config.features.enable_divisional_charts:
            divisional = self.calculate_divisional_charts(chart)

        # Calculate dasha
        dasha = {}
        if self.config.features.enable_dasha_predictions:
            dasha = self.calculate_dasha(chart)
            chart_data["dasha"] = dasha

        # Calculate ashtakavarga
        ashtakavarga = {}
        if self.config.features.enable_ashtakavarga:
            ashtakavarga = self.calculate_ashtakavarga(chart)

        # Get research context
        research_context = {}
        if include_research:
            research_context = self._get_research_context(chart_data)

        # Generate predictions
        predictions = self._generate_predictions(chart_data, topics)

        return AnalysisResult(
            chart=chart_data,
            yogas=yogas,
            divisional_charts=divisional,
            dasha=dasha,
            ashtakavarga=ashtakavarga,
            predictions=predictions,
            research_context=research_context,
            metadata={
                "generated_at": datetime.now().isoformat(),
                "name": birth_data.name,
                "topics_analyzed": topics
            }
        )

    def _get_research_context(self, chart_data: Dict) -> Dict:
        """Get research context for the chart."""
        context = {}

        # Get relevant yoga information
        yogas = chart_data.get("yogas", [])
        if yogas:
            yoga_names = [y.get("name") for y in yogas[:5] if isinstance(y, dict)]
            context["yogas_info"] = []
            for name in yoga_names:
                if name:
                    info = self.classical_kb.get_yoga(name)
                    if info:
                        context["yogas_info"].append(info)

        # Find similar famous charts
        if self.config.features.enable_chart_comparison and self.famous_charts_db:
            try:
                similar = self.famous_charts_db.find_similar(chart_data)
                context["similar_charts"] = similar[:3] if similar else []
            except Exception as e:
                logger.warning(f"Famous chart comparison failed: {e}")
                context["similar_charts"] = []

        return context

    def _generate_predictions(
        self,
        chart_data: Dict,
        topics: List[str]
    ) -> Dict[str, Any]:
        """Generate predictions for specified topics."""
        predictions = {}

        for topic in topics:
            try:
                topic_enum = PredictionTopic(topic)
            except ValueError:
                topic_enum = PredictionTopic.GENERAL

            request = PredictionRequest(
                chart_data=chart_data,
                topic=topic_enum
            )

            try:
                response = self.prediction_engine.predict(request)
                # PredictionResponse has a list of PredictionResult
                if response.predictions:
                    pred_result = response.predictions[0]
                    predictions[topic] = {
                        "summary": pred_result.summary,
                        "factors": [f.to_dict() if hasattr(f, 'to_dict') else f for f in pred_result.factors],
                        "confidence": pred_result.confidence,
                        "recommendations": pred_result.suggestions
                    }
                else:
                    predictions[topic] = {
                        "summary": f"Analysis for {topic}",
                        "factors": [],
                        "confidence": response.overall_confidence,
                        "recommendations": []
                    }
            except Exception as e:
                logger.warning(f"Prediction for {topic} failed: {e}")
                predictions[topic] = {
                    "summary": f"Analysis for {topic}",
                    "factors": [],
                    "confidence": 0.5,
                    "recommendations": []
                }

        return predictions

    # =========================================================================
    # Conversation Methods
    # =========================================================================

    def start_session(
        self,
        birth_data: Optional[BirthData] = None
    ) -> str:
        """
        Start a conversation session.

        Args:
            birth_data: Optional birth data for context

        Returns:
            Session ID
        """
        chart_data = None
        if birth_data:
            chart_data = self.get_chart_data(birth_data)

        session_id = self.orchestrator.start_session(chart_data)
        logger.info(f"Started session: {session_id}")
        return session_id

    def chat(
        self,
        message: str,
        session_id: Optional[str] = None,
        chart_data: Optional[Dict] = None
    ) -> str:
        """
        Process a chat message.

        Args:
            message: User message
            session_id: Optional session ID
            chart_data: Optional chart data

        Returns:
            Response text
        """
        if session_id:
            response = self.orchestrator.process_in_session(session_id, message)
        else:
            response = self.orchestrator.process_query(message, chart_data)

        return response.final_response

    def ask(
        self,
        question: str,
        birth_data: Optional[BirthData] = None
    ) -> str:
        """
        Ask a single question about a chart.

        Args:
            question: Question to ask
            birth_data: Optional birth data

        Returns:
            Response text
        """
        chart_data = None
        if birth_data:
            chart_data = self.get_chart_data(birth_data)

        response = process_jyotish_query(question, chart_data)
        return response.final_response

    # =========================================================================
    # Research Methods
    # =========================================================================

    def search_classical_texts(
        self,
        query: str,
        category: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict]:
        """
        Search classical texts.

        Args:
            query: Search query
            category: Optional category filter
            limit: Maximum results

        Returns:
            Search results
        """
        results = self.classical_kb.search_by_keyword(query, category=category)
        return results[:limit]

    def get_yoga_info(self, yoga_name: str) -> Optional[Dict]:
        """
        Get information about a yoga.

        Args:
            yoga_name: Name of the yoga

        Returns:
            Yoga information or None
        """
        return self.classical_kb.get_yoga(yoga_name)

    def find_similar_charts(
        self,
        chart_data: Dict,
        limit: int = 5
    ) -> List[Dict]:
        """
        Find similar famous charts.

        Args:
            chart_data: Chart to compare
            limit: Maximum results

        Returns:
            Similar charts
        """
        if not self.famous_charts_db:
            return []

        try:
            results = self.famous_charts_db.find_similar(chart_data)
            return results[:limit] if results else []
        except Exception:
            return []

    # =========================================================================
    # Output Formatting Methods
    # =========================================================================

    def format_analysis(
        self,
        result: AnalysisResult,
        format: str = "markdown"
    ) -> str:
        """
        Format analysis result.

        Args:
            result: Analysis result
            format: Output format (markdown, json, html, plain)

        Returns:
            Formatted output
        """
        import json as json_module

        # Create a combined data structure
        data = {
            "chart": result.chart,
            "yogas": result.yogas,
            "divisional_charts": result.divisional_charts,
            "dasha": result.dasha,
            "predictions": result.predictions,
            "metadata": result.metadata
        }

        if format == "json":
            return json_module.dumps(data, indent=2, default=str)

        elif format == "markdown":
            lines = []
            lines.append(f"# Chart Analysis")
            lines.append(f"\n## Lagna: {data['chart'].get('lagna', 'Unknown')}")

            # Planets
            if data['chart'].get('planets'):
                lines.append("\n## Planetary Positions")
                for planet, info in data['chart']['planets'].items():
                    if isinstance(info, dict):
                        sign = info.get('sign', '')
                        house = info.get('house', '')
                        lines.append(f"- **{planet}**: {sign} (House {house})")

            # Yogas
            if data['yogas']:
                lines.append("\n## Yogas")
                for yoga in data['yogas'][:5]:
                    if isinstance(yoga, dict):
                        lines.append(f"- {yoga.get('name', 'Unknown')} ({yoga.get('strength', 'moderate')})")

            # Predictions
            if data['predictions']:
                lines.append("\n## Predictions")
                for topic, pred in data['predictions'].items():
                    lines.append(f"\n### {topic.title()}")
                    if isinstance(pred, dict):
                        if pred.get('summary'):
                            lines.append(f"{pred['summary']}")

            return "\n".join(lines)

        elif format == "html":
            return f"<html><body><pre>{json_module.dumps(data, indent=2, default=str)}</pre></body></html>"

        else:  # plain
            lines = []
            lines.append(f"Chart Analysis")
            lines.append(f"Lagna: {data['chart'].get('lagna', 'Unknown')}")
            if data['yogas']:
                yoga_names = [y.get('name', '') for y in data['yogas'][:3] if isinstance(y, dict)]
                lines.append(f"Yogas: {', '.join(yoga_names)}")
            return "\n".join(lines)

    # =========================================================================
    # Utility Methods
    # =========================================================================

    def get_stats(self) -> Dict:
        """Get application statistics."""
        return {
            "environment": self.config.environment.value,
            "llm_provider": self.config.llm.provider.value,
            "llm_stats": self.llm_client.get_stats(),
            "features": {
                "streaming": self.config.features.enable_streaming,
                "web_search": self.config.features.enable_web_search,
                "chart_comparison": self.config.features.enable_chart_comparison
            }
        }


# =============================================================================
# Convenience Functions
# =============================================================================

def create_app(config: Optional[JyotishAIConfig] = None) -> JyotishAI:
    """Create a JyotishAI application instance."""
    return JyotishAI(config)


def quick_analysis(
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int,
    latitude: float = 0.0,
    longitude: float = 0.0,
    timezone: float = 0.0,
    place: str = ""
) -> AnalysisResult:
    """
    Perform a quick analysis with minimal setup.

    Args:
        year, month, day, hour, minute: Birth time
        latitude, longitude: Birth location
        timezone: Timezone offset
        place: Place name

    Returns:
        AnalysisResult
    """
    app = JyotishAI()
    birth_data = BirthData(
        year=year,
        month=month,
        day=day,
        hour=hour,
        minute=minute,
        latitude=latitude,
        longitude=longitude,
        timezone=timezone,
        place=place
    )
    return app.analyze(birth_data)


def quick_question(
    question: str,
    birth_data: Optional[Dict] = None
) -> str:
    """
    Ask a quick question.

    Args:
        question: Question to ask
        birth_data: Optional birth data dict

    Returns:
        Response text
    """
    app = JyotishAI()

    if birth_data:
        bd = BirthData(**birth_data)
        return app.ask(question, bd)

    return app.ask(question)
