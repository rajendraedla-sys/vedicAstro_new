"""
Prediction Engine Core

Orchestrates all JyotishAI components to generate predictions:
- Timing analysis (Dasha, Transit, Ashtakavarga)
- Pattern matching (Nadi search, Famous charts)
- Research synthesis (RAG, Classical texts)
- Confidence scoring and calibration

This is the main entry point for prediction generation.
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from enum import Enum
import math
import logging

logger = logging.getLogger(__name__)

# Import 6-layer timing engine
try:
    from backend.timing_engine import TimingEngine as SixLayerTimingEngine
    from backend.timing_engine import TimingWindow as TimingEngineWindow
    TIMING_ENGINE_AVAILABLE = True
except ImportError:
    TIMING_ENGINE_AVAILABLE = False
    SixLayerTimingEngine = None


class PredictionTopic(Enum):
    """Topics for prediction."""
    CAREER = "career"
    RELATIONSHIP = "relationship"
    WEALTH = "wealth"
    HEALTH = "health"
    EDUCATION = "education"
    SPIRITUAL = "spiritual"
    CHILDREN = "children"
    TRAVEL = "travel"
    TIMING = "timing"
    GENERAL = "general"


class ConfidenceLevel(Enum):
    """Confidence level categories."""
    VERY_HIGH = "very_high"  # >= 0.85
    HIGH = "high"            # >= 0.70
    MODERATE = "moderate"    # >= 0.55
    LOW = "low"              # >= 0.40
    VERY_LOW = "very_low"    # < 0.40


class PredictionTimeframe(Enum):
    """Timeframe for predictions."""
    IMMEDIATE = "immediate"      # Next 1-3 months
    SHORT_TERM = "short_term"    # 3-12 months
    MEDIUM_TERM = "medium_term"  # 1-3 years
    LONG_TERM = "long_term"      # 3-10 years
    LIFETIME = "lifetime"        # Overall life patterns


@dataclass
class PredictionRequest:
    """Request for a prediction."""
    chart_data: Dict
    topic: PredictionTopic
    timeframe: PredictionTimeframe = PredictionTimeframe.MEDIUM_TERM
    current_date: Optional[datetime] = None
    specific_query: Optional[str] = None
    include_timing: bool = True
    include_remedies: bool = False
    detail_level: str = "standard"  # "brief", "standard", "detailed"

    def __post_init__(self):
        if self.current_date is None:
            self.current_date = datetime.now(timezone.utc)


@dataclass
class PredictionFactor:
    """A factor contributing to the prediction."""
    name: str
    category: str  # "planetary", "house", "yoga", "dasha", "transit", "pattern"
    influence: str  # "positive", "negative", "neutral", "mixed"
    strength: float  # 0-1
    description: str
    source: str  # Where this factor comes from


@dataclass
class TimingWindow:
    """A timing window for prediction."""
    start_date: datetime
    end_date: datetime
    intensity: float  # 0-1
    description: str
    triggers: List[str]


@dataclass
class PredictionResult:
    """A single prediction result."""
    topic: str
    summary: str
    detailed_analysis: str
    factors: List[PredictionFactor]
    timing_windows: List[TimingWindow]
    confidence: float
    confidence_level: ConfidenceLevel
    warnings: List[str]
    suggestions: List[str]


@dataclass
class PredictionResponse:
    """Complete prediction response."""
    request_id: str
    generated_at: str
    chart_summary: Dict
    predictions: List[PredictionResult]
    overall_confidence: float
    sources_used: List[str]
    metadata: Dict = field(default_factory=dict)


class ConfidenceCalculator:
    """Calculates and calibrates confidence scores."""

    def __init__(self):
        """Initialize confidence calculator."""
        # Weights for different evidence types
        self.weights = {
            "classical_text": 0.25,
            "yoga_pattern": 0.20,
            "dasha_transit": 0.20,
            "nadi_pattern": 0.15,
            "famous_chart": 0.10,
            "web_source": 0.05,
            "degree_precision": 0.05
        }

    def calculate(
        self,
        evidence_scores: Dict[str, float],
        sample_size: int = 0,
        agreement_factor: float = 1.0
    ) -> Tuple[float, ConfidenceLevel]:
        """
        Calculate overall confidence score.

        Args:
            evidence_scores: Dict of evidence type to score (0-1)
            sample_size: Number of similar charts found
            agreement_factor: How much evidence agrees (0-1)

        Returns:
            Tuple of (confidence score, confidence level)
        """
        # Calculate weighted sum
        weighted_sum = 0.0
        total_weight = 0.0

        for evidence_type, score in evidence_scores.items():
            weight = self.weights.get(evidence_type, 0.05)
            weighted_sum += score * weight
            total_weight += weight

        if total_weight > 0:
            base_confidence = weighted_sum / total_weight
        else:
            base_confidence = 0.3  # Default low confidence

        # Adjust for sample size (diminishing returns)
        if sample_size > 0:
            sample_bonus = min(0.15, math.log(sample_size + 1) / 20)
            base_confidence += sample_bonus

        # Adjust for agreement
        base_confidence *= agreement_factor

        # Clamp to valid range
        confidence = max(0.1, min(0.95, base_confidence))

        # Determine level
        level = self._score_to_level(confidence)

        return round(confidence, 3), level

    def _score_to_level(self, score: float) -> ConfidenceLevel:
        """Convert score to confidence level."""
        if score >= 0.85:
            return ConfidenceLevel.VERY_HIGH
        elif score >= 0.70:
            return ConfidenceLevel.HIGH
        elif score >= 0.55:
            return ConfidenceLevel.MODERATE
        elif score >= 0.40:
            return ConfidenceLevel.LOW
        else:
            return ConfidenceLevel.VERY_LOW


class ChartAnalyzer:
    """Analyzes chart data for prediction factors."""

    def __init__(self):
        """Initialize chart analyzer."""
        # House significations by topic
        self.topic_houses = {
            PredictionTopic.CAREER: [1, 2, 6, 10, 11],
            PredictionTopic.RELATIONSHIP: [1, 5, 7, 8, 12],
            PredictionTopic.WEALTH: [1, 2, 5, 9, 11],
            PredictionTopic.HEALTH: [1, 6, 8, 12],
            PredictionTopic.EDUCATION: [2, 4, 5, 9],
            PredictionTopic.SPIRITUAL: [5, 8, 9, 12],
            PredictionTopic.CHILDREN: [2, 5, 9, 11],
            PredictionTopic.TRAVEL: [3, 7, 9, 12],
        }

        # Key planets by topic
        self.topic_planets = {
            PredictionTopic.CAREER: ["Sun", "Saturn", "Mercury", "Jupiter", "Mars"],
            PredictionTopic.RELATIONSHIP: ["Venus", "Jupiter", "Moon", "Mars"],
            PredictionTopic.WEALTH: ["Jupiter", "Venus", "Mercury", "Moon"],
            PredictionTopic.HEALTH: ["Sun", "Moon", "Mars", "Saturn"],
            PredictionTopic.EDUCATION: ["Mercury", "Jupiter", "Moon"],
            PredictionTopic.SPIRITUAL: ["Jupiter", "Ketu", "Moon", "Sun"],
            PredictionTopic.CHILDREN: ["Jupiter", "Moon", "Venus"],
            PredictionTopic.TRAVEL: ["Moon", "Rahu", "Jupiter"],
        }

    def analyze_for_topic(
        self,
        chart_data: Dict,
        topic: PredictionTopic
    ) -> List[PredictionFactor]:
        """
        Analyze chart for factors relevant to a topic.

        Args:
            chart_data: Chart data dict
            topic: Prediction topic

        Returns:
            List of PredictionFactor
        """
        factors = []

        # Get relevant houses and planets
        relevant_houses = self.topic_houses.get(topic, [1, 10])
        relevant_planets = self.topic_planets.get(topic, ["Sun", "Moon"])

        planets = chart_data.get("planets", {})
        lagna = chart_data.get("lagna", "")
        yogas = chart_data.get("yogas", [])

        # Analyze Lagna
        factors.append(self._analyze_lagna(lagna, topic))

        # Analyze relevant planets
        for planet in relevant_planets:
            if planet in planets:
                factor = self._analyze_planet(planet, planets[planet], topic)
                factors.append(factor)

        # Analyze yogas
        for yoga in yogas:
            if self._yoga_relevant_to_topic(yoga, topic):
                factor = self._analyze_yoga(yoga, topic)
                factors.append(factor)

        # Check for special conditions
        special_factors = self._check_special_conditions(chart_data, topic)
        factors.extend(special_factors)

        return factors

    def _analyze_lagna(self, lagna: str, topic: PredictionTopic) -> PredictionFactor:
        """Analyze lagna influence on topic."""
        # Lagna characteristics
        lagna_traits = {
            "Aries": {"career": "positive", "health": "positive"},
            "Taurus": {"wealth": "positive", "relationship": "positive"},
            "Gemini": {"education": "positive", "career": "positive"},
            "Cancer": {"health": "neutral", "children": "positive"},
            "Leo": {"career": "positive", "spiritual": "neutral"},
            "Virgo": {"health": "positive", "education": "positive"},
            "Libra": {"relationship": "positive", "career": "positive"},
            "Scorpio": {"spiritual": "positive", "health": "mixed"},
            "Sagittarius": {"education": "positive", "travel": "positive"},
            "Capricorn": {"career": "positive", "wealth": "positive"},
            "Aquarius": {"spiritual": "positive", "career": "positive"},
            "Pisces": {"spiritual": "positive", "health": "mixed"}
        }

        traits = lagna_traits.get(lagna, {})
        topic_str = topic.value
        influence = traits.get(topic_str, "neutral")

        strength = 0.6 if influence == "positive" else 0.4 if influence == "negative" else 0.5

        return PredictionFactor(
            name=f"{lagna} Lagna",
            category="planetary",
            influence=influence,
            strength=strength,
            description=f"The {lagna} ascendant shapes the native's approach to {topic_str}.",
            source="Chart Analysis"
        )

    def _analyze_planet(
        self,
        planet: str,
        planet_data: Dict,
        topic: PredictionTopic
    ) -> PredictionFactor:
        """Analyze planet's influence on topic."""
        sign = planet_data.get("sign", "")
        house = planet_data.get("house", 0)
        dignity = planet_data.get("dignity", "")
        degree = planet_data.get("degree", 15.0)

        # Determine influence based on dignity and house
        influence = "neutral"
        strength = 0.5

        if dignity == "exalted":
            influence = "positive"
            strength = 0.85
        elif dignity == "own":
            influence = "positive"
            strength = 0.75
        elif dignity == "debilitated":
            influence = "negative"
            strength = 0.3
        elif dignity == "friend":
            influence = "positive"
            strength = 0.65
        elif dignity == "enemy":
            influence = "negative"
            strength = 0.4

        # Adjust for relevant house placement
        relevant_houses = self.topic_houses.get(topic, [])
        if house in relevant_houses:
            strength = min(1.0, strength + 0.1)

        description = f"{planet} in {sign} in the {house}th house"
        if dignity:
            description += f" ({dignity})"

        return PredictionFactor(
            name=f"{planet} Position",
            category="planetary",
            influence=influence,
            strength=round(strength, 2),
            description=description,
            source="Chart Analysis"
        )

    def _analyze_yoga(self, yoga: Dict, topic: PredictionTopic) -> PredictionFactor:
        """Analyze yoga's influence on topic."""
        name = yoga.get("name", "Unknown Yoga")
        strength_str = yoga.get("strength", "moderate")

        strength_map = {"strong": 0.85, "moderate": 0.65, "weak": 0.45}
        strength = strength_map.get(strength_str, 0.5)

        return PredictionFactor(
            name=name,
            category="yoga",
            influence="positive",
            strength=strength,
            description=f"{name} is present in the chart with {strength_str} strength.",
            source="Yoga Analysis"
        )

    def _yoga_relevant_to_topic(self, yoga: Dict, topic: PredictionTopic) -> bool:
        """Check if yoga is relevant to topic."""
        name = yoga.get("name", "").lower()

        topic_yogas = {
            PredictionTopic.CAREER: ["raja", "budhaditya", "hamsa", "saraswati"],
            PredictionTopic.RELATIONSHIP: ["malavya", "chandra", "venus"],
            PredictionTopic.WEALTH: ["dhana", "lakshmi", "gaja-kesari", "chandra-mangala"],
            PredictionTopic.HEALTH: ["ayur", "moon", "sun"],
            PredictionTopic.EDUCATION: ["saraswati", "budhaditya", "hamsa"],
            PredictionTopic.SPIRITUAL: ["hamsa", "ketu", "moksha", "viparita"],
        }

        relevant = topic_yogas.get(topic, [])
        return any(y in name for y in relevant)

    def _check_special_conditions(
        self,
        chart_data: Dict,
        topic: PredictionTopic
    ) -> List[PredictionFactor]:
        """Check for special astrological conditions."""
        factors = []

        # Check for Vargottama planets
        planets = chart_data.get("planets", {})
        for planet, data in planets.items():
            if data.get("is_vargottama"):
                factors.append(PredictionFactor(
                    name=f"Vargottama {planet}",
                    category="degree_precision",
                    influence="positive",
                    strength=0.7,
                    description=f"{planet} is Vargottama, strengthening its significations.",
                    source="Degree Precision Analysis"
                ))

        return factors


class PredictionEngine:
    """
    Main prediction engine that orchestrates all components.
    """

    def __init__(self):
        """Initialize prediction engine."""
        self.chart_analyzer = ChartAnalyzer()
        self.confidence_calculator = ConfidenceCalculator()
        self._request_counter = 0

    def predict(self, request: PredictionRequest) -> PredictionResponse:
        """
        Generate predictions based on request.

        Args:
            request: PredictionRequest with chart and topic

        Returns:
            PredictionResponse with predictions
        """
        self._request_counter += 1
        request_id = f"pred_{self._request_counter}_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

        # Analyze chart
        factors = self.chart_analyzer.analyze_for_topic(
            request.chart_data,
            request.topic
        )

        # Get timing windows if requested
        timing_windows = []
        if request.include_timing:
            timing_windows = self._analyze_timing(request)

        # Calculate confidence
        evidence_scores = self._gather_evidence_scores(factors)
        confidence, confidence_level = self.confidence_calculator.calculate(
            evidence_scores,
            sample_size=len(factors),
            agreement_factor=self._calculate_agreement(factors)
        )

        # Generate prediction result
        prediction = self._generate_prediction(
            request,
            factors,
            timing_windows,
            confidence,
            confidence_level
        )

        # Build response
        return PredictionResponse(
            request_id=request_id,
            generated_at=datetime.now(timezone.utc).isoformat(),
            chart_summary=self._create_chart_summary(request.chart_data),
            predictions=[prediction],
            overall_confidence=confidence,
            sources_used=self._get_sources(factors),
            metadata={
                "topic": request.topic.value,
                "timeframe": request.timeframe.value,
                "detail_level": request.detail_level
            }
        )

    def predict_multiple(
        self,
        chart_data: Dict,
        topics: List[PredictionTopic],
        timeframe: PredictionTimeframe = PredictionTimeframe.MEDIUM_TERM
    ) -> PredictionResponse:
        """
        Generate predictions for multiple topics.

        Args:
            chart_data: Chart data
            topics: List of topics
            timeframe: Timeframe for predictions

        Returns:
            PredictionResponse with multiple predictions
        """
        self._request_counter += 1
        request_id = f"multi_{self._request_counter}_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

        predictions = []
        all_sources = set()
        confidences = []

        for topic in topics:
            request = PredictionRequest(
                chart_data=chart_data,
                topic=topic,
                timeframe=timeframe
            )

            factors = self.chart_analyzer.analyze_for_topic(chart_data, topic)
            timing_windows = self._analyze_timing(request)

            evidence_scores = self._gather_evidence_scores(factors)
            confidence, confidence_level = self.confidence_calculator.calculate(
                evidence_scores,
                sample_size=len(factors)
            )

            prediction = self._generate_prediction(
                request, factors, timing_windows, confidence, confidence_level
            )
            predictions.append(prediction)
            confidences.append(confidence)
            all_sources.update(self._get_sources(factors))

        overall_confidence = sum(confidences) / len(confidences) if confidences else 0.5

        return PredictionResponse(
            request_id=request_id,
            generated_at=datetime.now(timezone.utc).isoformat(),
            chart_summary=self._create_chart_summary(chart_data),
            predictions=predictions,
            overall_confidence=round(overall_confidence, 3),
            sources_used=list(all_sources),
            metadata={
                "topics": [t.value for t in topics],
                "timeframe": timeframe.value
            }
        )

    def _analyze_timing(self, request: PredictionRequest) -> List[TimingWindow]:
        """
        Analyze timing using 6-layer timing engine.

        Layers:
        1. Vimsottari Dasha (natal promise)
        2. Gochara from Moon (current transits)
        3. Ashtakavarga bindu gate
        4. Tajaka annual chart (sub-year precision)
        5. Degree-level precision
        6. Shadbala minimum threshold
        """
        windows = []

        # Try to use 6-layer timing engine if available
        if TIMING_ENGINE_AVAILABLE and SixLayerTimingEngine is not None:
            try:
                # Initialize timing engine with chart data
                timing_engine = SixLayerTimingEngine(request.chart_data)

                # Convert topic enum to string for timing engine
                topic_str = request.topic.value if hasattr(request.topic, 'value') else str(request.topic)

                # Compute timing windows using all 6 layers
                months_map = {
                    PredictionTimeframe.IMMEDIATE: 3,
                    PredictionTimeframe.SHORT_TERM: 12,
                    PredictionTimeframe.MEDIUM_TERM: 36,
                    PredictionTimeframe.LONG_TERM: 120,
                    PredictionTimeframe.LIFETIME: 240
                }
                months_ahead = months_map.get(request.timeframe, 24)

                engine_windows = timing_engine.compute_timing_windows(
                    topic=topic_str,
                    months_ahead=months_ahead
                )

                # Convert timing engine windows to prediction windows
                for tw in engine_windows:
                    # Parse dates from timing engine
                    try:
                        start = datetime.strptime(tw.start_date, "%Y-%m-%d") if isinstance(tw.start_date, str) else tw.start_date
                        end = datetime.strptime(tw.end_date, "%Y-%m-%d") if isinstance(tw.end_date, str) else tw.end_date
                    except (ValueError, AttributeError):
                        start = request.current_date
                        end = request.current_date + timedelta(days=90)

                    windows.append(TimingWindow(
                        start_date=start,
                        end_date=end,
                        intensity=tw.confidence if hasattr(tw, 'confidence') else 0.7,
                        description=tw.description if hasattr(tw, 'description') else f"Timing window for {topic_str}",
                        triggers=tw.supporting_factors if hasattr(tw, 'supporting_factors') else [tw.primary_factor] if hasattr(tw, 'primary_factor') else []
                    ))

                if windows:
                    logger.info(f"6-layer timing engine produced {len(windows)} windows for {topic_str}")
                    return windows

            except Exception as e:
                logger.warning(f"6-layer timing engine error: {e}, falling back to basic timing")

        # Fallback: Basic dasha-based timing
        dasha = request.chart_data.get("dasha", {})
        current_dasha = dasha.get("current_mahadasha", "")
        current_antardasha = dasha.get("current_antardasha", "")

        # Also check active_dasha format
        if not current_dasha:
            active_dasha = request.chart_data.get("active_dasha", {})
            current_dasha = active_dasha.get("maha_dasha", "")
            current_antardasha = active_dasha.get("antar_dasha", "")

        if current_dasha:
            windows.append(TimingWindow(
                start_date=request.current_date,
                end_date=request.current_date + timedelta(days=365),
                intensity=0.7,
                description=f"Current {current_dasha}-{current_antardasha} dasha period",
                triggers=[f"{current_dasha} Mahadasha", f"{current_antardasha} Antardasha"]
            ))

        return windows

    def _gather_evidence_scores(self, factors: List[PredictionFactor]) -> Dict[str, float]:
        """Gather evidence scores from factors."""
        scores = {}
        category_counts = {}

        for factor in factors:
            category = factor.category
            if category not in scores:
                scores[category] = 0.0
                category_counts[category] = 0

            scores[category] += factor.strength
            category_counts[category] += 1

        # Average scores per category
        for category in scores:
            if category_counts[category] > 0:
                scores[category] /= category_counts[category]

        return scores

    def _calculate_agreement(self, factors: List[PredictionFactor]) -> float:
        """Calculate how much factors agree."""
        if not factors:
            return 0.5

        positive = sum(1 for f in factors if f.influence == "positive")
        negative = sum(1 for f in factors if f.influence == "negative")
        total = len(factors)

        if total == 0:
            return 0.5

        # Higher agreement if most factors lean one way
        dominant = max(positive, negative)
        agreement = dominant / total

        return round(agreement, 2)

    def _generate_prediction(
        self,
        request: PredictionRequest,
        factors: List[PredictionFactor],
        timing_windows: List[TimingWindow],
        confidence: float,
        confidence_level: ConfidenceLevel
    ) -> PredictionResult:
        """Generate prediction result from analysis."""
        topic = request.topic

        # Determine overall influence
        positive_factors = [f for f in factors if f.influence == "positive"]
        negative_factors = [f for f in factors if f.influence == "negative"]

        # Generate summary
        summary = self._generate_summary(topic, positive_factors, negative_factors, confidence_level)

        # Generate detailed analysis
        detailed = self._generate_detailed_analysis(
            topic, factors, request.detail_level
        )

        # Generate warnings
        warnings = self._generate_warnings(negative_factors, confidence_level)

        # Generate suggestions
        suggestions = self._generate_suggestions(topic, factors)

        return PredictionResult(
            topic=topic.value,
            summary=summary,
            detailed_analysis=detailed,
            factors=factors,
            timing_windows=timing_windows,
            confidence=confidence,
            confidence_level=confidence_level,
            warnings=warnings,
            suggestions=suggestions
        )

    def _generate_summary(
        self,
        topic: PredictionTopic,
        positive: List[PredictionFactor],
        negative: List[PredictionFactor],
        confidence_level: ConfidenceLevel
    ) -> str:
        """Generate prediction summary."""
        topic_name = topic.value.replace("_", " ").title()

        if len(positive) > len(negative) * 2:
            outlook = "favorable"
        elif len(negative) > len(positive) * 2:
            outlook = "challenging"
        elif len(positive) > len(negative):
            outlook = "moderately favorable"
        elif len(negative) > len(positive):
            outlook = "requires attention"
        else:
            outlook = "balanced with mixed influences"

        summary = f"The outlook for {topic_name} is {outlook}. "

        if positive:
            top_positive = sorted(positive, key=lambda x: x.strength, reverse=True)[:2]
            pos_names = [f.name for f in top_positive]
            summary += f"Key supportive factors include {', '.join(pos_names)}. "

        if negative:
            top_negative = sorted(negative, key=lambda x: x.strength, reverse=True)[:1]
            summary += f"Areas to be mindful of: {top_negative[0].name}. "

        confidence_text = {
            ConfidenceLevel.VERY_HIGH: "This assessment has high confidence.",
            ConfidenceLevel.HIGH: "This assessment has good confidence.",
            ConfidenceLevel.MODERATE: "This assessment has moderate confidence.",
            ConfidenceLevel.LOW: "This assessment should be considered preliminary.",
            ConfidenceLevel.VERY_LOW: "Limited data available; interpret with caution."
        }
        summary += confidence_text.get(confidence_level, "")

        return summary

    def _generate_detailed_analysis(
        self,
        topic: PredictionTopic,
        factors: List[PredictionFactor],
        detail_level: str
    ) -> str:
        """Generate detailed analysis."""
        lines = [f"## {topic.value.title()} Analysis\n"]

        # Group by category
        categories = {}
        for factor in factors:
            cat = factor.category
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(factor)

        for category, cat_factors in categories.items():
            lines.append(f"\n### {category.replace('_', ' ').title()}\n")

            for factor in sorted(cat_factors, key=lambda x: x.strength, reverse=True):
                influence_icon = "+" if factor.influence == "positive" else "-" if factor.influence == "negative" else "~"
                lines.append(f"- [{influence_icon}] **{factor.name}** (strength: {factor.strength:.0%})")

                if detail_level != "brief":
                    lines.append(f"  {factor.description}")

        return "\n".join(lines)

    def _generate_warnings(
        self,
        negative_factors: List[PredictionFactor],
        confidence_level: ConfidenceLevel
    ) -> List[str]:
        """Generate warnings based on analysis."""
        warnings = []

        for factor in negative_factors:
            if factor.strength >= 0.6:
                warnings.append(f"{factor.name} may present challenges: {factor.description}")

        if confidence_level in [ConfidenceLevel.LOW, ConfidenceLevel.VERY_LOW]:
            warnings.append("Limited astrological evidence available for this assessment.")

        return warnings

    def _generate_suggestions(
        self,
        topic: PredictionTopic,
        factors: List[PredictionFactor]
    ) -> List[str]:
        """Generate suggestions based on analysis."""
        suggestions = []

        # Topic-specific suggestions
        topic_suggestions = {
            PredictionTopic.CAREER: [
                "Focus on strengthening Saturn-related activities (discipline, patience)",
                "Consider timing major career moves during favorable dasha periods"
            ],
            PredictionTopic.RELATIONSHIP: [
                "Pay attention to Venus and 7th house transits for relationship timing",
                "Focus on communication and understanding during challenging periods"
            ],
            PredictionTopic.WEALTH: [
                "Leverage Jupiter transits for financial growth opportunities",
                "Be cautious during Saturn transits over wealth houses"
            ],
            PredictionTopic.HEALTH: [
                "Monitor health during 6th and 8th house transits",
                "Strengthen Sun and Moon through appropriate practices"
            ]
        }

        suggestions.extend(topic_suggestions.get(topic, []))

        return suggestions[:3]  # Limit to top 3

    def _create_chart_summary(self, chart_data: Dict) -> Dict:
        """Create summary of chart for response."""
        return {
            "lagna": chart_data.get("lagna", ""),
            "moon_sign": chart_data.get("planets", {}).get("Moon", {}).get("sign", ""),
            "sun_sign": chart_data.get("planets", {}).get("Sun", {}).get("sign", ""),
            "nakshatra": chart_data.get("nakshatra", ""),
            "yoga_count": len(chart_data.get("yogas", [])),
            "current_dasha": chart_data.get("dasha", {}).get("current_mahadasha", "")
        }

    def _get_sources(self, factors: List[PredictionFactor]) -> List[str]:
        """Get unique sources from factors."""
        return list(set(f.source for f in factors))


def create_prediction_engine() -> PredictionEngine:
    """Create a prediction engine instance."""
    return PredictionEngine()


def predict_for_chart(
    chart_data: Dict,
    topic: str,
    timeframe: str = "medium_term"
) -> PredictionResponse:
    """
    Convenience function for single topic prediction.

    Args:
        chart_data: Chart data dict
        topic: Topic string
        timeframe: Timeframe string

    Returns:
        PredictionResponse
    """
    engine = PredictionEngine()

    topic_enum = PredictionTopic(topic)
    timeframe_enum = PredictionTimeframe(timeframe)

    request = PredictionRequest(
        chart_data=chart_data,
        topic=topic_enum,
        timeframe=timeframe_enum
    )

    return engine.predict(request)
