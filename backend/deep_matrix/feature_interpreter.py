"""
Feature Interpreter - Maps Features to Astrological Meanings
=============================================================

Phase D: Creates human-readable interpretations for ML features.

This module bridges the gap between:
- Generic feature names (feature_352, feature_829)
- Actual astrological meanings (Venus in 7th house, Jupiter aspect)

The interpreter:
1. Maps feature indices to schema names
2. Generates natural language descriptions
3. Provides context for predictions
4. Explains why a prediction was made

Example:
    feature_352 -> "Venus_house" -> "Venus in 7th house"
    -> "Venus, the natural significator of marriage, is placed in the
       7th house of partnerships, indicating strong marriage potential"
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import re


@dataclass
class FeatureInterpretation:
    """Complete interpretation of a feature."""
    index: int
    name: str
    group: str
    short_description: str
    detailed_description: str
    astrological_significance: str
    typical_range: Tuple[float, float]
    positive_meaning: str
    negative_meaning: str


class ComprehensiveFeatureInterpreter:
    """
    Comprehensive interpreter for Deep Matrix features.

    Provides multiple levels of interpretation:
    1. Technical: feature_352 -> Venus_house
    2. Descriptive: Venus is in house 7
    3. Astrological: Marriage significator in partnership house
    4. Predictive: Strong indication of marriage potential
    """

    # Planet meanings
    PLANET_MEANINGS = {
        "sun": {
            "name": "Sun",
            "sanskrit": "Surya",
            "nature": "Soul, Self, Authority",
            "significations": ["father", "government", "leadership", "health", "ego", "vitality"],
            "positive": "Strong willpower, leadership ability, good health",
            "negative": "Ego issues, conflicts with authority, health problems"
        },
        "moon": {
            "name": "Moon",
            "sanskrit": "Chandra",
            "nature": "Mind, Emotions, Mother",
            "significations": ["mother", "emotions", "mind", "public", "travel", "liquids"],
            "positive": "Emotional stability, good mental health, popularity",
            "negative": "Mood swings, anxiety, maternal relationship issues"
        },
        "mars": {
            "name": "Mars",
            "sanskrit": "Mangal/Kuja",
            "nature": "Energy, Courage, Action",
            "significations": ["siblings", "courage", "property", "surgery", "accidents", "sports"],
            "positive": "High energy, courage, athletic ability, technical skills",
            "negative": "Aggression, accidents, conflicts, surgical operations"
        },
        "mercury": {
            "name": "Mercury",
            "sanskrit": "Budha",
            "nature": "Intellect, Communication, Business",
            "significations": ["communication", "intellect", "business", "maternal uncle", "skin"],
            "positive": "Sharp intellect, good communication, business acumen",
            "negative": "Nervous disorders, speech issues, skin problems"
        },
        "jupiter": {
            "name": "Jupiter",
            "sanskrit": "Guru/Brihaspati",
            "nature": "Wisdom, Fortune, Expansion",
            "significations": ["wisdom", "fortune", "children", "higher education", "religion", "husband"],
            "positive": "Wisdom, good fortune, children, spiritual growth",
            "negative": "Overconfidence, weight issues, liver problems"
        },
        "venus": {
            "name": "Venus",
            "sanskrit": "Shukra",
            "nature": "Love, Beauty, Luxury",
            "significations": ["wife", "marriage", "luxury", "arts", "vehicles", "beauty"],
            "positive": "Happy marriage, artistic talent, material comforts",
            "negative": "Relationship problems, overindulgence, reproductive issues"
        },
        "saturn": {
            "name": "Saturn",
            "sanskrit": "Shani",
            "nature": "Discipline, Karma, Delays",
            "significations": ["longevity", "career", "discipline", "hardship", "servants", "chronic illness"],
            "positive": "Discipline, longevity, career success through hard work",
            "negative": "Delays, obstacles, chronic health issues, depression"
        },
        "rahu": {
            "name": "Rahu",
            "sanskrit": "Rahu (North Node)",
            "nature": "Obsession, Foreign, Unconventional",
            "significations": ["foreign", "obsession", "technology", "sudden events", "illusion"],
            "positive": "Foreign success, technological skills, unconventional success",
            "negative": "Confusion, addiction, sudden downfalls, deception"
        },
        "ketu": {
            "name": "Ketu",
            "sanskrit": "Ketu (South Node)",
            "nature": "Spirituality, Detachment, Past",
            "significations": ["spirituality", "past life", "liberation", "loss", "mysticism"],
            "positive": "Spiritual wisdom, intuition, liberation",
            "negative": "Losses, accidents, mysterious ailments"
        }
    }

    # House meanings
    HOUSE_MEANINGS = {
        1: {
            "name": "1st House (Lagna/Ascendant)",
            "domain": "Self, Body, Personality",
            "significations": ["self", "personality", "physical body", "appearance", "head", "beginnings"],
            "natural_ruler": "Mars (Aries)"
        },
        2: {
            "name": "2nd House (Dhana Bhava)",
            "domain": "Wealth, Family, Speech",
            "significations": ["wealth", "family", "speech", "food", "right eye", "face"],
            "natural_ruler": "Venus (Taurus)"
        },
        3: {
            "name": "3rd House (Sahaja Bhava)",
            "domain": "Siblings, Courage, Communication",
            "significations": ["siblings", "courage", "communication", "short travels", "arms", "skills"],
            "natural_ruler": "Mercury (Gemini)"
        },
        4: {
            "name": "4th House (Sukha Bhava)",
            "domain": "Mother, Home, Happiness",
            "significations": ["mother", "home", "property", "vehicles", "education", "chest"],
            "natural_ruler": "Moon (Cancer)"
        },
        5: {
            "name": "5th House (Putra Bhava)",
            "domain": "Children, Creativity, Romance",
            "significations": ["children", "creativity", "romance", "education", "speculation", "stomach"],
            "natural_ruler": "Sun (Leo)"
        },
        6: {
            "name": "6th House (Ripu Bhava)",
            "domain": "Enemies, Disease, Service",
            "significations": ["enemies", "disease", "service", "daily work", "debts", "intestines"],
            "natural_ruler": "Mercury (Virgo)"
        },
        7: {
            "name": "7th House (Kalatra Bhava)",
            "domain": "Marriage, Partnerships, Business",
            "significations": ["spouse", "marriage", "partnerships", "business", "public dealings", "reproductive organs"],
            "natural_ruler": "Venus (Libra)"
        },
        8: {
            "name": "8th House (Randhra Bhava)",
            "domain": "Longevity, Transformation, Secrets",
            "significations": ["death", "longevity", "inheritance", "occult", "transformation", "reproductive organs"],
            "natural_ruler": "Mars (Scorpio)"
        },
        9: {
            "name": "9th House (Dharma Bhava)",
            "domain": "Fortune, Father, Higher Learning",
            "significations": ["fortune", "father", "religion", "higher education", "long travels", "thighs"],
            "natural_ruler": "Jupiter (Sagittarius)"
        },
        10: {
            "name": "10th House (Karma Bhava)",
            "domain": "Career, Status, Public Life",
            "significations": ["career", "status", "authority", "public life", "father's profession", "knees"],
            "natural_ruler": "Saturn (Capricorn)"
        },
        11: {
            "name": "11th House (Labha Bhava)",
            "domain": "Gains, Friends, Aspirations",
            "significations": ["gains", "income", "friends", "elder siblings", "wishes", "ankles"],
            "natural_ruler": "Saturn (Aquarius)"
        },
        12: {
            "name": "12th House (Vyaya Bhava)",
            "domain": "Losses, Moksha, Foreign Lands",
            "significations": ["losses", "expenditure", "foreign", "spirituality", "sleep", "feet"],
            "natural_ruler": "Jupiter (Pisces)"
        }
    }

    # Dignity meanings
    DIGNITY_MEANINGS = {
        "exalted": {
            "strength": 1.0,
            "description": "Exalted - Highest dignity",
            "effect": "Planet functions at its best, giving excellent results",
            "example": "Sun in Aries, Moon in Taurus, Mars in Capricorn"
        },
        "own": {
            "strength": 0.8,
            "description": "Own Sign - Strong placement",
            "effect": "Planet is comfortable and gives good results",
            "example": "Sun in Leo, Moon in Cancer, Mars in Aries/Scorpio"
        },
        "moolatrikona": {
            "strength": 0.85,
            "description": "Moolatrikona - Office position",
            "effect": "Planet functions very well, almost as good as exaltation",
            "example": "Sun in Leo 0-20°, Moon in Taurus 4-30°"
        },
        "friend": {
            "strength": 0.6,
            "description": "Friend's Sign - Comfortable",
            "effect": "Planet is supported and gives moderate positive results",
            "example": "Jupiter in Cancer (friend Moon's sign)"
        },
        "neutral": {
            "strength": 0.5,
            "description": "Neutral Sign - Mixed results",
            "effect": "Planet gives mixed results, neither strongly positive nor negative",
            "example": "Mercury in Cancer (neutral to Moon)"
        },
        "enemy": {
            "strength": 0.3,
            "description": "Enemy's Sign - Uncomfortable",
            "effect": "Planet struggles and may give challenging results",
            "example": "Sun in Libra (enemy Venus's sign)"
        },
        "debilitated": {
            "strength": 0.1,
            "description": "Debilitated - Lowest dignity",
            "effect": "Planet is weakest here, giving difficult results",
            "example": "Sun in Libra, Moon in Scorpio, Mars in Cancer"
        }
    }

    # Yoga meanings
    YOGA_MEANINGS = {
        "gajakesari": "Gajakesari Yoga: Jupiter in kendra from Moon. Gives wisdom, eloquence, and lasting fame.",
        "raja": "Raja Yoga: Connection between kendra and trikona lords. Gives power, authority, and status.",
        "dhana": "Dhana Yoga: Connection between wealth-giving houses. Indicates financial prosperity.",
        "hamsa": "Hamsa Yoga: Jupiter in own/exalted sign in kendra. Gives righteousness and spiritual wisdom.",
        "malavya": "Malavya Yoga: Venus in own/exalted sign in kendra. Gives luxury, beauty, and artistic talent.",
        "ruchaka": "Ruchaka Yoga: Mars in own/exalted sign in kendra. Gives courage, leadership, and physical strength.",
        "bhadra": "Bhadra Yoga: Mercury in own/exalted sign in kendra. Gives intellect, business acumen, and eloquence.",
        "sasa": "Sasa Yoga: Saturn in own/exalted sign in kendra. Gives authority, land, and subordinates.",
        "lakshmi": "Lakshmi Yoga: Lagna lord strong, 9th lord in kendra/trikona. Indicates great wealth and fortune.",
        "kemadruma": "Kemadruma Yoga: No planets in 2nd/12th from Moon. Can indicate poverty and loneliness (negative).",
        "shakata": "Shakata Yoga: Moon in 6th/8th from Jupiter. Can indicate financial fluctuations (negative).",
        "budha_aditya": "Budha-Aditya Yoga: Sun-Mercury conjunction. Gives intelligence and success in intellectual pursuits.",
        "chandra_mangala": "Chandra-Mangala Yoga: Moon-Mars conjunction. Gives wealth through bold endeavors."
    }

    def __init__(self, feature_schema=None):
        """Initialize with optional feature schema."""
        self.schema = feature_schema
        self._feature_names = None
        self._interpretations_cache = {}

    def set_feature_names(self, names: List[str]):
        """Set feature names directly."""
        self._feature_names = names

    def get_feature_name(self, index: int) -> str:
        """Get feature name by index."""
        if self._feature_names and index < len(self._feature_names):
            return self._feature_names[index]
        if self.schema:
            return self.schema.get_feature_by_index(index)
        return f"feature_{index}"

    def interpret(self, feature_name: str, value: float = None) -> FeatureInterpretation:
        """
        Get comprehensive interpretation of a feature.

        Args:
            feature_name: Name of the feature (e.g., "Venus_house", "yoga_gajakesari")
            value: Optional feature value for context

        Returns:
            FeatureInterpretation with all levels of meaning
        """
        # Check cache
        cache_key = f"{feature_name}_{value}"
        if cache_key in self._interpretations_cache:
            return self._interpretations_cache[cache_key]

        name_lower = feature_name.lower()

        # Determine group
        group = self._determine_group(name_lower)

        # Get short description
        short_desc = self._get_short_description(feature_name, value)

        # Get detailed description
        detailed_desc = self._get_detailed_description(feature_name, value)

        # Get astrological significance
        astro_significance = self._get_astrological_significance(feature_name, value)

        # Get typical range
        typical_range = self._get_typical_range(name_lower)

        # Get positive/negative meanings
        positive, negative = self._get_value_meanings(feature_name, value)

        interpretation = FeatureInterpretation(
            index=self._feature_names.index(feature_name) if self._feature_names and feature_name in self._feature_names else -1,
            name=feature_name,
            group=group,
            short_description=short_desc,
            detailed_description=detailed_desc,
            astrological_significance=astro_significance,
            typical_range=typical_range,
            positive_meaning=positive,
            negative_meaning=negative
        )

        self._interpretations_cache[cache_key] = interpretation
        return interpretation

    def _determine_group(self, name_lower: str) -> str:
        """Determine which feature group this belongs to."""
        if any(p in name_lower for p in ["sun_", "moon_", "mars_", "mercury_", "jupiter_", "venus_", "saturn_", "rahu_", "ketu_"]):
            if "dignity" in name_lower:
                return "dignity"
            elif "house" in name_lower:
                return "planet_position"
            elif "nakshatra" in name_lower:
                return "nakshatra"
            elif "bala" in name_lower:
                return "shadbala"
            else:
                return "planet"
        elif "aspect_" in name_lower:
            return "aspect"
        elif "conjunction_" in name_lower:
            return "conjunction"
        elif "yoga_" in name_lower:
            return "yoga"
        elif "house_" in name_lower:
            return "house"
        elif "dasha" in name_lower or "md_" in name_lower or "ad_" in name_lower:
            return "dasha"
        elif "transit" in name_lower:
            return "transit"
        elif "ashtakavarga" in name_lower:
            return "ashtakavarga"
        elif "rel_" in name_lower:
            return "relationship"
        else:
            return "general"

    def _get_short_description(self, feature_name: str, value: float = None) -> str:
        """Get a short (5-10 word) description."""
        name_lower = feature_name.lower()

        # Planet-based features
        for planet_key, planet_info in self.PLANET_MEANINGS.items():
            if planet_key in name_lower:
                planet_name = planet_info["name"]

                if "house" in name_lower and value is not None:
                    house = int(value) if value >= 1 else int(value * 12) + 1
                    return f"{planet_name} in {house}th house"
                elif "_is_exalted" in name_lower:
                    return f"{planet_name} exalted" if value else f"{planet_name} not exalted"
                elif "_is_debilitated" in name_lower:
                    return f"{planet_name} debilitated" if value else f"{planet_name} not debilitated"
                elif "_is_retrograde" in name_lower:
                    return f"{planet_name} retrograde" if value else f"{planet_name} direct"
                elif "_is_combust" in name_lower:
                    return f"{planet_name} combust" if value else f"{planet_name} not combust"
                elif "dignity" in name_lower:
                    return f"{planet_name} dignity status"
                elif "strength" in name_lower:
                    return f"{planet_name} strength level"
                elif "nakshatra" in name_lower:
                    return f"{planet_name} nakshatra position"

        # Aspect features
        if "aspect_" in name_lower:
            parts = name_lower.replace("aspect_", "").split("_to_")
            if len(parts) == 2:
                p1 = parts[0].title()
                p2 = parts[1].split("_")[0].title()
                if "exists" in name_lower:
                    return f"{p1} aspects {p2}" if value else f"No {p1}-{p2} aspect"
                else:
                    return f"{p1}-{p2} aspect strength"

        # Conjunction features
        if "conjunction_" in name_lower:
            parts = name_lower.replace("conjunction_", "").replace("_exists", "").split("_")
            if len(parts) >= 2:
                return f"{parts[0].title()}-{parts[1].title()} conjunction"

        # Yoga features
        if "yoga_" in name_lower:
            yoga_name = name_lower.replace("yoga_", "").replace("_", " ").title()
            return f"{yoga_name} yoga present" if value else f"No {yoga_name} yoga"

        # House features
        for house_num in range(1, 13):
            if f"house_{house_num}_" in name_lower:
                if "lord" in name_lower:
                    return f"{house_num}th house lord status"
                else:
                    return f"{house_num}th house indicator"

        # Dasha features
        if "md_" in name_lower:
            return "Mahadasha indicator"
        elif "ad_" in name_lower:
            return "Antardasha indicator"
        elif "dasha" in name_lower:
            return "Dasha timing factor"

        # Relationship features
        if "rel_" in name_lower:
            if "7th" in name_lower:
                return "7th house marriage indicator"
            elif "venus" in name_lower:
                return "Venus relationship factor"
            elif "timing" in name_lower:
                return "Marriage timing factor"
            else:
                return "Relationship indicator"

        return feature_name.replace("_", " ").title()

    def _get_detailed_description(self, feature_name: str, value: float = None) -> str:
        """Get a detailed paragraph-length description."""
        name_lower = feature_name.lower()

        # Planet-based features
        for planet_key, planet_info in self.PLANET_MEANINGS.items():
            if planet_key in name_lower:
                planet_name = planet_info["name"]
                nature = planet_info["nature"]

                if "house" in name_lower and value is not None:
                    house = int(value) if value >= 1 else int(value * 12) + 1
                    if house in self.HOUSE_MEANINGS:
                        house_info = self.HOUSE_MEANINGS[house]
                        return (
                            f"{planet_name}, the planet of {nature}, is placed in the "
                            f"{house_info['name']}. This house governs {house_info['domain']}. "
                            f"Key significations include: {', '.join(house_info['significations'][:4])}."
                        )

                if "_is_exalted" in name_lower:
                    return (
                        f"{planet_name} is in its sign of exaltation, the highest dignity. "
                        f"When exalted, {planet_name} gives its best results: {planet_info['positive']}."
                    )

                if "_is_debilitated" in name_lower:
                    return (
                        f"{planet_name} is in its sign of debilitation, the lowest dignity. "
                        f"This can manifest as: {planet_info['negative']}. However, neecha-bhanga "
                        f"(cancellation of debilitation) can mitigate these effects."
                    )

        # Yoga features
        if "yoga_" in name_lower:
            yoga_key = name_lower.replace("yoga_", "").split("_")[0]
            if yoga_key in self.YOGA_MEANINGS:
                return self.YOGA_MEANINGS[yoga_key]

        # Aspect features
        if "aspect_" in name_lower:
            parts = name_lower.replace("aspect_", "").split("_to_")
            if len(parts) == 2:
                p1 = parts[0].title()
                p2 = parts[1].split("_")[0].title()
                p1_info = self.PLANET_MEANINGS.get(parts[0], {})
                p2_info = self.PLANET_MEANINGS.get(parts[1].split("_")[0], {})

                return (
                    f"Aspect between {p1} ({p1_info.get('nature', '')}) and "
                    f"{p2} ({p2_info.get('nature', '')}). When these planets aspect each other, "
                    f"their energies combine and influence each other's significations."
                )

        return self._get_short_description(feature_name, value)

    def _get_astrological_significance(self, feature_name: str, value: float = None) -> str:
        """Get the astrological significance for predictions."""
        name_lower = feature_name.lower()

        # Marriage/relationship features
        if "rel_" in name_lower or "7th" in name_lower or "venus" in name_lower:
            if "7th_lord" in name_lower and "house" in name_lower:
                return (
                    "The placement of the 7th lord is crucial for marriage timing and quality. "
                    "Its house position indicates where marriage-related activities manifest."
                )
            elif "venus" in name_lower and "dignity" in name_lower:
                return (
                    "Venus's dignity is critical for marriage happiness. Strong Venus indicates "
                    "harmonious relationships, while weak Venus may indicate relationship challenges."
                )
            elif "darakaraka" in name_lower:
                return (
                    "The Darakaraka (lowest degree planet excluding Rahu/Ketu) is the Jaimini "
                    "significator of spouse. Its position indicates spouse characteristics."
                )

        # Career features
        if "10th" in name_lower or ("saturn" in name_lower and "career" not in name_lower):
            return (
                "The 10th house and its lord govern career, profession, and public standing. "
                "Saturn's influence here relates to discipline and long-term career building."
            )

        # Wealth features
        if "2nd" in name_lower or "11th" in name_lower or "dhana" in name_lower:
            return (
                "The 2nd and 11th houses are primary indicators of wealth and income. "
                "Strong connections indicate financial prosperity."
            )

        return "This factor contributes to the overall astrological assessment."

    def _get_typical_range(self, name_lower: str) -> Tuple[float, float]:
        """Get typical value range for the feature."""
        if "_is_" in name_lower or "exists" in name_lower:
            return (0.0, 1.0)  # Binary
        elif "house" in name_lower and "strength" not in name_lower:
            return (1.0, 12.0)  # House numbers
        elif "sign" in name_lower:
            return (1.0, 12.0)  # Sign numbers
        elif "nakshatra" in name_lower:
            return (0.0, 27.0)  # Nakshatra numbers
        elif "strength" in name_lower or "score" in name_lower:
            return (0.0, 1.0)  # Normalized strength
        elif "bala" in name_lower:
            return (0.0, 1.0)  # Shadbala normalized
        elif "ashtakavarga" in name_lower:
            return (0.0, 8.0)  # Bindus
        else:
            return (0.0, 1.0)  # Default normalized

    def _get_value_meanings(self, feature_name: str, value: float = None) -> Tuple[str, str]:
        """Get positive and negative interpretations."""
        name_lower = feature_name.lower()

        # Planet dignity features
        for planet_key, planet_info in self.PLANET_MEANINGS.items():
            if planet_key in name_lower:
                return (planet_info["positive"], planet_info["negative"])

        # House features
        for house_num in range(1, 13):
            if f"house_{house_num}" in name_lower:
                house_info = self.HOUSE_MEANINGS.get(house_num, {})
                return (
                    f"Strong {house_num}th house: Good for {', '.join(house_info.get('significations', [])[:2])}",
                    f"Weak {house_num}th house: Challenges in {', '.join(house_info.get('significations', [])[:2])}"
                )

        return ("Positive indicator", "Negative indicator")

    def explain_prediction(
        self,
        top_features: List[Tuple[str, float]],
        prediction_score: float,
        event_type: str = "marriage"
    ) -> str:
        """
        Generate a natural language explanation of why a prediction was made.

        Args:
            top_features: List of (feature_name, importance) tuples
            prediction_score: The predicted score (0-1)
            event_type: Type of event (marriage, career, etc.)

        Returns:
            Human-readable explanation
        """
        explanation_parts = []

        # Opening based on prediction
        if prediction_score >= 0.7:
            outcome = "strong positive"
        elif prediction_score >= 0.5:
            outcome = "moderately positive"
        elif prediction_score >= 0.3:
            outcome = "mixed"
        else:
            outcome = "challenging"

        explanation_parts.append(
            f"This chart shows {outcome} indications for {event_type} (score: {prediction_score:.0%})."
        )

        # Key factors
        explanation_parts.append("\nKey contributing factors:")

        for i, (feature_name, importance) in enumerate(top_features[:5]):
            interp = self.interpret(feature_name)
            explanation_parts.append(
                f"\n{i+1}. {interp.short_description}"
            )
            if importance > 0.1:
                explanation_parts.append(f"   {interp.astrological_significance}")

        return "\n".join(explanation_parts)


# Singleton instance
_interpreter: Optional[ComprehensiveFeatureInterpreter] = None


def get_interpreter() -> ComprehensiveFeatureInterpreter:
    """Get the global feature interpreter instance."""
    global _interpreter
    if _interpreter is None:
        _interpreter = ComprehensiveFeatureInterpreter()
    return _interpreter


# Convenience functions
def interpret_feature(feature_name: str, value: float = None) -> str:
    """Quick interpretation of a single feature."""
    interpreter = get_interpreter()
    interp = interpreter.interpret(feature_name, value)
    return interp.detailed_description


def explain_top_features(
    top_features: List[Tuple[str, float]],
    prediction_score: float,
    event_type: str = "marriage"
) -> str:
    """Generate explanation from top features."""
    interpreter = get_interpreter()
    return interpreter.explain_prediction(top_features, prediction_score, event_type)


if __name__ == "__main__":
    # Test the interpreter
    interpreter = ComprehensiveFeatureInterpreter()

    test_features = [
        ("Venus_house", 7),
        ("Jupiter_is_exalted", 1),
        ("yoga_gajakesari", 1),
        ("aspect_Jupiter_to_Venus_exists", 1),
        ("rel_7th_lord_dignity", 0.8),
        ("Saturn_is_retrograde", 1),
        ("house_7_lord_house", 9)
    ]

    print("=" * 60)
    print("FEATURE INTERPRETATION TEST")
    print("=" * 60)

    for feature_name, value in test_features:
        interp = interpreter.interpret(feature_name, value)
        print(f"\n{feature_name} = {value}")
        print(f"  Group: {interp.group}")
        print(f"  Short: {interp.short_description}")
        print(f"  Detailed: {interp.detailed_description[:100]}...")

    # Test prediction explanation
    print("\n" + "=" * 60)
    print("PREDICTION EXPLANATION TEST")
    print("=" * 60)

    top_features = [
        ("Venus_house", 0.15),
        ("yoga_gajakesari", 0.12),
        ("rel_7th_lord_dignity", 0.10),
        ("Jupiter_is_exalted", 0.08),
        ("aspect_Jupiter_to_Venus_exists", 0.06)
    ]

    explanation = interpreter.explain_prediction(
        top_features,
        prediction_score=0.78,
        event_type="marriage"
    )

    print(explanation)
