"""
Topic-Specific Prediction Handlers

Specialized predictors for each life area:
- CareerPredictor: Professional success, work environment
- RelationshipPredictor: Marriage, partnerships
- WealthPredictor: Financial matters, prosperity
- HealthPredictor: Physical and mental health
- TimingPredictor: Event timing using dasha-transit

Each predictor applies topic-specific rules and interpretations.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from datetime import datetime, timezone

from .prediction_engine import (
    PredictionFactor,
    PredictionResult,
    ConfidenceLevel,
    TimingWindow,
    PredictionTopic
)


@dataclass
class TopicAnalysis:
    """Analysis result from a topic predictor."""
    topic: PredictionTopic
    primary_factors: List[PredictionFactor]
    secondary_factors: List[PredictionFactor]
    timing_indicators: List[Dict]
    strength_score: float  # 0-1, overall topic strength
    key_insights: List[str]
    cautions: List[str]


class BaseTopicPredictor(ABC):
    """Base class for topic-specific predictors."""

    def __init__(self):
        """Initialize predictor."""
        self.topic: PredictionTopic = PredictionTopic.GENERAL

    @abstractmethod
    def analyze(self, chart_data: Dict) -> TopicAnalysis:
        """Analyze chart for this topic."""
        pass

    @abstractmethod
    def get_key_houses(self) -> List[int]:
        """Get primary houses for this topic."""
        pass

    @abstractmethod
    def get_key_planets(self) -> List[str]:
        """Get primary planets for this topic."""
        pass

    def _get_house_lord(self, house: int, lagna: str) -> str:
        """Get the lord of a house based on lagna."""
        # Sign order from Aries
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                 "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

        # Lords of signs
        sign_lords = {
            "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
            "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
            "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
            "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
        }

        try:
            lagna_index = signs.index(lagna)
            house_sign_index = (lagna_index + house - 1) % 12
            house_sign = signs[house_sign_index]
            return sign_lords[house_sign]
        except (ValueError, KeyError):
            return ""

    def _assess_planet_strength(self, planet_data: Dict) -> float:
        """Assess planet's strength (0-1)."""
        dignity = planet_data.get("dignity", "")
        degree = planet_data.get("degree", 15.0)

        # Base strength from dignity
        dignity_strength = {
            "exalted": 0.95,
            "own": 0.80,
            "moolatrikona": 0.75,
            "friend": 0.65,
            "neutral": 0.50,
            "enemy": 0.35,
            "debilitated": 0.20
        }
        base = dignity_strength.get(dignity, 0.50)

        # Degree adjustments (stronger in middle degrees)
        if 10 <= degree <= 20:
            base += 0.05
        elif degree < 3 or degree > 27:
            base -= 0.05

        # Vargottama bonus
        if planet_data.get("is_vargottama"):
            base += 0.10

        return min(1.0, max(0.1, base))


class CareerPredictor(BaseTopicPredictor):
    """Predicts career and professional matters."""

    def __init__(self):
        super().__init__()
        self.topic = PredictionTopic.CAREER

    def get_key_houses(self) -> List[int]:
        return [1, 2, 6, 10, 11]

    def get_key_planets(self) -> List[str]:
        return ["Sun", "Saturn", "Mercury", "Jupiter", "Mars"]

    def analyze(self, chart_data: Dict) -> TopicAnalysis:
        """Analyze career potential."""
        primary_factors = []
        secondary_factors = []
        insights = []
        cautions = []

        planets = chart_data.get("planets", {})
        lagna = chart_data.get("lagna", "")
        yogas = chart_data.get("yogas", [])

        # Analyze 10th house lord
        tenth_lord = self._get_house_lord(10, lagna)
        if tenth_lord and tenth_lord in planets:
            lord_data = planets[tenth_lord]
            strength = self._assess_planet_strength(lord_data)

            influence = "positive" if strength >= 0.6 else "negative" if strength < 0.4 else "neutral"

            primary_factors.append(PredictionFactor(
                name=f"10th Lord ({tenth_lord})",
                category="house_lord",
                influence=influence,
                strength=strength,
                description=f"10th house lord {tenth_lord} in {lord_data.get('sign', '')} "
                           f"in house {lord_data.get('house', '')}",
                source="Career Analysis"
            ))

            if strength >= 0.7:
                insights.append(f"Strong 10th lord indicates career success and recognition")
            elif strength < 0.4:
                cautions.append(f"10th lord needs strengthening for career stability")

        # Analyze Sun (authority, leadership)
        if "Sun" in planets:
            sun_data = planets["Sun"]
            sun_strength = self._assess_planet_strength(sun_data)
            sun_house = sun_data.get("house", 0)

            influence = "positive" if sun_strength >= 0.6 else "neutral"
            if sun_house in [1, 10, 11]:
                influence = "positive"
                sun_strength = min(1.0, sun_strength + 0.1)

            primary_factors.append(PredictionFactor(
                name="Sun (Authority)",
                category="planetary",
                influence=influence,
                strength=sun_strength,
                description=f"Sun in {sun_data.get('sign', '')} indicates leadership potential",
                source="Career Analysis"
            ))

        # Analyze Saturn (career stability, hard work)
        if "Saturn" in planets:
            saturn_data = planets["Saturn"]
            saturn_strength = self._assess_planet_strength(saturn_data)
            saturn_house = saturn_data.get("house", 0)

            influence = "positive" if saturn_house in [3, 6, 10, 11] else "neutral"
            if saturn_data.get("dignity") == "exalted":
                insights.append("Exalted Saturn brings exceptional career achievements through discipline")

            primary_factors.append(PredictionFactor(
                name="Saturn (Discipline)",
                category="planetary",
                influence=influence,
                strength=saturn_strength,
                description=f"Saturn's placement affects work ethic and career longevity",
                source="Career Analysis"
            ))

        # Check career-related yogas
        career_yogas = ["Raja", "Budhaditya", "Hamsa", "Saraswati", "Amala"]
        for yoga in yogas:
            yoga_name = yoga.get("name", "")
            if any(cy.lower() in yoga_name.lower() for cy in career_yogas):
                strength_map = {"strong": 0.85, "moderate": 0.65, "weak": 0.45}
                strength = strength_map.get(yoga.get("strength", "moderate"), 0.5)

                secondary_factors.append(PredictionFactor(
                    name=yoga_name,
                    category="yoga",
                    influence="positive",
                    strength=strength,
                    description=f"{yoga_name} enhances career prospects",
                    source="Yoga Analysis"
                ))
                insights.append(f"{yoga_name} supports professional success")

        # Calculate overall strength
        all_factors = primary_factors + secondary_factors
        if all_factors:
            strength_score = sum(f.strength for f in all_factors) / len(all_factors)
        else:
            strength_score = 0.5

        return TopicAnalysis(
            topic=self.topic,
            primary_factors=primary_factors,
            secondary_factors=secondary_factors,
            timing_indicators=[],
            strength_score=round(strength_score, 3),
            key_insights=insights,
            cautions=cautions
        )


class RelationshipPredictor(BaseTopicPredictor):
    """Predicts relationship and marriage matters."""

    def __init__(self):
        super().__init__()
        self.topic = PredictionTopic.RELATIONSHIP

    def get_key_houses(self) -> List[int]:
        return [1, 5, 7, 8, 12]

    def get_key_planets(self) -> List[str]:
        return ["Venus", "Jupiter", "Moon", "Mars", "Rahu"]

    def analyze(self, chart_data: Dict) -> TopicAnalysis:
        """Analyze relationship potential."""
        primary_factors = []
        secondary_factors = []
        insights = []
        cautions = []

        planets = chart_data.get("planets", {})
        lagna = chart_data.get("lagna", "")
        yogas = chart_data.get("yogas", [])

        # Analyze 7th house lord
        seventh_lord = self._get_house_lord(7, lagna)
        if seventh_lord and seventh_lord in planets:
            lord_data = planets[seventh_lord]
            strength = self._assess_planet_strength(lord_data)
            house = lord_data.get("house", 0)

            influence = "positive" if strength >= 0.6 else "negative" if strength < 0.4 else "neutral"

            # 7th lord in certain houses
            if house in [1, 4, 7, 10]:
                influence = "positive"
                insights.append("7th lord in Kendra promises stable relationships")
            elif house in [6, 8, 12]:
                cautions.append("7th lord in dusthana may bring relationship challenges")

            primary_factors.append(PredictionFactor(
                name=f"7th Lord ({seventh_lord})",
                category="house_lord",
                influence=influence,
                strength=strength,
                description=f"7th house lord {seventh_lord} governs marriage and partnerships",
                source="Relationship Analysis"
            ))

        # Analyze Venus (love, harmony)
        if "Venus" in planets:
            venus_data = planets["Venus"]
            venus_strength = self._assess_planet_strength(venus_data)
            venus_sign = venus_data.get("sign", "")

            influence = "positive" if venus_strength >= 0.6 else "neutral"

            if venus_data.get("dignity") == "exalted":
                insights.append("Exalted Venus blesses with beautiful relationships")
            elif venus_data.get("dignity") == "debilitated":
                cautions.append("Venus needs attention for relationship harmony")

            primary_factors.append(PredictionFactor(
                name="Venus (Love)",
                category="planetary",
                influence=influence,
                strength=venus_strength,
                description=f"Venus in {venus_sign} shapes romantic nature and attractions",
                source="Relationship Analysis"
            ))

        # Analyze Jupiter (spouse, blessings)
        if "Jupiter" in planets:
            jupiter_data = planets["Jupiter"]
            jupiter_strength = self._assess_planet_strength(jupiter_data)

            # Jupiter aspects on 7th are beneficial
            jupiter_house = jupiter_data.get("house", 0)
            aspects_7th = jupiter_house in [1, 3, 7, 11]  # Jupiter aspects 5,7,9 from itself

            influence = "positive" if jupiter_strength >= 0.5 or aspects_7th else "neutral"

            secondary_factors.append(PredictionFactor(
                name="Jupiter (Blessings)",
                category="planetary",
                influence=influence,
                strength=jupiter_strength,
                description="Jupiter's influence on marriage and spouse quality",
                source="Relationship Analysis"
            ))

        # Check for Mars-7th house issues (Manglik)
        if "Mars" in planets:
            mars_data = planets["Mars"]
            mars_house = mars_data.get("house", 0)

            if mars_house in [1, 4, 7, 8, 12]:
                cautions.append(f"Mars in {mars_house}th house - Manglik consideration applies")
                secondary_factors.append(PredictionFactor(
                    name="Mars (Manglik)",
                    category="planetary",
                    influence="mixed",
                    strength=0.5,
                    description="Manglik dosha present - requires matching consideration",
                    source="Relationship Analysis"
                ))

        # Calculate overall strength
        all_factors = primary_factors + secondary_factors
        if all_factors:
            strength_score = sum(f.strength for f in all_factors) / len(all_factors)
        else:
            strength_score = 0.5

        return TopicAnalysis(
            topic=self.topic,
            primary_factors=primary_factors,
            secondary_factors=secondary_factors,
            timing_indicators=[],
            strength_score=round(strength_score, 3),
            key_insights=insights,
            cautions=cautions
        )


class WealthPredictor(BaseTopicPredictor):
    """Predicts wealth and financial matters."""

    def __init__(self):
        super().__init__()
        self.topic = PredictionTopic.WEALTH

    def get_key_houses(self) -> List[int]:
        return [1, 2, 5, 9, 11]

    def get_key_planets(self) -> List[str]:
        return ["Jupiter", "Venus", "Mercury", "Moon", "Sun"]

    def analyze(self, chart_data: Dict) -> TopicAnalysis:
        """Analyze wealth potential."""
        primary_factors = []
        secondary_factors = []
        insights = []
        cautions = []

        planets = chart_data.get("planets", {})
        lagna = chart_data.get("lagna", "")
        yogas = chart_data.get("yogas", [])

        # Analyze 2nd house lord (accumulated wealth)
        second_lord = self._get_house_lord(2, lagna)
        if second_lord and second_lord in planets:
            lord_data = planets[second_lord]
            strength = self._assess_planet_strength(lord_data)
            house = lord_data.get("house", 0)

            influence = "positive" if strength >= 0.6 else "neutral"
            if house in [1, 2, 5, 9, 10, 11]:
                influence = "positive"
                insights.append("2nd lord well-placed supports wealth accumulation")

            primary_factors.append(PredictionFactor(
                name=f"2nd Lord ({second_lord})",
                category="house_lord",
                influence=influence,
                strength=strength,
                description=f"2nd house lord governs accumulated wealth and family resources",
                source="Wealth Analysis"
            ))

        # Analyze 11th house lord (gains)
        eleventh_lord = self._get_house_lord(11, lagna)
        if eleventh_lord and eleventh_lord in planets:
            lord_data = planets[eleventh_lord]
            strength = self._assess_planet_strength(lord_data)

            influence = "positive" if strength >= 0.55 else "neutral"

            primary_factors.append(PredictionFactor(
                name=f"11th Lord ({eleventh_lord})",
                category="house_lord",
                influence=influence,
                strength=strength,
                description="11th house lord governs gains and income",
                source="Wealth Analysis"
            ))

        # Analyze Jupiter (wealth, expansion)
        if "Jupiter" in planets:
            jupiter_data = planets["Jupiter"]
            jupiter_strength = self._assess_planet_strength(jupiter_data)

            influence = "positive" if jupiter_strength >= 0.6 else "neutral"

            if jupiter_data.get("dignity") == "exalted":
                insights.append("Exalted Jupiter promises significant wealth")

            primary_factors.append(PredictionFactor(
                name="Jupiter (Abundance)",
                category="planetary",
                influence=influence,
                strength=jupiter_strength,
                description="Jupiter governs wealth expansion and prosperity",
                source="Wealth Analysis"
            ))

        # Check for Dhana Yogas
        wealth_yogas = ["Dhana", "Lakshmi", "Gaja-Kesari", "Chandra-Mangala"]
        for yoga in yogas:
            yoga_name = yoga.get("name", "")
            if any(wy.lower() in yoga_name.lower() for wy in wealth_yogas):
                strength_map = {"strong": 0.90, "moderate": 0.70, "weak": 0.50}
                strength = strength_map.get(yoga.get("strength", "moderate"), 0.6)

                secondary_factors.append(PredictionFactor(
                    name=yoga_name,
                    category="yoga",
                    influence="positive",
                    strength=strength,
                    description=f"{yoga_name} is a wealth-giving combination",
                    source="Yoga Analysis"
                ))
                insights.append(f"{yoga_name} indicates wealth potential")

        # Calculate overall strength
        all_factors = primary_factors + secondary_factors
        if all_factors:
            strength_score = sum(f.strength for f in all_factors) / len(all_factors)
        else:
            strength_score = 0.5

        return TopicAnalysis(
            topic=self.topic,
            primary_factors=primary_factors,
            secondary_factors=secondary_factors,
            timing_indicators=[],
            strength_score=round(strength_score, 3),
            key_insights=insights,
            cautions=cautions
        )


class HealthPredictor(BaseTopicPredictor):
    """Predicts health and vitality matters."""

    def __init__(self):
        super().__init__()
        self.topic = PredictionTopic.HEALTH

    def get_key_houses(self) -> List[int]:
        return [1, 6, 8, 12]

    def get_key_planets(self) -> List[str]:
        return ["Sun", "Moon", "Mars", "Saturn"]

    def analyze(self, chart_data: Dict) -> TopicAnalysis:
        """Analyze health indicators."""
        primary_factors = []
        secondary_factors = []
        insights = []
        cautions = []

        planets = chart_data.get("planets", {})
        lagna = chart_data.get("lagna", "")

        # Analyze Lagna lord (vitality)
        lagna_lord = self._get_house_lord(1, lagna)
        if lagna_lord and lagna_lord in planets:
            lord_data = planets[lagna_lord]
            strength = self._assess_planet_strength(lord_data)
            house = lord_data.get("house", 0)

            influence = "positive" if strength >= 0.6 else "negative" if strength < 0.4 else "neutral"

            if house in [6, 8, 12]:
                cautions.append("Lagna lord in dusthana requires health attention")
                influence = "negative" if influence != "positive" else "mixed"

            primary_factors.append(PredictionFactor(
                name=f"Lagna Lord ({lagna_lord})",
                category="house_lord",
                influence=influence,
                strength=strength,
                description="Lagna lord determines overall vitality and constitution",
                source="Health Analysis"
            ))

            if strength >= 0.7:
                insights.append("Strong Lagna lord indicates robust constitution")

        # Analyze Sun (vitality, heart)
        if "Sun" in planets:
            sun_data = planets["Sun"]
            sun_strength = self._assess_planet_strength(sun_data)

            influence = "positive" if sun_strength >= 0.6 else "neutral"

            primary_factors.append(PredictionFactor(
                name="Sun (Vitality)",
                category="planetary",
                influence=influence,
                strength=sun_strength,
                description="Sun governs vitality, heart, and overall energy",
                source="Health Analysis"
            ))

        # Analyze Moon (mind, emotions)
        if "Moon" in planets:
            moon_data = planets["Moon"]
            moon_strength = self._assess_planet_strength(moon_data)

            influence = "positive" if moon_strength >= 0.55 else "neutral"

            if moon_data.get("dignity") == "debilitated":
                cautions.append("Moon needs strengthening for mental wellness")

            primary_factors.append(PredictionFactor(
                name="Moon (Mind)",
                category="planetary",
                influence=influence,
                strength=moon_strength,
                description="Moon governs mental health and emotional balance",
                source="Health Analysis"
            ))

        # Check 6th lord (diseases)
        sixth_lord = self._get_house_lord(6, lagna)
        if sixth_lord and sixth_lord in planets:
            lord_data = planets[sixth_lord]
            house = lord_data.get("house", 0)

            # 6th lord in certain houses
            if house in [6, 8, 12]:
                insights.append("6th lord well-contained reduces health issues")
            elif house in [1, 7]:
                cautions.append("6th lord placement requires health vigilance")

        # Calculate overall strength
        all_factors = primary_factors + secondary_factors
        if all_factors:
            strength_score = sum(f.strength for f in all_factors) / len(all_factors)
        else:
            strength_score = 0.5

        return TopicAnalysis(
            topic=self.topic,
            primary_factors=primary_factors,
            secondary_factors=secondary_factors,
            timing_indicators=[],
            strength_score=round(strength_score, 3),
            key_insights=insights,
            cautions=cautions
        )


class TimingPredictor(BaseTopicPredictor):
    """Predicts timing of events using dasha-transit."""

    def __init__(self):
        super().__init__()
        self.topic = PredictionTopic.TIMING

    def get_key_houses(self) -> List[int]:
        return list(range(1, 13))  # All houses relevant for timing

    def get_key_planets(self) -> List[str]:
        return ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

    def analyze(self, chart_data: Dict) -> TopicAnalysis:
        """Analyze timing indicators."""
        primary_factors = []
        secondary_factors = []
        insights = []
        cautions = []
        timing_indicators = []

        dasha = chart_data.get("dasha", {})
        planets = chart_data.get("planets", {})

        # Current dasha analysis
        mahadasha = dasha.get("current_mahadasha", "")
        antardasha = dasha.get("current_antardasha", "")

        if mahadasha:
            md_planet_data = planets.get(mahadasha, {})
            md_strength = self._assess_planet_strength(md_planet_data) if md_planet_data else 0.5

            influence = "positive" if md_strength >= 0.6 else "negative" if md_strength < 0.4 else "neutral"

            primary_factors.append(PredictionFactor(
                name=f"{mahadasha} Mahadasha",
                category="dasha",
                influence=influence,
                strength=md_strength,
                description=f"Currently running {mahadasha} major period",
                source="Dasha Analysis"
            ))

            # Dasha lord significations
            dasha_meanings = {
                "Sun": "authority, father, government, recognition",
                "Moon": "mind, mother, public, emotions",
                "Mars": "energy, siblings, property, courage",
                "Mercury": "intellect, communication, business",
                "Jupiter": "wisdom, children, luck, expansion",
                "Venus": "relationships, luxury, arts, vehicles",
                "Saturn": "discipline, delays, hard work, longevity",
                "Rahu": "foreign, unconventional, sudden changes",
                "Ketu": "spirituality, detachment, past karma"
            }

            if mahadasha in dasha_meanings:
                insights.append(f"{mahadasha} period emphasizes: {dasha_meanings[mahadasha]}")

            timing_indicators.append({
                "period": f"{mahadasha}-{antardasha}",
                "type": "dasha",
                "significance": f"Major life themes governed by {mahadasha}"
            })

        if antardasha:
            ad_planet_data = planets.get(antardasha, {})
            ad_strength = self._assess_planet_strength(ad_planet_data) if ad_planet_data else 0.5

            influence = "positive" if ad_strength >= 0.6 else "neutral"

            secondary_factors.append(PredictionFactor(
                name=f"{antardasha} Antardasha",
                category="dasha",
                influence=influence,
                strength=ad_strength,
                description=f"Currently running {antardasha} sub-period within {mahadasha}",
                source="Dasha Analysis"
            ))

        # Calculate overall strength
        all_factors = primary_factors + secondary_factors
        if all_factors:
            strength_score = sum(f.strength for f in all_factors) / len(all_factors)
        else:
            strength_score = 0.5

        return TopicAnalysis(
            topic=self.topic,
            primary_factors=primary_factors,
            secondary_factors=secondary_factors,
            timing_indicators=timing_indicators,
            strength_score=round(strength_score, 3),
            key_insights=insights,
            cautions=cautions
        )


class TopicPredictorFactory:
    """Factory for creating topic-specific predictors."""

    _predictors = {
        PredictionTopic.CAREER: CareerPredictor,
        PredictionTopic.RELATIONSHIP: RelationshipPredictor,
        PredictionTopic.WEALTH: WealthPredictor,
        PredictionTopic.HEALTH: HealthPredictor,
        PredictionTopic.TIMING: TimingPredictor,
    }

    @classmethod
    def get_predictor(cls, topic: PredictionTopic) -> BaseTopicPredictor:
        """Get predictor for a topic."""
        predictor_class = cls._predictors.get(topic)
        if predictor_class:
            return predictor_class()
        # Return career predictor as default
        return CareerPredictor()

    @classmethod
    def get_all_predictors(cls) -> Dict[PredictionTopic, BaseTopicPredictor]:
        """Get all available predictors."""
        return {topic: cls.get_predictor(topic) for topic in cls._predictors}


def analyze_topic(chart_data: Dict, topic: str) -> TopicAnalysis:
    """
    Convenience function to analyze a topic.

    Args:
        chart_data: Chart data dict
        topic: Topic string

    Returns:
        TopicAnalysis
    """
    topic_enum = PredictionTopic(topic)
    predictor = TopicPredictorFactory.get_predictor(topic_enum)
    return predictor.analyze(chart_data)
