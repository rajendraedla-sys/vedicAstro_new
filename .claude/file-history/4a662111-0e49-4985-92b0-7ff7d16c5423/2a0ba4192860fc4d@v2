from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import date, time

class BirthDataRequest(BaseModel):
    name: Optional[str] = None
    gender: Optional[str] = None  # "male" / "female"
    dob: str
    tob: str
    pob: str
    ayanamsha: str = "Lahiri"
    source_reliability: str = "birth_certificate"
    session_id: str

class ChartComputeResponse(BaseModel):
    chart_digest: dict
    svg: Optional[str] = None
    session_id: str

class ObservableProfileRequest(BaseModel):
    session_id: str
    career_function: Optional[str] = None
    industry: Optional[str] = None
    family_descriptors: Optional[dict] = {}
    health_markers: Optional[list] = []

class TimelineEventRequest(BaseModel):
    session_id: str
    event_type: str
    year: Optional[int] = None
    body_part: Optional[str] = None
    context: Optional[str] = None

class PatternSwipeRequest(BaseModel):
    session_id: str
    card_id: int
    direction: str

class PredictionOutcomeRequest(BaseModel):
    outcome: str
    notes: Optional[str] = None

class FamilyChartRequest(BaseModel):
    session_id: str
    relation: str
    dob: Optional[str] = None
    tob: Optional[str] = None
    pob: Optional[str] = None

class SessionMessage(BaseModel):
    session_id: str
    question_id: Optional[str] = None
    answer: Optional[str] = None
    message_type: str = "confirm"


# =============================================================================
# Retrospective Validation Models
# =============================================================================

class RetrospectiveEventRequest(BaseModel):
    """Request to submit a past life event for validation"""
    session_id: str
    event_category: str  # marriage, career_start, children, etc.
    event_subtype: Optional[str] = None
    event_date: Optional[str] = None  # YYYY-MM-DD format
    event_year: Optional[int] = None  # If exact date unknown
    age_at_event: Optional[float] = None
    event_description: Optional[str] = None
    notes: Optional[str] = None


class RetrospectiveEventResponse(BaseModel):
    """Response after validating a retrospective event"""
    event_id: str
    event_category: str
    age_at_event: float

    # Dasha at event
    dasha_period: str  # e.g., "Saturn-Venus-Mars"
    mahadasha: str
    antardasha: str
    pratyantardasha: Optional[str] = None

    # Validation results
    validation_status: str  # validated, contradicted, inconclusive
    match_strength: str  # perfect, strong, moderate, weak, mismatch
    match_score: float
    confidence_adjustment: float

    # What was validated
    houses_activated: List[int] = []
    planets_involved: List[str] = []
    validated_rules: List[str] = []

    # Message
    message: str


class RetrospectiveValidationSummary(BaseModel):
    """Summary of all retrospective validations for a chart"""
    session_id: str
    total_events: int
    validated_events: int
    contradicted_events: int
    inconclusive_events: int

    average_match_score: float
    overall_confidence_adjustment: float

    strongest_validations: List[dict] = []
    areas_needing_review: List[str] = []


class EventCategoryInfo(BaseModel):
    """Information about an event category"""
    category: str
    description: str
    importance: str  # major, moderate, minor
    relevant_houses: List[int]
    relevant_karakas: List[str]
    typical_age_range: Optional[List[int]] = None


# =============================================================================
# Name Analysis Models
# =============================================================================

class NameAnalysisRequest(BaseModel):
    """Request for name-destiny analysis"""
    session_id: str
    native_name: str
    father_name: Optional[str] = None
    mother_name: Optional[str] = None
    spouse_name: Optional[str] = None
    children_names: Optional[List[str]] = None


class NameAnalysisResponse(BaseModel):
    """Response with name analysis results"""
    native_name: str
    first_syllable: str
    moon_nakshatra: str
    moon_rashi: str

    # Match status
    matches_nakshatra: bool
    match_type: str  # perfect_match, partial_match, no_match
    syllable_element: str
    overall_alignment_score: float
    confidence_adjustment: float

    # Destiny indicators
    destiny_themes: List[str] = []
    career_indications: List[str] = []
    relationship_style: Optional[str] = None
    health_focus: Optional[str] = None
    spiritual_path: Optional[str] = None

    # Mismatch effects (if any)
    mismatch_effects: List[str] = []
    remedial_measures: List[str] = []

    # Family analysis
    family_correlations: dict = {}


# =============================================================================
# Tattva Health Models
# =============================================================================

class TattvaHealthRequest(BaseModel):
    """Request for Tattva/Ayurvedic health analysis"""
    session_id: str


class TattvaHealthResponse(BaseModel):
    """Response with Tattva health analysis"""
    # Element balance (percentages)
    element_balance: dict  # {fire: 25.5, water: 20.0, ...}
    dominant_element: str
    deficient_element: str
    balance_score: float

    # Dosha balance
    dosha_balance: dict  # {vata: 33.0, pitta: 35.0, kapha: 32.0}
    dominant_dosha: str
    prakruti: str  # Birth constitution

    # Health predictions
    vulnerable_body_parts: List[str] = []
    disease_tendencies: List[str] = []
    protective_factors: List[str] = []
    element_imbalances: List[str] = []

    # Active medical combinations
    medical_combinations: List[dict] = []

    # Recommendations
    ayurvedic_recommendations: List[str] = []

    # Confidence
    confidence: float


# =============================================================================
# Intelligent Report Models
# =============================================================================

class IntelligentReportRequest(BaseModel):
    """Request for intelligent horoscope report"""
    session_id: str
    topics: Optional[List[str]] = None  # marriage, career, children, health, wealth
    include_past_validation: bool = False
    include_name_analysis: bool = False
    include_tattva_health: bool = False
    include_timing_analysis: bool = True


class TemporalChapter(BaseModel):
    """A chapter with Past/Present/Future sections"""
    topic: str
    title: str

    # Context
    native_context: str  # "35-year-old male in establishment phase"
    current_dasha: str  # "Moon-Rahu-Mars"

    # Temporal sections
    past_narrative: str
    present_narrative: str
    future_narrative: str

    # Key data
    relevant_yogas: List[str] = []
    key_rules: List[str] = []
    timing_windows: List[dict] = []

    # Confidence
    confidence: float


class IntelligentReportResponse(BaseModel):
    """Response with intelligent horoscope report"""
    session_id: str
    name: str
    age: float
    life_stage: str

    # Life context
    life_context: dict

    # Dasha analysis
    dasha_analysis: dict

    # Temporal chapters
    chapters: List[TemporalChapter] = []

    # Optional analyses
    name_analysis: Optional[dict] = None
    tattva_health: Optional[dict] = None
    retrospective_summary: Optional[dict] = None

    # Overall
    overall_confidence: float
    generated_at: str
