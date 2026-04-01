"""
Outcome Data Models
===================

Phase 2: Outcome Data Collection

Defines data models for collecting life events and outcomes
that will be used to train the prediction models.

Event Categories:
- Career: Job changes, promotions, business outcomes
- Relationship: Marriage, divorce, partnerships
- Health: Illnesses, surgeries, recoveries
- Finance: Gains, losses, investments
- Education: Degrees, certifications, learning
- Family: Children, family events
- Spiritual: Initiations, pilgrimages
- Travel: Relocations, foreign travel
- Legal: Court cases, contracts
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Dict, List, Optional, Any
from enum import Enum
import json
import numpy as np


class EventCategory(str, Enum):
    """Primary event categories for ML labeling."""
    CAREER = "career"
    RELATIONSHIP = "relationship"
    HEALTH = "health"
    FINANCE = "finance"
    EDUCATION = "education"
    FAMILY = "family"
    SPIRITUAL = "spiritual"
    TRAVEL = "travel"
    LEGAL = "legal"
    OTHER = "other"


class EventOutcome(str, Enum):
    """Outcome classification for events."""
    HIGHLY_POSITIVE = "highly_positive"    # Score: 1.0
    POSITIVE = "positive"                   # Score: 0.75
    NEUTRAL = "neutral"                     # Score: 0.5
    NEGATIVE = "negative"                   # Score: 0.25
    HIGHLY_NEGATIVE = "highly_negative"     # Score: 0.0


class EventCertainty(str, Enum):
    """How certain is the event date/details."""
    EXACT = "exact"           # Exact date known
    APPROXIMATE = "approximate"  # Within a week
    MONTH = "month"           # Within the month
    YEAR = "year"             # Within the year


# Event subtype definitions per category
EVENT_SUBTYPES = {
    EventCategory.CAREER: [
        "new_job", "promotion", "job_loss", "business_start",
        "business_closure", "major_project", "recognition",
        "career_change", "retirement", "partnership"
    ],
    EventCategory.RELATIONSHIP: [
        "marriage", "engagement", "divorce", "separation",
        "new_relationship", "breakup", "reconciliation",
        "meeting_spouse", "romantic_milestone"
    ],
    EventCategory.HEALTH: [
        "illness_onset", "surgery", "recovery", "accident",
        "diagnosis", "chronic_condition", "mental_health",
        "hospitalization", "treatment_start", "remission"
    ],
    EventCategory.FINANCE: [
        "major_gain", "major_loss", "inheritance", "investment",
        "property_purchase", "property_sale", "debt",
        "loan", "windfall", "bankruptcy"
    ],
    EventCategory.EDUCATION: [
        "degree_start", "degree_completion", "certification",
        "exam_pass", "exam_fail", "scholarship",
        "study_abroad", "course_completion"
    ],
    EventCategory.FAMILY: [
        "child_birth", "adoption", "parent_death", "sibling_event",
        "family_reunion", "family_conflict", "elder_care"
    ],
    EventCategory.SPIRITUAL: [
        "initiation", "pilgrimage", "retreat", "teacher_meeting",
        "awakening", "practice_start"
    ],
    EventCategory.TRAVEL: [
        "relocation", "immigration", "foreign_travel",
        "return_home", "long_journey"
    ],
    EventCategory.LEGAL: [
        "lawsuit_filed", "lawsuit_won", "lawsuit_lost",
        "contract_signed", "legal_settlement", "arrest"
    ],
    EventCategory.OTHER: [
        "other_positive", "other_negative", "other_neutral"
    ]
}


@dataclass
class DetailedLifeEvent:
    """
    Comprehensive life event for ML training.

    Captures all relevant information about a life event
    including timing, category, outcome, and astrological context.
    """
    # Core identification
    id: Optional[str] = None
    user_id: str = ""
    chart_id: str = ""

    # Event details
    category: EventCategory = EventCategory.OTHER
    subtype: str = "other"
    title: str = ""
    description: str = ""

    # Timing
    event_date: date = field(default_factory=date.today)
    date_certainty: EventCertainty = EventCertainty.APPROXIMATE
    duration_days: Optional[int] = None  # For ongoing events

    # Outcome classification
    outcome: EventOutcome = EventOutcome.NEUTRAL
    outcome_score: float = 0.5  # 0-1 continuous scale
    impact_score: float = 0.5   # How significant (0-1)

    # Astrological context (captured at event time)
    mahadasha_lord: str = ""
    antardasha_lord: str = ""
    pratyantardasha_lord: str = ""

    # Feature vector at event time
    feature_vector: Optional[np.ndarray] = None
    feature_version: str = "2.0.0"

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    verified: bool = False
    source: str = "user_input"  # user_input, astrologer_verified, historical

    # Additional context
    notes: str = ""
    related_events: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "chart_id": self.chart_id,
            "category": self.category.value,
            "subtype": self.subtype,
            "title": self.title,
            "description": self.description,
            "event_date": self.event_date.isoformat(),
            "date_certainty": self.date_certainty.value,
            "duration_days": self.duration_days,
            "outcome": self.outcome.value,
            "outcome_score": self.outcome_score,
            "impact_score": self.impact_score,
            "mahadasha_lord": self.mahadasha_lord,
            "antardasha_lord": self.antardasha_lord,
            "pratyantardasha_lord": self.pratyantardasha_lord,
            "feature_vector": self.feature_vector.tolist() if self.feature_vector is not None else None,
            "feature_version": self.feature_version,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "verified": self.verified,
            "source": self.source,
            "notes": self.notes,
            "related_events": self.related_events,
            "tags": self.tags
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DetailedLifeEvent":
        """Create from dictionary."""
        feature_vector = None
        if data.get("feature_vector"):
            feature_vector = np.array(data["feature_vector"], dtype=np.float32)

        return cls(
            id=data.get("id"),
            user_id=data.get("user_id", ""),
            chart_id=data.get("chart_id", ""),
            category=EventCategory(data.get("category", "other")),
            subtype=data.get("subtype", "other"),
            title=data.get("title", ""),
            description=data.get("description", ""),
            event_date=date.fromisoformat(data["event_date"]) if data.get("event_date") else date.today(),
            date_certainty=EventCertainty(data.get("date_certainty", "approximate")),
            duration_days=data.get("duration_days"),
            outcome=EventOutcome(data.get("outcome", "neutral")),
            outcome_score=data.get("outcome_score", 0.5),
            impact_score=data.get("impact_score", 0.5),
            mahadasha_lord=data.get("mahadasha_lord", ""),
            antardasha_lord=data.get("antardasha_lord", ""),
            pratyantardasha_lord=data.get("pratyantardasha_lord", ""),
            feature_vector=feature_vector,
            feature_version=data.get("feature_version", "2.0.0"),
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else datetime.now(),
            updated_at=datetime.fromisoformat(data["updated_at"]) if data.get("updated_at") else datetime.now(),
            verified=data.get("verified", False),
            source=data.get("source", "user_input"),
            notes=data.get("notes", ""),
            related_events=data.get("related_events", []),
            tags=data.get("tags", [])
        )


@dataclass
class MLTrainingLabel:
    """
    ML training label derived from life events.

    Connects feature vectors to outcomes for supervised learning.
    """
    id: Optional[str] = None
    event_id: str = ""
    chart_id: str = ""

    # Features
    feature_vector: np.ndarray = field(default_factory=lambda: np.zeros(2404))
    feature_version: str = "2.0.0"

    # Labels (multi-task learning)
    category_label: int = 0  # Category index
    outcome_label: float = 0.5  # Continuous outcome 0-1

    # Binary labels for specific predictions
    career_positive: Optional[float] = None
    relationship_positive: Optional[float] = None
    health_concern: Optional[float] = None
    finance_positive: Optional[float] = None

    # Timing labels
    event_year: int = 0
    event_month: int = 0
    age_at_event: float = 0.0

    # Dasha context labels
    mahadasha_idx: int = 0
    antardasha_idx: int = 0

    # Quality indicators
    certainty_weight: float = 1.0  # Weight based on date certainty
    verification_weight: float = 0.5  # Weight based on verification

    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "event_id": self.event_id,
            "chart_id": self.chart_id,
            "feature_vector": self.feature_vector.tolist(),
            "feature_version": self.feature_version,
            "category_label": self.category_label,
            "outcome_label": self.outcome_label,
            "career_positive": self.career_positive,
            "relationship_positive": self.relationship_positive,
            "health_concern": self.health_concern,
            "finance_positive": self.finance_positive,
            "event_year": self.event_year,
            "event_month": self.event_month,
            "age_at_event": self.age_at_event,
            "mahadasha_idx": self.mahadasha_idx,
            "antardasha_idx": self.antardasha_idx,
            "certainty_weight": self.certainty_weight,
            "verification_weight": self.verification_weight,
            "created_at": self.created_at.isoformat()
        }


@dataclass
class EventFormSchema:
    """
    Dynamic form schema for event capture.

    Defines what fields to show for each event category.
    """
    category: EventCategory
    required_fields: List[str] = field(default_factory=list)
    optional_fields: List[str] = field(default_factory=list)
    subtype_options: List[str] = field(default_factory=list)
    outcome_hints: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def get_schema(cls, category: EventCategory) -> "EventFormSchema":
        """Get form schema for a category."""
        base_required = ["event_date", "title", "outcome"]
        base_optional = ["description", "notes", "impact_score"]

        schemas = {
            EventCategory.CAREER: cls(
                category=category,
                required_fields=base_required + ["subtype"],
                optional_fields=base_optional + ["duration_days", "related_events"],
                subtype_options=EVENT_SUBTYPES[EventCategory.CAREER],
                outcome_hints={
                    "highly_positive": "Major promotion, dream job, business success",
                    "positive": "Good progress, recognition, stable growth",
                    "neutral": "Routine change, lateral move",
                    "negative": "Setback, demotion, project failure",
                    "highly_negative": "Job loss, business failure, career crisis"
                }
            ),
            EventCategory.RELATIONSHIP: cls(
                category=category,
                required_fields=base_required + ["subtype"],
                optional_fields=base_optional + ["related_events"],
                subtype_options=EVENT_SUBTYPES[EventCategory.RELATIONSHIP],
                outcome_hints={
                    "highly_positive": "Marriage, finding soulmate",
                    "positive": "Relationship deepening, engagement",
                    "neutral": "Relationship changes, adjustments",
                    "negative": "Conflicts, temporary separation",
                    "highly_negative": "Divorce, painful breakup"
                }
            ),
            EventCategory.HEALTH: cls(
                category=category,
                required_fields=base_required + ["subtype"],
                optional_fields=base_optional + ["duration_days"],
                subtype_options=EVENT_SUBTYPES[EventCategory.HEALTH],
                outcome_hints={
                    "highly_positive": "Complete recovery, exceptional health",
                    "positive": "Improving health, successful treatment",
                    "neutral": "Stable condition, minor issues",
                    "negative": "Health decline, ongoing issues",
                    "highly_negative": "Serious illness, major surgery, accident"
                }
            ),
            EventCategory.FINANCE: cls(
                category=category,
                required_fields=base_required + ["subtype"],
                optional_fields=base_optional + ["impact_score"],
                subtype_options=EVENT_SUBTYPES[EventCategory.FINANCE],
                outcome_hints={
                    "highly_positive": "Major windfall, inheritance, business profit",
                    "positive": "Good returns, salary increase",
                    "neutral": "Stable finances, routine transactions",
                    "negative": "Losses, unexpected expenses",
                    "highly_negative": "Major loss, bankruptcy, debt crisis"
                }
            )
        }

        return schemas.get(category, cls(
            category=category,
            required_fields=base_required,
            optional_fields=base_optional,
            subtype_options=EVENT_SUBTYPES.get(category, ["other"]),
            outcome_hints={}
        ))


# Outcome score mapping
OUTCOME_SCORES = {
    EventOutcome.HIGHLY_POSITIVE: 1.0,
    EventOutcome.POSITIVE: 0.75,
    EventOutcome.NEUTRAL: 0.5,
    EventOutcome.NEGATIVE: 0.25,
    EventOutcome.HIGHLY_NEGATIVE: 0.0
}

# Certainty weights for ML training
CERTAINTY_WEIGHTS = {
    EventCertainty.EXACT: 1.0,
    EventCertainty.APPROXIMATE: 0.9,
    EventCertainty.MONTH: 0.7,
    EventCertainty.YEAR: 0.4
}

# Category indices for multi-class classification
CATEGORY_INDICES = {cat: idx for idx, cat in enumerate(EventCategory)}

# Dasha lord indices
DASHA_LORD_INDICES = {
    "Sun": 0, "Moon": 1, "Mars": 2, "Rahu": 3,
    "Jupiter": 4, "Saturn": 5, "Mercury": 6, "Ketu": 7, "Venus": 8
}
