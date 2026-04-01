"""
Intelligent Feedback API Routes

Routes for the intelligent feedback system including:
- Lagna verification with physical traits
- Age-based event probing
- Dasha-correlated event validation
- Human-readable predictions
"""

from typing import Optional, List, Dict, Any
from datetime import datetime

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

# Try to import from backend module
try:
    from backend.intelligent_feedback import (
        generate_lagna_verification,
        generate_age_based_probes,
        generate_dasha_based_probes,
        generate_prediction_explanation,
        generate_intelligent_feedback_session,
        LAGNA_PHYSICAL_TRAITS,
        DASHA_EVENT_PROBES,
    )
    INTELLIGENT_FEEDBACK_AVAILABLE = True
except ImportError:
    INTELLIGENT_FEEDBACK_AVAILABLE = False
    LAGNA_PHYSICAL_TRAITS = {}
    DASHA_EVENT_PROBES = {}


router = APIRouter(prefix="/api/intelligent-feedback", tags=["Intelligent Feedback"])


# Request/Response models
class FeedbackResponse(BaseModel):
    session_id: str
    probe_id: str
    response: str
    expected: Optional[str] = None
    year: Optional[int] = None


class PredictionRequest(BaseModel):
    session_id: str
    topic: str = "all"


# Mock chart data for when session not found
def _get_mock_chart_data(session_id: str) -> Dict[str, Any]:
    """Get chart data for session (mock for now)."""
    return {
        "lagna": "Libra",
        "birth_year": 1978,
        "current_age": 47,
        "active_dasha": {
            "maha_dasha": "Mercury",
            "antar_dasha": "Saturn",
            "start": "2025-03",
            "end": "2028-01"
        },
        "past_dashas": [
            {"lord": "Venus", "start_year": 1978, "end_year": 1998},
            {"lord": "Sun", "start_year": 1998, "end_year": 2004},
            {"lord": "Moon", "start_year": 2004, "end_year": 2014},
            {"lord": "Mars", "start_year": 2014, "end_year": 2021},
            {"lord": "Rahu", "start_year": 2021, "end_year": 2039},
        ],
        "planets": {
            "Sun": {"house": 10, "sign": "Cancer"},
            "Moon": {"house": 1, "sign": "Libra"},
            "Mars": {"house": 11, "sign": "Scorpio"},
            "Mercury": {"house": 10, "sign": "Cancer"},
            "Jupiter": {"house": 9, "sign": "Gemini"},
            "Venus": {"house": 11, "sign": "Virgo"},
            "Saturn": {"house": 11, "sign": "Leo"},
            "Rahu": {"house": 1, "sign": "Virgo"},
            "Ketu": {"house": 7, "sign": "Pisces"},
        }
    }


# Session trust tracking (in-memory for now)
_session_trust: Dict[str, float] = {}


def _get_session_trust(session_id: str) -> float:
    """Get current trust score for session."""
    return _session_trust.get(session_id, 35.0)


def _update_session_trust(session_id: str, delta: float) -> float:
    """Update trust score for session."""
    current = _get_session_trust(session_id)
    new_trust = min(100, max(0, current + delta))
    _session_trust[session_id] = new_trust
    return new_trust


@router.get("/session/{session_id}")
async def get_intelligent_feedback_session(session_id: str):
    """
    Get full intelligent feedback session with all probes.

    Returns lagna verification data, age-based probes, and dasha-based probes.
    """
    if not INTELLIGENT_FEEDBACK_AVAILABLE:
        raise HTTPException(status_code=503, detail="Intelligent feedback module not available")

    chart_data = _get_mock_chart_data(session_id)

    try:
        session = generate_intelligent_feedback_session(chart_data)
        session["current_trust"] = _get_session_trust(session_id)
        return session
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/lagna-traits/{lagna}")
async def get_lagna_traits(lagna: str):
    """
    Get physical traits expected for a given Lagna (Ascendant).

    Returns face shape, body type, height, complexion, and distinguishing features.
    """
    # Normalize lagna name
    lagna_normalized = lagna.strip().capitalize()

    if INTELLIGENT_FEEDBACK_AVAILABLE and lagna_normalized in LAGNA_PHYSICAL_TRAITS:
        traits = LAGNA_PHYSICAL_TRAITS[lagna_normalized]
        return {
            "lagna": lagna_normalized,
            "traits": traits,
            "trust_value": 15
        }

    # Fallback traits if module not available
    fallback_traits = {
        "Aries": {"face_shape": "oval", "body_type": "athletic", "height": "medium", "complexion": "fair to reddish", "distinguishing": "prominent forehead"},
        "Taurus": {"face_shape": "square", "body_type": "stocky", "height": "medium to short", "complexion": "fair", "distinguishing": "thick neck, beautiful eyes"},
        "Gemini": {"face_shape": "long", "body_type": "slim", "height": "tall", "complexion": "fair", "distinguishing": "expressive hands"},
        "Cancer": {"face_shape": "round", "body_type": "soft", "height": "medium", "complexion": "pale", "distinguishing": "soft features"},
        "Leo": {"face_shape": "oval", "body_type": "athletic", "height": "tall", "complexion": "fair to golden", "distinguishing": "broad shoulders"},
        "Virgo": {"face_shape": "oval", "body_type": "slim", "height": "medium", "complexion": "fair", "distinguishing": "youthful appearance"},
        "Libra": {"face_shape": "oval", "body_type": "balanced", "height": "medium to tall", "complexion": "fair", "distinguishing": "symmetrical features, pleasant smile"},
        "Scorpio": {"face_shape": "angular", "body_type": "compact", "height": "medium", "complexion": "medium to dark", "distinguishing": "intense eyes, magnetic presence"},
        "Sagittarius": {"face_shape": "long", "body_type": "athletic", "height": "tall", "complexion": "fair to medium", "distinguishing": "large forehead"},
        "Capricorn": {"face_shape": "long", "body_type": "lean", "height": "medium", "complexion": "dark or olive", "distinguishing": "prominent cheekbones"},
        "Aquarius": {"face_shape": "square", "body_type": "slim", "height": "tall", "complexion": "fair", "distinguishing": "high forehead, unique features"},
        "Pisces": {"face_shape": "round", "body_type": "soft", "height": "medium", "complexion": "fair to pale", "distinguishing": "dreamy eyes, large eyes"},
    }

    if lagna_normalized in fallback_traits:
        return {
            "lagna": lagna_normalized,
            "traits": fallback_traits[lagna_normalized],
            "trust_value": 15
        }

    raise HTTPException(status_code=404, detail=f"Lagna '{lagna}' not found")


@router.post("/response")
async def submit_feedback_response(data: FeedbackResponse):
    """
    Submit a feedback response for a probe.

    Updates trust score based on match between expected and actual response.
    """
    session_id = data.session_id
    probe_id = data.probe_id
    response = data.response.lower()
    expected = (data.expected or "").lower()

    # Calculate trust adjustment
    trust_adjustment = 0

    if probe_id.startswith("lagna_"):
        # Lagna verification
        if response == expected or response == "yes":
            trust_adjustment = 5
        elif response in ["partial", "partially", "somewhat"]:
            trust_adjustment = 3
        else:
            trust_adjustment = 1  # Still valuable feedback
    elif probe_id.startswith("age_"):
        # Age-based probes
        if response == "yes":
            trust_adjustment = 3
        elif response == "partially":
            trust_adjustment = 1.5
    elif probe_id.startswith("dasha_"):
        # Dasha-based probes (most valuable)
        if response == "yes":
            trust_adjustment = 5
        elif response == "dont_remember":
            trust_adjustment = 0
        else:
            trust_adjustment = 1
    else:
        # Generic feedback
        trust_adjustment = 2 if response == "yes" else 1

    new_trust = _update_session_trust(session_id, trust_adjustment)

    return {
        "success": True,
        "probe_id": probe_id,
        "trust_adjustment": trust_adjustment,
        "total_trust_score": new_trust,
        "message": f"Response recorded. Trust +{trust_adjustment}"
    }


@router.get("/predictions/{session_id}")
async def get_intelligent_predictions(
    session_id: str,
    topic: str = Query("all", description="Prediction topic: career, marriage, wealth, health, children, or all")
):
    """
    Get human-readable predictions for a session.

    Returns predictions with confidence breakdowns and explanations.
    """
    chart_data = _get_mock_chart_data(session_id)
    trust_score = _get_session_trust(session_id)

    # Generate predictions based on chart
    topics_to_predict = [topic] if topic != "all" else ["career", "marriage", "wealth", "health", "children"]
    predictions = []

    for pred_topic in topics_to_predict:
        if INTELLIGENT_FEEDBACK_AVAILABLE:
            try:
                pred = generate_prediction_explanation(chart_data, pred_topic, trust_score)
                predictions.append(pred)
            except Exception as e:
                predictions.append(_generate_fallback_prediction(chart_data, pred_topic, trust_score))
        else:
            predictions.append(_generate_fallback_prediction(chart_data, pred_topic, trust_score))

    return {
        "session_id": session_id,
        "trust_score": trust_score,
        "predictions": predictions
    }


def _generate_fallback_prediction(chart_data: Dict, topic: str, trust_score: float) -> Dict:
    """Generate a fallback prediction when intelligent module not available."""
    current_dasha = chart_data.get("active_dasha", {})
    maha = current_dasha.get("maha_dasha", "Mercury")
    antar = current_dasha.get("antar_dasha", "Saturn")

    # Calculate base confidence from trust score
    base_confidence = min(85, trust_score + 20)

    topic_data = {
        "career": {
            "outlook": "favorable" if maha in ["Mercury", "Jupiter", "Sun"] else "mixed",
            "specific_predictions": [
                "Intellectual pursuits and communication skills highlighted",
                "Favorable for analytical and business activities"
            ],
            "why_favorable": [f"{maha}-{antar} activates professional growth"],
            "why_challenging": ["Saturn influence may bring slow but steady progress"],
            "cautions": ["Avoid major decisions during Mercury retrograde periods"],
        },
        "marriage": {
            "outlook": "mixed" if antar == "Saturn" else "favorable",
            "specific_predictions": [
                "Relationship dynamics may require patience",
                "Focus on communication with partner"
            ],
            "why_favorable": ["7th house aspects support partnerships"],
            "why_challenging": [f"Saturn antardasha may test relationship patience"],
            "cautions": ["Avoid rushing into commitments during this period"],
        },
        "wealth": {
            "outlook": "favorable",
            "specific_predictions": [
                "Multiple income sources indicated",
                "Good period for investments and savings"
            ],
            "why_favorable": ["11th house placements support gains"],
            "why_challenging": [],
            "cautions": ["Avoid speculative ventures without proper analysis"],
        },
        "health": {
            "outlook": "mixed",
            "specific_predictions": [
                "Mental health needs attention",
                "Focus on nervous system and skin health"
            ],
            "why_favorable": ["Lagna lord supports overall vitality"],
            "why_challenging": [f"{antar} dasha may affect stress levels"],
            "cautions": ["Regular exercise and meditation recommended"],
        },
        "children": {
            "outlook": "favorable" if maha in ["Jupiter", "Moon"] else "mixed",
            "specific_predictions": [
                "Favorable for children's education and growth",
                "Creative pursuits highlighted"
            ],
            "why_favorable": ["5th house aspects support progeny matters"],
            "why_challenging": [],
            "cautions": ["Focus on quality time with family"],
        },
    }

    data = topic_data.get(topic, topic_data["career"])

    return {
        "topic": topic,
        "period": f"{current_dasha.get('start', '2025-03')} to {current_dasha.get('end', '2028-01')}",
        "outlook": data["outlook"],
        "confidence": int(base_confidence),
        "specific_predictions": data["specific_predictions"],
        "why_favorable": data["why_favorable"],
        "why_challenging": data["why_challenging"],
        "timing_factors": [f"{maha} Mahadasha with {antar} Antardasha"],
        "cautions": data["cautions"],
        "confidence_breakdown": {
            "dasha_alignment": 25,
            "house_strength": 20,
            "trust_validation": int(trust_score * 0.3),
        },
        "similar_charts_note": f"Based on chart analysis with {int(trust_score)}% trust validation"
    }


@router.get("/forecast/{session_id}")
async def get_intelligent_forecast(
    session_id: str,
    topic: str = Query("career", description="Forecast topic")
):
    """
    Get detailed forecast for a specific topic.

    Returns timing windows, best/caution periods, and specific guidance.
    """
    chart_data = _get_mock_chart_data(session_id)
    trust_score = _get_session_trust(session_id)

    current_year = datetime.now().year

    # Generate forecast data
    forecast = {
        "session_id": session_id,
        "topic": topic,
        "current_trust": trust_score,
        "best_periods": [
            {
                "start": f"{current_year}-04",
                "end": f"{current_year}-09",
                "confidence": min(85, trust_score + 35),
                "reason": f"Jupiter transit favorable for {topic}"
            },
            {
                "start": f"{current_year + 1}-01",
                "end": f"{current_year + 1}-04",
                "confidence": min(80, trust_score + 30),
                "reason": f"Antardasha shift brings new opportunities"
            }
        ],
        "caution_periods": [
            {
                "start": f"{current_year}-06-15",
                "end": f"{current_year}-07-10",
                "reason": "Mercury retrograde - avoid major decisions"
            }
        ],
        "active_dasha": chart_data.get("active_dasha"),
        "guidance": [
            f"Current {chart_data.get('active_dasha', {}).get('maha_dasha', 'Mercury')}-{chart_data.get('active_dasha', {}).get('antar_dasha', 'Saturn')} period emphasizes patience and methodical approach",
            "Focus on building solid foundations rather than quick gains",
            "Network expansion and intellectual pursuits favored"
        ]
    }

    return forecast


@router.get("/dasha-probes/{session_id}")
async def get_dasha_probes(
    session_id: str,
    limit: int = Query(6, ge=1, le=20)
):
    """
    Get dasha-based event probes for validation.

    Returns questions based on past dasha periods for the user's age.
    """
    chart_data = _get_mock_chart_data(session_id)

    if INTELLIGENT_FEEDBACK_AVAILABLE:
        try:
            probes = generate_dasha_based_probes(chart_data, limit=limit)
            return {"session_id": session_id, "probes": probes}
        except:
            pass

    # Fallback probes
    past_dashas = chart_data.get("past_dashas", [])
    probes = []

    dasha_questions = {
        "Venus": [
            ("Did you experience significant relationship events?", "relationship"),
            ("Did you acquire vehicles or luxury items?", "wealth"),
        ],
        "Sun": [
            ("Did your father's health or career change significantly?", "family"),
            ("Did you gain recognition or authority?", "career"),
        ],
        "Moon": [
            ("Did you experience travel or relocation?", "travel"),
            ("Were there significant changes with your mother?", "family"),
        ],
        "Mars": [
            ("Did you experience property matters or disputes?", "wealth"),
            ("Were there any surgeries or accidents?", "health"),
        ],
        "Rahu": [
            ("Did you travel abroad or have foreign connections?", "travel"),
            ("Were there sudden changes in career or life direction?", "career"),
        ],
        "Jupiter": [
            ("Did you experience spiritual growth or higher education?", "spiritual"),
            ("Were there children-related events?", "children"),
        ],
        "Saturn": [
            ("Did you face career challenges or delays?", "career"),
            ("Were there chronic health issues?", "health"),
        ],
        "Mercury": [
            ("Did you start a business or intellectual pursuit?", "career"),
            ("Were there significant education achievements?", "education"),
        ],
        "Ketu": [
            ("Did you experience spiritual awakening or detachment?", "spiritual"),
            ("Were there losses or endings?", "loss"),
        ],
    }

    probe_id = 1
    for dasha in past_dashas[-3:]:  # Last 3 dashas
        lord = dasha.get("lord", "Venus")
        start_year = dasha.get("start_year", 2000)
        end_year = dasha.get("end_year", 2010)

        if lord in dasha_questions:
            for question, category in dasha_questions[lord][:1]:  # One question per dasha
                probes.append({
                    "id": f"dasha_{probe_id}",
                    "dasha_period": f"{lord} Mahadasha",
                    "year_range": [start_year, end_year],
                    "question": question,
                    "category": category,
                    "trust_value": 5
                })
                probe_id += 1

                if len(probes) >= limit:
                    break

        if len(probes) >= limit:
            break

    return {"session_id": session_id, "probes": probes}


@router.get("/age-probes/{session_id}")
async def get_age_probes(
    session_id: str,
    limit: int = Query(8, ge=1, le=20)
):
    """
    Get age-based event probes for validation.

    Returns questions relevant to the user's life stage.
    """
    chart_data = _get_mock_chart_data(session_id)
    current_age = chart_data.get("current_age", 45)

    if INTELLIGENT_FEEDBACK_AVAILABLE:
        try:
            probes = generate_age_based_probes(chart_data, limit=limit)
            return {"session_id": session_id, "current_age": current_age, "probes": probes}
        except:
            pass

    # Fallback probes based on age brackets
    age_questions = []
    birth_year = chart_data.get("birth_year", 1978)

    if current_age >= 25:
        age_questions.append({
            "id": "age_1",
            "age_bracket": "18-25",
            "year_range": [birth_year + 18, birth_year + 25],
            "question": "Did you complete higher education or start your first job?",
            "category": "education",
            "trust_value": 3
        })

    if current_age >= 32:
        age_questions.append({
            "id": "age_2",
            "age_bracket": "25-32",
            "year_range": [birth_year + 25, birth_year + 32],
            "question": "Did you get married or enter a significant relationship?",
            "category": "relationship",
            "trust_value": 3
        })
        age_questions.append({
            "id": "age_3",
            "age_bracket": "25-32",
            "year_range": [birth_year + 25, birth_year + 32],
            "question": "Did you establish yourself in your career?",
            "category": "career",
            "trust_value": 3
        })

    if current_age >= 40:
        age_questions.append({
            "id": "age_4",
            "age_bracket": "32-40",
            "year_range": [birth_year + 32, birth_year + 40],
            "question": "Did you have children during this period?",
            "category": "children",
            "trust_value": 3
        })
        age_questions.append({
            "id": "age_5",
            "age_bracket": "32-40",
            "year_range": [birth_year + 32, birth_year + 40],
            "question": "Did you purchase property or make significant investments?",
            "category": "wealth",
            "trust_value": 3
        })

    if current_age >= 50:
        age_questions.append({
            "id": "age_6",
            "age_bracket": "40-50",
            "year_range": [birth_year + 40, birth_year + 50],
            "question": "Did you experience career peak or major changes?",
            "category": "career",
            "trust_value": 3
        })
        age_questions.append({
            "id": "age_7",
            "age_bracket": "40-50",
            "year_range": [birth_year + 40, birth_year + 50],
            "question": "Were there any significant health events?",
            "category": "health",
            "trust_value": 3
        })

    return {
        "session_id": session_id,
        "current_age": current_age,
        "probes": age_questions[:limit]
    }


# =============================================================================
# RETROSPECTIVE VALIDATION API (Task 23)
# =============================================================================

# Try to import retrospective validation engine
try:
    from backend.retrospective_validation_engine import (
        RetrospectiveValidationEngine,
        validate_event_for_chart,
        get_dasha_at_age_for_chart,
    )
    RETROSPECTIVE_AVAILABLE = True
except ImportError:
    RETROSPECTIVE_AVAILABLE = False

# Try to import rule feedback loop
try:
    from backend.rule_feedback_loop import (
        RuleFeedbackLoop,
        create_feedback_loop,
    )
    FEEDBACK_LOOP_AVAILABLE = True
except ImportError:
    FEEDBACK_LOOP_AVAILABLE = False


# In-memory storage for retrospective validation sessions
_retrospective_sessions: Dict[str, Dict] = {}


# Pydantic models for retrospective validation
class RetrospectiveEventRequest(BaseModel):
    """Request to submit a past event for validation."""
    session_id: str
    event_category: str = Query(..., description="Event type: marriage, career_start, career_change, child_birth, health_issue, wealth_gain, property, education, travel, spiritual")
    event_year: Optional[int] = None
    event_month: Optional[int] = Query(None, ge=1, le=12)
    age_at_event: Optional[float] = Query(None, ge=0, le=120)
    description: str = ""

    model_config = {
        "json_schema_extra": {
            "example": {
                "session_id": "session_123",
                "event_category": "marriage",
                "event_year": 2010,
                "age_at_event": 28,
                "description": "Got married in July"
            }
        }
    }


class RetrospectiveEventResponse(BaseModel):
    """Response after validating a retrospective event."""
    success: bool
    event_id: str
    event_category: str
    age_at_event: float

    # Dasha context
    dasha_mahadasha: str
    dasha_antardasha: str
    dasha_period: str  # "Jupiter-Venus" format

    # Validation results
    match_strength: str  # perfect, strong, moderate, weak, mismatch
    match_score: float
    confidence_adjustment: float
    match_details: str

    # Trust impact
    trust_delta: float
    new_trust_score: float

    # Rule tracking
    rules_validated: int
    rules_contradicted: int


class RetrospectiveSummaryResponse(BaseModel):
    """Summary of all retrospective validations for a session."""
    session_id: str
    total_events: int
    validated_events: int
    contradicted_events: int
    inconclusive_events: int

    # Scores
    average_match_score: float
    total_confidence_adjustment: float
    current_trust_score: float

    # Event breakdown
    events: List[Dict[str, Any]]

    # Category stats
    category_breakdown: Dict[str, int]

    # Rule stats
    total_rules_validated: int
    total_rules_contradicted: int


def _get_or_create_session(session_id: str) -> Dict:
    """Get or create a retrospective validation session."""
    if session_id not in _retrospective_sessions:
        chart_data = _get_mock_chart_data(session_id)
        birth_year = chart_data.get("birth_year", 1978)

        # Create date of birth from birth_year
        from datetime import date
        dob = date(birth_year, 6, 15)  # Approximate mid-year

        _retrospective_sessions[session_id] = {
            "session_id": session_id,
            "chart_data": chart_data,
            "dob": dob,
            "events": [],
            "validation_engine": None,
            "created_at": datetime.now().isoformat()
        }

        # Create validation engine if available
        if RETROSPECTIVE_AVAILABLE:
            try:
                _retrospective_sessions[session_id]["validation_engine"] = RetrospectiveValidationEngine(
                    chart_data=chart_data,
                    dob=dob
                )
            except Exception as e:
                pass

    return _retrospective_sessions[session_id]


@router.post("/retrospective/event", response_model=RetrospectiveEventResponse)
async def submit_retrospective_event(data: RetrospectiveEventRequest):
    """
    Submit a past life event for retrospective validation.

    Validates the event against the chart's dasha periods to determine
    how well the timing aligns with astrological predictions.

    Returns validation results including:
    - Which dasha was running at the event time
    - Match strength (perfect, strong, moderate, weak, mismatch)
    - Confidence adjustment based on the match
    - Trust score update
    """
    session = _get_or_create_session(data.session_id)
    chart_data = session["chart_data"]
    dob = session["dob"]

    # Calculate age at event
    birth_year = chart_data.get("birth_year", 1978)
    if data.age_at_event is not None:
        age = data.age_at_event
    elif data.event_year is not None:
        age = data.event_year - birth_year
        if data.event_month:
            age += (data.event_month - 6) / 12  # Adjust for month
    else:
        raise HTTPException(status_code=400, detail="Must provide age_at_event or event_year")

    # Validate using engine if available
    if RETROSPECTIVE_AVAILABLE and session.get("validation_engine"):
        try:
            engine = session["validation_engine"]
            result = engine.validate_event(
                event_category=data.event_category,
                age_at_event=age,
                description=data.description
            )

            # Calculate trust adjustment
            trust_delta = result.validation.confidence_adjustment * 100  # Convert to percentage points
            new_trust = _update_session_trust(data.session_id, trust_delta)

            # Store event
            event_record = {
                "event_id": result.event_id,
                "category": data.event_category,
                "age": age,
                "dasha": f"{result.dasha_period.mahadasha}-{result.dasha_period.antardasha}",
                "match_strength": result.validation.match_strength.value,
                "match_score": result.validation.match_score,
                "confidence_adjustment": result.validation.confidence_adjustment,
                "description": data.description,
                "validated_at": datetime.now().isoformat()
            }
            session["events"].append(event_record)

            return RetrospectiveEventResponse(
                success=True,
                event_id=result.event_id,
                event_category=data.event_category,
                age_at_event=round(age, 1),
                dasha_mahadasha=result.dasha_period.mahadasha,
                dasha_antardasha=result.dasha_period.antardasha,
                dasha_period=f"{result.dasha_period.mahadasha}-{result.dasha_period.antardasha}",
                match_strength=result.validation.match_strength.value,
                match_score=round(result.validation.match_score, 3),
                confidence_adjustment=round(result.validation.confidence_adjustment, 3),
                match_details=result.validation.match_details,
                trust_delta=round(trust_delta, 1),
                new_trust_score=round(new_trust, 1),
                rules_validated=len(result.rules_validated),
                rules_contradicted=len(result.rules_contradicted)
            )

        except Exception as e:
            # Fall through to fallback
            pass

    # Fallback validation when engine not available
    fallback_result = _fallback_retrospective_validation(
        chart_data, data.event_category, age, data.description
    )

    # Store event
    event_id = f"{data.event_category}_{int(age)}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    event_record = {
        "event_id": event_id,
        "category": data.event_category,
        "age": age,
        "dasha": fallback_result["dasha_period"],
        "match_strength": fallback_result["match_strength"],
        "match_score": fallback_result["match_score"],
        "confidence_adjustment": fallback_result["confidence_adjustment"],
        "description": data.description,
        "validated_at": datetime.now().isoformat()
    }
    session["events"].append(event_record)

    # Update trust
    trust_delta = fallback_result["confidence_adjustment"] * 100
    new_trust = _update_session_trust(data.session_id, trust_delta)

    return RetrospectiveEventResponse(
        success=True,
        event_id=event_id,
        event_category=data.event_category,
        age_at_event=round(age, 1),
        dasha_mahadasha=fallback_result["mahadasha"],
        dasha_antardasha=fallback_result["antardasha"],
        dasha_period=fallback_result["dasha_period"],
        match_strength=fallback_result["match_strength"],
        match_score=round(fallback_result["match_score"], 3),
        confidence_adjustment=round(fallback_result["confidence_adjustment"], 3),
        match_details=fallback_result["match_details"],
        trust_delta=round(trust_delta, 1),
        new_trust_score=round(new_trust, 1),
        rules_validated=fallback_result.get("rules_validated", 0),
        rules_contradicted=fallback_result.get("rules_contradicted", 0)
    )


def _fallback_retrospective_validation(
    chart_data: Dict,
    event_category: str,
    age: float,
    description: str
) -> Dict:
    """Fallback validation when engine not available."""
    # Simplified dasha calculation
    DASHA_LORDS = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
    DASHA_YEARS = [7, 20, 6, 10, 7, 18, 16, 19, 17]

    # Get starting dasha (assume Moon in Rohini = Moon dasha start)
    planets = chart_data.get("planets", {})
    moon_nakshatra = planets.get("Moon", {}).get("nakshatra", "Rohini")

    nakshatra_lord_map = {
        "Ashwini": "Ketu", "Bharani": "Venus", "Krittika": "Sun",
        "Rohini": "Moon", "Mrigashira": "Mars", "Ardra": "Rahu",
        "Punarvasu": "Jupiter", "Pushya": "Saturn", "Ashlesha": "Mercury",
    }
    start_lord = nakshatra_lord_map.get(moon_nakshatra, "Moon")
    start_idx = DASHA_LORDS.index(start_lord) if start_lord in DASHA_LORDS else 3

    # Find dasha at age
    cumulative_age = 0
    mahadasha = "Unknown"
    for i in range(18):  # Multiple cycles
        idx = (start_idx + i) % 9
        lord = DASHA_LORDS[idx]
        years = DASHA_YEARS[idx]
        if cumulative_age <= age < cumulative_age + years:
            mahadasha = lord
            break
        cumulative_age += years

    # Calculate antardasha (simplified)
    md_years = DASHA_YEARS[DASHA_LORDS.index(mahadasha)] if mahadasha in DASHA_LORDS else 10
    age_into_md = (age - cumulative_age) if cumulative_age <= age else 0
    ad_idx = int((age_into_md / md_years) * 9) % 9
    antardasha = DASHA_LORDS[(DASHA_LORDS.index(mahadasha) + ad_idx) % 9] if mahadasha in DASHA_LORDS else "Venus"

    # Category-specific karakas and houses
    CATEGORY_CONFIG = {
        "marriage": {"karakas": ["Venus", "Jupiter"], "houses": [7, 2]},
        "career_start": {"karakas": ["Saturn", "Sun"], "houses": [10, 6]},
        "career_change": {"karakas": ["Saturn", "Rahu"], "houses": [10, 3]},
        "child_birth": {"karakas": ["Jupiter", "Moon"], "houses": [5, 9]},
        "health_issue": {"karakas": ["Saturn", "Mars"], "houses": [6, 8]},
        "wealth_gain": {"karakas": ["Jupiter", "Venus"], "houses": [2, 11]},
        "property": {"karakas": ["Mars", "Saturn"], "houses": [4, 2]},
        "education": {"karakas": ["Mercury", "Jupiter"], "houses": [4, 9]},
        "travel": {"karakas": ["Rahu", "Moon"], "houses": [9, 12]},
        "spiritual": {"karakas": ["Ketu", "Jupiter"], "houses": [9, 12]},
    }

    config = CATEGORY_CONFIG.get(event_category, {"karakas": [], "houses": []})
    karakas = config["karakas"]

    # Calculate match score
    score = 0.0
    details = []

    if mahadasha in karakas:
        score += 0.5
        details.append(f"MD {mahadasha} is karaka for {event_category}")
    if antardasha in karakas:
        score += 0.3
        details.append(f"AD {antardasha} is karaka")

    # Determine match strength
    if score >= 0.7:
        strength = "strong"
        conf_adj = 0.08
    elif score >= 0.4:
        strength = "moderate"
        conf_adj = 0.05
    elif score >= 0.2:
        strength = "weak"
        conf_adj = 0.02
    else:
        strength = "weak"
        conf_adj = 0.01

    return {
        "mahadasha": mahadasha,
        "antardasha": antardasha,
        "dasha_period": f"{mahadasha}-{antardasha}",
        "match_strength": strength,
        "match_score": score,
        "confidence_adjustment": conf_adj,
        "match_details": "; ".join(details) if details else "No specific karaka match found",
        "rules_validated": 1 if score >= 0.4 else 0,
        "rules_contradicted": 0
    }


@router.get("/retrospective/summary/{session_id}", response_model=RetrospectiveSummaryResponse)
async def get_retrospective_summary(session_id: str):
    """
    Get summary of all retrospective validations for a session.

    Returns:
    - Total events validated
    - Breakdown by validation status (validated, contradicted, inconclusive)
    - Average match score
    - Total confidence adjustment
    - List of all validated events with details
    - Category breakdown
    """
    if session_id not in _retrospective_sessions:
        # Return empty summary for new session
        return RetrospectiveSummaryResponse(
            session_id=session_id,
            total_events=0,
            validated_events=0,
            contradicted_events=0,
            inconclusive_events=0,
            average_match_score=0.0,
            total_confidence_adjustment=0.0,
            current_trust_score=_get_session_trust(session_id),
            events=[],
            category_breakdown={},
            total_rules_validated=0,
            total_rules_contradicted=0
        )

    session = _retrospective_sessions[session_id]
    events = session.get("events", [])

    if not events:
        return RetrospectiveSummaryResponse(
            session_id=session_id,
            total_events=0,
            validated_events=0,
            contradicted_events=0,
            inconclusive_events=0,
            average_match_score=0.0,
            total_confidence_adjustment=0.0,
            current_trust_score=_get_session_trust(session_id),
            events=[],
            category_breakdown={},
            total_rules_validated=0,
            total_rules_contradicted=0
        )

    # Calculate stats
    validated = sum(1 for e in events if e.get("match_strength") in ["perfect", "strong"])
    contradicted = sum(1 for e in events if e.get("match_strength") == "mismatch")
    inconclusive = len(events) - validated - contradicted

    avg_score = sum(e.get("match_score", 0) for e in events) / len(events)
    total_conf = sum(e.get("confidence_adjustment", 0) for e in events)

    # Category breakdown
    category_counts: Dict[str, int] = {}
    for e in events:
        cat = e.get("category", "unknown")
        category_counts[cat] = category_counts.get(cat, 0) + 1

    # Rule stats (from engine if available)
    total_validated = 0
    total_contradicted = 0
    if RETROSPECTIVE_AVAILABLE and session.get("validation_engine"):
        try:
            engine = session["validation_engine"]
            summary = engine.get_validation_summary()
            total_validated = summary.get("validated", 0)
            total_contradicted = summary.get("contradicted", 0)
        except:
            pass

    return RetrospectiveSummaryResponse(
        session_id=session_id,
        total_events=len(events),
        validated_events=validated,
        contradicted_events=contradicted,
        inconclusive_events=inconclusive,
        average_match_score=round(avg_score, 3),
        total_confidence_adjustment=round(total_conf, 3),
        current_trust_score=_get_session_trust(session_id),
        events=events,
        category_breakdown=category_counts,
        total_rules_validated=total_validated,
        total_rules_contradicted=total_contradicted
    )


@router.get("/retrospective/dasha-at-age/{session_id}")
async def get_dasha_at_age(
    session_id: str,
    age: float = Query(..., ge=0, le=120, description="Age in years")
):
    """
    Get the dasha period that was running at a specific age.

    Useful for understanding what planetary periods were active
    during significant life events.
    """
    session = _get_or_create_session(session_id)
    chart_data = session["chart_data"]
    dob = session["dob"]

    if RETROSPECTIVE_AVAILABLE:
        try:
            result = get_dasha_at_age_for_chart(chart_data, dob, age)
            return {
                "session_id": session_id,
                "age": age,
                "mahadasha": result["mahadasha"],
                "antardasha": result["antardasha"],
                "dasha_period": f"{result['mahadasha']}-{result['antardasha']}",
                "start_age": result.get("start_age", 0),
                "end_age": result.get("end_age", 0)
            }
        except Exception as e:
            pass

    # Fallback calculation
    fallback = _fallback_retrospective_validation(chart_data, "general", age, "")
    return {
        "session_id": session_id,
        "age": age,
        "mahadasha": fallback["mahadasha"],
        "antardasha": fallback["antardasha"],
        "dasha_period": fallback["dasha_period"]
    }


@router.delete("/retrospective/session/{session_id}")
async def clear_retrospective_session(session_id: str):
    """
    Clear all retrospective data for a session.

    This removes all validated events and resets the session.
    """
    if session_id in _retrospective_sessions:
        del _retrospective_sessions[session_id]

    return {
        "success": True,
        "message": f"Retrospective session {session_id} cleared",
        "session_id": session_id
    }


@router.get("/retrospective/categories")
async def get_event_categories():
    """
    Get available event categories for retrospective validation.

    Returns list of supported event categories with descriptions.
    """
    return {
        "categories": [
            {"id": "marriage", "name": "Marriage", "description": "Marriage or significant relationship commitment"},
            {"id": "career_start", "name": "Career Start", "description": "First job or career beginning"},
            {"id": "career_change", "name": "Career Change", "description": "Job change, promotion, or career shift"},
            {"id": "child_birth", "name": "Child Birth", "description": "Birth of children"},
            {"id": "health_issue", "name": "Health Issue", "description": "Significant health event or illness"},
            {"id": "wealth_gain", "name": "Wealth Gain", "description": "Major financial gain or inheritance"},
            {"id": "property", "name": "Property", "description": "Property purchase or real estate"},
            {"id": "education", "name": "Education", "description": "Degree completion or educational milestone"},
            {"id": "travel", "name": "Travel", "description": "Significant travel or relocation"},
            {"id": "spiritual", "name": "Spiritual", "description": "Spiritual awakening or religious event"},
            {"id": "loss", "name": "Loss", "description": "Significant loss (financial, relationship, or family)"},
            {"id": "accident", "name": "Accident", "description": "Accident or injury"},
        ]
    }
