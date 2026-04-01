"""
Session State Definition for LangGraph State Machine

Defines the complete SessionState TypedDict that flows through
the 10-state Nadi session workflow.
"""

from typing import TypedDict, Optional, List, Annotated, Literal
from dataclasses import dataclass, field
from datetime import datetime, timezone
import operator


# State names as literals for type safety
StateType = Literal[
    "INIT", "COMPUTING", "LAGNA_VERIFY", "OBSERVING",
    "RECTIFYING", "VALIDATING", "RESEARCHING",
    "PREDICTING", "DELIVERED", "LEARNING"
]


class Message(TypedDict, total=False):
    """Message structure for conversation history."""
    type: str
    content: str
    role: str  # "user", "assistant", "system"
    timestamp: str
    metadata: dict


class ConfirmedEvent(TypedDict, total=False):
    """Structure for confirmed life events."""
    event_type: str
    date: str
    description: str
    confirmed_at: str
    dasha_period: str
    match_score: float


class TimingWindow(TypedDict, total=False):
    """Structure for timing predictions."""
    period: str
    quarter: str
    confidence: float
    layers_aligned: int
    description: str
    primary_planet: str
    supporting_factors: List[str]


class RectificationCandidate(TypedDict, total=False):
    """Structure for birth time rectification candidates."""
    time: str
    lagna: str
    lagna_degree: float
    confidence: float
    supporting_events: List[str]
    method: str  # "tattva", "kp", "event_based"


class ObservableProfile(TypedDict, total=False):
    """Observable life profile gathered through Socratic questioning."""
    career_function: str
    industry: str
    career_level: str
    marital_status: str
    children_count: int
    education_level: str
    health_concerns: List[str]
    family_descriptors: dict
    significant_events: List[dict]
    personality_traits: List[str]


class ResearchBrief(TypedDict, total=False):
    """Research output from Pattern Matching and Research agents."""
    nadi_evidence: Optional[dict]
    similar_count: int
    average_chart_similarity: float
    average_life_similarity: float
    outcome_statistics: dict
    classical_references: List[dict]
    research_citations: List[str]


class SessionState(TypedDict, total=False):
    """
    Complete session state for LangGraph Nadi workflow.

    This state flows through all 10 nodes of the session graph,
    accumulating data as the conversation progresses.
    """

    # =========================================================================
    # Session Identity
    # =========================================================================
    session_id: str
    user_id: int
    created_at: str
    last_updated: str

    # =========================================================================
    # Birth Data (Input)
    # =========================================================================
    birth_date: str  # YYYY-MM-DD
    birth_time: str  # HH:MM:SS
    birth_place: str
    timezone_offset: float
    coordinates: dict  # {"lat": float, "lon": float}
    ayanamsha: str  # "Lahiri", "Raman", "KP"

    # =========================================================================
    # Chart Data (Computed)
    # =========================================================================
    chart_digest: Optional[dict]  # Full D-1 chart
    chart_digest_filtered: dict   # Per-agent views
    d9_positions: Optional[dict]  # Navamsa positions
    d10_positions: Optional[dict] # Dashamsa positions
    special_lagnas: Optional[dict]  # AL, UL, HL, GL
    karakas: Optional[dict]  # Jaimini Chara Karakas
    gochara: Optional[dict]  # Current transits from Moon
    tajaka: Optional[dict]   # Annual chart

    # =========================================================================
    # Validation State
    # =========================================================================
    lagna_confirmed: bool
    lagna_mismatch: bool
    lagna_verification_responses: List[dict]
    events_confirmed: int
    confirmed_events: List[ConfirmedEvent]
    validation_mismatches: int
    caution_flags: List[str]

    # =========================================================================
    # Trust & Reliability
    # =========================================================================
    trust_score: float  # 0-100
    reliability_source: str  # "birth_certificate", "mothers_memory", etc.
    reliability_multiplier: float  # 0.55-1.0 based on source
    actual_confidence: float  # trust_score * reliability_multiplier

    # =========================================================================
    # Observable Profile
    # =========================================================================
    observable_profile: ObservableProfile
    career_function: Optional[str]
    industry: Optional[str]
    family_descriptors: dict
    pattern_responses: List[dict]

    # =========================================================================
    # Research & Matching
    # =========================================================================
    research_brief: Optional[ResearchBrief]
    similar_profiles: List[dict]
    chart_embedding: Optional[List[float]]  # 512-dim vector
    life_embedding: Optional[List[float]]   # 256-dim vector

    # =========================================================================
    # Timing & Predictions
    # =========================================================================
    timing_windows: List[TimingWindow]
    timing_analysis: Optional[dict]  # Full 6-layer breakdown
    prediction_topic: Optional[str]  # "career", "marriage", etc.
    prediction_planets: List[str]  # Relevant planets for topic
    prediction_draft: Optional[dict]
    predictions: List[dict]
    delivered_predictions: List[dict]

    # =========================================================================
    # Rectification
    # =========================================================================
    rectification_candidates: List[RectificationCandidate]
    selected_birth_time: Optional[str]
    rectification_method: Optional[str]
    rectification_confidence: float

    # =========================================================================
    # State Machine Control
    # =========================================================================
    current_state: StateType
    previous_state: Optional[StateType]
    state_history: List[str]
    state_entry_time: str

    # =========================================================================
    # Conversation History
    # =========================================================================
    messages: Annotated[List[Message], operator.add]  # Accumulates via add
    pending_questions: List[dict]
    user_responses: List[dict]

    # =========================================================================
    # Error Handling
    # =========================================================================
    errors: List[str]
    warnings: List[str]
    last_error: Optional[str]


# Initial state factory
def create_initial_state(
    session_id: str,
    user_id: int,
    birth_date: str,
    birth_time: str,
    birth_place: str,
    reliability_source: str = "user_provided"
) -> SessionState:
    """
    Create initial session state with default values.

    Args:
        session_id: Unique session identifier
        user_id: User ID from database
        birth_date: Date of birth (YYYY-MM-DD)
        birth_time: Time of birth (HH:MM or HH:MM:SS)
        birth_place: Place of birth
        reliability_source: Source of birth data

    Returns:
        Initialized SessionState
    """
    # Reliability multipliers based on source
    RELIABILITY_MULTIPLIERS = {
        "birth_certificate": 1.0,
        "hospital_record": 0.95,
        "family_record": 0.85,
        "mothers_memory": 0.55,
        "fathers_memory": 0.60,
        "relatives_memory": 0.50,
        "approximation": 0.40,
        "user_provided": 0.70  # Default
    }

    multiplier = RELIABILITY_MULTIPLIERS.get(reliability_source, 0.70)
    now = datetime.now(timezone.utc).isoformat()

    return SessionState(
        # Identity
        session_id=session_id,
        user_id=user_id,
        created_at=now,
        last_updated=now,

        # Birth data
        birth_date=birth_date,
        birth_time=birth_time,
        birth_place=birth_place,
        timezone_offset=5.5,  # Default to IST
        coordinates={},
        ayanamsha="Lahiri",

        # Chart data (computed later)
        chart_digest=None,
        chart_digest_filtered={},
        d9_positions=None,
        d10_positions=None,
        special_lagnas=None,
        karakas=None,
        gochara=None,
        tajaka=None,

        # Validation
        lagna_confirmed=False,
        lagna_mismatch=False,
        lagna_verification_responses=[],
        events_confirmed=0,
        confirmed_events=[],
        validation_mismatches=0,
        caution_flags=[],

        # Trust
        trust_score=0.0,
        reliability_source=reliability_source,
        reliability_multiplier=multiplier,
        actual_confidence=0.0,

        # Observable profile
        observable_profile=ObservableProfile(),
        career_function=None,
        industry=None,
        family_descriptors={},
        pattern_responses=[],

        # Research
        research_brief=None,
        similar_profiles=[],
        chart_embedding=None,
        life_embedding=None,

        # Timing
        timing_windows=[],
        timing_analysis=None,
        prediction_topic=None,
        prediction_planets=[],
        prediction_draft=None,
        predictions=[],
        delivered_predictions=[],

        # Rectification
        rectification_candidates=[],
        selected_birth_time=None,
        rectification_method=None,
        rectification_confidence=0.0,

        # State machine
        current_state="INIT",
        previous_state=None,
        state_history=["INIT"],
        state_entry_time=now,

        # Conversation
        messages=[],
        pending_questions=[],
        user_responses=[],

        # Errors
        errors=[],
        warnings=[],
        last_error=None
    )


def update_state_timestamp(state: SessionState) -> SessionState:
    """Update last_updated timestamp."""
    state["last_updated"] = datetime.now(timezone.utc).isoformat()
    return state


def transition_state(state: SessionState, new_state: StateType) -> SessionState:
    """
    Transition to a new state, updating history.

    Args:
        state: Current session state
        new_state: Target state

    Returns:
        Updated state with new current_state
    """
    state["previous_state"] = state.get("current_state")
    state["current_state"] = new_state
    state["state_history"] = state.get("state_history", []) + [new_state]
    state["state_entry_time"] = datetime.now(timezone.utc).isoformat()
    state["last_updated"] = datetime.now(timezone.utc).isoformat()
    return state


def calculate_actual_confidence(state: SessionState) -> float:
    """Calculate actual confidence from trust score and reliability."""
    trust = state.get("trust_score", 0)
    multiplier = state.get("reliability_multiplier", 0.7)
    return trust * multiplier


def check_prediction_gate(state: SessionState) -> bool:
    """
    Check if prediction gate conditions are met.

    Gate conditions:
    1. actual_confidence >= 65
    2. events_confirmed >= 3
    3. lagna_confirmed == True

    Returns:
        True if all conditions met
    """
    actual_confidence = calculate_actual_confidence(state)
    events = state.get("events_confirmed", 0)
    lagna_ok = state.get("lagna_confirmed", False)

    return actual_confidence >= 65 and events >= 3 and lagna_ok


# Valid state transitions
VALID_TRANSITIONS = {
    "INIT": ["COMPUTING"],
    "COMPUTING": ["LAGNA_VERIFY"],
    "LAGNA_VERIFY": ["OBSERVING", "RECTIFYING"],
    "OBSERVING": ["VALIDATING", "OBSERVING"],
    "RECTIFYING": ["LAGNA_VERIFY", "COMPUTING"],
    "VALIDATING": ["RESEARCHING", "RECTIFYING", "VALIDATING"],
    "RESEARCHING": ["PREDICTING"],
    "PREDICTING": ["DELIVERED", "RESEARCHING"],
    "DELIVERED": ["LEARNING", "PREDICTING"],
    "LEARNING": ["DELIVERED"]
}


def is_valid_transition(from_state: StateType, to_state: StateType) -> bool:
    """Check if state transition is valid."""
    valid_targets = VALID_TRANSITIONS.get(from_state, [])
    return to_state in valid_targets
