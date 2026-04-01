"""
Proactive Insight Engine

Generates unprompted insights based on:
1. Current dasha period analysis
2. Upcoming transit windows
3. Chart patterns that haven't been discussed
4. Time-sensitive opportunities
5. Confirmed events that unlock new insights

The AI "observes and declares" rather than waiting to be asked.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class InsightPriority(Enum):
    """Priority levels for proactive insights."""
    URGENT = "urgent"       # Time-sensitive, should surface immediately
    HIGH = "high"           # Important pattern, surface soon
    MEDIUM = "medium"       # Valuable but not urgent
    LOW = "low"             # Background information


class InsightCategory(Enum):
    """Categories of proactive insights."""
    TIMING_WINDOW = "timing_window"
    DASHA_TRANSITION = "dasha_transition"
    TRANSIT_ALERT = "transit_alert"
    PATTERN_DISCOVERY = "pattern_discovery"
    EVENT_CORRELATION = "event_correlation"
    YOGA_ACTIVATION = "yoga_activation"
    REMEDIAL_SUGGESTION = "remedial_suggestion"
    COMPARISON_INSIGHT = "comparison_insight"


@dataclass
class ProactiveInsight:
    """A single proactive insight to surface to the user."""
    category: InsightCategory
    priority: InsightPriority
    title: str
    content: str
    evidence: List[str]
    timing: Optional[str] = None
    follow_up_questions: List[str] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict:
        return {
            "category": self.category.value,
            "priority": self.priority.value,
            "title": self.title,
            "content": self.content,
            "evidence": self.evidence,
            "timing": self.timing,
            "follow_up_questions": self.follow_up_questions,
            "metadata": self.metadata
        }


class ProactiveInsightEngine:
    """
    Engine that generates proactive insights based on chart analysis.

    Design principle: The AI observes patterns and declares findings
    without waiting for the user to ask specific questions.
    """

    def __init__(self):
        self._timing_engine = None
        self._rule_engine = None
        self._ml_predictor = None
        self._init_components()

    def _init_components(self):
        """Lazy load analysis components."""
        try:
            from backend.timing_engine import TimingEngine
            self._timing_engine = TimingEngine
        except ImportError:
            pass

        try:
            from backend.chart_rule_engine import get_chart_rule_engine
            self._rule_engine = get_chart_rule_engine()
        except ImportError:
            pass

        try:
            from backend.deep_matrix import PredictionGenerator
            self._ml_predictor = PredictionGenerator()
        except ImportError:
            pass

    def generate_insights(
        self,
        chart_data: Dict,
        session_context: Dict = None,
        max_insights: int = 5
    ) -> List[ProactiveInsight]:
        """
        Generate proactive insights for a chart.

        Args:
            chart_data: Birth chart digest
            session_context: Current session state (topics discussed, events confirmed, etc.)
            max_insights: Maximum number of insights to return

        Returns:
            List of ProactiveInsight objects, sorted by priority
        """
        insights = []
        session_context = session_context or {}
        topics_discussed = session_context.get("topics_discussed", [])
        confirmed_events = session_context.get("confirmed_events", [])
        turn_count = session_context.get("turn_count", 0)

        # 1. Dasha transition insights
        insights.extend(self._analyze_dasha_transitions(chart_data))

        # 2. Timing window insights
        insights.extend(self._analyze_timing_windows(chart_data, topics_discussed))

        # 3. Undiscussed pattern insights
        insights.extend(self._analyze_undiscussed_patterns(chart_data, topics_discussed))

        # 4. Event correlation insights
        if confirmed_events:
            insights.extend(self._analyze_event_correlations(chart_data, confirmed_events))

        # 5. Yoga activation insights
        insights.extend(self._analyze_yoga_activations(chart_data))

        # 6. First-turn declarations (if new session)
        if turn_count == 0:
            insights.extend(self._generate_opening_declarations(chart_data))

        # Sort by priority and return top N
        priority_order = {
            InsightPriority.URGENT: 0,
            InsightPriority.HIGH: 1,
            InsightPriority.MEDIUM: 2,
            InsightPriority.LOW: 3
        }
        insights.sort(key=lambda x: priority_order[x.priority])

        return insights[:max_insights]

    def _analyze_dasha_transitions(self, chart_data: Dict) -> List[ProactiveInsight]:
        """Analyze current and upcoming dasha transitions."""
        insights = []
        active_dasha = chart_data.get("active_dasha", {})

        if not active_dasha:
            return insights

        maha = active_dasha.get("maha_dasha", "")
        antar = active_dasha.get("antar_dasha", "")
        maha_end = active_dasha.get("maha_end", "")
        antar_end = active_dasha.get("antar_end", "")

        # Check if antardasha is ending soon (within 6 months)
        if antar_end:
            try:
                end_date = datetime.strptime(antar_end.split("T")[0], "%Y-%m-%d")
                months_left = (end_date - datetime.now()).days / 30

                if 0 < months_left <= 6:
                    next_antar = self._get_next_antardasha(maha, antar)
                    insights.append(ProactiveInsight(
                        category=InsightCategory.DASHA_TRANSITION,
                        priority=InsightPriority.HIGH if months_left <= 2 else InsightPriority.MEDIUM,
                        title=f"Antardasha Transition Approaching",
                        content=f"Your {antar} antardasha within {maha} mahadasha ends in approximately {int(months_left)} months. The transition to {next_antar} antardasha will shift the focus of this life chapter.",
                        evidence=[
                            f"Current: {maha}-{antar}",
                            f"Transition: ~{end_date.strftime('%B %Y')}",
                            f"Next: {maha}-{next_antar}"
                        ],
                        timing=f"Transition in {int(months_left)} months",
                        follow_up_questions=[
                            f"What themes should I expect in {next_antar} antardasha?",
                            "How can I prepare for this transition?"
                        ]
                    ))
            except (ValueError, TypeError):
                pass

        # Analyze current dasha lord placement
        planets = chart_data.get("planets", {})
        maha_data = planets.get(maha, {})
        if maha_data:
            house = maha_data.get("house", 0)
            sign = maha_data.get("sign", "")
            dignity = maha_data.get("dignity", "")

            priority = InsightPriority.MEDIUM
            if dignity in ["exalted", "own"]:
                priority = InsightPriority.HIGH

            house_meanings = self._get_house_meaning(house)

            insights.append(ProactiveInsight(
                category=InsightCategory.DASHA_TRANSITION,
                priority=priority,
                title=f"{maha} Mahadasha Active",
                content=f"Your current {maha} mahadasha lord is placed in the {house}th house in {sign}. This period emphasizes {house_meanings}.",
                evidence=[
                    f"{maha} in house {house}",
                    f"Sign: {sign}",
                    f"Dignity: {dignity or 'neutral'}"
                ],
                follow_up_questions=[
                    f"What specific results does {maha} in house {house} give?",
                    f"How does {antar} antardasha modify these results?"
                ]
            ))

        return insights

    def _analyze_timing_windows(
        self,
        chart_data: Dict,
        topics_discussed: List[str]
    ) -> List[ProactiveInsight]:
        """Analyze upcoming favorable timing windows."""
        insights = []

        if not self._timing_engine:
            return insights

        try:
            engine = self._timing_engine(chart_data)

            # Check timing for key life areas
            areas = ["career", "marriage", "wealth", "health"]

            for area in areas:
                if area in topics_discussed:
                    continue  # Skip if already discussed

                windows = engine.compute_timing_windows(topic=area, months_ahead=12)
                if windows:
                    best = windows[0]
                    if hasattr(best, 'confidence') and best.confidence >= 0.6:
                        insights.append(ProactiveInsight(
                            category=InsightCategory.TIMING_WINDOW,
                            priority=InsightPriority.MEDIUM,
                            title=f"Favorable {area.title()} Window Detected",
                            content=f"Analysis indicates a favorable period for {area}-related matters approaching. {getattr(best, 'description', '')}",
                            evidence=[
                                f"Period: {getattr(best, 'period', 'upcoming')}",
                                f"Confidence: {getattr(best, 'confidence', 0.5):.0%}",
                                f"Primary factor: {getattr(best, 'primary_factor', 'dasha alignment')}"
                            ],
                            timing=getattr(best, 'start_date', 'upcoming'),
                            follow_up_questions=[
                                f"Tell me more about this {area} timing window",
                                f"What actions should I take during this period?"
                            ]
                        ))
        except Exception as e:
            logger.warning(f"Timing analysis error: {e}")

        return insights

    def _analyze_undiscussed_patterns(
        self,
        chart_data: Dict,
        topics_discussed: List[str]
    ) -> List[ProactiveInsight]:
        """Find significant patterns not yet discussed."""
        insights = []

        # Map chart features to topics
        planets = chart_data.get("planets", {})
        lagna = chart_data.get("lagna", "")

        # Check for strong planetary positions
        strength_checks = [
            ("Sun", 10, "career", "Sun in 10th house gives strong leadership and career authority"),
            ("Moon", 4, "family", "Moon in 4th house gives deep emotional connection to home and mother"),
            ("Mars", 1, "identity", "Mars in 1st house gives dynamic energy and assertive personality"),
            ("Jupiter", 9, "spiritual", "Jupiter in 9th house gives natural philosophical wisdom"),
            ("Venus", 7, "marriage", "Venus in 7th house indicates harmonious partnership potential"),
            ("Saturn", 10, "career", "Saturn in 10th house brings disciplined career achievement"),
        ]

        for planet, house, topic, meaning in strength_checks:
            if topic in topics_discussed:
                continue

            planet_data = planets.get(planet, {})
            if planet_data.get("house") == house:
                insights.append(ProactiveInsight(
                    category=InsightCategory.PATTERN_DISCOVERY,
                    priority=InsightPriority.MEDIUM,
                    title=f"Notable {planet} Placement",
                    content=meaning,
                    evidence=[
                        f"{planet} in house {house}",
                        f"Sign: {planet_data.get('sign', '?')}",
                        f"Related to: {topic}"
                    ],
                    follow_up_questions=[
                        f"How does this {planet} placement affect my {topic}?",
                        f"What results does {planet} in house {house} typically give?"
                    ]
                ))

        # Check for exalted/debilitated planets
        for planet, data in planets.items():
            if not isinstance(data, dict):
                continue

            dignity = data.get("dignity", "")
            if dignity == "exalted" and planet not in str(topics_discussed):
                insights.append(ProactiveInsight(
                    category=InsightCategory.PATTERN_DISCOVERY,
                    priority=InsightPriority.HIGH,
                    title=f"Exalted {planet} in Chart",
                    content=f"Your {planet} is exalted in {data.get('sign', '')} - this is a position of great strength. The matters signified by {planet} are naturally enhanced in your life.",
                    evidence=[
                        f"{planet} exalted in {data.get('sign', '?')}",
                        f"House: {data.get('house', '?')}"
                    ],
                    follow_up_questions=[
                        f"What does exalted {planet} mean for me?",
                        f"When is {planet}'s influence most active?"
                    ]
                ))
            elif dignity == "debilitated":
                insights.append(ProactiveInsight(
                    category=InsightCategory.PATTERN_DISCOVERY,
                    priority=InsightPriority.MEDIUM,
                    title=f"{planet} Needs Attention",
                    content=f"Your {planet} is debilitated in {data.get('sign', '')} - this indicates an area requiring conscious effort and potential remedial measures.",
                    evidence=[
                        f"{planet} debilitated in {data.get('sign', '?')}",
                        f"House: {data.get('house', '?')}"
                    ],
                    follow_up_questions=[
                        f"What challenges does debilitated {planet} bring?",
                        f"What remedies help strengthen {planet}?"
                    ]
                ))

        return insights[:3]  # Limit to avoid overwhelming

    def _analyze_event_correlations(
        self,
        chart_data: Dict,
        confirmed_events: List[Dict]
    ) -> List[ProactiveInsight]:
        """Find correlations between confirmed events and chart patterns."""
        insights = []

        if not confirmed_events:
            return insights

        active_dasha = chart_data.get("active_dasha", {})
        maha = active_dasha.get("maha_dasha", "")

        # Map event types to expected dasha lords
        event_dasha_map = {
            "marriage": ["Venus", "Jupiter", "Moon"],
            "career_change": ["Saturn", "Sun", "Rahu"],
            "relocation": ["Rahu", "Moon", "Saturn"],
            "child_birth": ["Jupiter", "Moon", "Venus"],
            "health_issue": ["Saturn", "Mars", "Ketu"],
            "financial_gain": ["Jupiter", "Venus", "Mercury"],
        }

        for event in confirmed_events[-3:]:  # Check recent events
            event_type = event.get("type", "")
            event_year = event.get("year", 0)

            expected_lords = event_dasha_map.get(event_type, [])

            if maha in expected_lords:
                insights.append(ProactiveInsight(
                    category=InsightCategory.EVENT_CORRELATION,
                    priority=InsightPriority.HIGH,
                    title=f"Event-Dasha Correlation Confirmed",
                    content=f"Your confirmed {event_type.replace('_', ' ')} event ({event_year}) correlates with {maha} mahadasha - a classic indicator. This validates your chart timing and suggests similar patterns in future {maha} periods.",
                    evidence=[
                        f"Event: {event_type} ({event_year})",
                        f"Dasha lord: {maha}",
                        f"Expected lords for {event_type}: {', '.join(expected_lords)}"
                    ],
                    follow_up_questions=[
                        f"What other events might occur in {maha} dasha?",
                        "Are there similar patterns in my past?"
                    ]
                ))

        return insights

    def _analyze_yoga_activations(self, chart_data: Dict) -> List[ProactiveInsight]:
        """Analyze which yogas are currently activating."""
        insights = []

        yogas = chart_data.get("yogas", [])
        active_dasha = chart_data.get("active_dasha", {})
        maha = active_dasha.get("maha_dasha", "")

        for yoga in yogas[:5]:  # Check top yogas
            yoga_name = yoga.get("name", "")
            yoga_planets = yoga.get("planets", [])
            strength = yoga.get("strength", "moderate")

            # Check if current dasha lord is involved in yoga
            if maha in yoga_planets:
                insights.append(ProactiveInsight(
                    category=InsightCategory.YOGA_ACTIVATION,
                    priority=InsightPriority.HIGH,
                    title=f"{yoga_name} Currently Activating",
                    content=f"Your {yoga_name} yoga is currently being activated by {maha} mahadasha. This is a period when the yoga's results can manifest more strongly.",
                    evidence=[
                        f"Yoga: {yoga_name}",
                        f"Strength: {strength}",
                        f"Activating dasha: {maha}",
                        f"Yoga planets: {', '.join(yoga_planets)}"
                    ],
                    follow_up_questions=[
                        f"What results does {yoga_name} yoga give?",
                        "How can I maximize this yoga's potential?"
                    ]
                ))

        return insights

    def _generate_opening_declarations(self, chart_data: Dict) -> List[ProactiveInsight]:
        """Generate powerful opening declarations for a new session."""
        insights = []

        lagna = chart_data.get("lagna", "")
        planets = chart_data.get("planets", {})
        active_dasha = chart_data.get("active_dasha", {})
        maha = active_dasha.get("maha_dasha", "")
        yogas = chart_data.get("yogas", [])

        # Lagna declaration
        lagna_traits = self._get_lagna_traits(lagna)
        insights.append(ProactiveInsight(
            category=InsightCategory.PATTERN_DISCOVERY,
            priority=InsightPriority.HIGH,
            title=f"{lagna} Rising",
            content=f"With {lagna} as your ascendant, {lagna_traits}",
            evidence=[f"Lagna: {lagna}"],
            follow_up_questions=[
                "What does my lagna reveal about my life path?",
                "How does my lagna lord's placement modify this?"
            ]
        ))

        # Most significant planet
        strongest = self._find_strongest_planet(planets)
        if strongest:
            planet, data = strongest
            insights.append(ProactiveInsight(
                category=InsightCategory.PATTERN_DISCOVERY,
                priority=InsightPriority.HIGH,
                title=f"{planet} Prominence",
                content=f"Your {planet} in {data.get('sign', '')} (house {data.get('house', '')}) is particularly significant. This planet's themes will weave through your life story.",
                evidence=[
                    f"{planet} in {data.get('sign', '')}",
                    f"House: {data.get('house', '')}",
                    f"Dignity: {data.get('dignity', 'neutral')}"
                ],
                follow_up_questions=[
                    f"How does {planet} influence my life?",
                    f"What career paths suit {planet} prominence?"
                ]
            ))

        # Current dasha theme
        if maha:
            insights.append(ProactiveInsight(
                category=InsightCategory.DASHA_TRANSITION,
                priority=InsightPriority.MEDIUM,
                title=f"Current Life Chapter: {maha}",
                content=f"You are in {maha} mahadasha - this sets the overarching theme of your current life chapter. {maha}'s significations are prominent now.",
                evidence=[f"Mahadasha: {maha}"],
                follow_up_questions=[
                    f"What themes does {maha} mahadasha bring?",
                    "How long does this period last?"
                ]
            ))

        return insights

    def _get_next_antardasha(self, maha: str, current_antar: str) -> str:
        """Get the next antardasha in sequence."""
        sequence = ["Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu", "Venus"]
        try:
            idx = sequence.index(current_antar)
            return sequence[(idx + 1) % len(sequence)]
        except ValueError:
            return "next"

    def _get_house_meaning(self, house: int) -> str:
        """Get brief meaning of a house."""
        meanings = {
            1: "self, personality, vitality",
            2: "wealth, speech, family",
            3: "courage, siblings, communication",
            4: "home, mother, emotional security",
            5: "creativity, children, intelligence",
            6: "enemies, disease, service",
            7: "partnership, marriage, others",
            8: "transformation, occult, longevity",
            9: "fortune, higher learning, father",
            10: "career, status, authority",
            11: "gains, aspirations, elder siblings",
            12: "losses, liberation, foreign lands"
        }
        return meanings.get(house, "various life matters")

    def _get_lagna_traits(self, lagna: str) -> str:
        """Get brief lagna description."""
        traits = {
            "Aries": "you embody initiative and courage. Leadership comes naturally, though patience may require cultivation.",
            "Taurus": "stability and material comfort are central to your nature. You build slowly but durably.",
            "Gemini": "curiosity and communication define you. Multiple interests and adaptability are your strengths.",
            "Cancer": "emotional depth and nurturing instincts guide you. Home and family hold special significance.",
            "Leo": "dignity and self-expression are essential to your wellbeing. You naturally attract attention.",
            "Virgo": "analytical precision and service orientation mark your approach. Details matter deeply to you.",
            "Libra": "harmony and partnership are fundamental needs. You see multiple perspectives naturally.",
            "Scorpio": "intensity and transformation run through your life. You penetrate beneath surfaces.",
            "Sagittarius": "philosophical expansion and freedom define your path. You seek meaning and adventure.",
            "Capricorn": "ambition and discipline structure your approach. Achievement through persistent effort is your way.",
            "Aquarius": "originality and humanitarian vision guide you. You think in terms of collective benefit.",
            "Pisces": "sensitivity and spiritual inclination permeate your nature. Boundaries between self and other blur easily."
        }
        return traits.get(lagna, "your ascendant shapes how you engage with the world.")

    def _find_strongest_planet(self, planets: Dict) -> Optional[Tuple[str, Dict]]:
        """Find the most prominently placed planet."""
        strength_scores = []

        for planet, data in planets.items():
            if not isinstance(data, dict) or planet == "Lagna":
                continue

            score = 0
            dignity = data.get("dignity", "")

            if dignity == "exalted":
                score += 3
            elif dignity == "own":
                score += 2
            elif dignity == "debilitated":
                score -= 1

            # Angular houses boost
            house = data.get("house", 0)
            if house in [1, 4, 7, 10]:
                score += 2
            elif house in [5, 9]:
                score += 1

            strength_scores.append((planet, data, score))

        if strength_scores:
            strongest = max(strength_scores, key=lambda x: x[2])
            return (strongest[0], strongest[1])

        return None


# Singleton instance
_insight_engine: Optional[ProactiveInsightEngine] = None


def get_insight_engine() -> ProactiveInsightEngine:
    """Get or create the insight engine singleton."""
    global _insight_engine
    if _insight_engine is None:
        _insight_engine = ProactiveInsightEngine()
    return _insight_engine


def generate_proactive_insights(
    chart_data: Dict,
    session_context: Dict = None,
    max_insights: int = 5
) -> List[Dict]:
    """
    Main API function to generate proactive insights.
    Returns a list of insight dictionaries.
    """
    engine = get_insight_engine()
    insights = engine.generate_insights(chart_data, session_context, max_insights)
    return [i.to_dict() for i in insights]
