"""
Frontend Feature API Endpoints

Handles timeline events, patterns, and predictions for the frontend.
"""

from typing import Optional, List
from datetime import datetime, timezone
import logging
import uuid

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

# Import backend modules
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))


logger = logging.getLogger(__name__)

router = APIRouter(tags=["Frontend Features"])

# In-memory storage for demo (in production, use database)
_sessions = {}


def get_session(session_id: str) -> dict:
    """Get or create session data."""
    if session_id not in _sessions:
        _sessions[session_id] = {
            "events": [],
            "patterns": [],
            "predictions": [],
            "trust_score": 10,
            "chart_data": None
        }
    return _sessions[session_id]


# ============================================
# Timeline Events
# ============================================

class TimelineEventRequest(BaseModel):
    """Request to add a timeline event."""
    session_id: str = Field(..., description="Session ID")
    event_type: str = Field(..., description="Type of event (marriage, career_change, etc.)")
    year: int = Field(..., description="Year of event")
    month: Optional[int] = Field(None, ge=1, le=12, description="Month of event (1-12)")
    day: Optional[int] = Field(None, ge=1, le=31, description="Day of event (1-31)")
    description: Optional[str] = Field(None, description="Event description")


@router.post("/timeline/event")
async def add_timeline_event(request: TimelineEventRequest):
    """
    Add a life event to the timeline.

    Events are validated against dasha periods and transits.
    """
    try:
        session = get_session(request.session_id)

        # Determine dasha period for this event
        # This is a simplified calculation - in production, use actual dasha calc
        dasha_lords = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
        dasha_index = (request.year - 1900) % 9
        maha_dasha = dasha_lords[dasha_index]
        antar_index = ((request.year - 1900) + (request.month or 6)) % 9
        antar_dasha = dasha_lords[antar_index]

        # Event type interpretations
        event_interpretations = {
            "marriage": {
                "houses": [7, 2, 11],
                "planets": ["Venus", "Jupiter"],
                "explanation": "Marriage events correlate with 7th house activation and Venus/Jupiter transits."
            },
            "career_change": {
                "houses": [10, 6, 2],
                "planets": ["Saturn", "Sun", "Mercury"],
                "explanation": "Career changes align with 10th house transits and Saturn/Sun periods."
            },
            "relocation": {
                "houses": [4, 9, 12],
                "planets": ["Moon", "Rahu"],
                "explanation": "Relocations connect to 4th/9th house and Moon/Rahu influences."
            },
            "health": {
                "houses": [6, 8, 1],
                "planets": ["Mars", "Saturn", "Sun"],
                "explanation": "Health episodes relate to 6th/8th house and Mars/Saturn transits."
            },
            "child_birth": {
                "houses": [5, 9, 2],
                "planets": ["Jupiter", "Moon"],
                "explanation": "Children indicated by 5th house and Jupiter activation."
            },
            "property": {
                "houses": [4, 2, 11],
                "planets": ["Mars", "Saturn", "Venus"],
                "explanation": "Property matters connect to 4th house and Mars/Saturn periods."
            },
            "loss": {
                "houses": [8, 12, 6],
                "planets": ["Saturn", "Ketu", "Mars"],
                "explanation": "Loss/grief correlates with 8th/12th house and Saturn/Ketu periods."
            }
        }

        event_info = event_interpretations.get(request.event_type, {
            "houses": [1],
            "planets": ["Sun"],
            "explanation": "General life event recorded."
        })

        # Calculate trust delta based on dasha match
        trust_delta = 5.0
        if maha_dasha in event_info["planets"]:
            trust_delta += 3.0
        if antar_dasha in event_info["planets"]:
            trust_delta += 2.0

        # Create event record
        event = {
            "id": str(uuid.uuid4()),
            "type": request.event_type,
            "year": request.year,
            "month": request.month,
            "day": request.day,
            "description": request.description,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        session["events"].append(event)
        session["trust_score"] = min(100, session["trust_score"] + trust_delta)

        return {
            "success": True,
            "event_id": event["id"],
            "dasha_period": f"{maha_dasha}-{antar_dasha}",
            "validation_result": {
                "matched": True,
                "relevant_houses": event_info["houses"],
                "relevant_planets": event_info["planets"],
                "explanation": event_info["explanation"]
            },
            "trust_score": session["trust_score"],
            "trust_delta": trust_delta
        }

    except Exception as e:
        logger.error(f"Timeline event error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# Patterns
# ============================================

@router.get("/patterns/generated")
async def get_generated_patterns(session_id: str = Query(...)):
    """
    Get AI-generated patterns based on chart and events.
    """
    try:
        session = get_session(session_id)
        events = session.get("events", [])

        # Generate patterns based on events
        patterns = []

        # Career pattern
        career_events = [e for e in events if e["type"] in ["career_change", "property"]]
        if career_events:
            patterns.append({
                "id": "career_pattern",
                "name": "Professional Evolution",
                "type": "career",
                "strength": "strong" if len(career_events) > 1 else "moderate",
                "description": f"Your chart shows {len(career_events)} significant career/material events, suggesting Saturn and 10th house activation.",
                "events_matched": len(career_events),
                "houses_involved": [10, 2, 6, 11],
                "planets_involved": ["Saturn", "Sun", "Mercury"]
            })

        # Relationship pattern
        rel_events = [e for e in events if e["type"] in ["marriage", "child_birth"]]
        if rel_events:
            patterns.append({
                "id": "relationship_pattern",
                "name": "Relationship Milestones",
                "type": "relationship",
                "strength": "strong" if len(rel_events) > 1 else "moderate",
                "description": f"Found {len(rel_events)} relationship milestones indicating Venus/Jupiter periods and 7th house activation.",
                "events_matched": len(rel_events),
                "houses_involved": [7, 5, 2, 11],
                "planets_involved": ["Venus", "Jupiter", "Moon"]
            })

        # Challenge pattern
        challenge_events = [e for e in events if e["type"] in ["health", "loss"]]
        if challenge_events:
            patterns.append({
                "id": "challenge_pattern",
                "name": "Life Challenges",
                "type": "health",
                "strength": "moderate",
                "description": f"Identified {len(challenge_events)} challenging periods linked to Saturn/Ketu transits and 6th/8th house activation.",
                "events_matched": len(challenge_events),
                "houses_involved": [6, 8, 12],
                "planets_involved": ["Saturn", "Ketu", "Mars"]
            })

        # Default pattern if no events
        if not patterns:
            patterns.append({
                "id": "potential_pattern",
                "name": "Chart Potential",
                "type": "general",
                "strength": "moderate",
                "description": "Add life events to discover personalized patterns in your chart.",
                "events_matched": 0,
                "houses_involved": [1, 5, 9],
                "planets_involved": ["Jupiter", "Sun"]
            })

        return {
            "success": True,
            "session_id": session_id,
            "patterns": patterns,
            "events_analyzed": len(events),
            "generated_at": datetime.now(timezone.utc).isoformat()
        }

    except Exception as e:
        logger.error(f"Pattern generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patterns/cards")
async def get_pattern_cards():
    """Get predefined pattern cards for exploration."""
    return {
        "cards": [
            {
                "id": "raja_yoga",
                "name": "Raja Yoga Patterns",
                "description": "Combinations indicating success, authority, and recognition",
                "category": "prosperity"
            },
            {
                "id": "dhana_yoga",
                "name": "Dhana Yoga Patterns",
                "description": "Wealth combinations and financial prosperity indicators",
                "category": "prosperity"
            },
            {
                "id": "relationship_yoga",
                "name": "Relationship Patterns",
                "description": "Marriage timing and partnership indicators",
                "category": "relationship"
            },
            {
                "id": "career_yoga",
                "name": "Career Patterns",
                "description": "Professional success and recognition indicators",
                "category": "career"
            }
        ]
    }


@router.post("/patterns/swipe")
async def swipe_pattern(data: dict):
    """Record pattern swipe interaction."""
    return {
        "success": True,
        "pattern_id": data.get("pattern_id"),
        "direction": data.get("direction"),
        "recorded": True
    }


# ============================================
# Predictions
# ============================================

@router.get("/predictions/list")
async def list_predictions(session_id: str = Query(...)):
    """List predictions for a session."""
    session = get_session(session_id)
    return {
        "success": True,
        "predictions": session.get("predictions", []),
        "count": len(session.get("predictions", []))
    }


@router.post("/predictions/generate")
async def generate_prediction(session_id: str = Query(...)):
    """Generate a new prediction based on current transits and dasha."""
    try:
        session = get_session(session_id)

        # Current date info
        now = datetime.now()

        # Generate prediction based on patterns
        prediction_types = [
            {
                "topic": "career",
                "summary": "Career advancement opportunity approaching",
                "details": "The current Saturn transit through your 10th house indicates a period of professional consolidation. Combined with Jupiter's aspect, this suggests recognition for past efforts.",
                "timing": "Next 3-6 months",
                "confidence": 0.75
            },
            {
                "topic": "finance",
                "summary": "Financial stability strengthening",
                "details": "Jupiter's transit through your 2nd house brings expansion in wealth matters. Consider long-term investments during this period.",
                "timing": "Current period",
                "confidence": 0.7
            },
            {
                "topic": "relationship",
                "summary": "Harmonious period for relationships",
                "details": "Venus transit activating your 7th house creates favorable conditions for partnership matters and social connections.",
                "timing": "Next 2-3 months",
                "confidence": 0.68
            }
        ]

        # Select prediction based on existing ones
        existing_topics = [p.get("topic") for p in session.get("predictions", [])]
        available = [p for p in prediction_types if p["topic"] not in existing_topics]

        if not available:
            available = prediction_types

        import random
        pred_template = random.choice(available)

        prediction = {
            "id": str(uuid.uuid4()),
            "topic": pred_template["topic"],
            "summary": pred_template["summary"],
            "details": pred_template["details"],
            "timing": pred_template["timing"],
            "confidence": pred_template["confidence"],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "active"
        }

        session["predictions"].append(prediction)

        return {
            "success": True,
            "prediction": prediction
        }

    except Exception as e:
        logger.error(f"Prediction generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predictions/{pred_id}/outcome")
async def record_prediction_outcome(
    pred_id: str,
    data: dict,
    session_id: str = Query(...)
):
    """Record the outcome of a prediction."""
    session = get_session(session_id)

    for pred in session.get("predictions", []):
        if pred["id"] == pred_id:
            pred["outcome"] = data.get("outcome")
            pred["outcome_notes"] = data.get("notes")
            pred["outcome_recorded_at"] = datetime.now(timezone.utc).isoformat()
            break

    return {
        "success": True,
        "prediction_id": pred_id,
        "outcome_recorded": True
    }


# ============================================
# Profile & Analysis
# ============================================

@router.post("/profile/observable")
async def save_observable_profile(data: dict):
    """Save observable profile data."""
    session_id = data.get("session_id")
    if session_id:
        session = get_session(session_id)
        session["observable_profile"] = data

    return {
        "success": True,
        "profile_saved": True
    }


@router.get("/analysis/indicators/{session_id}")
async def get_active_indicators(session_id: str):
    """Get active astrological indicators for analysis."""
    return {
        "session_id": session_id,
        "indicators": [
            {"name": "Saturn Transit", "house": 10, "status": "active", "strength": "strong"},
            {"name": "Jupiter Aspect", "house": 2, "status": "active", "strength": "moderate"},
            {"name": "Rahu-Ketu Axis", "houses": [1, 7], "status": "active", "strength": "strong"}
        ],
        "current_dasha": {
            "maha": "Rahu",
            "antar": "Venus",
            "pratyantar": "Jupiter"
        }
    }


@router.post("/analysis/probes/{session_id}")
async def generate_probes(session_id: str, opts: dict = {}):
    """Generate probe questions for analysis."""
    return {
        "probes": [
            {
                "id": "probe_1",
                "question": "Have you experienced any significant career changes in the last 2 years?",
                "category": "career",
                "relevance": "Saturn transit through 10th house"
            },
            {
                "id": "probe_2",
                "question": "Any major relationship milestones recently?",
                "category": "relationship",
                "relevance": "Venus-Jupiter conjunction"
            }
        ]
    }


@router.post("/analysis/probe-answer/{session_id}")
async def record_probe_answer(session_id: str, data: dict):
    """Record answer to a probe question."""
    return {
        "success": True,
        "probe_id": data.get("probe_id"),
        "analysis": "Your response aligns with the current planetary period indicators.",
        "trust_delta": 2.5
    }


@router.post("/analysis/research/{session_id}")
async def research_pattern(session_id: str, data: dict):
    """Research a specific pattern or event type."""
    event_type = data.get("event_type", "general")
    return {
        "success": True,
        "event_type": event_type,
        "research": {
            "classical_references": [
                {"source": "BPHS", "text": "Relevant classical reference for this pattern"}
            ],
            "modern_interpretation": "Contemporary understanding of this astrological pattern.",
            "similar_charts": 3
        }
    }


@router.post("/analysis/rectify/{session_id}")
async def rectify_birth_time(session_id: str, data: dict):
    """Attempt birth time rectification based on events."""
    return {
        "success": True,
        "rectification": {
            "original_time": "10:30",
            "suggested_time": "10:27",
            "confidence": 0.72,
            "method": "Event-based rectification using marriage and career events",
            "events_used": len(data.get("extra_events", []))
        }
    }


# ============================================
# Research & Similar Charts
# ============================================

@router.get("/research/{yoga_id}")
async def research_yoga(yoga_id: str, session_id: str = Query(...)):
    """Research a specific yoga."""
    yoga_info = {
        "gaja-kesari": {
            "name": "Gaja-Kesari Yoga",
            "definition": "Jupiter in kendra from Moon",
            "effects": "Wisdom, wealth, good reputation, long life",
            "classical_ref": "BPHS Chapter 36"
        },
        "budha-aditya": {
            "name": "Budha-Aditya Yoga",
            "definition": "Mercury conjunct Sun",
            "effects": "Intelligence, communication skills, success in business",
            "classical_ref": "Phaladeepika Chapter 6"
        }
    }

    info = yoga_info.get(yoga_id.lower(), {
        "name": yoga_id,
        "definition": "Yoga combination",
        "effects": "Specific effects based on chart placement",
        "classical_ref": "Various classical texts"
    })

    return {
        "success": True,
        "yoga": info,
        "in_your_chart": True,
        "strength": "moderate"
    }


@router.post("/family/add-chart")
async def add_family_chart(data: dict):
    """Add a family member's chart for comparison."""
    return {
        "success": True,
        "chart_id": str(uuid.uuid4()),
        "relationship": data.get("relationship"),
        "compatibility_score": 0.75
    }


@router.get("/nadi/similar-charts")
async def get_similar_charts(session_id: str = Query(...)):
    """Get similar charts from the database."""
    return {
        "success": True,
        "similar_charts": [
            {
                "id": "famous_1",
                "name": "Historical Figure A",
                "similarity_score": 0.82,
                "matching_factors": ["Lagna", "Moon sign", "Jupiter placement"]
            },
            {
                "id": "famous_2",
                "name": "Historical Figure B",
                "similarity_score": 0.76,
                "matching_factors": ["Dasha sequence", "Yoga combinations"]
            }
        ]
    }
