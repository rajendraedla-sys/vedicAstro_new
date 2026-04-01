"""
Astrological Reasoning Engine

This engine performs ACTUAL Vedic astrological reasoning using PVR Narasimha Rao's
methodology. It doesn't just check simple conditions - it builds a chain of
reasoning like a real astrologer would.

Key Differences from simple rule matching:
1. Analyzes SIGNIFICATION CHAINS (what can each planet deliver?)
2. Applies THREE-LEVEL RULE (MD/AD/PAD must all point to the event)
3. Considers ASPECTS, CONJUNCTIONS, EXCHANGES (not just ownership)
4. Uses KARAKA analysis (natural significators)
5. Builds REASONING NARRATIVE (why this prediction, not just what)
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# VEDIC ASTROLOGY CONSTANTS
# =============================================================================

SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}

SIGN_NUMBERS = {
    "Aries": 1, "Taurus": 2, "Gemini": 3, "Cancer": 4, "Leo": 5, "Virgo": 6,
    "Libra": 7, "Scorpio": 8, "Sagittarius": 9, "Capricorn": 10, "Aquarius": 11, "Pisces": 12
}

# Yogakaraka planets for each lagna (gives results of both kendra and trikona)
YOGAKARAKA = {
    "Aries": None,           # No single yogakaraka
    "Taurus": "Saturn",      # 9th & 10th lord
    "Gemini": None,
    "Cancer": "Mars",        # 5th & 10th lord
    "Leo": "Mars",           # 4th & 9th lord
    "Virgo": None,
    "Libra": "Saturn",       # 4th & 5th lord
    "Scorpio": None,         # (Moon is close but not perfect)
    "Sagittarius": None,
    "Capricorn": "Venus",    # 5th & 10th lord
    "Aquarius": "Venus",     # 4th & 9th lord
    "Pisces": None
}

# Natural karakas (significators) for life areas
KARAKAS = {
    "career": ["Sun", "Saturn", "Mercury", "Jupiter"],  # Authority, Service, Business, Wisdom
    "marriage": ["Venus", "Jupiter", "Moon"],           # Love, Husband, Mind
    "wealth": ["Jupiter", "Venus", "Mercury"],          # Expansion, Luxury, Trade
    "children": ["Jupiter", "Venus"],                   # Putrakaraka
    "health": ["Sun", "Moon", "Mars"],                  # Vitality, Mind, Energy
    "education": ["Jupiter", "Mercury", "Moon"],        # Wisdom, Intellect, Mind
    "travel": ["Moon", "Rahu", "Jupiter"],              # Movement, Foreign, Expansion
    "property": ["Mars", "Venus", "Moon"],              # Land, Comfort, Home
}

# Topic to relevant houses
TOPIC_HOUSES = {
    "career": [10, 6, 2, 11],   # Karma, Service, Income, Gains
    "marriage": [7, 2, 11, 5],  # Spouse, Family, Gains, Romance
    "wealth": [2, 11, 5, 9],    # Wealth, Gains, Luck, Fortune
    "children": [5, 9, 2],      # Progeny, Fortune, Family
    "health": [1, 6, 8],        # Self, Disease, Chronic
    "education": [4, 5, 9],     # Basic, Higher, Wisdom
    "travel": [9, 12, 3, 7],    # Long, Foreign, Short, Abroad
    "property": [4, 2, 11],     # Home, Assets, Gains
}

# Planetary aspects (special aspects for Mars, Jupiter, Saturn, Rahu/Ketu)
SPECIAL_ASPECTS = {
    "Mars": [4, 8],      # 4th and 8th aspects in addition to 7th
    "Jupiter": [5, 9],   # 5th and 9th aspects in addition to 7th
    "Saturn": [3, 10],   # 3rd and 10th aspects in addition to 7th
    "Rahu": [5, 9],      # Like Jupiter
    "Ketu": [5, 9],      # Like Jupiter
}


@dataclass
class SignificationChain:
    """Represents what a planet can signify/deliver for a given lagna."""
    planet: str
    houses_owned: List[int]        # Houses this planet lords
    house_placed: int              # Which house the planet sits in
    houses_aspected: List[int]     # Houses the planet aspects
    dignity: str                   # exalted, own, friend, neutral, enemy, debilitated
    is_yogakaraka: bool
    is_karaka_for: List[str]       # Natural karaka for which topics
    conjunctions: List[str]        # Planets conjunct with this
    aspects_received: List[str]    # Planets aspecting this
    is_in_mks: bool                # Marana Karaka Sthana
    nakshatra_lord: str            # Lord of the nakshatra it's in


@dataclass
class ReasoningStep:
    """A single step in the astrological reasoning chain."""
    rule_name: str
    condition: str
    result: str
    impact: str  # "supports", "opposes", "neutral"
    confidence_delta: float
    pvr_reference: str


@dataclass
class PredictionReasoning:
    """Complete reasoning for a prediction."""
    topic: str
    question: str
    lagna: str
    current_dasha: str

    # Reasoning chain
    steps: List[ReasoningStep]

    # Final assessment
    overall_assessment: str  # favorable, mixed, challenging
    confidence: float
    timing_window: str

    # Natural language explanation
    narrative: str


class AstroReasoningEngine:
    """
    Performs multi-step astrological reasoning following PVR methodology.

    Unlike simple rule matching, this engine:
    1. Builds complete signification chains for all planets
    2. Applies the Three-Level Rule systematically
    3. Chains multiple rules together to reach conclusions
    4. Generates human-readable reasoning narrative
    """

    def __init__(self, chart_digest: Dict):
        self.chart = chart_digest
        self.planets = chart_digest.get("planets", {})
        self.houses = chart_digest.get("houses", {})
        self.dasha = chart_digest.get("active_dasha", {})
        self.navamsa = chart_digest.get("navamsa", {})
        self.gochara = chart_digest.get("gochara", {})

        # Get lagna info
        lagna_info = self.planets.get("Lagna", {})
        self.lagna = chart_digest.get("lagna", lagna_info.get("sign", "Aries"))
        self.lagna_num = SIGN_NUMBERS.get(self.lagna, 1)

        # Build signification chains for all planets
        self.significations = self._build_all_significations()

    def _get_house_lord(self, house_num: int) -> str:
        """Get the lord of a house for this lagna."""
        sign_num = ((self.lagna_num - 1 + house_num - 1) % 12) + 1
        sign_names = list(SIGN_NUMBERS.keys())
        sign = sign_names[sign_num - 1]
        return SIGN_LORDS[sign]

    def _get_houses_owned(self, planet: str) -> List[int]:
        """Get which houses a planet owns for this lagna."""
        houses = []
        for house in range(1, 13):
            if self._get_house_lord(house) == planet:
                houses.append(house)
        return houses

    def _get_aspects(self, planet: str, house_from: int) -> List[int]:
        """Get all houses a planet aspects from its position."""
        aspects = []

        # All planets aspect 7th from themselves
        seventh = ((house_from - 1 + 6) % 12) + 1
        aspects.append(seventh)

        # Special aspects
        if planet in SPECIAL_ASPECTS:
            for offset in SPECIAL_ASPECTS[planet]:
                aspected = ((house_from - 1 + offset - 1) % 12) + 1
                aspects.append(aspected)

        return aspects

    def _build_all_significations(self) -> Dict[str, SignificationChain]:
        """Build signification chains for all planets."""
        significations = {}

        for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
            planet_data = self.planets.get(planet, {})
            house = planet_data.get("house", 1)

            # Find conjunctions (planets in same house)
            conjunctions = []
            for other_planet, other_data in self.planets.items():
                if other_planet != planet and other_planet != "Lagna":
                    if other_data.get("house") == house:
                        conjunctions.append(other_planet)

            # Find aspects received
            aspects_received = []
            for other_planet, other_data in self.planets.items():
                if other_planet != planet and other_planet != "Lagna":
                    other_house = other_data.get("house", 1)
                    if house in self._get_aspects(other_planet, other_house):
                        aspects_received.append(other_planet)

            # Check MKS
            MKS_POSITIONS = {
                "Sun": 12, "Moon": 8, "Mars": 7, "Mercury": 7,
                "Jupiter": 3, "Venus": 6, "Saturn": 1, "Rahu": 9, "Ketu": 5
            }
            is_in_mks = (house == MKS_POSITIONS.get(planet, 0))

            # Find karaka relationships
            karaka_for = []
            for topic, karakas in KARAKAS.items():
                if planet in karakas:
                    karaka_for.append(topic)

            significations[planet] = SignificationChain(
                planet=planet,
                houses_owned=self._get_houses_owned(planet),
                house_placed=house,
                houses_aspected=self._get_aspects(planet, house),
                dignity=planet_data.get("dignity", "neutral"),
                is_yogakaraka=(planet == YOGAKARAKA.get(self.lagna)),
                is_karaka_for=karaka_for,
                conjunctions=conjunctions,
                aspects_received=aspects_received,
                is_in_mks=is_in_mks,
                nakshatra_lord=planet_data.get("nakshatra_lord", "")
            )

        return significations

    def _planet_connected_to_house(self, planet: str, house: int) -> Tuple[bool, str]:
        """
        Check if a planet is connected to a house and HOW.
        Returns (is_connected, connection_type)

        A planet can be connected by:
        1. OWNERSHIP - lords the house
        2. PLACEMENT - sits in the house
        3. ASPECT - aspects the house
        4. CONJUNCTION - conjunct with the house lord
        5. EXCHANGE - mutual exchange with house lord
        """
        sig = self.significations.get(planet)
        if not sig:
            return False, ""

        house_lord = self._get_house_lord(house)

        # 1. Ownership
        if house in sig.houses_owned:
            return True, f"lords the {house}th house"

        # 2. Placement
        if sig.house_placed == house:
            return True, f"placed in the {house}th house"

        # 3. Aspect
        if house in sig.houses_aspected:
            return True, f"aspects the {house}th house"

        # 4. Conjunction with house lord
        if house_lord in sig.conjunctions:
            return True, f"conjunct with {house_lord} (lord of {house}th)"

        # 5. Exchange (parivartana) - planet in house lord's sign, house lord in planet's sign
        house_lord_sig = self.significations.get(house_lord)
        if house_lord_sig:
            # Check if they're in each other's signs
            if (sig.house_placed in house_lord_sig.houses_owned and
                house_lord_sig.house_placed in sig.houses_owned):
                return True, f"exchange (parivartana) with {house_lord}"

        return False, ""

    def _analyze_dasha_lord(self, planet: str, topic: str) -> List[ReasoningStep]:
        """
        Apply PVR's 7-step dasha lord analysis.
        """
        steps = []
        sig = self.significations.get(planet)
        if not sig:
            return steps

        topic_houses = TOPIC_HOUSES.get(topic, [1, 10])

        # Step 1: What houses does the dasha lord own?
        owned_houses = sig.houses_owned
        topic_connection_by_ownership = any(h in topic_houses for h in owned_houses)

        if topic_connection_by_ownership:
            connected_houses = [h for h in owned_houses if h in topic_houses]
            steps.append(ReasoningStep(
                rule_name="Dasha Lord Ownership",
                condition=f"{planet} owns houses {owned_houses}",
                result=f"Connected to {topic} via {connected_houses}",
                impact="supports",
                confidence_delta=15.0,
                pvr_reference="PVR: 'Dasha lord's ownership brings those domains into focus'"
            ))

        # Step 2: What house is the dasha lord placed in?
        if sig.house_placed in topic_houses:
            steps.append(ReasoningStep(
                rule_name="Dasha Lord Placement",
                condition=f"{planet} placed in {sig.house_placed}th house",
                result=f"Directly activates {topic} matters",
                impact="supports",
                confidence_delta=12.0,
                pvr_reference="PVR: 'Dasha lord in a house directly activates that house'"
            ))

        # Step 3: Does dasha lord aspect topic houses?
        aspected_topic_houses = [h for h in sig.houses_aspected if h in topic_houses]
        if aspected_topic_houses:
            steps.append(ReasoningStep(
                rule_name="Dasha Lord Aspect",
                condition=f"{planet} aspects houses {sig.houses_aspected}",
                result=f"Influences {topic} via aspect on {aspected_topic_houses}",
                impact="supports",
                confidence_delta=8.0,
                pvr_reference="PVR: 'Dasha lord's aspects activate those houses'"
            ))

        # Step 4: Dignity check
        if sig.dignity in ["exalted", "own", "moolatrikona"]:
            steps.append(ReasoningStep(
                rule_name="Dasha Lord Dignity",
                condition=f"{planet} is {sig.dignity}",
                result=f"Strong delivery capacity for {topic}",
                impact="supports",
                confidence_delta=10.0,
                pvr_reference="PVR: 'Strong planets deliver their promises fully'"
            ))
        elif sig.dignity == "debilitated":
            steps.append(ReasoningStep(
                rule_name="Dasha Lord Debilitation",
                condition=f"{planet} is debilitated",
                result=f"Weak delivery, {topic} results may be delayed or partial",
                impact="opposes",
                confidence_delta=-12.0,
                pvr_reference="PVR: 'Debilitated planets struggle to deliver results'"
            ))

        # Step 5: MKS check
        if sig.is_in_mks:
            steps.append(ReasoningStep(
                rule_name="Marana Karaka Sthana",
                condition=f"{planet} in MKS (house {sig.house_placed})",
                result=f"{planet}'s significations are severely damaged",
                impact="opposes",
                confidence_delta=-15.0,
                pvr_reference="PVR: 'MKS planets give very bad results for their significations'"
            ))

        # Step 6: Yogakaraka check
        if sig.is_yogakaraka:
            steps.append(ReasoningStep(
                rule_name="Yogakaraka Status",
                condition=f"{planet} is Yogakaraka for {self.lagna}",
                result=f"Auspicious results amplified across all areas",
                impact="supports",
                confidence_delta=15.0,
                pvr_reference="PVR: 'Yogakaraka gives excellent results for both kendra and trikona'"
            ))

        # Step 7: Natural karaka connection
        if topic in sig.is_karaka_for:
            steps.append(ReasoningStep(
                rule_name="Natural Karaka",
                condition=f"{planet} is natural karaka for {topic}",
                result=f"Inherently connected to {topic} matters",
                impact="supports",
                confidence_delta=8.0,
                pvr_reference="PVR: 'Natural karakas always influence their significations'"
            ))

        return steps

    def _apply_three_level_rule(self, topic: str) -> List[ReasoningStep]:
        """
        Apply PVR's Three-Level Rule: MD, AD, and PAD must all agree.
        """
        steps = []

        maha = self.dasha.get("maha_dasha", "")
        antar = self.dasha.get("antar_dasha", "")
        prat = self.dasha.get("pratyantardasha", "")

        topic_houses = TOPIC_HOUSES.get(topic, [1, 10])

        # Check each level's connection
        connections = {}
        for level, planet in [("Mahadasha", maha), ("Antardasha", antar), ("Pratyantardasha", prat)]:
            if not planet:
                continue

            connected = False
            connection_details = []

            for house in topic_houses:
                is_connected, how = self._planet_connected_to_house(planet, house)
                if is_connected:
                    connected = True
                    connection_details.append(f"{house}th ({how})")

            connections[level] = {
                "planet": planet,
                "connected": connected,
                "details": connection_details
            }

        # Count connected levels
        connected_levels = sum(1 for v in connections.values() if v["connected"])

        if connected_levels == 3:
            steps.append(ReasoningStep(
                rule_name="Three-Level Rule (STRONG)",
                condition=f"All three dasha levels connected to {topic}",
                result=f"Strong indication for {topic} event",
                impact="supports",
                confidence_delta=25.0,
                pvr_reference="PVR: 'When MD, AD, and PAD all point to the same signification, the event is almost certain'"
            ))
        elif connected_levels == 2:
            steps.append(ReasoningStep(
                rule_name="Three-Level Rule (MODERATE)",
                condition=f"Two dasha levels connected to {topic}",
                result=f"Moderate indication, needs trigger",
                impact="supports",
                confidence_delta=15.0,
                pvr_reference="PVR: 'Two levels agreeing creates potential, third level triggers'"
            ))
        elif connected_levels == 1:
            steps.append(ReasoningStep(
                rule_name="Three-Level Rule (WEAK)",
                condition=f"Only one dasha level connected to {topic}",
                result=f"Weak current indication for {topic}",
                impact="neutral",
                confidence_delta=5.0,
                pvr_reference="PVR: 'Single level activation brings attention but not events'"
            ))
        else:
            steps.append(ReasoningStep(
                rule_name="Three-Level Rule (ABSENT)",
                condition=f"No dasha levels connected to {topic}",
                result=f"Current period not focused on {topic}",
                impact="opposes",
                confidence_delta=-10.0,
                pvr_reference="PVR: 'Without dasha support, events don't manifest'"
            ))

        # Add details for each level
        for level, data in connections.items():
            planet = data["planet"]
            if data["connected"]:
                details = ", ".join(data["details"])
                steps.append(ReasoningStep(
                    rule_name=f"{level} Connection",
                    condition=f"{planet} ({level})",
                    result=f"Connected to {topic} via: {details}",
                    impact="supports",
                    confidence_delta=0,  # Already counted above
                    pvr_reference=""
                ))

        return steps

    def _analyze_transits(self, topic: str) -> List[ReasoningStep]:
        """Analyze current transits (gochara) for topic activation."""
        steps = []
        topic_houses = TOPIC_HOUSES.get(topic, [1, 10])

        current_gochara = self.gochara.get("current_gochara", {})

        for planet in ["Jupiter", "Saturn"]:
            if planet in current_gochara:
                transit_data = current_gochara[planet]
                house_from_moon = transit_data.get("house_from_moon", 0)

                if house_from_moon in topic_houses:
                    is_favorable = transit_data.get("is_favorable", False)

                    if is_favorable:
                        steps.append(ReasoningStep(
                            rule_name=f"{planet} Transit",
                            condition=f"{planet} transiting {house_from_moon}th from Moon",
                            result=f"Activating {topic} matters positively",
                            impact="supports",
                            confidence_delta=10.0,
                            pvr_reference="PVR: 'Jupiter/Saturn transits trigger dasha results'"
                        ))
                    else:
                        steps.append(ReasoningStep(
                            rule_name=f"{planet} Transit",
                            condition=f"{planet} transiting {house_from_moon}th from Moon",
                            result=f"Creating challenges in {topic}",
                            impact="opposes",
                            confidence_delta=-8.0,
                            pvr_reference="PVR: 'Difficult transits delay or obstruct results'"
                        ))

        return steps

    def reason(self, topic: str, question: str = "") -> PredictionReasoning:
        """
        Perform complete astrological reasoning for a topic.

        This is the main entry point - it chains all reasoning steps together
        and produces a complete prediction with narrative explanation.
        """
        all_steps = []

        # Step 1: Analyze each dasha lord
        maha = self.dasha.get("maha_dasha", "")
        antar = self.dasha.get("antar_dasha", "")
        prat = self.dasha.get("pratyantardasha", "")

        if maha:
            all_steps.extend(self._analyze_dasha_lord(maha, topic))
        if antar:
            all_steps.extend(self._analyze_dasha_lord(antar, topic))
        if prat:
            all_steps.extend(self._analyze_dasha_lord(prat, topic))

        # Step 2: Apply Three-Level Rule
        all_steps.extend(self._apply_three_level_rule(topic))

        # Step 3: Analyze transits
        all_steps.extend(self._analyze_transits(topic))

        # Calculate final confidence
        base_confidence = 50.0
        for step in all_steps:
            base_confidence += step.confidence_delta

        final_confidence = max(15, min(95, base_confidence))

        # Determine assessment
        positive_steps = [s for s in all_steps if s.impact == "supports"]
        negative_steps = [s for s in all_steps if s.impact == "opposes"]

        if len(positive_steps) >= len(negative_steps) * 2 and final_confidence >= 65:
            assessment = "favorable"
        elif len(negative_steps) >= len(positive_steps) * 2 or final_confidence < 40:
            assessment = "challenging"
        else:
            assessment = "mixed"

        # Build timing window
        prat_end = self.dasha.get("prat_end", "")
        antar_end = self.dasha.get("antar_end", "")
        timing = f"PAD ends {prat_end}, AD ends {antar_end}" if prat_end else f"AD ends {antar_end}"

        # Build narrative
        narrative = self._build_narrative(topic, all_steps, assessment, final_confidence)

        return PredictionReasoning(
            topic=topic,
            question=question,
            lagna=self.lagna,
            current_dasha=self.dasha.get("full_period", ""),
            steps=all_steps,
            overall_assessment=assessment,
            confidence=round(final_confidence, 1),
            timing_window=timing,
            narrative=narrative
        )

    def _build_narrative(self, topic: str, steps: List[ReasoningStep],
                         assessment: str, confidence: float) -> str:
        """Build a human-readable narrative explanation."""

        full_period = self.dasha.get("full_period", "current dasha")
        prat_end = self.dasha.get("prat_end", "")
        antar_end = self.dasha.get("antar_end", "")

        # Opening
        narrative = f"Analyzing {topic} for {self.lagna} lagna in {full_period} period:\n\n"

        # Key positive factors
        positive = [s for s in steps if s.impact == "supports" and s.confidence_delta > 0]
        if positive:
            narrative += "SUPPORTING FACTORS:\n"
            for step in positive[:4]:  # Top 4
                narrative += f"  - {step.result}\n"
            narrative += "\n"

        # Key challenges
        negative = [s for s in steps if s.impact == "opposes"]
        if negative:
            narrative += "CHALLENGES:\n"
            for step in negative[:3]:  # Top 3
                narrative += f"  - {step.result}\n"
            narrative += "\n"

        # Timing
        narrative += f"TIMING:\n"
        if prat_end:
            narrative += f"  - Pratyantardasha ends: {prat_end} (immediate trigger window)\n"
        if antar_end:
            narrative += f"  - Antardasha ends: {antar_end} (broader period)\n"
        narrative += "\n"

        # Assessment
        narrative += f"ASSESSMENT: {assessment.upper()} ({confidence:.0f}% confidence)\n"

        return narrative


# =============================================================================
# CONVENIENCE FUNCTION
# =============================================================================

def get_astrological_reasoning(chart_digest: Dict, topic: str, question: str = "") -> Dict:
    """
    Get complete astrological reasoning for a topic.

    Returns a dict with:
    - reasoning_steps: List of rule applications
    - assessment: favorable/mixed/challenging
    - confidence: 0-100
    - timing: timing window
    - narrative: human-readable explanation
    """
    engine = AstroReasoningEngine(chart_digest)
    result = engine.reason(topic, question)

    return {
        "topic": result.topic,
        "question": result.question,
        "lagna": result.lagna,
        "current_dasha": result.current_dasha,
        "reasoning_steps": [
            {
                "rule": s.rule_name,
                "condition": s.condition,
                "result": s.result,
                "impact": s.impact,
                "pvr_reference": s.pvr_reference
            }
            for s in result.steps
        ],
        "assessment": result.overall_assessment,
        "confidence": result.confidence,
        "timing": result.timing_window,
        "narrative": result.narrative
    }
