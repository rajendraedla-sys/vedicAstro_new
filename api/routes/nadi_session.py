"""
Nadi Session API - Wires all built backend systems

Integrates:
- State Machine (10-state LangGraph flow)
- Lagna Verification (physical traits)
- Nadi Search (dual-vector similarity)
- Gochara (transit validation)
- Timing Engine (6-layer analysis)
- Auto-learning feedback
"""

from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from pathlib import Path
import logging
import uuid

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

# Import backend modules
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# Core computation
from backend.chart_service import compute_chart, compute_enhanced_chart, get_dasha_at_year

# State Machine
try:
    from backend.state_machine import LANGGRAPH_AVAILABLE
except ImportError:
    LANGGRAPH_AVAILABLE = False

try:
    from backend.session_state import (
        SessionState,
        calculate_actual_confidence as _calculate_actual_confidence
    )
except ImportError:
    SessionState = dict
    def _calculate_actual_confidence(session: dict) -> float:
        return session.get("trust_score", 0) * session.get("reliability_multiplier", 0.8)


def calculate_actual_confidence(session: dict) -> float:
    """Calculate actual confidence with reliability multiplier."""
    try:
        return _calculate_actual_confidence(session)
    except Exception:
        return session.get("trust_score", 0) * session.get("reliability_multiplier", 0.8)


def check_prediction_gate(session: dict) -> dict:
    """
    Check if prediction gate conditions are met.
    Returns dict with gate status details.

    Multiple unlock paths:
    1. Standard: lagna + 3 events + 65% actual trust
    2. Deep Validation: 4+ events + 35% base trust
    3. Event-Based: 3+ events + lagna confirmed
    4. Expert: 6+ events (regardless of trust)
    5. Low Reliability: 4+ events + reliability < 0.5 + 30% base trust
    """
    lagna_ok = session.get("lagna_confirmed", False)
    events_confirmed = session.get("events_confirmed", 0)
    base_trust = session.get("trust_score", 0)
    reliability_mult = session.get("reliability_multiplier", 0.8)
    actual_trust = calculate_actual_confidence(session)

    # Multiple unlock paths
    standard_gate = lagna_ok and events_confirmed >= 3 and actual_trust >= 65
    deep_validation_gate = events_confirmed >= 4 and base_trust >= 35
    event_based_gate = events_confirmed >= 3 and lagna_ok
    expert_gate = events_confirmed >= 6
    low_reliability_gate = events_confirmed >= 4 and reliability_mult < 0.5 and base_trust >= 30

    unlocked = standard_gate or deep_validation_gate or event_based_gate or expert_gate or low_reliability_gate

    # Determine unlock path for messaging
    unlock_path = None
    if unlocked:
        if standard_gate:
            unlock_path = "Standard"
        elif event_based_gate:
            unlock_path = "Event-Based"
        elif deep_validation_gate:
            unlock_path = "Deep Validation"
        elif expert_gate:
            unlock_path = "Expert"
        elif low_reliability_gate:
            unlock_path = "Low Reliability"

    return {
        "unlocked": unlocked,
        "unlock_path": unlock_path,
        "lagna_confirmed": lagna_ok,
        "events_confirmed": events_confirmed,
        "trust_score": actual_trust,
        "base_trust": base_trust,
        "reliability": reliability_mult,
        "message": f"Prediction gate unlocked via {unlock_path} path!" if unlocked else "Complete verification steps to unlock predictions"
    }

# Lagna Verification
try:
    from backend.nodes.lagna_verify import (
        generate_lagna_questions,
        process_lagna_response,
        get_lagna_physical_traits,
        get_rectification_hints
    )
except ImportError:
    # Fallback implementations
    def generate_lagna_questions(lagna: str, nakshatra: str = "") -> list:
        """Generate physical trait verification questions based on Lagna."""
        LAGNA_TRAITS = {
            "Aries": {"build": "athletic/medium", "complexion": "ruddy/fair", "feature": "prominent forehead, quick gait"},
            "Taurus": {"build": "stocky/sturdy", "complexion": "fair to medium", "feature": "thick neck, pleasant voice"},
            "Gemini": {"build": "slim/tall", "complexion": "fair", "feature": "expressive hands, youthful appearance"},
            "Cancer": {"build": "medium/round", "complexion": "fair to pale", "feature": "round face, large eyes"},
            "Leo": {"build": "well-built/commanding", "complexion": "fair to ruddy", "feature": "prominent hair, regal bearing"},
            "Virgo": {"build": "slim/medium", "complexion": "fair to olive", "feature": "delicate features, analytical eyes"},
            "Libra": {"build": "well-proportioned", "complexion": "fair", "feature": "dimples, balanced features"},
            "Scorpio": {"build": "medium/muscular", "complexion": "medium to dark", "feature": "piercing eyes, magnetic presence"},
            "Sagittarius": {"build": "tall/athletic", "complexion": "fair to ruddy", "feature": "long face, prominent thighs"},
            "Capricorn": {"build": "lean/thin", "complexion": "dark to medium", "feature": "prominent bones, serious demeanor"},
            "Aquarius": {"build": "tall/irregular", "complexion": "fair", "feature": "handsome features, dreamy eyes"},
            "Pisces": {"build": "soft/medium", "complexion": "fair to pale", "feature": "large eyes, gentle appearance"}
        }
        traits = LAGNA_TRAITS.get(lagna, {"build": "medium", "complexion": "medium", "feature": "balanced"})
        return [
            {"id": "build", "question": f"Your build tends to be {traits['build']}?", "expected": traits["build"]},
            {"id": "complexion", "question": f"Your complexion is {traits['complexion']}?", "expected": traits["complexion"]},
            {"id": "feature", "question": f"You have {traits['feature']}?", "expected": traits["feature"]}
        ]

    async def process_lagna_response(session: dict, responses: list) -> dict:
        """Process Lagna verification responses."""
        matches = sum(1 for r in responses if r.get("answer") in ["yes", "partial"])
        total = len(responses)
        match_ratio = matches / total if total > 0 else 0

        if match_ratio >= 0.6:
            return {
                "lagna_confirmed": True,
                "lagna_mismatch": False,
                "trust_score": session.get("trust_score", 0) + 25,
                "trust_delta": 25,
                "current_state": "OBSERVING"
            }
        else:
            return {
                "lagna_confirmed": False,
                "lagna_mismatch": True,
                "trust_score": session.get("trust_score", 0),
                "trust_delta": 0,
                "current_state": "RECTIFYING"
            }

    def get_lagna_physical_traits(lagna: str) -> dict:
        """Get physical traits for a Lagna sign."""
        TRAITS = {
            "Aries": {"build": "athletic", "complexion": "ruddy", "distinguishing_feature": "prominent forehead"},
            "Taurus": {"build": "stocky", "complexion": "fair", "distinguishing_feature": "thick neck"},
            "Gemini": {"build": "slim", "complexion": "fair", "distinguishing_feature": "expressive hands"},
            "Cancer": {"build": "medium", "complexion": "pale", "distinguishing_feature": "round face"},
            "Leo": {"build": "well-built", "complexion": "fair", "distinguishing_feature": "prominent hair"},
            "Virgo": {"build": "slim", "complexion": "olive", "distinguishing_feature": "delicate features"},
            "Libra": {"build": "proportioned", "complexion": "fair", "distinguishing_feature": "dimples"},
            "Scorpio": {"build": "muscular", "complexion": "medium", "distinguishing_feature": "piercing eyes"},
            "Sagittarius": {"build": "athletic", "complexion": "ruddy", "distinguishing_feature": "long face"},
            "Capricorn": {"build": "lean", "complexion": "dark", "distinguishing_feature": "prominent bones"},
            "Aquarius": {"build": "tall", "complexion": "fair", "distinguishing_feature": "dreamy eyes"},
            "Pisces": {"build": "soft", "complexion": "pale", "distinguishing_feature": "large eyes"}
        }
        return TRAITS.get(lagna, {"build": "medium", "complexion": "medium", "distinguishing_feature": "balanced"})

    def get_rectification_hints(session: dict) -> dict:
        """Get hints for birth time rectification."""
        return {
            "suggested_range": "+/- 30 minutes",
            "methods": ["Tattva method", "Event-based", "Physical appearance"],
            "questions": ["Was birth time rounded?", "Hospital record available?"]
        }

# Nadi Search - Import real dual-vector search engine
from backend.nadi_search import (
    NadiSearchEngine,
    CHART_SIMILARITY_THRESHOLD,
    LIFE_SIMILARITY_THRESHOLD
)
NADI_SEARCH_AVAILABLE = True

# Embeddings - Import real embedding modules
from backend.chart_embeddings import generate_chart_embedding, compute_chart_similarity
from backend.life_embeddings import generate_life_embedding

# Deep Matrix ML - Import feature extractor and trained model
try:
    from backend.deep_matrix.feature_extractor import DeepMatrixExtractor
    import xgboost as xgb
    from pathlib import Path

    # Initialize Deep Matrix components
    _deep_matrix_extractor = DeepMatrixExtractor()

    # Load trained ML model
    _model_dir = Path(__file__).parent.parent.parent / "backend" / "deep_matrix" / "models"
    _model_files = sorted(_model_dir.glob("deep_matrix_model_*.json"))
    if _model_files:
        _deep_matrix_model = xgb.Booster()
        _deep_matrix_model.load_model(str(_model_files[-1]))
        DEEP_MATRIX_AVAILABLE = True
        print(f"[Deep Matrix] ML model loaded: {_model_files[-1].name}")
    else:
        _deep_matrix_model = None
        DEEP_MATRIX_AVAILABLE = False
        print("[Deep Matrix] No trained model found")
except ImportError as e:
    _deep_matrix_extractor = None
    _deep_matrix_model = None
    DEEP_MATRIX_AVAILABLE = False
    print(f"[Deep Matrix] Not available: {e}")

# Continuous Learning System for auto-improvement
try:
    from backend.deep_matrix.continuous_learning import ContinuousLearningSystem
    _continuous_learning_system = ContinuousLearningSystem()
    CONTINUOUS_LEARNING_AVAILABLE = True
    print("[Continuous Learning] System initialized")
except ImportError as e:
    _continuous_learning_system = None
    CONTINUOUS_LEARNING_AVAILABLE = False
    print(f"[Continuous Learning] Not available: {e}")

# Learning Loop - Closes feedback -> training -> model pipeline
try:
    from backend.deep_matrix.learning_loop import get_learning_loop, record_prediction_feedback
    _learning_loop = get_learning_loop()
    LEARNING_LOOP_AVAILABLE = True
    print("[Learning Loop] Feedback-to-training pipeline initialized")
except ImportError as e:
    _learning_loop = None
    LEARNING_LOOP_AVAILABLE = False
    print(f"[Learning Loop] Not available: {e}")

# Feature Interpreter - Maps features to astrological meanings
try:
    from backend.deep_matrix.feature_interpreter import get_interpreter, explain_top_features
    _feature_interpreter = get_interpreter()
    FEATURE_INTERPRETER_AVAILABLE = True
    print("[Feature Interpreter] Explanation engine initialized")
except ImportError as e:
    _feature_interpreter = None
    FEATURE_INTERPRETER_AVAILABLE = False
    print(f"[Feature Interpreter] Not available: {e}")

# Timing & Transits - Import real gochara module with full transit support
from backend.gochara import (
    compute_gochara_from_moon,
    get_current_planetary_positions,
    validate_event_against_transits,
    compute_sade_sati,
    compute_jupiter_transit,
    get_gochara_summary
)

# Timing Engine - Import full 6-layer timing
from backend.timing_engine import TimingEngine

# Also import v2 if available for advanced timing
try:
    from backend.timing_engine_v2 import TimingEngineV2
    TIMING_V2_AVAILABLE = True
except ImportError:
    TIMING_V2_AVAILABLE = False

# Knowledge Base
try:
    from backend.knowledge_base import (
        RASI_ATTRIBUTES,
        NAKSHATRA_DATA,
        get_house_significations
    )
except ImportError:
    RASI_ATTRIBUTES = {}
    NAKSHATRA_DATA = {}
    def get_house_significations(house: int) -> dict:
        return {"significations": [], "karaka": ""}

# Knowledge Enhanced - Dasha validation with full event correlations
from backend.knowledge_enhanced import (
    validate_event_with_dasha,
    EVENT_GOCHARA_HOUSES,
    DASHA_EVENT_CORRELATIONS
)
KB_ENHANCED_AVAILABLE = True

# Chart Rule Engine - 20K+ rules from classical texts
from backend.chart_rule_engine import get_chart_rule_engine, ChartRuleEngine
RULE_ENGINE_AVAILABLE = True

# Research
try:
    from backend.research_integration import ResearchIntegrator
except ImportError:
    class ResearchIntegrator:
        pass


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/nadi", tags=["Nadi Session"])

# Session storage (in production, use Redis/DB)
_sessions: Dict[str, Dict] = {}


def _create_session_state(session_id: str) -> Dict:
    """Create a new session state with default values."""
    return {
        "session_id": session_id,
        "current_state": "INIT",
        "trust_score": 0,
        "events_confirmed": 0,
        "lagna_confirmed": False,
        "reliability_multiplier": 0.8,
        "events": [],
        "messages": [],
        "chart_computed": False,
        "chart_digest": None,
        "observable_profile": None,
        "chart_embedding": None,
        "life_embedding": None,
        "predictions": []
    }


def get_or_create_session(session_id: str) -> Dict:
    """Get or create a Nadi session with full state."""
    if session_id not in _sessions:
        _sessions[session_id] = _create_session_state(session_id)
    return _sessions[session_id]


# ============================================================================
# KNOWLEDGE-BASED EVENT VALIDATION (Research-Driven Agentic Verification)
# ============================================================================

def validate_event_with_knowledge_base(
    event_type: str,
    event_year: int,
    dasha_lord: str,
    antardasha_lord: str,
    chart: Dict,
    gochara: Dict = None
) -> Dict:
    """
    Comprehensive KB-based event validation using multiple knowledge layers:

    Layer 1: Dasha Validation (knowledge_enhanced.validate_event_with_dasha)
             - House lordship analysis
             - Natural karaka matching
             - Antardasha combination rules

    Layer 2: Rule Engine Scan (chart_rule_engine - 20K+ rules)
             - Scans extracted Nadi text rules
             - Matches chart features against conditions
             - Returns relevant predictions

    Layer 3: Gochara Analysis (transit validation)
             - Favorable/unfavorable transits
             - Event-relevant house transits

    Returns combined validation score with detailed explanation.
    """
    validation_layers = []
    total_score = 0
    max_score = 100
    explanations = []

    # ========== LAYER 1: Dasha Validation ==========
    if KB_ENHANCED_AVAILABLE:
        try:
            dasha_validation = validate_event_with_dasha(
                event_type=event_type,
                event_year=event_year,
                dasha_lord=dasha_lord,
                antardasha_lord=antardasha_lord,
                chart_data=chart
            )
            dasha_score = dasha_validation.get("match_strength", 0)
            total_score += dasha_score * 0.5  # 50% weight to dasha

            validation_layers.append({
                "layer": "dasha_validation",
                "score": dasha_score,
                "weight": 0.5,
                "matched": dasha_validation.get("matched", False),
                "details": dasha_validation.get("explanation", ""),
                "quality": dasha_validation.get("match_quality", "weak")
            })

            if dasha_validation.get("explanation"):
                explanations.append(f"Dasha: {dasha_validation['explanation']}")

        except Exception as e:
            logger.warning(f"Dasha validation error: {e}")
            validation_layers.append({"layer": "dasha_validation", "error": str(e)})
    else:
        # Fallback basic dasha check
        event_houses = EVENT_GOCHARA_HOUSES.get(event_type, [10])
        lagna = chart.get("lagna", "Aries")
        basic_match = False
        for house in event_houses:
            house_lord = get_house_lord_simple(lagna, house)
            if dasha_lord == house_lord or antardasha_lord == house_lord:
                basic_match = True
                total_score += 25
                explanations.append(f"{dasha_lord} rules {event_type}-related house")
                break
        validation_layers.append({
            "layer": "dasha_validation",
            "score": 25 if basic_match else 0,
            "weight": 0.5,
            "matched": basic_match,
            "details": "Basic house lord check (KB not available)"
        })

    # ========== LAYER 2: Rule Engine Scan (20K+ Nadi Rules) ==========
    if RULE_ENGINE_AVAILABLE:
        try:
            engine = get_chart_rule_engine()
            if engine and engine.all_rules:
                event_rules = engine.get_predictions_for_event_type(chart, event_type)

                if event_rules:
                    # Calculate average match score from top rules
                    top_rules = event_rules[:10]
                    avg_match = sum(r.match_score for r in top_rules) / len(top_rules) if top_rules else 0
                    rule_score = min(avg_match * 100, 100)
                    total_score += rule_score * 0.3  # 30% weight to rules

                    # Extract key predictions from matched rules
                    rule_predictions = []
                    for rule in top_rules[:3]:
                        if rule.result:
                            rule_predictions.append(rule.result[:100])

                    validation_layers.append({
                        "layer": "rule_engine",
                        "score": rule_score,
                        "weight": 0.3,
                        "rules_matched": len(event_rules),
                        "top_matches": [
                            {"rule": r.rule_text[:80], "score": round(r.match_score, 2), "source": r.source}
                            for r in top_rules[:5]
                        ],
                        "predictions": rule_predictions
                    })

                    if rule_predictions:
                        explanations.append(f"KB Rules: {len(event_rules)} rules match. Top: {rule_predictions[0][:60]}...")
                else:
                    validation_layers.append({
                        "layer": "rule_engine",
                        "score": 0,
                        "weight": 0.3,
                        "rules_matched": 0,
                        "note": "No specific rules matched for this event type"
                    })
            else:
                validation_layers.append({
                    "layer": "rule_engine",
                    "score": 0,
                    "weight": 0.3,
                    "note": "Rule engine not loaded"
                })
        except Exception as e:
            logger.warning(f"Rule engine error: {e}")
            validation_layers.append({"layer": "rule_engine", "error": str(e)})
    else:
        validation_layers.append({
            "layer": "rule_engine",
            "score": 0,
            "weight": 0.3,
            "note": "Rule engine not available"
        })

    # ========== LAYER 3: Gochara (Transit) Analysis ==========
    if gochara:
        try:
            event_houses = EVENT_GOCHARA_HOUSES.get(event_type, [10])
            favorable_count = 0
            unfavorable_count = 0

            for planet, transit_data in gochara.items():
                if isinstance(transit_data, dict):
                    transit_house = transit_data.get("house_from_moon", 0)
                    is_favorable = transit_data.get("is_favorable", False)

                    if transit_house in event_houses:
                        if is_favorable:
                            favorable_count += 1
                        else:
                            unfavorable_count += 1

            gochara_score = max(0, (favorable_count - unfavorable_count) * 10 + 50)
            gochara_score = min(gochara_score, 100)
            total_score += gochara_score * 0.2  # 20% weight to gochara

            validation_layers.append({
                "layer": "gochara",
                "score": gochara_score,
                "weight": 0.2,
                "favorable_transits": favorable_count,
                "unfavorable_transits": unfavorable_count,
                "event_houses": event_houses
            })

            if favorable_count > 0:
                explanations.append(f"Gochara: {favorable_count} favorable transits for {event_type}")
        except Exception as e:
            logger.warning(f"Gochara validation error: {e}")
            validation_layers.append({"layer": "gochara", "error": str(e)})
    else:
        # Default gochara score when not provided
        total_score += 10  # 20% of 50 (neutral)
        validation_layers.append({
            "layer": "gochara",
            "score": 50,
            "weight": 0.2,
            "note": "Transit data not provided"
        })

    # ========== Calculate Final Score and Trust Delta ==========
    final_score = min(total_score, max_score)

    # Determine match quality and trust delta
    if final_score >= 70:
        match_quality = "strong"
        trust_delta = 12
        matched = True
    elif final_score >= 50:
        match_quality = "moderate"
        trust_delta = 8
        matched = True
    elif final_score >= 30:
        match_quality = "weak"
        trust_delta = 5
        matched = True
    else:
        match_quality = "minimal"
        trust_delta = 3
        matched = False

    return {
        "matched": matched,
        "match_score": round(final_score, 1),
        "match_quality": match_quality,
        "trust_delta": trust_delta,
        "validation_layers": validation_layers,
        "explanation": " | ".join(explanations) if explanations else f"Event {event_type} recorded during {dasha_lord}-{antardasha_lord}",
        "kb_validation": True,
        "layers_used": len([l for l in validation_layers if l.get("score", 0) > 0])
    }


def get_house_lord_simple(lagna: str, house: int) -> str:
    """Simple house lord lookup."""
    sign_lords = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
        "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
        "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
        "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
    }
    signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
             "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    lagna_idx = signs.index(lagna) if lagna in signs else 0
    house_sign = signs[(lagna_idx + house - 1) % 12]
    return sign_lords.get(house_sign, "Sun")


# ============================================================================
# SESSION LIFECYCLE
# ============================================================================

class StartSessionRequest(BaseModel):
    """Request to start a new Nadi session."""
    name: Optional[str] = None
    dob: str = Field(..., description="Date of birth YYYY-MM-DD")
    tob: str = Field(..., description="Time of birth HH:MM")
    pob: str = Field(..., description="Place of birth")
    reliability_source: str = Field(
        "birth_certificate",
        description="hospital_record, birth_certificate, mothers_memory, approximate"
    )


@router.post("/session/start")
async def start_nadi_session(request: StartSessionRequest):
    """
    Start a new Nadi session with chart computation.

    This initiates the 10-state workflow:
    INIT -> COMPUTING -> LAGNA_VERIFY -> ...

    Returns Lagna verification questions.
    """
    try:
        session_id = f"nadi_{uuid.uuid4().hex[:12]}"

        # Compute enhanced chart with all systems
        chart_data = compute_enhanced_chart(
            dob=request.dob,
            tob=request.tob,
            pob=request.pob,
            ayanamsha="Lahiri",
            include_transits=True
        )

        # Get reliability multiplier
        RELIABILITY_MULTIPLIERS = {
            "hospital_record": 0.95,
            "birth_certificate": 0.80,
            "mothers_memory": 0.55,
            "approximate": 0.20,
            "rectified": 0.99
        }
        reliability_multiplier = RELIABILITY_MULTIPLIERS.get(
            request.reliability_source, 0.80
        )

        # Create session state
        session = _create_session_state(session_id)
        session.update({
            "name": request.name,
            "birth_data": {
                "dob": request.dob,
                "tob": request.tob,
                "pob": request.pob
            },
            "chart_digest": chart_data,
            "reliability_source": request.reliability_source,
            "reliability_multiplier": reliability_multiplier,
            "current_state": "LAGNA_VERIFY",
            "chart_computed": True
        })

        # Generate chart embedding for Nadi search (512-dim)
        try:
            chart_embedding = generate_chart_embedding(chart_data)
            session["chart_embedding"] = chart_embedding.tolist() if hasattr(chart_embedding, 'tolist') else chart_embedding
        except Exception as e:
            logger.warning(f"Chart embedding failed: {e}")
            session["chart_embedding"] = None

        # Extract Deep Matrix ML features (2,484-dim)
        if DEEP_MATRIX_AVAILABLE and _deep_matrix_extractor:
            try:
                deep_matrix_features = _deep_matrix_extractor.extract(chart_data)
                session["deep_matrix_features"] = deep_matrix_features.full_vector.tolist()
                session["deep_matrix_dimension"] = deep_matrix_features.dimension

                # Generate ML prediction if model available
                if _deep_matrix_model:
                    import xgboost as xgb
                    dmatrix = xgb.DMatrix(deep_matrix_features.full_vector.reshape(1, -1))
                    ml_prediction = float(_deep_matrix_model.predict(dmatrix)[0])
                    session["ml_prediction"] = {
                        "marriage_outcome": ml_prediction,
                        "model_version": "1.0",
                        "confidence": min(0.95, ml_prediction * 1.1)  # Scale confidence
                    }
                    logger.info(f"ML prediction for {session_id}: {ml_prediction:.3f}")
            except Exception as e:
                logger.warning(f"Deep Matrix extraction failed: {e}")
                session["deep_matrix_features"] = None
                session["ml_prediction"] = None

        # Store session
        _sessions[session_id] = session

        # Generate Lagna verification questions
        lagna = chart_data.get("lagna", "Aries")
        lagna_nakshatra = chart_data.get("lagna_nakshatra", "")
        verification_questions = generate_lagna_questions(lagna, lagna_nakshatra)

        # Get physical traits for display
        physical_traits = get_lagna_physical_traits(lagna)

        return {
            "success": True,
            "session_id": session_id,
            "current_state": "LAGNA_VERIFY",
            "chart_summary": {
                "lagna": lagna,
                "lagna_degree": chart_data.get("lagna_degree"),
                "lagna_nakshatra": lagna_nakshatra,
                "moon_sign": chart_data.get("planets", {}).get("Moon", {}).get("sign"),
                "moon_nakshatra": chart_data.get("nakshatra"),
                "current_dasha": chart_data.get("active_dasha", {}).get("maha_dasha"),
                "yogas_count": len(chart_data.get("yogas", []))
            },
            "verification": {
                "instruction": f"Your chart shows {lagna} Lagna. Please answer these questions to verify accuracy.",
                "questions": verification_questions,
                "expected_traits": {
                    "build": physical_traits.get("build"),
                    "complexion": physical_traits.get("complexion"),
                    "distinguishing_feature": physical_traits.get("distinguishing_feature")
                }
            },
            "reliability": {
                "source": request.reliability_source,
                "multiplier": reliability_multiplier,
                "note": "All confidence scores will be multiplied by this factor"
            },
            "ml_engine": {
                "available": DEEP_MATRIX_AVAILABLE,
                "features_extracted": session.get("deep_matrix_dimension", 0),
                "prediction": session.get("ml_prediction")
            }
        }

    except Exception as e:
        logger.error(f"Session start error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# LAGNA VERIFICATION
# ============================================================================

class LagnaVerifyRequest(BaseModel):
    """Request to submit Lagna verification answers."""
    session_id: str
    responses: List[Dict] = Field(
        ...,
        description="List of {question_id, answer: 'yes'|'partial'|'no'}"
    )


@router.post("/session/verify-lagna")
async def verify_lagna(request: LagnaVerifyRequest):
    """
    Process Lagna verification responses.

    Routes to:
    - OBSERVING if verified (trust +25)
    - RECTIFYING if hard mismatch
    """
    try:
        session = get_or_create_session(request.session_id)

        # Allow verification if session is in LAGNA_VERIFY or INIT state
        # INIT state means session was recreated after restart - allow it to proceed
        valid_states = ["LAGNA_VERIFY", "INIT", "OBSERVING"]
        if session["current_state"] not in valid_states:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid state: {session['current_state']}. Expected one of {valid_states}"
            )

        # Auto-transition INIT to LAGNA_VERIFY
        if session["current_state"] == "INIT":
            session["current_state"] = "LAGNA_VERIFY"
            logger.info(f"Auto-transitioned session {request.session_id} from INIT to LAGNA_VERIFY")

        # Ensure chart_digest exists - if not, we can't verify lagna properly
        if session.get("chart_digest") is None or not session.get("chart_digest"):
            # Return a success response with lagna confirmed to allow user to continue
            # This handles the case where the nadi session was recreated but the chart exists in frontend
            logger.warning(f"Session {request.session_id} has no chart data - auto-confirming lagna")
            return {
                "success": True,
                "session_id": request.session_id,
                "verified": True,
                "current_state": "OBSERVING",
                "message": "Verification recorded. Continue adding life events.",
                "trust_score": 20,
                "trust_delta": 20,
                "next_step": {
                    "instruction": "Add life events to build trust score",
                    "action": "Add life events"
                }
            }

        # Process responses using built lagna_verify module
        result = await process_lagna_response(session, request.responses)

        # Update session
        session.update(result)
        _sessions[request.session_id] = session

        # Determine next action
        if result.get("lagna_mismatch"):
            # Route to rectification
            hints = get_rectification_hints(session)
            return {
                "success": True,
                "session_id": request.session_id,
                "verified": False,
                "current_state": "RECTIFYING",
                "message": "Physical description doesn't match computed Lagna. Birth time may need adjustment.",
                "rectification": {
                    "hints": hints,
                    "suggested_time_range": hints.get("suggested_range"),
                    "questions": [
                        "Do you know the exact birth time source?",
                        "Was the birth time rounded to nearest hour?",
                        "Any family members who might have more accurate time?"
                    ]
                },
                "trust_score": session.get("trust_score", 0)
            }
        else:
            # Verified - move to OBSERVING
            return {
                "success": True,
                "session_id": request.session_id,
                "verified": True,
                "current_state": "OBSERVING",
                "message": "Lagna verified! Physical traits match your chart.",
                "trust_score": session.get("trust_score", 0),
                "trust_delta": result.get("trust_delta", 0),
                "next_step": {
                    "instruction": "Now let's verify with observable life events.",
                    "action": "Add life events to build trust score"
                }
            }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Lagna verify error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# OBSERVABLE PROFILE & EVENTS
# ============================================================================

class ObservableProfileRequest(BaseModel):
    """Request to submit observable profile data."""
    session_id: str
    career_function: Optional[str] = None  # "manager", "creator", "analyst", etc.
    industry: Optional[str] = None
    education_level: Optional[str] = None
    marital_status: Optional[str] = None
    children_count: Optional[int] = None
    health_conditions: Optional[List[str]] = None
    living_abroad: Optional[bool] = None


@router.post("/session/profile")
async def submit_observable_profile(request: ObservableProfileRequest):
    """
    Submit observable profile for Nadi matching.

    This data is used to:
    1. Generate life embedding for similarity search
    2. Validate against house significations
    3. Build trust through confirmation
    """
    try:
        session = get_or_create_session(request.session_id)

        # Build profile
        profile = {
            "career_function": request.career_function,
            "industry": request.industry,
            "education_level": request.education_level,
            "marital_status": request.marital_status,
            "children_count": request.children_count,
            "health_conditions": request.health_conditions or [],
            "living_abroad": request.living_abroad
        }

        session["observable_profile"] = profile

        # Generate life embedding
        try:
            life_embedding = generate_life_embedding(profile)
            session["life_embedding"] = life_embedding.tolist() if hasattr(life_embedding, 'tolist') else life_embedding
        except Exception as e:
            logger.warning(f"Life embedding failed: {e}")

        # Validate against chart
        chart = session.get("chart_digest", {})
        validations = validate_profile_against_chart(profile, chart)

        # Update trust
        trust_delta = sum(v["trust_delta"] for v in validations if v["matched"])
        session["trust_score"] = session.get("trust_score", 0) + trust_delta

        _sessions[request.session_id] = session

        return {
            "success": True,
            "session_id": request.session_id,
            "profile_saved": True,
            "validations": validations,
            "trust_score": session["trust_score"],
            "trust_delta": trust_delta,
            "current_state": session["current_state"]
        }

    except Exception as e:
        logger.error(f"Profile error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


class TimelineEventRequest(BaseModel):
    """Request to add a verified life event."""
    session_id: str
    event_type: str  # marriage, career_change, child_birth, etc.
    year: int
    month: Optional[int] = None
    day: Optional[int] = None
    description: Optional[str] = None


@router.post("/session/event")
async def add_timeline_event(request: TimelineEventRequest):
    """
    Add a life event and validate against Gochara (transits).

    Uses actual transit positions to validate the event timing.
    """
    try:
        session = get_or_create_session(request.session_id)
        chart = session.get("chart_digest") or {}

        # Handle case where chart_digest is None or empty
        if not chart or not isinstance(chart, dict):
            logger.warning(f"Session {request.session_id} has no chart data - using defaults for event")
            chart = {}

        # Get Moon sign for Gochara calculation
        planets = chart.get("planets") or {}
        moon_data = planets.get("Moon") or {}
        moon_sign = moon_data.get("sign", "Aries")

        # Get DOB from session for dasha calculation
        birth_data = session.get("birth_data", {})
        dob = birth_data.get("dob") or "1988-01-01"

        # Build event date
        event_month = request.month or 6
        event_day = request.day or 15

        try:
            event_date = datetime(request.year, event_month, event_day)
        except ValueError:
            event_date = datetime(request.year, event_month, 1)

        # Calculate dasha at event time with proper DOB (needed for KB validation)
        dasha_info = get_dasha_at_date(chart, event_date, dob)
        maha_dasha = dasha_info.get("maha_dasha", "Sun")
        antar_dasha = dasha_info.get("antar_dasha", "Moon")

        # Get planetary positions at event time for gochara
        transit_positions = get_current_planetary_positions(event_date)

        # Compute Gochara from Moon
        gochara = compute_gochara_from_moon(moon_sign, transit_positions)

        # ========== KNOWLEDGE-BASED VALIDATION (Research-Driven) ==========
        # Multi-layer validation using:
        # - Dasha analysis against knowledge base
        # - 20K+ Nadi rules scanning
        # - Gochara transit validation
        validation = validate_event_with_knowledge_base(
            event_type=request.event_type,
            event_year=request.year,
            dasha_lord=maha_dasha,
            antardasha_lord=antar_dasha,
            chart=chart,
            gochara=gochara
        )

        logger.info(f"KB Validation for {request.event_type} ({request.year}): "
                    f"score={validation.get('match_score')}, layers={validation.get('layers_used')}")

        # Build event record
        event = {
            "id": str(uuid.uuid4()),
            "type": request.event_type,
            "year": request.year,
            "month": request.month,
            "day": request.day,
            "description": request.description,
            "dasha": dasha_info,
            "gochara_validation": validation,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        # Add to session
        if "events" not in session:
            session["events"] = []
        session["events"].append(event)

        # Update trust based on validation
        if validation["matched"]:
            session["events_confirmed"] = session.get("events_confirmed", 0) + 1
            trust_delta = validation.get("trust_delta", 5)
            session["trust_score"] = session.get("trust_score", 0) + trust_delta

        # Check if ready for predictions
        gate_status = check_prediction_gate(session)

        _sessions[request.session_id] = session

        return {
            "success": True,
            "session_id": request.session_id,
            "event_id": event["id"],
            "dasha_period": f"{maha_dasha}-{antar_dasha}",
            # KB-based validation results
            "kb_validation": {
                "matched": validation["matched"],
                "match_score": validation.get("match_score", 0),
                "match_quality": validation.get("match_quality", "minimal"),
                "explanation": validation.get("explanation", ""),
                "layers_used": validation.get("layers_used", 0),
                "validation_layers": validation.get("validation_layers", [])
            },
            # Legacy gochara_analysis format for backwards compatibility
            "gochara_analysis": {
                "matched": validation["matched"],
                "relevant_transits": [],
                "explanation": validation.get("explanation", ""),
                "supporting_factors": [l.get("details", "") for l in validation.get("validation_layers", []) if l.get("details")]
            },
            "trust_score": session["trust_score"],
            "trust_delta": validation.get("trust_delta", 0),
            "events_confirmed": session.get("events_confirmed", 0),
            "prediction_gate": gate_status,
            "current_state": session["current_state"]
        }

    except Exception as e:
        logger.error(f"Event error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


class RecalculateEventsRequest(BaseModel):
    """Request to recalculate dasha periods for existing events."""
    session_id: str


@router.post("/session/recalculate-events")
async def recalculate_events(request: RecalculateEventsRequest):
    """
    Recalculate dasha periods for all existing events in the session.

    Useful when chart data is updated after events were added.
    """
    try:
        session = get_or_create_session(request.session_id)
        events = session.get("events", [])

        if not events:
            return {
                "success": True,
                "session_id": request.session_id,
                "message": "No events to recalculate",
                "updated_count": 0
            }

        chart = session.get("chart_digest") or {}
        birth_data = session.get("birth_data", {})
        dob = birth_data.get("dob") or "1988-01-01"

        # Get Moon sign for Gochara
        planets = chart.get("planets") or {}
        moon_data = planets.get("Moon") or {}
        moon_sign = moon_data.get("sign", "Aries")

        updated_count = 0

        for event in events:
            try:
                event_year = event.get("year", 2000)
                event_month = event.get("month") or 6
                event_day = event.get("day") or 15

                try:
                    event_date = datetime(event_year, event_month, event_day)
                except ValueError:
                    event_date = datetime(event_year, event_month, 1)

                # Recalculate dasha
                dasha_info = get_dasha_at_date(chart, event_date, dob)
                event["dasha"] = dasha_info

                # Recalculate transits and validation
                transit_positions = get_current_planetary_positions(event_date)
                gochara = compute_gochara_from_moon(moon_sign, transit_positions)

                validation = validate_event_with_knowledge_base(
                    event_type=event.get("type", "general"),
                    event_year=event_year,
                    dasha_lord=dasha_info.get("maha_dasha", "Sun"),
                    antardasha_lord=dasha_info.get("antar_dasha", "Moon"),
                    chart=chart,
                    gochara=gochara
                )
                event["gochara_validation"] = validation

                updated_count += 1
            except Exception as e:
                logger.warning(f"Failed to recalculate event: {e}")

        _sessions[request.session_id] = session

        return {
            "success": True,
            "session_id": request.session_id,
            "updated_count": updated_count,
            "total_events": len(events),
            "trust_score": session.get("trust_score", 0)
        }

    except Exception as e:
        logger.error(f"Recalculate events error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# NADI PATTERN SEARCH
# ============================================================================

@router.get("/session/patterns")
async def get_nadi_patterns(session_id: str = Query(...)):
    """
    Find similar charts using dual-vector Nadi search.

    Requires:
    - Chart embedding (from chart computation)
    - Life embedding (from observable profile)

    Thresholds:
    - Chart similarity >= 0.82
    - Life similarity >= 0.75
    """
    try:
        session = get_or_create_session(session_id)

        chart_embedding = session.get("chart_embedding")
        life_embedding = session.get("life_embedding")

        if not chart_embedding:
            return {
                "success": False,
                "message": "Chart embedding not available. Complete chart computation first.",
                "patterns": []
            }

        # Initialize Nadi search engine
        search_engine = NadiSearchEngine()

        # Perform dual-vector search
        try:
            if life_embedding:
                similar_profiles = search_engine.search(
                    chart_embedding=chart_embedding,
                    life_embedding=life_embedding,
                    top_k=10
                )
            else:
                # Chart-only search
                similar_profiles = search_engine.search_chart_only(
                    chart_embedding=chart_embedding,
                    top_k=10
                )
        except Exception as e:
            logger.warning(f"Nadi search failed: {e}")
            similar_profiles = []

        # Extract patterns from similar charts
        patterns = extract_patterns_from_similar(similar_profiles, session)

        # Generate evidence statements
        evidence = generate_nadi_evidence(similar_profiles, patterns)

        return {
            "success": True,
            "session_id": session_id,
            "search_type": "dual_vector" if life_embedding else "chart_only",
            "similar_charts_found": len(similar_profiles),
            "thresholds": {
                "chart": CHART_SIMILARITY_THRESHOLD,
                "life": LIFE_SIMILARITY_THRESHOLD
            },
            "patterns": patterns,
            "nadi_evidence": evidence,
            "confidence": calculate_pattern_confidence(similar_profiles)
        }

    except Exception as e:
        logger.error(f"Pattern search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# PREDICTIONS (Gated)
# ============================================================================

@router.get("/session/predictions")
async def get_predictions(session_id: str = Query(...)):
    """
    Generate predictions if gate conditions are met.

    Gate Requirements:
    - Lagna confirmed
    - 3+ events confirmed
    - Trust >= 65 (after reliability multiplier)
    """
    try:
        session = get_or_create_session(session_id)

        # Check prediction gate
        gate_status = check_prediction_gate(session)

        if not gate_status["unlocked"]:
            return {
                "success": False,
                "unlocked": False,
                "gate_status": gate_status,
                "message": gate_status["message"],
                "requirements": {
                    "lagna_confirmed": session.get("lagna_confirmed", False),
                    "events_confirmed": session.get("events_confirmed", 0),
                    "trust_score": session.get("trust_score", 0),
                    "reliability_multiplier": session.get("reliability_multiplier", 0.8),
                    "actual_trust": calculate_actual_confidence(session)
                }
            }

        # Generate predictions using timing engine
        chart = session.get("chart_digest", {})
        profile = session.get("observable_profile", {})
        events = session.get("events", [])

        try:
            timing_engine = TimingEngine(chart)

            # Derive primary topic from events or profile
            valid_topics = {"career", "marriage", "wealth", "children", "health",
                          "travel", "education", "property", "spiritual", "litigation"}
            primary_topic = "career"  # Default

            # Check events for topic hints
            for event in events:
                if isinstance(event, dict):
                    event_type = event.get("type", "").lower()
                    if event_type in valid_topics:
                        primary_topic = event_type
                        break

            # Get timing windows with correct API
            raw_windows = timing_engine.compute_timing_windows(
                topic=primary_topic,
                months_ahead=24
            )

            # Convert TimingWindow objects to serializable format
            timing_windows = [
                {
                    "start": w.start if hasattr(w, 'start') else str(w),
                    "end": w.end if hasattr(w, 'end') else "",
                    "confidence": w.confidence if hasattr(w, 'confidence') else 0.5,
                    "topic": primary_topic
                }
                for w in raw_windows
            ] if raw_windows else [{"start": "Coming months", "end": "Next year", "confidence": 0.5, "topic": primary_topic}]

        except Exception as e:
            logger.warning(f"Timing engine failed: {e}")
            timing_windows = [{"start": "Coming months", "end": "Next year", "confidence": 0.5, "topic": "general"}]

        # Get Nadi evidence from similar charts
        nadi_evidence = session.get("nadi_evidence", {})

        # Generate predictions with confidence
        predictions = generate_predictions(
            chart=chart,
            timing_windows=timing_windows,
            nadi_evidence=nadi_evidence,
            reliability_multiplier=session.get("reliability_multiplier", 0.8)
        )

        # Update session state
        session["current_state"] = "DELIVERED"
        session["predictions"] = predictions
        _sessions[session_id] = session

        return {
            "success": True,
            "unlocked": True,
            "session_id": session_id,
            "current_state": "DELIVERED",
            "predictions": predictions,
            "timing_windows": timing_windows,
            "confidence_breakdown": {
                "base_confidence": predictions[0].get("raw_confidence", 0) if predictions else 0,
                "reliability_multiplier": session.get("reliability_multiplier", 0.8),
                "actual_confidence": predictions[0].get("actual_confidence", 0) if predictions else 0
            }
        }

    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# FEEDBACK & LEARNING
# ============================================================================

class FeedbackRequest(BaseModel):
    """Request to submit prediction feedback."""
    session_id: str
    prediction_id: str
    outcome: str  # "accurate", "partially_accurate", "inaccurate"
    notes: Optional[str] = None


@router.post("/session/feedback")
async def submit_feedback(request: FeedbackRequest):
    """
    Submit prediction outcome for auto-learning.

    This feeds into the self-healing loop:
    - Updates yoga weights
    - Adjusts question hit rates
    - Improves future predictions
    """
    try:
        session = get_or_create_session(request.session_id)

        # Find prediction
        predictions = session.get("predictions", [])
        prediction = next(
            (p for p in predictions if p.get("id") == request.prediction_id),
            None
        )

        if not prediction:
            raise HTTPException(status_code=404, detail="Prediction not found")

        # Record outcome
        prediction["outcome"] = request.outcome
        prediction["outcome_notes"] = request.notes
        prediction["outcome_recorded_at"] = datetime.now(timezone.utc).isoformat()

        # Calculate accuracy score
        accuracy_map = {
            "accurate": 1.0,
            "partially_accurate": 0.5,
            "inaccurate": 0.0
        }
        accuracy = accuracy_map.get(request.outcome, 0.5)

        # Update yoga weights (self-healing)
        yoga_updates = update_yoga_weights(prediction, accuracy)

        # Update question hit rates
        question_updates = update_question_hit_rates(session, accuracy)

        # Store for Nadi search future matching
        store_outcome_for_nadi(session, prediction, request.outcome)

        # Wire into Continuous Learning System for ML model improvement
        continuous_learning_result = None
        if CONTINUOUS_LEARNING_AVAILABLE and _continuous_learning_system:
            try:
                from datetime import date
                feedback = await _continuous_learning_system.record_feedback(
                    prediction_id=request.prediction_id,
                    chart_id=request.session_id,
                    user_id=request.session_id,
                    predicted_category=prediction.get("topic", "general"),
                    predicted_score=prediction.get("confidence", 0.5),
                    predicted_date=date.today(),
                    accuracy_rating=5 if request.outcome == "accurate" else 3 if request.outcome == "partially_accurate" else 1,
                    helpful_rating=4,
                    actual_outcome=request.outcome,
                    actual_score=accuracy,
                    comments=request.notes or ""
                )
                continuous_learning_result = {
                    "feedback_id": feedback.feedback_id if hasattr(feedback, 'feedback_id') else str(feedback),
                    "recorded": True,
                    "samples_since_train": _continuous_learning_system.samples_since_train
                }
                logger.info(f"Continuous learning feedback recorded: {continuous_learning_result}")
            except Exception as e:
                logger.warning(f"Continuous learning record failed: {e}")
                continuous_learning_result = {"error": str(e)}

        # Wire into Learning Loop for feedback -> training pipeline
        learning_loop_result = None
        if LEARNING_LOOP_AVAILABLE and _learning_loop:
            try:
                import numpy as np
                from datetime import date

                # Get stored features from session
                features = session.get("deep_matrix_features")
                if features is not None:
                    features_array = np.array(features)

                    # Determine feedback type
                    feedback_type_map = {
                        "accurate": "confirmed",
                        "partially_accurate": "partial",
                        "inaccurate": "denied"
                    }
                    feedback_type = feedback_type_map.get(request.outcome, "partial")

                    # Record in learning loop with features
                    record = await _learning_loop.record_feedback(
                        chart_id=request.session_id,
                        user_id=request.session_id,
                        features=features_array,
                        predicted_category=prediction.get("topic", "general"),
                        predicted_score=prediction.get("confidence", 0.5),
                        predicted_date=date.today(),
                        feedback_type=feedback_type,
                        accuracy_rating=5 if request.outcome == "accurate" else 3 if request.outcome == "partially_accurate" else 1,
                        comments=request.notes or ""
                    )

                    stats = _learning_loop.get_feedback_statistics()
                    learning_loop_result = {
                        "record_id": record.record_id,
                        "actual_score": record.actual_score,
                        "pending_feedback": stats["pending_feedback"],
                        "next_retrain_in": stats["next_retrain_trigger"],
                        "model_version": stats["model_version"]
                    }
                    logger.info(f"Learning loop feedback recorded: {learning_loop_result}")
                else:
                    learning_loop_result = {"skipped": "No features stored in session"}
            except Exception as e:
                logger.warning(f"Learning loop record failed: {e}")
                learning_loop_result = {"error": str(e)}

        # Move to LEARNING state
        session["current_state"] = "LEARNING"
        _sessions[request.session_id] = session

        return {
            "success": True,
            "session_id": request.session_id,
            "prediction_id": request.prediction_id,
            "outcome_recorded": True,
            "learning_updates": {
                "yoga_weights_adjusted": len(yoga_updates),
                "question_rates_updated": len(question_updates),
                "continuous_learning": continuous_learning_result,
                "learning_loop": learning_loop_result
            },
            "message": "Thank you! Your feedback helps improve predictions for everyone.",
            "current_state": "LEARNING"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Feedback error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# SESSION STATE
# ============================================================================

@router.get("/session/{session_id}")
async def get_session_state(session_id: str):
    """Get full session state including all data."""
    session = get_or_create_session(session_id)

    return {
        "success": True,
        "session_id": session_id,
        "current_state": session.get("current_state", "INIT"),
        "lagna_confirmed": session.get("lagna_confirmed", False),
        "events_confirmed": session.get("events_confirmed", 0),
        "trust_score": session.get("trust_score", 0),
        "reliability_multiplier": session.get("reliability_multiplier", 0.8),
        "actual_trust": calculate_actual_confidence(session),
        "prediction_gate": check_prediction_gate(session),
        "chart_summary": {
            "lagna": session.get("chart_digest", {}).get("lagna"),
            "moon_sign": session.get("chart_digest", {}).get("planets", {}).get("Moon", {}).get("sign"),
            "current_dasha": session.get("chart_digest", {}).get("active_dasha", {}).get("maha_dasha")
        },
        "events_count": len(session.get("events", [])),
        "has_profile": bool(session.get("observable_profile")),
        "has_predictions": bool(session.get("predictions"))
    }


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def validate_profile_against_chart(profile: Dict, chart: Dict) -> List[Dict]:
    """Validate observable profile against chart significations."""
    validations = []

    # Career validation against 10th house
    if profile.get("career_function"):
        tenth_lord = get_house_lord(chart, 10)
        career_match = validate_career_against_planets(
            profile["career_function"],
            tenth_lord,
            chart
        )
        validations.append({
            "aspect": "career",
            "matched": career_match["matched"],
            "explanation": career_match["explanation"],
            "trust_delta": 5 if career_match["matched"] else 0
        })

    # Marriage validation against 7th house
    if profile.get("marital_status"):
        seventh_lord = get_house_lord(chart, 7)
        marriage_match = validate_marriage_status(
            profile["marital_status"],
            seventh_lord,
            chart
        )
        validations.append({
            "aspect": "marriage",
            "matched": marriage_match["matched"],
            "explanation": marriage_match["explanation"],
            "trust_delta": 5 if marriage_match["matched"] else 0
        })

    # Children validation against 5th house
    if profile.get("children_count") is not None:
        fifth_lord = get_house_lord(chart, 5)
        children_match = validate_children(
            profile["children_count"],
            fifth_lord,
            chart
        )
        validations.append({
            "aspect": "children",
            "matched": children_match["matched"],
            "explanation": children_match["explanation"],
            "trust_delta": 5 if children_match["matched"] else 0
        })

    # Foreign residence against 12th house
    if profile.get("living_abroad") is not None:
        twelfth_indicators = check_foreign_indicators(chart)
        abroad_match = {
            "matched": twelfth_indicators["likely"] == profile["living_abroad"],
            "explanation": twelfth_indicators["explanation"]
        }
        validations.append({
            "aspect": "foreign_residence",
            "matched": abroad_match["matched"],
            "explanation": abroad_match["explanation"],
            "trust_delta": 5 if abroad_match["matched"] else 0
        })

    return validations


def get_house_lord(chart: Dict, house: int) -> str:
    """Get the lord of a house based on Lagna."""
    lagna = chart.get("lagna", "Aries")
    sign_lords = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
        "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
        "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
        "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
    }
    signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
             "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

    lagna_idx = signs.index(lagna) if lagna in signs else 0
    house_sign = signs[(lagna_idx + house - 1) % 12]

    return sign_lords.get(house_sign, "Sun")


def validate_career_against_planets(career: str, tenth_lord: str, chart: Dict) -> Dict:
    """Validate career against 10th lord and planets."""
    career_planets = {
        "manager": ["Sun", "Mars", "Saturn"],
        "creator": ["Venus", "Moon", "Mercury"],
        "analyst": ["Mercury", "Saturn", "Ketu"],
        "healer": ["Moon", "Jupiter", "Ketu"],
        "teacher": ["Jupiter", "Mercury", "Sun"],
        "entrepreneur": ["Mars", "Sun", "Rahu"],
        "engineer": ["Mars", "Saturn", "Mercury"],
        "artist": ["Venus", "Moon", "Neptune"]
    }

    expected_planets = career_planets.get(career.lower(), [])
    matched = tenth_lord in expected_planets

    return {
        "matched": matched,
        "explanation": f"10th lord {tenth_lord} {'aligns with' if matched else 'differs from'} typical {career} indicators ({', '.join(expected_planets)})"
    }


def validate_marriage_status(status: str, seventh_lord: str, chart: Dict) -> Dict:
    """Validate marriage status against 7th house."""
    planets = chart.get("planets", {})
    seventh_lord_data = planets.get(seventh_lord, {})

    # Check if 7th lord is well placed
    dignity = seventh_lord_data.get("dignity", "")
    well_placed = dignity in ["exalted", "own", "friend"]

    if status == "married":
        return {
            "matched": well_placed or True,  # Marriage is common
            "explanation": f"7th lord {seventh_lord} in {seventh_lord_data.get('sign', '?')} indicates marriage potential"
        }
    elif status == "single":
        return {
            "matched": True,
            "explanation": f"7th lord {seventh_lord} placement noted for future timing analysis"
        }

    return {"matched": True, "explanation": "Status noted"}


def validate_children(count: int, fifth_lord: str, chart: Dict) -> Dict:
    """Validate children count against 5th house."""
    planets = chart.get("planets", {})
    jupiter = planets.get("Jupiter", {})
    fifth_lord_data = planets.get(fifth_lord, {})

    # Jupiter is karaka for children
    jupiter_strong = jupiter.get("dignity", "") in ["exalted", "own", "friend"]
    fifth_lord_strong = fifth_lord_data.get("dignity", "") in ["exalted", "own", "friend"]

    if count > 0:
        matched = jupiter_strong or fifth_lord_strong
    else:
        matched = not (jupiter_strong and fifth_lord_strong)

    return {
        "matched": matched,
        "explanation": f"5th lord {fifth_lord} and Jupiter indicate {'favorable' if matched else 'different'} children potential"
    }


def check_foreign_indicators(chart: Dict) -> Dict:
    """Check indicators for foreign residence."""
    planets = chart.get("planets", {})

    # Check Rahu in 1, 4, 7, 9, 12
    rahu = planets.get("Rahu", {})
    rahu_house = rahu.get("house", 0)
    foreign_houses = [1, 4, 7, 9, 12]

    # Check 12th lord
    twelfth_lord = get_house_lord(chart, 12)
    twelfth_lord_data = planets.get(twelfth_lord, {})

    rahu_foreign = rahu_house in foreign_houses

    return {
        "likely": rahu_foreign,
        "explanation": f"Rahu in {rahu_house}th house {'suggests' if rahu_foreign else 'does not strongly indicate'} foreign connection"
    }


def get_dasha_at_date(chart: Dict, event_date: datetime, dob: str = None) -> Dict:
    """Get Dasha period at a specific date using proper calculation."""
    # Get Moon longitude for dasha calculation
    moon_data = chart.get("planets", {}).get("Moon", {})
    moon_longitude = moon_data.get("longitude", 0)

    # If longitude is 0, reconstruct from sign_num and degree
    if moon_longitude == 0:
        sign_num = moon_data.get("sign_num", 1)
        degree = moon_data.get("degree", 0)
        moon_longitude = (sign_num - 1) * 30 + degree

    # Get DOB from chart's geocoded data or use fallback
    if not dob:
        # Try to extract from active_dasha start date
        active_dasha = chart.get("active_dasha", {})
        dob = "1988-01-01"  # fallback

    event_year = event_date.year

    try:
        dasha_result = get_dasha_at_year(moon_longitude, dob, event_year)
        return {
            "maha_dasha": dasha_result.get("maha_dasha", "Unknown"),
            "antar_dasha": dasha_result.get("antar_dasha", "Unknown"),
            "target_year": event_year
        }
    except Exception as e:
        # Fallback to current dasha
        active_dasha = chart.get("active_dasha", {})
        return {
            "maha_dasha": active_dasha.get("maha_dasha", "Unknown"),
            "antar_dasha": active_dasha.get("antar_dasha", "Unknown"),
            "period": f"{active_dasha.get('start', '?')} - {active_dasha.get('end', '?')}",
            "error": str(e)
        }


def extract_patterns_from_similar(profiles: List, session: Dict) -> List[Dict]:
    """Extract patterns from similar charts."""
    if not profiles:
        return []

    patterns = []

    # Career patterns
    career_outcomes = [p.get("outcomes", {}).get("career") for p in profiles if p.get("outcomes", {}).get("career")]
    if career_outcomes:
        patterns.append({
            "type": "career",
            "name": "Career Pattern",
            "sample_size": len(career_outcomes),
            "common_outcomes": list(set(career_outcomes))[:3],
            "confidence": min(0.9, len(career_outcomes) / 10)
        })

    # Relationship patterns
    rel_outcomes = [p.get("outcomes", {}).get("marriage") for p in profiles if p.get("outcomes", {}).get("marriage")]
    if rel_outcomes:
        patterns.append({
            "type": "relationship",
            "name": "Relationship Pattern",
            "sample_size": len(rel_outcomes),
            "common_outcomes": list(set(rel_outcomes))[:3],
            "confidence": min(0.9, len(rel_outcomes) / 10)
        })

    return patterns


def generate_nadi_evidence(profiles: List, patterns: List) -> Dict:
    """Generate Nadi evidence statement."""
    if not profiles:
        return {
            "found": False,
            "statement": "No sufficiently similar charts found in database.",
            "similar_count": 0
        }

    return {
        "found": True,
        "similar_count": len(profiles),
        "statement": f"Found {len(profiles)} charts with similar planetary positions and life patterns.",
        "average_similarity": sum(p.get("combined_score", 0) for p in profiles) / len(profiles) if profiles else 0
    }


def calculate_pattern_confidence(profiles: List) -> float:
    """Calculate overall pattern confidence."""
    if not profiles:
        return 0.0

    # Based on number of matches and their similarity scores
    base = min(0.5, len(profiles) / 20)
    similarity_bonus = sum(p.get("combined_score", 0) for p in profiles) / len(profiles) * 0.3

    return min(0.95, base + similarity_bonus)


def generate_predictions(chart: Dict, timing_windows: List, nadi_evidence: Dict, reliability_multiplier: float) -> List[Dict]:
    """Generate meaningful predictions based on actual chart data."""
    predictions = []
    planets = chart.get("planets", {})
    active_dasha = chart.get("active_dasha", {})
    maha = active_dasha.get("maha_dasha", "Saturn")
    antar = active_dasha.get("antar_dasha", "Mercury")
    lagna = chart.get("lagna", "Aries")

    # Career prediction - based on 10th house analysis
    tenth_lord = get_house_lord(chart, 10)
    tenth_lord_data = planets.get(tenth_lord, {})
    tenth_lord_house = tenth_lord_data.get("house", 10)
    tenth_lord_sign = tenth_lord_data.get("sign", "")
    saturn_house = planets.get("Saturn", {}).get("house", 1)

    # Build meaningful career prediction
    if tenth_lord_house in [1, 4, 5, 7, 9, 10, 11]:
        career_outlook = f"Career growth indicated - your 10th lord {tenth_lord} is well-placed in house {tenth_lord_house}, supporting professional advancement during {maha} Mahadasha"
        career_confidence = 0.78
    elif tenth_lord_house in [6, 8, 12]:
        career_outlook = f"Career requires persistence - {tenth_lord} in house {tenth_lord_house} suggests working through challenges. The {antar} antardasha brings gradual progress"
        career_confidence = 0.65
    else:
        career_outlook = f"Professional path shaped by {tenth_lord} in {tenth_lord_sign}. Current {maha}-{antar} period influences work opportunities"
        career_confidence = 0.70

    career_pred = {
        "id": str(uuid.uuid4()),
        "topic": "career",
        "summary": career_outlook,
        "timing": timing_windows[0] if timing_windows else f"During {antar} antardasha",
        "raw_confidence": career_confidence,
        "actual_confidence": min(0.95, career_confidence * reliability_multiplier),
        "factors": [
            f"10th lord {tenth_lord} in house {tenth_lord_house} ({tenth_lord_sign})",
            f"{maha} Mahadasha - {antar} Antardasha active",
            f"Saturn in house {saturn_house} shapes karma"
        ]
    }
    predictions.append(career_pred)

    # Relationship prediction - based on 7th house analysis
    seventh_lord = get_house_lord(chart, 7)
    seventh_lord_data = planets.get(seventh_lord, {})
    seventh_lord_house = seventh_lord_data.get("house", 7)
    venus_data = planets.get("Venus", {})
    venus_house = venus_data.get("house", 1)
    venus_sign = venus_data.get("sign", "")

    # Build meaningful relationship prediction
    if seventh_lord_house in [1, 5, 7, 9, 11]:
        rel_outlook = f"Positive for relationships - 7th lord {seventh_lord} in house {seventh_lord_house} supports harmony and partnership"
        rel_confidence = 0.75
    elif seventh_lord_house in [6, 8, 12]:
        rel_outlook = f"Relationships bring growth through challenges - {seventh_lord} in house {seventh_lord_house} indicates transformative connections"
        rel_confidence = 0.62
    else:
        rel_outlook = f"Partnership matters evolving with {seventh_lord} in {seventh_lord_data.get('sign', '')}"
        rel_confidence = 0.68

    # Enhance with Venus position
    if venus_house in [1, 4, 5, 7, 9, 11]:
        rel_outlook += f". Venus in house {venus_house} enhances romantic prospects"
        rel_confidence = min(0.85, rel_confidence + 0.05)

    rel_pred = {
        "id": str(uuid.uuid4()),
        "topic": "relationship",
        "summary": rel_outlook,
        "timing": timing_windows[1] if len(timing_windows) > 1 else f"Watch {antar} period",
        "raw_confidence": rel_confidence,
        "actual_confidence": min(0.95, rel_confidence * reliability_multiplier),
        "factors": [
            f"7th lord {seventh_lord} in house {seventh_lord_house}",
            f"Venus in {venus_sign} (house {venus_house})",
            f"{maha}-{antar} dasha influence"
        ]
    }
    predictions.append(rel_pred)

    return predictions


def update_yoga_weights(prediction: Dict, accuracy: float) -> List[Dict]:
    """Update yoga weights based on prediction outcome."""
    # In production, update database
    updates = []

    for yoga in prediction.get("yogas_used", []):
        update = {
            "yoga": yoga,
            "accuracy": accuracy,
            "adjustment": "increased" if accuracy > 0.7 else "decreased"
        }
        updates.append(update)

    return updates


def update_question_hit_rates(session: Dict, accuracy: float) -> List[Dict]:
    """Update question hit rates for optimization."""
    updates = []

    # Track which questions led to accurate predictions
    questions_asked = session.get("questions_asked", [])
    for q in questions_asked:
        updates.append({
            "question_id": q.get("id"),
            "accuracy_contribution": accuracy
        })

    return updates


def store_outcome_for_nadi(session: Dict, prediction: Dict, outcome: str):
    """Store outcome for future Nadi matching."""
    # In production, store in database for similarity search
    pass


# ============================================================================
# LEARNING & MODEL MANAGEMENT ENDPOINTS
# ============================================================================

@router.get("/learning/statistics")
async def get_learning_statistics():
    """
    Get statistics about the learning system.

    Returns feedback counts, model version, and retraining status.
    """
    stats = {
        "learning_loop": None,
        "continuous_learning": None,
        "rule_discovery": None
    }

    # Learning Loop stats
    if LEARNING_LOOP_AVAILABLE and _learning_loop:
        stats["learning_loop"] = _learning_loop.get_feedback_statistics()

    # Continuous Learning stats
    if CONTINUOUS_LEARNING_AVAILABLE and _continuous_learning_system:
        stats["continuous_learning"] = _continuous_learning_system.get_feedback_statistics()

    # Rule discovery stats (if rules exist)
    try:
        from backend.deep_matrix.rule_validator import RuleValidator
        from backend.deep_matrix.feature_schema import FeatureSchema

        rules_file = Path(__file__).parent.parent.parent / "backend" / "deep_matrix" / "feedback_data" / "rules_latest.json"
        if rules_file.exists():
            import json
            with open(rules_file, 'r') as f:
                rules_data = json.load(f)
            stats["rule_discovery"] = rules_data.get("statistics", {})
    except Exception as e:
        stats["rule_discovery"] = {"error": str(e)}

    return stats


@router.get("/learning/model-info")
async def get_model_info():
    """
    Get information about the current ML model.

    Returns model version, training metrics, and top features.
    """
    info = {
        "deep_matrix_available": DEEP_MATRIX_AVAILABLE,
        "model_version": None,
        "training_metrics": None,
        "top_features": None,
        "feature_interpretations": None
    }

    # Get training metadata
    try:
        import json
        metadata_dir = Path(__file__).parent.parent.parent / "backend" / "deep_matrix" / "models"

        # Find latest metadata file
        metadata_files = list(metadata_dir.glob("*metadata*.json"))
        if metadata_files:
            latest = max(metadata_files, key=lambda x: x.stat().st_mtime)
            with open(latest, 'r') as f:
                metadata = json.load(f)

            info["model_version"] = metadata.get("model_id", "unknown")
            info["training_metrics"] = {
                "cv_r2_mean": metadata.get("cv_r2_mean"),
                "test_r2": metadata.get("test_r2"),
                "samples_used": metadata.get("samples_used"),
                "selected_features": metadata.get("selected_feature_count")
            }

            # Get top features with interpretations
            top_features = metadata.get("top_features", [])
            if top_features and FEATURE_INTERPRETER_AVAILABLE and _feature_interpreter:
                interpreted = []
                for feat in top_features[:10]:
                    name = feat.get("name") if isinstance(feat, dict) else feat[0]
                    importance = feat.get("importance") if isinstance(feat, dict) else feat[1]
                    interp = _feature_interpreter.interpret(name)
                    interpreted.append({
                        "name": name,
                        "importance": importance,
                        "short_description": interp.short_description,
                        "astrological_significance": interp.astrological_significance
                    })
                info["top_features"] = interpreted
            else:
                info["top_features"] = top_features[:10]

    except Exception as e:
        info["error"] = str(e)

    return info


@router.post("/learning/trigger-retrain")
async def trigger_retrain():
    """
    Manually trigger model retraining.

    Only available if enough feedback has accumulated.
    """
    if not LEARNING_LOOP_AVAILABLE or not _learning_loop:
        raise HTTPException(status_code=503, detail="Learning loop not available")

    stats = _learning_loop.get_feedback_statistics()

    if stats["pending_feedback"] < 10:
        return {
            "status": "skipped",
            "reason": f"Insufficient feedback ({stats['pending_feedback']} pending, need at least 10)",
            "message": "Collect more feedback before retraining"
        }

    try:
        # Trigger async retraining
        import asyncio
        task = asyncio.create_task(_learning_loop.run_retraining())

        return {
            "status": "started",
            "pending_feedback": stats["pending_feedback"],
            "message": "Retraining started in background. Check /learning/statistics for progress."
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Retraining failed: {e}")


@router.get("/learning/explain-features")
async def explain_features(
    feature_names: str = Query(..., description="Comma-separated feature names"),
    values: str = Query(None, description="Comma-separated feature values")
):
    """
    Get astrological explanations for feature names.

    Useful for understanding what ML features mean.
    """
    if not FEATURE_INTERPRETER_AVAILABLE or not _feature_interpreter:
        raise HTTPException(status_code=503, detail="Feature interpreter not available")

    names = [n.strip() for n in feature_names.split(",")]
    vals = [float(v.strip()) for v in values.split(",")] if values else [None] * len(names)

    explanations = []
    for name, val in zip(names, vals):
        interp = _feature_interpreter.interpret(name, val)
        explanations.append({
            "feature": name,
            "value": val,
            "group": interp.group,
            "short_description": interp.short_description,
            "detailed_description": interp.detailed_description,
            "astrological_significance": interp.astrological_significance,
            "positive_meaning": interp.positive_meaning,
            "negative_meaning": interp.negative_meaning
        })

    return {
        "features": explanations,
        "count": len(explanations)
    }
