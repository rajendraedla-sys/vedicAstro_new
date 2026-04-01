"""
Retrospective Validation Scoring Engine
=======================================

Defines scoring weights for validating predictions against actual life events.

This system:
1. Validates past events against dasha periods
2. Adjusts confidence based on matches/mismatches
3. Weights different event types by importance
4. Tracks rule accuracy over time

The core principle: If we predict "Saturn dasha delays marriage" and the person
confirms they got married at 32 during Saturn dasha, our confidence in that rule
INCREASES. If they got married at 25 during Jupiter dasha, we need to adjust.

Classical References:
- K.N. Rao's "Timing Events Through Vimshottari Dasha"
- PVR Narasimha Rao's case study methodology
- Traditional Nadi timing verification approaches
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
from datetime import date
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# EVENT CATEGORIES AND WEIGHTS
# =============================================================================

class EventCategory(Enum):
    """Categories of life events for validation"""
    MARRIAGE = "marriage"
    CHILDREN = "children"
    CAREER_START = "career_start"
    CAREER_CHANGE = "career_change"
    PROMOTION = "promotion"
    JOB_LOSS = "job_loss"
    EDUCATION = "education"
    HIGHER_EDUCATION = "higher_education"
    FOREIGN_TRAVEL = "foreign_travel"
    FOREIGN_SETTLEMENT = "foreign_settlement"
    PROPERTY_PURCHASE = "property_purchase"
    PROPERTY_SALE = "property_sale"
    VEHICLE_PURCHASE = "vehicle_purchase"
    HEALTH_ISSUE = "health_issue"
    SURGERY = "surgery"
    ACCIDENT = "accident"
    PARENT_DEATH = "parent_death"
    SIBLING_EVENT = "sibling_event"
    INHERITANCE = "inheritance"
    WEALTH_GAIN = "wealth_gain"
    WEALTH_LOSS = "wealth_loss"
    SPIRITUAL_EVENT = "spiritual_event"
    RELATIONSHIP_START = "relationship_start"
    RELATIONSHIP_END = "relationship_end"


class ValidationStrength(Enum):
    """How strongly an event validates a prediction"""
    PERFECT = "perfect"         # Exact dasha period match
    STRONG = "strong"           # Correct MD, correct AD
    MODERATE = "moderate"       # Correct MD, different AD
    WEAK = "weak"               # General house lord match
    MISMATCH = "mismatch"       # Prediction contradicted
    IRRELEVANT = "irrelevant"   # Event not related to rule


# =============================================================================
# EVENT VALIDATION WEIGHTS
# =============================================================================

EVENT_VALIDATION_WEIGHTS: Dict[str, Dict] = {
    # Major life events - highest weight
    "marriage": {
        "base_weight": 1.0,
        "importance": "major",
        "validation_houses": [7, 2, 11],
        "primary_karakas": ["Venus", "Jupiter"],
        "dasha_match_bonus": 0.20,      # +20% confidence if dasha matches
        "dasha_mismatch_penalty": -0.10, # -10% if contradicts
        "description": "Marriage is a major karmic event. Strong validation signal."
    },
    "children": {
        "base_weight": 0.95,
        "importance": "major",
        "validation_houses": [5, 9],
        "primary_karakas": ["Jupiter"],
        "dasha_match_bonus": 0.18,
        "dasha_mismatch_penalty": -0.08,
        "description": "Birth of children strongly validates 5th house and Jupiter analysis."
    },
    "career_start": {
        "base_weight": 0.85,
        "importance": "major",
        "validation_houses": [10, 6, 2],
        "primary_karakas": ["Sun", "Saturn"],
        "dasha_match_bonus": 0.15,
        "dasha_mismatch_penalty": -0.07,
        "description": "First job timing validates 10th house and career dasha analysis."
    },
    "career_change": {
        "base_weight": 0.75,
        "importance": "moderate",
        "validation_houses": [10, 8, 3],
        "primary_karakas": ["Saturn", "Rahu"],
        "dasha_match_bonus": 0.12,
        "dasha_mismatch_penalty": -0.06,
        "description": "Career changes involve 8th (transformation) and 10th house."
    },
    "promotion": {
        "base_weight": 0.70,
        "importance": "moderate",
        "validation_houses": [10, 11, 9],
        "primary_karakas": ["Jupiter", "Sun"],
        "dasha_match_bonus": 0.10,
        "dasha_mismatch_penalty": -0.05,
        "description": "Promotions validate 10th-11th house predictions."
    },
    "job_loss": {
        "base_weight": 0.80,
        "importance": "major",
        "validation_houses": [8, 6, 12],
        "primary_karakas": ["Saturn", "Rahu"],
        "dasha_match_bonus": 0.15,
        "dasha_mismatch_penalty": -0.08,
        "description": "Job loss is significant negative event. 8th house activation."
    },
    "education": {
        "base_weight": 0.65,
        "importance": "moderate",
        "validation_houses": [4, 5],
        "primary_karakas": ["Mercury"],
        "dasha_match_bonus": 0.08,
        "dasha_mismatch_penalty": -0.04,
        "description": "Education milestones validate 4th-5th house analysis."
    },
    "higher_education": {
        "base_weight": 0.75,
        "importance": "moderate",
        "validation_houses": [9, 5, 4],
        "primary_karakas": ["Jupiter", "Mercury"],
        "dasha_match_bonus": 0.12,
        "dasha_mismatch_penalty": -0.05,
        "description": "Higher education strongly validates 9th house predictions."
    },
    "foreign_travel": {
        "base_weight": 0.70,
        "importance": "moderate",
        "validation_houses": [9, 12, 7],
        "primary_karakas": ["Rahu", "Jupiter"],
        "dasha_match_bonus": 0.10,
        "dasha_mismatch_penalty": -0.05,
        "description": "Foreign travel validates 9th-12th house and Rahu analysis."
    },
    "foreign_settlement": {
        "base_weight": 0.85,
        "importance": "major",
        "validation_houses": [12, 9, 4],
        "primary_karakas": ["Rahu", "Moon"],
        "dasha_match_bonus": 0.15,
        "dasha_mismatch_penalty": -0.08,
        "description": "Permanent relocation is major life event. Strong validation."
    },
    "property_purchase": {
        "base_weight": 0.80,
        "importance": "major",
        "validation_houses": [4, 2, 11],
        "primary_karakas": ["Mars", "Saturn"],
        "dasha_match_bonus": 0.12,
        "dasha_mismatch_penalty": -0.06,
        "description": "Property acquisition validates 4th house and Mars analysis."
    },
    "property_sale": {
        "base_weight": 0.70,
        "importance": "moderate",
        "validation_houses": [4, 12, 8],
        "primary_karakas": ["Saturn"],
        "dasha_match_bonus": 0.10,
        "dasha_mismatch_penalty": -0.05,
        "description": "Property disposal involves 12th (loss) from 4th."
    },
    "vehicle_purchase": {
        "base_weight": 0.55,
        "importance": "minor",
        "validation_houses": [4, 11],
        "primary_karakas": ["Venus", "Mars"],
        "dasha_match_bonus": 0.06,
        "dasha_mismatch_penalty": -0.03,
        "description": "Vehicle acquisition - minor but validates 4th house."
    },
    "health_issue": {
        "base_weight": 0.75,
        "importance": "moderate",
        "validation_houses": [6, 1, 8],
        "primary_karakas": ["Saturn", "Mars"],
        "dasha_match_bonus": 0.12,
        "dasha_mismatch_penalty": -0.06,
        "description": "Health events validate 6th-8th house and planet-disease mapping."
    },
    "surgery": {
        "base_weight": 0.80,
        "importance": "major",
        "validation_houses": [8, 6, 1],
        "primary_karakas": ["Mars", "Ketu"],
        "dasha_match_bonus": 0.14,
        "dasha_mismatch_penalty": -0.07,
        "description": "Surgery strongly validates Mars and 8th house analysis."
    },
    "accident": {
        "base_weight": 0.85,
        "importance": "major",
        "validation_houses": [8, 6, 3],
        "primary_karakas": ["Mars", "Rahu", "Ketu"],
        "dasha_match_bonus": 0.15,
        "dasha_mismatch_penalty": -0.08,
        "description": "Accidents are sudden 8th house events. Strong validation."
    },
    "parent_death": {
        "base_weight": 0.90,
        "importance": "major",
        "validation_houses": [4, 9, 10],  # 4th for mother, 9th for father
        "primary_karakas": ["Sun", "Moon", "Saturn"],
        "dasha_match_bonus": 0.18,
        "dasha_mismatch_penalty": -0.09,
        "description": "Parent loss is karmic event. Validates 4th/9th and Saturn."
    },
    "inheritance": {
        "base_weight": 0.75,
        "importance": "moderate",
        "validation_houses": [8, 2, 4],
        "primary_karakas": ["Saturn", "Jupiter"],
        "dasha_match_bonus": 0.12,
        "dasha_mismatch_penalty": -0.06,
        "description": "Inheritance validates 8th house (unearned wealth)."
    },
    "wealth_gain": {
        "base_weight": 0.70,
        "importance": "moderate",
        "validation_houses": [2, 11, 5],
        "primary_karakas": ["Jupiter", "Venus"],
        "dasha_match_bonus": 0.10,
        "dasha_mismatch_penalty": -0.05,
        "description": "Significant gains validate 2nd-11th house analysis."
    },
    "wealth_loss": {
        "base_weight": 0.75,
        "importance": "moderate",
        "validation_houses": [12, 8, 2],
        "primary_karakas": ["Ketu", "Saturn"],
        "dasha_match_bonus": 0.12,
        "dasha_mismatch_penalty": -0.06,
        "description": "Major losses validate 12th house and malefic dashas."
    },
    "spiritual_event": {
        "base_weight": 0.65,
        "importance": "moderate",
        "validation_houses": [9, 12, 5],
        "primary_karakas": ["Jupiter", "Ketu"],
        "dasha_match_bonus": 0.10,
        "dasha_mismatch_penalty": -0.04,
        "description": "Spiritual initiations validate 9th-12th and Ketu."
    },
    "relationship_start": {
        "base_weight": 0.60,
        "importance": "minor",
        "validation_houses": [7, 5, 11],
        "primary_karakas": ["Venus"],
        "dasha_match_bonus": 0.08,
        "dasha_mismatch_penalty": -0.04,
        "description": "Relationship beginnings validate 5th-7th house."
    },
    "relationship_end": {
        "base_weight": 0.65,
        "importance": "moderate",
        "validation_houses": [7, 8, 12],
        "primary_karakas": ["Saturn", "Ketu"],
        "dasha_match_bonus": 0.10,
        "dasha_mismatch_penalty": -0.05,
        "description": "Breakups/divorces validate 8th-12th from 7th."
    }
}


# =============================================================================
# DASHA MATCH SCORING
# =============================================================================

DASHA_MATCH_SCORES: Dict[str, float] = {
    # MD + AD + PAD all match = perfect
    "md_ad_pad_match": 1.00,

    # MD + AD match, PAD different
    "md_ad_match": 0.85,

    # Only MD matches
    "md_only_match": 0.60,

    # MD matches karaka (e.g., Venus MD for marriage)
    "karaka_md_match": 0.75,

    # AD matches karaka
    "karaka_ad_match": 0.50,

    # House lord MD match
    "house_lord_md_match": 0.70,

    # House lord AD match
    "house_lord_ad_match": 0.45,

    # Transit support only (no dasha match)
    "transit_only": 0.30,

    # No match at all
    "no_match": 0.00,

    # Contradicts prediction (opposite dasha expected)
    "contradiction": -0.50
}


# =============================================================================
# RULE CONFIDENCE ADJUSTMENTS
# =============================================================================

CONFIDENCE_ADJUSTMENTS: Dict[str, Dict] = {
    "validation_match": {
        "strong_match": +0.15,      # Rule validated strongly
        "moderate_match": +0.10,    # Rule partially validated
        "weak_match": +0.05,        # Marginal validation
        "no_match": 0.00,           # Inconclusive
        "contradiction": -0.10,     # Rule contradicted
        "strong_contradiction": -0.15  # Rule strongly contradicted
    },
    "sample_size_factors": {
        "first_validation": 0.5,    # First validation counts less
        "2_5_validations": 0.8,     # Growing confidence
        "6_10_validations": 1.0,    # Standard weight
        "11_plus_validations": 1.2  # High confidence from many samples
    },
    "event_recency": {
        "within_1_year": 1.0,       # Recent events remembered accurately
        "1_5_years": 0.95,          # Slight memory degradation
        "5_10_years": 0.85,         # More memory uncertainty
        "10_plus_years": 0.70       # Distant memories less reliable
    }
}


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class EventValidation:
    """Result of validating a single event against chart/dasha"""
    event_category: str
    event_date: date
    age_at_event: float
    event_description: str

    # Dasha at event time
    mahadasha: str
    antardasha: str
    pratyantardasha: Optional[str] = None

    # Match analysis
    match_strength: ValidationStrength = ValidationStrength.IRRELEVANT
    match_score: float = 0.0
    confidence_adjustment: float = 0.0

    # Which predictions validated
    validated_rules: List[str] = field(default_factory=list)
    contradicted_rules: List[str] = field(default_factory=list)

    # Details
    match_details: str = ""
    house_activations: List[int] = field(default_factory=list)
    karaka_involvement: List[str] = field(default_factory=list)


@dataclass
class ValidationSummary:
    """Summary of all validations for a chart"""
    total_events: int = 0
    validated_events: int = 0
    contradicted_events: int = 0
    inconclusive_events: int = 0

    average_match_score: float = 0.0
    confidence_adjustment: float = 0.0

    strongest_validations: List[EventValidation] = field(default_factory=list)
    strongest_contradictions: List[EventValidation] = field(default_factory=list)

    rule_accuracy_updates: Dict[str, float] = field(default_factory=dict)


# =============================================================================
# SCORING FUNCTIONS
# =============================================================================

def calculate_dasha_match_score(
    event: Dict,
    dasha_at_event: Dict,
    event_config: Dict,
    chart_data: Dict
) -> Tuple[float, ValidationStrength, str]:
    """
    Calculate how well an event's dasha matches expected significators.

    Args:
        event: Event details (category, date, age)
        dasha_at_event: MD/AD/PAD running at event time
        event_config: Configuration for this event type from EVENT_VALIDATION_WEIGHTS
        chart_data: Full chart for house lord analysis

    Returns:
        Tuple of (score, strength, details)
    """
    md = dasha_at_event.get("mahadasha", "")
    ad = dasha_at_event.get("antardasha", "")
    pad = dasha_at_event.get("pratyantardasha", "")

    validation_houses = event_config.get("validation_houses", [])
    primary_karakas = event_config.get("primary_karakas", [])

    score = 0.0
    strength = ValidationStrength.WEAK
    details = []

    # Get house lords from chart
    planets = chart_data.get("planets", {})
    lagna = chart_data.get("lagna", "")

    # Simplified house lord lookup (would need proper implementation)
    house_lords = _get_house_lords(lagna, chart_data)

    # Check if MD is a karaka
    if md in primary_karakas:
        score += DASHA_MATCH_SCORES["karaka_md_match"]
        details.append(f"MD {md} is primary karaka for {event.get('category')}")
        strength = ValidationStrength.STRONG

    # Check if AD is a karaka
    if ad in primary_karakas:
        score += DASHA_MATCH_SCORES["karaka_ad_match"]
        details.append(f"AD {ad} is karaka")
        if strength == ValidationStrength.STRONG:
            strength = ValidationStrength.PERFECT

    # Check if MD is house lord
    for house in validation_houses:
        lord = house_lords.get(house, "")
        if md == lord:
            score += DASHA_MATCH_SCORES["house_lord_md_match"]
            details.append(f"MD {md} is {house}th lord")
            if strength.value in ["weak", "irrelevant"]:
                strength = ValidationStrength.MODERATE
        if ad == lord:
            score += DASHA_MATCH_SCORES["house_lord_ad_match"]
            details.append(f"AD {ad} is {house}th lord")

    # Normalize score to 0-1 range
    score = min(1.0, max(-0.5, score))

    # Determine final strength
    if score >= 0.9:
        strength = ValidationStrength.PERFECT
    elif score >= 0.7:
        strength = ValidationStrength.STRONG
    elif score >= 0.4:
        strength = ValidationStrength.MODERATE
    elif score >= 0.2:
        strength = ValidationStrength.WEAK
    elif score < 0:
        strength = ValidationStrength.MISMATCH

    return score, strength, "; ".join(details)


def _get_house_lords(lagna: str, chart_data: Dict) -> Dict[int, str]:
    """Get house lords based on lagna. Simplified implementation."""
    # Standard sign lordships
    SIGN_LORDS = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
        "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
        "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
    }

    SIGN_ORDER = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                  "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

    house_lords = {}

    if lagna in SIGN_ORDER:
        lagna_index = SIGN_ORDER.index(lagna)
        for house in range(1, 13):
            sign_index = (lagna_index + house - 1) % 12
            sign = SIGN_ORDER[sign_index]
            house_lords[house] = SIGN_LORDS[sign]

    return house_lords


def calculate_confidence_adjustment(
    validations: List[EventValidation],
    existing_confidence: float = 0.7
) -> Tuple[float, Dict[str, float]]:
    """
    Calculate overall confidence adjustment from multiple validations.

    Args:
        validations: List of event validations
        existing_confidence: Current base confidence

    Returns:
        Tuple of (new_confidence, per_rule_adjustments)
    """
    if not validations:
        return existing_confidence, {}

    total_adjustment = 0.0
    rule_adjustments = {}

    for v in validations:
        event_weight = EVENT_VALIDATION_WEIGHTS.get(v.event_category, {})
        base_weight = event_weight.get("base_weight", 0.5)

        if v.match_strength == ValidationStrength.PERFECT:
            adj = event_weight.get("dasha_match_bonus", 0.15) * 1.2
        elif v.match_strength == ValidationStrength.STRONG:
            adj = event_weight.get("dasha_match_bonus", 0.15)
        elif v.match_strength == ValidationStrength.MODERATE:
            adj = event_weight.get("dasha_match_bonus", 0.15) * 0.6
        elif v.match_strength == ValidationStrength.MISMATCH:
            adj = event_weight.get("dasha_mismatch_penalty", -0.10)
        else:
            adj = 0.0

        total_adjustment += adj * base_weight

        # Track per-rule adjustments
        for rule in v.validated_rules:
            rule_adjustments[rule] = rule_adjustments.get(rule, 0) + adj
        for rule in v.contradicted_rules:
            rule_adjustments[rule] = rule_adjustments.get(rule, 0) - abs(adj)

    # Calculate sample size factor
    sample_factor = 1.0
    if len(validations) == 1:
        sample_factor = CONFIDENCE_ADJUSTMENTS["sample_size_factors"]["first_validation"]
    elif len(validations) <= 5:
        sample_factor = CONFIDENCE_ADJUSTMENTS["sample_size_factors"]["2_5_validations"]
    elif len(validations) <= 10:
        sample_factor = CONFIDENCE_ADJUSTMENTS["sample_size_factors"]["6_10_validations"]
    else:
        sample_factor = CONFIDENCE_ADJUSTMENTS["sample_size_factors"]["11_plus_validations"]

    total_adjustment *= sample_factor

    new_confidence = max(0.1, min(0.99, existing_confidence + total_adjustment))

    return round(new_confidence, 3), rule_adjustments


def validate_event_against_chart(
    event_category: str,
    event_date: date,
    event_description: str,
    chart_data: Dict,
    dasha_data: Dict
) -> EventValidation:
    """
    Validate a single event against chart and dasha data.

    Args:
        event_category: Type of event (marriage, career, etc.)
        event_date: When event occurred
        event_description: Description of the event
        chart_data: Birth chart data
        dasha_data: Dasha timeline data

    Returns:
        EventValidation with match analysis
    """
    from datetime import datetime

    # Calculate age at event
    dob = chart_data.get("dob", "")
    if dob:
        if isinstance(dob, str):
            try:
                dob_date = datetime.strptime(dob, "%Y-%m-%d").date()
            except ValueError:
                dob_date = date.today()
        else:
            dob_date = dob
        age_at_event = (event_date - dob_date).days / 365.25
    else:
        age_at_event = 0

    # Get dasha at event time (simplified - would use DashaLifeMapper)
    # This is a placeholder - actual implementation would query dasha timeline
    md = dasha_data.get("mahadasha_at_event", "Unknown")
    ad = dasha_data.get("antardasha_at_event", "Unknown")
    pad = dasha_data.get("pratyantardasha_at_event")

    dasha_at_event = {
        "mahadasha": md,
        "antardasha": ad,
        "pratyantardasha": pad
    }

    # Get event config
    event_config = EVENT_VALIDATION_WEIGHTS.get(event_category, {
        "base_weight": 0.5,
        "validation_houses": [],
        "primary_karakas": [],
        "dasha_match_bonus": 0.10,
        "dasha_mismatch_penalty": -0.05
    })

    # Calculate match score
    score, strength, details = calculate_dasha_match_score(
        {"category": event_category},
        dasha_at_event,
        event_config,
        chart_data
    )

    # Determine confidence adjustment
    if strength in [ValidationStrength.PERFECT, ValidationStrength.STRONG]:
        conf_adj = event_config.get("dasha_match_bonus", 0.10)
    elif strength == ValidationStrength.MISMATCH:
        conf_adj = event_config.get("dasha_mismatch_penalty", -0.05)
    else:
        conf_adj = 0.0

    return EventValidation(
        event_category=event_category,
        event_date=event_date,
        age_at_event=round(age_at_event, 1),
        event_description=event_description,
        mahadasha=md,
        antardasha=ad,
        pratyantardasha=pad,
        match_strength=strength,
        match_score=round(score, 3),
        confidence_adjustment=round(conf_adj, 3),
        validated_rules=[],  # Would be populated by rule matching
        contradicted_rules=[],
        match_details=details,
        house_activations=event_config.get("validation_houses", []),
        karaka_involvement=[k for k in event_config.get("primary_karakas", []) if k in [md, ad]]
    )


def get_validation_summary(validations: List[EventValidation]) -> ValidationSummary:
    """Generate summary statistics from multiple validations."""
    if not validations:
        return ValidationSummary()

    validated = [v for v in validations if v.match_strength in
                 [ValidationStrength.PERFECT, ValidationStrength.STRONG, ValidationStrength.MODERATE]]
    contradicted = [v for v in validations if v.match_strength == ValidationStrength.MISMATCH]
    inconclusive = [v for v in validations if v.match_strength in
                    [ValidationStrength.WEAK, ValidationStrength.IRRELEVANT]]

    avg_score = sum(v.match_score for v in validations) / len(validations)

    new_conf, rule_updates = calculate_confidence_adjustment(validations)

    # Sort by score for strongest validations/contradictions
    sorted_valid = sorted(validated, key=lambda x: x.match_score, reverse=True)
    sorted_contra = sorted(contradicted, key=lambda x: x.match_score)

    return ValidationSummary(
        total_events=len(validations),
        validated_events=len(validated),
        contradicted_events=len(contradicted),
        inconclusive_events=len(inconclusive),
        average_match_score=round(avg_score, 3),
        confidence_adjustment=round(new_conf - 0.7, 3),  # Delta from base
        strongest_validations=sorted_valid[:3],
        strongest_contradictions=sorted_contra[:3],
        rule_accuracy_updates=rule_updates
    )


def get_event_weight(event_category: str) -> float:
    """Get the importance weight for an event category."""
    config = EVENT_VALIDATION_WEIGHTS.get(event_category, {})
    return config.get("base_weight", 0.5)


def get_event_houses(event_category: str) -> List[int]:
    """Get the houses associated with an event category."""
    config = EVENT_VALIDATION_WEIGHTS.get(event_category, {})
    return config.get("validation_houses", [])


def get_event_karakas(event_category: str) -> List[str]:
    """Get the karaka planets for an event category."""
    config = EVENT_VALIDATION_WEIGHTS.get(event_category, {})
    return config.get("primary_karakas", [])
