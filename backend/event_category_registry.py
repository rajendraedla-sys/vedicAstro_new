"""
Event Category Registry
=======================

Centralized registry of all life event categories and subtypes.

This module provides:
1. EventCategory - 9 main life event categories
2. EventSubtype - 61+ specific event subtypes
3. EVENT_REGISTRY - Complete configuration per event type
4. Helper functions for event lookup

All event-related modules should use this registry for consistency:
- retrospective_validation_engine.py
- retrospective_scoring.py
- life_context_engine.py
- dasha_life_mapper.py
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# EVENT CATEGORIES (9 Main Categories)
# =============================================================================

class EventCategory(Enum):
    """Main life event categories."""
    EDUCATION = "education"
    CAREER = "career"
    MARRIAGE = "marriage"
    CHILDREN = "children"
    HEALTH = "health"
    WEALTH = "wealth"
    PROPERTY = "property"
    FOREIGN = "foreign"
    SPIRITUAL = "spiritual"


# =============================================================================
# EVENT SUBTYPES (61+ Specific Events)
# =============================================================================

class EventSubtype(Enum):
    """Specific event subtypes within each category."""

    # Education (7 subtypes)
    EDUCATION_START = "education_start"
    EDUCATION_COMPLETION = "education_completion"
    HIGHER_EDUCATION = "higher_education"
    PROFESSIONAL_DEGREE = "professional_degree"
    EDUCATION_BREAK = "education_break"
    FOREIGN_EDUCATION = "foreign_education"
    CERTIFICATION = "certification"

    # Career (12 subtypes)
    CAREER_START = "career_start"
    FIRST_JOB = "first_job"
    JOB_CHANGE = "job_change"
    PROMOTION = "promotion"
    CAREER_PEAK = "career_peak"
    JOB_LOSS = "job_loss"
    BUSINESS_START = "business_start"
    BUSINESS_FAILURE = "business_failure"
    RETIREMENT = "retirement"
    CAREER_CHANGE = "career_change"
    PROFESSIONAL_RECOGNITION = "professional_recognition"
    PARTNERSHIP = "partnership"

    # Marriage (8 subtypes)
    MARRIAGE = "marriage"
    ENGAGEMENT = "engagement"
    RELATIONSHIP_START = "relationship_start"
    RELATIONSHIP_END = "relationship_end"
    DIVORCE = "divorce"
    REMARRIAGE = "remarriage"
    SPOUSE_ILLNESS = "spouse_illness"
    WIDOWHOOD = "widowhood"

    # Children (8 subtypes)
    FIRST_CHILD = "first_child"
    SECOND_CHILD = "second_child"
    CHILD_EDUCATION = "child_education"
    CHILD_MARRIAGE = "child_marriage"
    CHILD_ILLNESS = "child_illness"
    CHILD_ACHIEVEMENT = "child_achievement"
    ADOPTION = "adoption"
    FERTILITY_ISSUES = "fertility_issues"

    # Health (10 subtypes)
    MINOR_ILLNESS = "minor_illness"
    MAJOR_ILLNESS = "major_illness"
    CHRONIC_CONDITION = "chronic_condition"
    SURGERY = "surgery"
    ACCIDENT = "accident"
    MENTAL_HEALTH = "mental_health"
    RECOVERY = "recovery"
    HOSPITALIZATION = "hospitalization"
    DISABILITY = "disability"
    NEAR_DEATH = "near_death"

    # Wealth (8 subtypes)
    INHERITANCE = "inheritance"
    WINDFALL = "windfall"
    MAJOR_PURCHASE = "major_purchase"
    INVESTMENT_GAIN = "investment_gain"
    INVESTMENT_LOSS = "investment_loss"
    DEBT = "debt"
    FINANCIAL_CRISIS = "financial_crisis"
    SPECULATION_GAIN = "speculation_gain"

    # Property (5 subtypes)
    PROPERTY_PURCHASE = "property_purchase"
    PROPERTY_SALE = "property_sale"
    VEHICLE_PURCHASE = "vehicle_purchase"
    LAND_ACQUISITION = "land_acquisition"
    CONSTRUCTION = "construction"

    # Foreign (5 subtypes)
    FOREIGN_TRAVEL = "foreign_travel"
    FOREIGN_SETTLEMENT = "foreign_settlement"
    FOREIGN_JOB = "foreign_job"
    IMMIGRATION = "immigration"
    RETURN_HOME = "return_home"

    # Spiritual (4 subtypes)
    SPIRITUAL_INITIATION = "spiritual_initiation"
    PILGRIMAGE = "pilgrimage"
    GURU_MEETING = "guru_meeting"
    SPIRITUAL_AWAKENING = "spiritual_awakening"

    # Family (4 subtypes)
    PARENT_DEATH = "parent_death"
    SIBLING_EVENT = "sibling_event"
    FAMILY_SEPARATION = "family_separation"
    FAMILY_REUNION = "family_reunion"


# =============================================================================
# EVENT CONFIGURATION DATA CLASS
# =============================================================================

@dataclass
class EventConfig:
    """Complete configuration for an event type."""
    category: EventCategory
    subtype: Optional[EventSubtype] = None
    name: str = ""
    description: str = ""

    # Astrological indicators
    primary_houses: List[int] = field(default_factory=list)
    secondary_houses: List[int] = field(default_factory=list)
    primary_karakas: List[str] = field(default_factory=list)
    secondary_karakas: List[str] = field(default_factory=list)

    # Divisional charts
    relevant_vargas: List[str] = field(default_factory=list)  # D9, D10, etc.

    # Timing
    natural_age_window_male: Tuple[int, int] = (0, 100)
    natural_age_window_female: Tuple[int, int] = (0, 100)

    # Dasha indicators
    favorable_dasha_lords: List[str] = field(default_factory=list)
    unfavorable_dasha_lords: List[str] = field(default_factory=list)
    # BPHS clarification: "modifying" planets change event nature, not block it
    # Mars: brings intensity, quick timing, potential conflict
    # Rahu: brings unconventional paths, foreign connection, obsessive quality
    modifying_dasha_lords: List[str] = field(default_factory=list)

    # Validation
    importance_weight: float = 0.5  # For retrospective validation
    validation_priority: int = 5  # 1-10 scale


# =============================================================================
# COMPLETE EVENT REGISTRY
# =============================================================================

EVENT_REGISTRY: Dict[str, EventConfig] = {

    # =========================================================================
    # EDUCATION EVENTS
    # =========================================================================
    "education_start": EventConfig(
        category=EventCategory.EDUCATION,
        subtype=EventSubtype.EDUCATION_START,
        name="Education Start",
        description="Beginning of formal education",
        primary_houses=[4, 5],
        secondary_houses=[1, 9],
        primary_karakas=["Mercury", "Jupiter"],
        secondary_karakas=["Moon"],
        relevant_vargas=["D1", "D24"],
        natural_age_window_male=(5, 7),
        natural_age_window_female=(5, 7),
        favorable_dasha_lords=["Mercury", "Jupiter", "Moon"],
        unfavorable_dasha_lords=["Rahu", "Ketu"],
        importance_weight=0.5,
        validation_priority=4
    ),

    "education_completion": EventConfig(
        category=EventCategory.EDUCATION,
        subtype=EventSubtype.EDUCATION_COMPLETION,
        name="Education Completion",
        description="Completion of primary/secondary education",
        primary_houses=[4, 5],
        secondary_houses=[9, 11],
        primary_karakas=["Mercury", "Jupiter"],
        secondary_karakas=["Saturn"],
        relevant_vargas=["D1", "D24"],
        natural_age_window_male=(21, 26),
        natural_age_window_female=(21, 25),
        favorable_dasha_lords=["Mercury", "Jupiter", "Venus"],
        unfavorable_dasha_lords=["Rahu", "Mars"],
        importance_weight=0.65,
        validation_priority=5
    ),

    "higher_education": EventConfig(
        category=EventCategory.EDUCATION,
        subtype=EventSubtype.HIGHER_EDUCATION,
        name="Higher Education",
        description="Post-graduate or advanced studies",
        primary_houses=[9, 5],
        secondary_houses=[4, 11],
        primary_karakas=["Jupiter", "Mercury"],
        secondary_karakas=["Venus"],
        relevant_vargas=["D1", "D24"],
        natural_age_window_male=(22, 30),
        natural_age_window_female=(22, 28),
        favorable_dasha_lords=["Jupiter", "Mercury", "Venus"],
        unfavorable_dasha_lords=["Saturn", "Rahu"],
        importance_weight=0.75,
        validation_priority=6
    ),

    "foreign_education": EventConfig(
        category=EventCategory.EDUCATION,
        subtype=EventSubtype.FOREIGN_EDUCATION,
        name="Foreign Education",
        description="Studies abroad",
        primary_houses=[9, 12, 4],
        secondary_houses=[7],
        primary_karakas=["Jupiter", "Rahu"],
        secondary_karakas=["Mercury"],
        relevant_vargas=["D1", "D24", "D4"],
        natural_age_window_male=(20, 30),
        natural_age_window_female=(20, 28),
        favorable_dasha_lords=["Jupiter", "Rahu", "Mercury"],
        unfavorable_dasha_lords=["Sun", "Saturn"],
        importance_weight=0.78,
        validation_priority=7
    ),

    # =========================================================================
    # CAREER EVENTS
    # =========================================================================
    "career_start": EventConfig(
        category=EventCategory.CAREER,
        subtype=EventSubtype.CAREER_START,
        name="Career Start",
        description="First significant job or career beginning",
        primary_houses=[10, 6],
        secondary_houses=[2, 11],
        primary_karakas=["Sun", "Saturn"],
        secondary_karakas=["Mercury", "Mars"],
        relevant_vargas=["D1", "D10"],
        natural_age_window_male=(22, 28),
        natural_age_window_female=(22, 26),
        favorable_dasha_lords=["Sun", "Saturn", "Mercury", "Mars"],
        unfavorable_dasha_lords=["Ketu"],
        importance_weight=0.85,
        validation_priority=8
    ),

    "promotion": EventConfig(
        category=EventCategory.CAREER,
        subtype=EventSubtype.PROMOTION,
        name="Promotion",
        description="Career advancement or recognition",
        primary_houses=[10, 11, 9],
        secondary_houses=[1, 2],
        primary_karakas=["Jupiter", "Sun"],
        secondary_karakas=["Mercury"],
        relevant_vargas=["D1", "D10"],
        natural_age_window_male=(28, 55),
        natural_age_window_female=(28, 50),
        favorable_dasha_lords=["Jupiter", "Sun", "Mercury"],
        unfavorable_dasha_lords=["Saturn", "Rahu"],
        importance_weight=0.70,
        validation_priority=6
    ),

    "job_loss": EventConfig(
        category=EventCategory.CAREER,
        subtype=EventSubtype.JOB_LOSS,
        name="Job Loss",
        description="Unemployment or layoff",
        primary_houses=[8, 6, 12],
        secondary_houses=[10],
        primary_karakas=["Saturn", "Rahu"],
        secondary_karakas=["Ketu"],
        relevant_vargas=["D1", "D10"],
        natural_age_window_male=(25, 60),
        natural_age_window_female=(25, 55),
        favorable_dasha_lords=[],  # None favorable
        unfavorable_dasha_lords=["Saturn", "Rahu", "Ketu"],
        importance_weight=0.80,
        validation_priority=7
    ),

    "career_peak": EventConfig(
        category=EventCategory.CAREER,
        subtype=EventSubtype.CAREER_PEAK,
        name="Career Peak",
        description="Height of professional achievement",
        primary_houses=[10, 11],
        secondary_houses=[1, 9],
        primary_karakas=["Sun", "Jupiter"],
        secondary_karakas=["Saturn", "Mars"],
        relevant_vargas=["D1", "D10"],
        natural_age_window_male=(42, 55),
        natural_age_window_female=(38, 50),
        favorable_dasha_lords=["Sun", "Jupiter", "Mercury"],
        unfavorable_dasha_lords=["Rahu", "Ketu"],
        importance_weight=0.85,
        validation_priority=8
    ),

    "retirement": EventConfig(
        category=EventCategory.CAREER,
        subtype=EventSubtype.RETIREMENT,
        name="Retirement",
        description="End of active career",
        primary_houses=[12, 4, 9],
        secondary_houses=[10],
        primary_karakas=["Saturn", "Jupiter"],
        secondary_karakas=["Moon"],
        relevant_vargas=["D1", "D10"],
        natural_age_window_male=(58, 65),
        natural_age_window_female=(55, 60),
        favorable_dasha_lords=["Jupiter", "Saturn", "Moon"],
        unfavorable_dasha_lords=["Mars"],
        importance_weight=0.75,
        validation_priority=6
    ),

    # =========================================================================
    # MARRIAGE EVENTS
    # =========================================================================
    "marriage": EventConfig(
        category=EventCategory.MARRIAGE,
        subtype=EventSubtype.MARRIAGE,
        name="Marriage",
        description="Wedding/formal marriage",
        primary_houses=[7, 2, 11],
        secondary_houses=[1, 4],
        primary_karakas=["Venus", "Jupiter"],
        secondary_karakas=["Moon"],
        relevant_vargas=["D1", "D9"],
        natural_age_window_male=(26, 32),
        natural_age_window_female=(22, 28),
        favorable_dasha_lords=["Venus", "Jupiter", "Moon", "Mercury"],
        unfavorable_dasha_lords=["Saturn", "Ketu"],
        # BPHS Ch.46: Rahu in 7th/11th brings foreign/unconventional spouse, not denial
        # Mars as 5th/9th lord or well-placed can facilitate marriage
        modifying_dasha_lords=["Rahu", "Mars"],
        importance_weight=1.0,
        validation_priority=10
    ),

    "divorce": EventConfig(
        category=EventCategory.MARRIAGE,
        subtype=EventSubtype.DIVORCE,
        name="Divorce",
        description="End of marriage",
        primary_houses=[7, 8, 12],
        secondary_houses=[6],
        primary_karakas=["Saturn", "Rahu"],
        secondary_karakas=["Ketu", "Mars"],
        relevant_vargas=["D1", "D9"],
        natural_age_window_male=(30, 55),
        natural_age_window_female=(28, 50),
        favorable_dasha_lords=[],
        unfavorable_dasha_lords=["Saturn", "Rahu", "Ketu", "Mars"],
        importance_weight=0.90,
        validation_priority=9
    ),

    "relationship_start": EventConfig(
        category=EventCategory.MARRIAGE,
        subtype=EventSubtype.RELATIONSHIP_START,
        name="Relationship Start",
        description="Beginning of significant relationship",
        primary_houses=[5, 7],
        secondary_houses=[11],
        primary_karakas=["Venus"],
        secondary_karakas=["Moon", "Mars"],
        relevant_vargas=["D1", "D9"],
        natural_age_window_male=(18, 35),
        natural_age_window_female=(17, 30),
        favorable_dasha_lords=["Venus", "Moon", "Jupiter"],
        unfavorable_dasha_lords=["Saturn", "Ketu"],
        importance_weight=0.60,
        validation_priority=5
    ),

    # =========================================================================
    # CHILDREN EVENTS
    # =========================================================================
    "first_child": EventConfig(
        category=EventCategory.CHILDREN,
        subtype=EventSubtype.FIRST_CHILD,
        name="First Child",
        description="Birth of first child",
        primary_houses=[5, 9],
        secondary_houses=[2, 11],
        primary_karakas=["Jupiter"],
        secondary_karakas=["Moon", "Venus"],
        relevant_vargas=["D1", "D7"],
        natural_age_window_male=(28, 36),
        natural_age_window_female=(24, 32),
        favorable_dasha_lords=["Jupiter", "Moon", "Venus", "Mercury"],
        unfavorable_dasha_lords=["Saturn", "Ketu"],
        # Mars can give children quickly but with complications
        modifying_dasha_lords=["Mars", "Rahu"],
        importance_weight=0.95,
        validation_priority=9
    ),

    "child_marriage": EventConfig(
        category=EventCategory.CHILDREN,
        subtype=EventSubtype.CHILD_MARRIAGE,
        name="Child's Marriage",
        description="Marriage of one's child",
        primary_houses=[5, 11],  # 5th for child, 11th is 7th from 5th
        secondary_houses=[9],
        primary_karakas=["Jupiter", "Venus"],
        secondary_karakas=["Moon"],
        relevant_vargas=["D1", "D7"],
        natural_age_window_male=(48, 65),
        natural_age_window_female=(45, 60),
        favorable_dasha_lords=["Jupiter", "Venus", "Moon"],
        unfavorable_dasha_lords=["Saturn"],
        importance_weight=0.80,
        validation_priority=7
    ),

    # =========================================================================
    # HEALTH EVENTS
    # =========================================================================
    "major_illness": EventConfig(
        category=EventCategory.HEALTH,
        subtype=EventSubtype.MAJOR_ILLNESS,
        name="Major Illness",
        description="Significant health crisis",
        primary_houses=[6, 8, 1],
        secondary_houses=[12],
        primary_karakas=["Saturn", "Mars"],
        secondary_karakas=["Rahu", "Ketu"],
        relevant_vargas=["D1", "D30"],
        natural_age_window_male=(35, 80),
        natural_age_window_female=(35, 80),
        favorable_dasha_lords=[],
        unfavorable_dasha_lords=["Saturn", "Mars", "Rahu", "Ketu"],
        importance_weight=0.85,
        validation_priority=8
    ),

    "surgery": EventConfig(
        category=EventCategory.HEALTH,
        subtype=EventSubtype.SURGERY,
        name="Surgery",
        description="Surgical procedure",
        primary_houses=[8, 6],
        secondary_houses=[1, 12],
        primary_karakas=["Mars", "Ketu"],
        secondary_karakas=["Saturn"],
        relevant_vargas=["D1", "D30"],
        natural_age_window_male=(25, 80),
        natural_age_window_female=(25, 80),
        favorable_dasha_lords=["Jupiter"],  # For recovery
        unfavorable_dasha_lords=["Mars", "Ketu", "Saturn"],
        importance_weight=0.80,
        validation_priority=8
    ),

    "accident": EventConfig(
        category=EventCategory.HEALTH,
        subtype=EventSubtype.ACCIDENT,
        name="Accident",
        description="Physical accident or injury",
        primary_houses=[8, 6, 3],
        secondary_houses=[1],
        primary_karakas=["Mars", "Rahu"],
        secondary_karakas=["Ketu"],
        relevant_vargas=["D1"],
        natural_age_window_male=(15, 70),
        natural_age_window_female=(15, 70),
        favorable_dasha_lords=[],
        unfavorable_dasha_lords=["Mars", "Rahu", "Ketu"],
        importance_weight=0.85,
        validation_priority=8
    ),

    # =========================================================================
    # WEALTH EVENTS
    # =========================================================================
    "inheritance": EventConfig(
        category=EventCategory.WEALTH,
        subtype=EventSubtype.INHERITANCE,
        name="Inheritance",
        description="Receiving ancestral wealth",
        primary_houses=[8, 2, 4],
        secondary_houses=[9],
        primary_karakas=["Saturn", "Jupiter"],
        secondary_karakas=["Moon"],
        relevant_vargas=["D1", "D2"],
        natural_age_window_male=(40, 70),
        natural_age_window_female=(40, 70),
        favorable_dasha_lords=["Jupiter", "Saturn", "Moon"],
        unfavorable_dasha_lords=["Rahu"],
        importance_weight=0.75,
        validation_priority=6
    ),

    "financial_crisis": EventConfig(
        category=EventCategory.WEALTH,
        subtype=EventSubtype.FINANCIAL_CRISIS,
        name="Financial Crisis",
        description="Major financial loss or crisis",
        primary_houses=[12, 8, 2],
        secondary_houses=[11],
        primary_karakas=["Saturn", "Rahu"],
        secondary_karakas=["Ketu"],
        relevant_vargas=["D1", "D2"],
        natural_age_window_male=(25, 65),
        natural_age_window_female=(25, 60),
        favorable_dasha_lords=[],
        unfavorable_dasha_lords=["Saturn", "Rahu", "Ketu"],
        importance_weight=0.80,
        validation_priority=7
    ),

    # =========================================================================
    # PROPERTY EVENTS
    # =========================================================================
    "property_purchase": EventConfig(
        category=EventCategory.PROPERTY,
        subtype=EventSubtype.PROPERTY_PURCHASE,
        name="Property Purchase",
        description="Buying land or house",
        primary_houses=[4, 2, 11],
        secondary_houses=[10],
        primary_karakas=["Mars", "Saturn"],
        secondary_karakas=["Jupiter", "Venus"],
        relevant_vargas=["D1", "D4"],
        natural_age_window_male=(30, 55),
        natural_age_window_female=(28, 50),
        favorable_dasha_lords=["Mars", "Saturn", "Jupiter", "Venus"],
        unfavorable_dasha_lords=["Rahu", "Ketu"],
        importance_weight=0.80,
        validation_priority=7
    ),

    # =========================================================================
    # FOREIGN EVENTS
    # =========================================================================
    "foreign_travel": EventConfig(
        category=EventCategory.FOREIGN,
        subtype=EventSubtype.FOREIGN_TRAVEL,
        name="Foreign Travel",
        description="International travel",
        primary_houses=[9, 12, 7],
        secondary_houses=[3],
        primary_karakas=["Rahu", "Jupiter"],
        secondary_karakas=["Moon"],
        relevant_vargas=["D1"],
        natural_age_window_male=(22, 60),
        natural_age_window_female=(22, 55),
        favorable_dasha_lords=["Rahu", "Jupiter", "Moon", "Venus"],
        unfavorable_dasha_lords=["Sun"],
        importance_weight=0.70,
        validation_priority=6
    ),

    "foreign_settlement": EventConfig(
        category=EventCategory.FOREIGN,
        subtype=EventSubtype.FOREIGN_SETTLEMENT,
        name="Foreign Settlement",
        description="Permanent residence abroad",
        primary_houses=[12, 9, 4],
        secondary_houses=[7],
        primary_karakas=["Rahu", "Moon"],
        secondary_karakas=["Jupiter"],
        relevant_vargas=["D1", "D4"],
        natural_age_window_male=(25, 45),
        natural_age_window_female=(23, 40),
        favorable_dasha_lords=["Rahu", "Moon", "Jupiter"],
        unfavorable_dasha_lords=["Sun"],
        importance_weight=0.85,
        validation_priority=8
    ),

    # =========================================================================
    # SPIRITUAL EVENTS
    # =========================================================================
    "spiritual_awakening": EventConfig(
        category=EventCategory.SPIRITUAL,
        subtype=EventSubtype.SPIRITUAL_AWAKENING,
        name="Spiritual Awakening",
        description="Significant spiritual experience or transformation",
        primary_houses=[9, 12, 5],
        secondary_houses=[8],
        primary_karakas=["Jupiter", "Ketu"],
        secondary_karakas=["Saturn"],
        relevant_vargas=["D1", "D20"],
        natural_age_window_male=(30, 70),
        natural_age_window_female=(30, 70),
        favorable_dasha_lords=["Jupiter", "Ketu", "Saturn", "Moon"],
        unfavorable_dasha_lords=["Rahu", "Mars"],
        importance_weight=0.65,
        validation_priority=5
    ),

    # =========================================================================
    # FAMILY EVENTS
    # =========================================================================
    "parent_death": EventConfig(
        category=EventCategory.CHILDREN,  # Using CHILDREN as proxy for family
        subtype=EventSubtype.PARENT_DEATH,
        name="Parent Death",
        description="Death of father or mother",
        primary_houses=[4, 9, 10],  # 4th mother, 9th father
        secondary_houses=[8],
        primary_karakas=["Sun", "Moon", "Saturn"],
        secondary_karakas=["Mars"],
        relevant_vargas=["D1", "D12"],
        natural_age_window_male=(40, 70),
        natural_age_window_female=(40, 70),
        favorable_dasha_lords=[],
        unfavorable_dasha_lords=["Saturn", "Mars", "Rahu"],
        importance_weight=0.90,
        validation_priority=9
    ),
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_event_config(event_key: str) -> Optional[EventConfig]:
    """Get configuration for an event type."""
    return EVENT_REGISTRY.get(event_key)


def get_events_by_category(category: EventCategory) -> List[EventConfig]:
    """Get all events in a category."""
    return [
        config for config in EVENT_REGISTRY.values()
        if config.category == category
    ]


def get_dasha_lords_for_event(event_key: str) -> Dict[str, List[str]]:
    """Get favorable, unfavorable, and modifying dasha lords for an event.

    Returns:
        Dict with 'favorable', 'unfavorable', and 'modifying' lists.
        - favorable: planets that promote the event
        - unfavorable: planets that block/delay the event
        - modifying: planets that change event nature without blocking
                     (e.g., Mars brings quick/intense, Rahu brings unconventional)
    """
    config = EVENT_REGISTRY.get(event_key)
    if not config:
        return {"favorable": [], "unfavorable": [], "modifying": []}

    return {
        "favorable": config.favorable_dasha_lords,
        "unfavorable": config.unfavorable_dasha_lords,
        "modifying": getattr(config, 'modifying_dasha_lords', [])
    }


def get_houses_for_event(event_key: str) -> Dict[str, List[int]]:
    """Get primary and secondary houses for an event."""
    config = EVENT_REGISTRY.get(event_key)
    if not config:
        return {"primary": [], "secondary": []}

    return {
        "primary": config.primary_houses,
        "secondary": config.secondary_houses
    }


def get_age_window(event_key: str, gender: str = "male") -> Tuple[int, int]:
    """Get natural age window for an event."""
    config = EVENT_REGISTRY.get(event_key)
    if not config:
        return (0, 100)

    if gender.lower() == "female":
        return config.natural_age_window_female
    return config.natural_age_window_male


def get_high_priority_events() -> List[str]:
    """Get events with high validation priority (8+)."""
    return [
        key for key, config in EVENT_REGISTRY.items()
        if config.validation_priority >= 8
    ]


def get_event_karakas(event_key: str) -> List[str]:
    """Get all karakas (primary + secondary) for an event."""
    config = EVENT_REGISTRY.get(event_key)
    if not config:
        return []

    return config.primary_karakas + config.secondary_karakas


def get_all_event_keys() -> List[str]:
    """Get all registered event keys."""
    return list(EVENT_REGISTRY.keys())


def get_category_stats() -> Dict[str, int]:
    """Get count of events per category."""
    stats = {}
    for config in EVENT_REGISTRY.values():
        cat = config.category.value
        stats[cat] = stats.get(cat, 0) + 1
    return stats
