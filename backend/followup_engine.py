"""
Follow-up Suggestion Engine

Generates intelligent follow-up suggestions based on:
1. Current conversation context
2. Topics not yet explored
3. Natural conversation flow
4. User's confirmed events and trust level
5. Chart-specific opportunities

Suggestions are designed to deepen the consultation naturally.
"""

import logging
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class FollowUpSuggestion:
    """A single follow-up suggestion."""
    text: str
    category: str
    relevance_score: float
    unlocks: List[str] = field(default_factory=list)  # What this question might reveal
    requires_trust: int = 0  # Minimum trust score needed


class FollowUpEngine:
    """
    Generates contextually relevant follow-up suggestions.

    The engine considers:
    - What has been discussed
    - What hasn't been explored yet
    - The user's trust level (higher trust = deeper questions)
    - Chart-specific patterns worth exploring
    """

    def __init__(self):
        # Topic dependency graph - some topics naturally lead to others
        self.topic_flow = {
            "career": ["timing", "wealth", "education"],
            "marriage": ["children", "timing", "compatibility"],
            "wealth": ["career", "timing", "property"],
            "health": ["longevity", "remedies", "timing"],
            "children": ["education", "timing", "family"],
            "spiritual": ["remedies", "timing", "past_life"],
            "timing": ["career", "marriage", "wealth"],
            "family": ["children", "property", "inheritance"],
        }

        # Trust-gated topics (require minimum trust to suggest)
        self.trust_gated = {
            "remedies": 40,
            "past_life": 50,
            "death": 60,
            "secret_enemies": 50,
            "occult": 45,
        }

        # Question templates by category
        self.templates = {
            "career": [
                "What type of career suits my chart best?",
                "When is the best time for a career change?",
                "How does my 10th house lord affect my profession?",
                "What industries align with my planetary strengths?",
            ],
            "marriage": [
                "What does my 7th house reveal about partnership?",
                "When is marriage timing favorable in my chart?",
                "What qualities should I look for in a partner?",
                "How does Venus placement affect my relationships?",
            ],
            "wealth": [
                "What are my chart's wealth indicators?",
                "When are financially favorable periods ahead?",
                "How can I maximize my 2nd and 11th house potential?",
                "What type of income suits my chart - salary or business?",
            ],
            "health": [
                "What health areas should I pay attention to?",
                "How does my 6th house affect my vitality?",
                "Are there any health-sensitive periods ahead?",
                "What lifestyle supports my chart's constitution?",
            ],
            "timing": [
                "What major periods are coming in my dasha sequence?",
                "When does my current antardasha change?",
                "What transits are significant this year?",
                "How do I prepare for upcoming planetary periods?",
            ],
            "children": [
                "What does my 5th house indicate about children?",
                "When is childbirth timing favorable?",
                "How many children does my chart suggest?",
                "What is my relationship with children like?",
            ],
            "spiritual": [
                "What does my chart say about spiritual growth?",
                "How does my 9th/12th house support meditation?",
                "What mantras or practices suit my chart?",
                "Is renunciation or worldly life better for me?",
            ],
            "family": [
                "What does my chart say about family relationships?",
                "How is my relationship with parents indicated?",
                "What about siblings and their influence?",
                "Are there family property matters to consider?",
            ],
            "remedies": [
                "What remedies can strengthen weak planets?",
                "Which gemstones suit my chart?",
                "What charitable acts are recommended?",
                "How can I appease malefic planetary influences?",
            ],
            "compatibility": [
                "How do I assess compatibility with someone?",
                "What makes a good match for my chart?",
                "Are there any relationship red flags to watch?",
                "How does Navamsa affect my partnerships?",
            ],
        }

    def generate_suggestions(
        self,
        chart_data: Dict,
        session_context: Dict,
        current_response: str = "",
        max_suggestions: int = 3
    ) -> List[FollowUpSuggestion]:
        """
        Generate follow-up suggestions based on context.

        Args:
            chart_data: Birth chart digest
            session_context: Session state (topics discussed, events, trust)
            current_response: The response being given (for context)
            max_suggestions: Maximum suggestions to return

        Returns:
            List of FollowUpSuggestion objects
        """
        suggestions = []

        topics_discussed = set(session_context.get("topics_discussed", []))
        trust_score = session_context.get("trust_score", 0)
        confirmed_events = session_context.get("confirmed_events", [])
        turn_count = session_context.get("turn_count", 0)

        # 1. Flow-based suggestions (topics that naturally follow)
        suggestions.extend(
            self._get_flow_suggestions(topics_discussed, trust_score)
        )

        # 2. Chart-specific suggestions (based on notable placements)
        suggestions.extend(
            self._get_chart_specific_suggestions(chart_data, topics_discussed)
        )

        # 3. Event-based suggestions (based on confirmed events)
        if confirmed_events:
            suggestions.extend(
                self._get_event_based_suggestions(confirmed_events, topics_discussed)
            )

        # 4. Exploration suggestions (unexplored important topics)
        suggestions.extend(
            self._get_exploration_suggestions(topics_discussed, trust_score)
        )

        # 5. Deepening suggestions (go deeper on discussed topics)
        if turn_count > 2:
            suggestions.extend(
                self._get_deepening_suggestions(topics_discussed, chart_data)
            )

        # Sort by relevance and deduplicate
        seen_texts = set()
        unique_suggestions = []
        for s in sorted(suggestions, key=lambda x: -x.relevance_score):
            if s.text not in seen_texts and trust_score >= s.requires_trust:
                seen_texts.add(s.text)
                unique_suggestions.append(s)

        return unique_suggestions[:max_suggestions]

    def _get_flow_suggestions(
        self,
        topics_discussed: Set[str],
        trust_score: float
    ) -> List[FollowUpSuggestion]:
        """Get suggestions based on natural topic flow."""
        suggestions = []

        for topic in topics_discussed:
            next_topics = self.topic_flow.get(topic, [])
            for next_topic in next_topics:
                if next_topic not in topics_discussed:
                    # Check trust gate
                    min_trust = self.trust_gated.get(next_topic, 0)
                    if trust_score >= min_trust:
                        templates = self.templates.get(next_topic, [])
                        if templates:
                            suggestions.append(FollowUpSuggestion(
                                text=templates[0],
                                category=next_topic,
                                relevance_score=0.8,
                                unlocks=[next_topic],
                                requires_trust=min_trust
                            ))

        return suggestions

    def _get_chart_specific_suggestions(
        self,
        chart_data: Dict,
        topics_discussed: Set[str]
    ) -> List[FollowUpSuggestion]:
        """Get suggestions based on notable chart features."""
        suggestions = []
        planets = chart_data.get("planets", {})
        yogas = chart_data.get("yogas", [])

        # Check for strong placements worth exploring
        for planet, data in planets.items():
            if not isinstance(data, dict) or planet == "Lagna":
                continue

            dignity = data.get("dignity", "")
            house = data.get("house", 0)

            # Exalted planets
            if dignity == "exalted":
                topic = self._planet_to_topic(planet)
                if topic and topic not in topics_discussed:
                    suggestions.append(FollowUpSuggestion(
                        text=f"My {planet} is exalted - how does this benefit me?",
                        category=topic,
                        relevance_score=0.9,
                        unlocks=[topic, "strength"]
                    ))

            # Debilitated planets
            elif dignity == "debilitated":
                topic = self._planet_to_topic(planet)
                if topic and topic not in topics_discussed:
                    suggestions.append(FollowUpSuggestion(
                        text=f"How can I strengthen my debilitated {planet}?",
                        category="remedies",
                        relevance_score=0.85,
                        unlocks=["remedies", topic],
                        requires_trust=30
                    ))

            # Angular house placements
            if house in [1, 4, 7, 10]:
                topic = self._house_to_topic(house)
                if topic and topic not in topics_discussed:
                    suggestions.append(FollowUpSuggestion(
                        text=f"What does {planet} in my {house}th house mean?",
                        category=topic,
                        relevance_score=0.75,
                        unlocks=[topic]
                    ))

        # Yoga-based suggestions
        for yoga in yogas[:3]:
            yoga_name = yoga.get("name", "")
            if yoga_name and "yoga" not in topics_discussed:
                suggestions.append(FollowUpSuggestion(
                    text=f"Tell me about my {yoga_name} yoga",
                    category="yoga",
                    relevance_score=0.85,
                    unlocks=["yoga", "strength"]
                ))
                break  # Just one yoga suggestion

        return suggestions

    def _get_event_based_suggestions(
        self,
        confirmed_events: List[Dict],
        topics_discussed: Set[str]
    ) -> List[FollowUpSuggestion]:
        """Get suggestions based on confirmed life events."""
        suggestions = []

        event_followups = {
            "marriage": [
                "How does my marriage dasha affect relationship quality?",
                "What does my Navamsa say about married life?"
            ],
            "career_change": [
                "Will there be more career changes ahead?",
                "What type of work suits my chart best?"
            ],
            "child_birth": [
                "What does my chart say about my children's future?",
                "How is my relationship with children indicated?"
            ],
            "health_issue": [
                "Are there other health-sensitive periods ahead?",
                "What preventive measures does my chart suggest?"
            ],
            "relocation": [
                "Does my chart favor foreign residence?",
                "What directions are auspicious for me?"
            ],
        }

        for event in confirmed_events[-3:]:
            event_type = event.get("type", "")
            followups = event_followups.get(event_type, [])

            for followup in followups:
                topic = event_type.split("_")[0]
                if topic not in topics_discussed:
                    suggestions.append(FollowUpSuggestion(
                        text=followup,
                        category=topic,
                        relevance_score=0.85,
                        unlocks=[topic, "timing"]
                    ))

        return suggestions

    def _get_exploration_suggestions(
        self,
        topics_discussed: Set[str],
        trust_score: float
    ) -> List[FollowUpSuggestion]:
        """Get suggestions for unexplored important topics."""
        suggestions = []

        # Core topics everyone should explore
        core_topics = ["career", "marriage", "wealth", "health"]

        for topic in core_topics:
            if topic not in topics_discussed:
                templates = self.templates.get(topic, [])
                if templates:
                    suggestions.append(FollowUpSuggestion(
                        text=templates[0],
                        category=topic,
                        relevance_score=0.7,
                        unlocks=[topic]
                    ))

        # Higher trust opens more topics
        if trust_score >= 40 and "spiritual" not in topics_discussed:
            suggestions.append(FollowUpSuggestion(
                text="What is my chart's spiritual potential?",
                category="spiritual",
                relevance_score=0.65,
                unlocks=["spiritual"],
                requires_trust=40
            ))

        if trust_score >= 50 and "remedies" not in topics_discussed:
            suggestions.append(FollowUpSuggestion(
                text="What remedies can improve my planetary influences?",
                category="remedies",
                relevance_score=0.6,
                unlocks=["remedies"],
                requires_trust=40
            ))

        return suggestions

    def _get_deepening_suggestions(
        self,
        topics_discussed: Set[str],
        chart_data: Dict
    ) -> List[FollowUpSuggestion]:
        """Get suggestions to go deeper on already-discussed topics."""
        suggestions = []

        deepening_questions = {
            "career": "What specific periods are best for career initiatives?",
            "marriage": "How does my Navamsa chart affect relationship quality?",
            "wealth": "What are the dhana yogas in my chart?",
            "health": "Which body parts need most attention based on my chart?",
            "timing": "How do transits modify my current dasha results?",
            "spiritual": "What is my chart's moksha potential?",
        }

        for topic in topics_discussed:
            if topic in deepening_questions:
                suggestions.append(FollowUpSuggestion(
                    text=deepening_questions[topic],
                    category=topic,
                    relevance_score=0.7,
                    unlocks=[f"{topic}_deep"]
                ))

        return suggestions

    def _planet_to_topic(self, planet: str) -> Optional[str]:
        """Map planet to primary topic."""
        mapping = {
            "Sun": "career",
            "Moon": "family",
            "Mars": "health",
            "Mercury": "education",
            "Jupiter": "spiritual",
            "Venus": "marriage",
            "Saturn": "career",
            "Rahu": "career",
            "Ketu": "spiritual",
        }
        return mapping.get(planet)

    def _house_to_topic(self, house: int) -> Optional[str]:
        """Map house to primary topic."""
        mapping = {
            1: "identity",
            2: "wealth",
            4: "family",
            5: "children",
            6: "health",
            7: "marriage",
            9: "spiritual",
            10: "career",
            11: "wealth",
            12: "spiritual",
        }
        return mapping.get(house)


# Singleton
_followup_engine: Optional[FollowUpEngine] = None


def get_followup_engine() -> FollowUpEngine:
    """Get or create the follow-up engine singleton."""
    global _followup_engine
    if _followup_engine is None:
        _followup_engine = FollowUpEngine()
    return _followup_engine


def generate_followup_suggestions(
    chart_data: Dict,
    session_context: Dict,
    current_response: str = "",
    max_suggestions: int = 3
) -> List[Dict]:
    """
    Main API function to generate follow-up suggestions.
    Returns list of suggestion dictionaries.
    """
    engine = get_followup_engine()
    suggestions = engine.generate_suggestions(
        chart_data, session_context, current_response, max_suggestions
    )
    return [
        {
            "text": s.text,
            "category": s.category,
            "relevance": s.relevance_score
        }
        for s in suggestions
    ]
