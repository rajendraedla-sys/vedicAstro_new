"""
LangGraph State Machine for Nadi Astrology Session

Implements the 10-state session workflow:
INIT -> COMPUTING -> LAGNA_VERIFY -> OBSERVING -> VALIDATING -> RESEARCHING -> PREDICTING -> DELIVERED -> LEARNING

With conditional routing for RECTIFYING state on Lagna mismatch.
"""

from typing import Dict, Literal, Optional, List
from datetime import datetime, timezone
import asyncio

try:
    from langgraph.graph import StateGraph, END
    from langgraph.checkpoint.memory import MemorySaver
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False
    StateGraph = None
    END = None
    MemorySaver = None

try:
    from .session_state import (
        SessionState,
        create_initial_state,
        transition_state,
        check_prediction_gate,
        is_valid_transition,
        calculate_actual_confidence
    )
    from .nodes.lagna_verify import lagna_verify_node, process_lagna_response
except ImportError:
    from session_state import (
        SessionState,
        create_initial_state,
        transition_state,
        check_prediction_gate,
        is_valid_transition,
        calculate_actual_confidence
    )
    from nodes.lagna_verify import lagna_verify_node, process_lagna_response


# ============================================================================
# NODE IMPLEMENTATIONS
# ============================================================================

async def init_node(state: Dict) -> Dict:
    """
    INIT: Initialize session with birth data.

    Sets up initial state, validates input data.
    """
    return {
        "current_state": "COMPUTING",
        "messages": [{
            "type": "init_complete",
            "role": "system",
            "content": "Session initialized. Computing birth chart...",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }


async def compute_node(state: Dict) -> Dict:
    """
    COMPUTING: Compute full birth chart with Phase 1 modules.

    Computes D-1, D-9, Special Lagnas, Karakas, and Gochara.
    """
    try:
        from .chart_service import compute_enhanced_chart
    except ImportError:
        from chart_service import compute_enhanced_chart

    birth_date = state.get("birth_date", "")
    birth_time = state.get("birth_time", "")
    birth_place = state.get("birth_place", "")

    if not all([birth_date, birth_time, birth_place]):
        return {
            "errors": state.get("errors", []) + ["Missing birth data"],
            "current_state": "INIT",
            "messages": [{
                "type": "error",
                "content": "Birth date, time, and place are required."
            }]
        }

    try:
        # Compute enhanced chart with all Phase 1 modules
        chart = compute_enhanced_chart(
            dob=birth_date,
            tob=birth_time,
            pob=birth_place,
            ayanamsha=state.get("ayanamsha", "Lahiri"),
            include_transits=True
        )

        return {
            "chart_digest": chart,
            "d9_positions": chart.get("navamsa", {}).get("positions"),
            "special_lagnas": chart.get("special_lagnas"),
            "karakas": chart.get("jaimini_karakas"),
            "gochara": chart.get("gochara"),
            "current_state": "LAGNA_VERIFY",
            "messages": [{
                "type": "chart_computed",
                "role": "system",
                "content": f"Chart computed. Lagna: {chart.get('lagna', 'Unknown')}",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }

    except Exception as e:
        return {
            "errors": state.get("errors", []) + [str(e)],
            "last_error": str(e),
            "current_state": "INIT",
            "messages": [{
                "type": "error",
                "content": f"Chart computation failed: {str(e)}"
            }]
        }


async def observe_node(state: Dict) -> Dict:
    """
    OBSERVING: Socratic questioning to build observable profile.

    Gathers information about career, family, significant events.
    """
    profile = state.get("observable_profile", {})
    events_confirmed = state.get("events_confirmed", 0)

    # Generate next question based on what's missing
    next_question = None

    if not profile.get("career_function"):
        next_question = {
            "id": "career_function",
            "question": "What is your primary occupation or professional role?",
            "type": "career",
            "required": True
        }
    elif not profile.get("marital_status"):
        next_question = {
            "id": "marital_status",
            "question": "What is your current marital status?",
            "type": "personal",
            "options": ["Single", "Married", "Divorced", "Widowed", "In a relationship"]
        }
    elif events_confirmed < 1:
        next_question = {
            "id": "significant_event",
            "question": "Can you share a significant life event (career change, marriage, health, etc.) and when it happened?",
            "type": "event",
            "required": True
        }

    if next_question:
        return {
            "pending_questions": [next_question],
            "current_state": "OBSERVING",
            "messages": [{
                "type": "question",
                "role": "assistant",
                "content": next_question["question"],
                "question_data": next_question,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }

    # Profile sufficiently complete - move to VALIDATING
    return {
        "current_state": "VALIDATING",
        "messages": [{
            "type": "observation_complete",
            "role": "system",
            "content": "Observable profile gathered. Proceeding to validation.",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }


async def rectify_node(state: Dict) -> Dict:
    """
    RECTIFYING: Birth time rectification when Lagna doesn't match.

    Uses Tattva method, event-based rectification, and KP sublord analysis.
    """
    chart = state.get("chart_digest", {})
    current_lagna = chart.get("lagna", "")
    lagna_degree = chart.get("lagna_degree", 15)

    # Generate rectification candidates
    # This is a simplified version - full implementation would use multiple methods
    candidates = []

    # Check adjacent signs if near boundary
    birth_time = state.get("birth_time", "12:00")
    time_parts = birth_time.split(":")
    hour = int(time_parts[0])
    minute = int(time_parts[1]) if len(time_parts) > 1 else 0

    # Generate candidates at +/- 10, 20, 30 minutes
    for delta in [-30, -20, -10, 10, 20, 30]:
        new_minute = minute + delta
        new_hour = hour

        if new_minute < 0:
            new_minute += 60
            new_hour -= 1
        elif new_minute >= 60:
            new_minute -= 60
            new_hour += 1

        if 0 <= new_hour < 24:
            candidates.append({
                "time": f"{new_hour:02d}:{new_minute:02d}",
                "delta_minutes": delta,
                "method": "boundary_search"
            })

    return {
        "rectification_candidates": candidates,
        "current_state": "COMPUTING",  # Re-compute with new time
        "messages": [{
            "type": "rectification",
            "role": "assistant",
            "content": f"The physical description doesn't match {current_lagna} Lagna well. Let me try a slightly different birth time to find a better match.",
            "candidates": candidates[:3],
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }


async def validate_node(state: Dict) -> Dict:
    """
    VALIDATING: Cross-validate chart with confirmed events.

    Checks if dasha periods align with life events.
    Gate: trust >= 65%, events >= 3, lagna confirmed.
    """
    trust_score = state.get("trust_score", 0)
    reliability_multiplier = state.get("reliability_multiplier", 0.7)
    actual_confidence = trust_score * reliability_multiplier
    events_confirmed = state.get("events_confirmed", 0)
    lagna_confirmed = state.get("lagna_confirmed", False)
    validation_mismatches = state.get("validation_mismatches", 0)

    # Check gate conditions
    gate_status = {
        "trust_met": actual_confidence >= 65,
        "events_met": events_confirmed >= 3,
        "lagna_met": lagna_confirmed,
        "actual_confidence": round(actual_confidence, 1),
        "events_confirmed": events_confirmed
    }

    all_conditions_met = all([gate_status["trust_met"], gate_status["events_met"], gate_status["lagna_met"]])

    if all_conditions_met:
        return {
            "current_state": "RESEARCHING",
            "messages": [{
                "type": "validation_passed",
                "role": "system",
                "content": "Validation complete. Chart accuracy confirmed. Proceeding to research phase.",
                "gate_status": gate_status,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }

    # Check if too many mismatches suggest rectification
    if validation_mismatches >= 3:
        return {
            "current_state": "RECTIFYING",
            "messages": [{
                "type": "validation_failed",
                "role": "assistant",
                "content": "Multiple event mismatches detected. The birth time may need adjustment.",
                "gate_status": gate_status,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }

    # Need more validation - ask for another event
    return {
        "current_state": "VALIDATING",
        "pending_questions": [{
            "id": f"event_{events_confirmed + 1}",
            "question": "Can you share another significant life event with its approximate date?",
            "type": "event_validation"
        }],
        "messages": [{
            "type": "need_more_validation",
            "role": "assistant",
            "content": f"I need a bit more validation. Current confidence: {actual_confidence:.0f}%. Events confirmed: {events_confirmed}.",
            "gate_status": gate_status,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }


async def research_node(state: Dict) -> Dict:
    """
    RESEARCHING: Pattern matching and classical reference lookup.

    Finds similar charts and gathers Nadi evidence.
    """
    # In full implementation, this would call pattern_matching_agent
    # For now, return placeholder

    chart = state.get("chart_digest", {})
    yogas = chart.get("yogas", [])

    research_brief = {
        "nadi_evidence": {
            "statement": "Based on classical principles and your chart configuration.",
            "sample_size": 0,
            "confidence": "moderate"
        },
        "similar_count": 0,
        "classical_references": [
            {"text": "Brihat Parashara Hora Shastra", "principle": "Dasha timing"}
        ],
        "yoga_analysis": [
            {"yoga": y.get("name"), "significance": y.get("strength")}
            for y in yogas[:5]
        ]
    }

    return {
        "research_brief": research_brief,
        "current_state": "PREDICTING",
        "messages": [{
            "type": "research_complete",
            "role": "system",
            "content": "Research phase complete. Generating predictions.",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }


async def predict_node(state: Dict) -> Dict:
    """
    PREDICTING: Generate timing-precise predictions.

    Combines 6-layer timing with research findings.
    """
    chart = state.get("chart_digest", {})
    research_brief = state.get("research_brief", {})
    timing_windows = state.get("timing_windows", [])

    # Generate prediction based on active dasha and transits
    active_dasha = chart.get("active_dasha", {})
    gochara = state.get("gochara", {})

    prediction = {
        "id": f"pred_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}",
        "topic": state.get("prediction_topic", "general"),
        "statement": f"During your current {active_dasha.get('maha_dasha', 'Unknown')}-{active_dasha.get('antar_dasha', 'Unknown')} period...",
        "timing_window": timing_windows[0] if timing_windows else None,
        "confidence": state.get("actual_confidence", 70),
        "supporting_factors": [],
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    return {
        "predictions": state.get("predictions", []) + [prediction],
        "current_state": "DELIVERED",
        "messages": [{
            "type": "prediction",
            "role": "assistant",
            "content": prediction["statement"],
            "prediction": prediction,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }


async def deliver_node(state: Dict) -> Dict:
    """
    DELIVERED: Present predictions to user.

    Handles follow-up questions like "Why do you believe this?"
    """
    predictions = state.get("predictions", [])

    return {
        "delivered_predictions": predictions,
        "current_state": "DELIVERED",
        "messages": [{
            "type": "delivered",
            "role": "assistant",
            "content": "I've shared my analysis. Feel free to ask 'Why do you believe this?' for any prediction, or ask about specific life areas.",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }


async def learn_node(state: Dict) -> Dict:
    """
    LEARNING: Process feedback and update weights.

    Handles confirmation/rejection of predictions.
    """
    # In full implementation, this would update yoga_weights and question_hit_rates

    return {
        "current_state": "DELIVERED",
        "messages": [{
            "type": "learning_complete",
            "role": "system",
            "content": "Feedback recorded. Thank you for helping improve predictions.",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }


# ============================================================================
# ROUTING FUNCTIONS
# ============================================================================

def route_after_lagna_verify(state: Dict) -> Literal["observe", "rectify"]:
    """Route based on Lagna verification result."""
    if state.get("lagna_mismatch"):
        return "rectify"
    return "observe"


def route_after_observe(state: Dict) -> Literal["validate", "continue"]:
    """Route when observation profile is complete enough."""
    profile = state.get("observable_profile", {})

    has_career = bool(profile.get("career_function"))
    has_family = bool(profile.get("marital_status") or profile.get("family_descriptors"))
    has_event = state.get("events_confirmed", 0) >= 1

    if has_career and (has_family or has_event):
        return "validate"
    return "continue"


def route_after_validate(state: Dict) -> Literal["research", "rectify", "continue"]:
    """Route based on validation gate conditions."""
    trust = state.get("trust_score", 0)
    reliability = state.get("reliability_multiplier", 0.8)
    actual_trust = trust * reliability
    events = state.get("events_confirmed", 0)
    lagna_ok = state.get("lagna_confirmed", False)

    # Check gate: trust >= 65 AND events >= 3 AND lagna confirmed
    if actual_trust >= 65 and events >= 3 and lagna_ok:
        return "research"

    # Check if too many mismatches suggest rectification
    if state.get("validation_mismatches", 0) >= 3:
        return "rectify"

    return "continue"


def route_after_predict(state: Dict) -> Literal["end", "research"]:
    """Route based on user interaction with prediction."""
    messages = state.get("messages", [])
    if not messages:
        return "end"

    last_message = messages[-1]

    # Check if user asked "Why?"
    if last_message.get("type") == "research_request":
        return "research"

    return "end"


# ============================================================================
# STATE GRAPH BUILDER
# ============================================================================

def build_session_graph():
    """
    Build the complete 10-state session graph.

    Returns:
        Compiled StateGraph with checkpointer
    """
    if not LANGGRAPH_AVAILABLE:
        raise ImportError("LangGraph is not installed. Install with: pip install langgraph")

    workflow = StateGraph(dict)  # Use dict for flexibility

    # Add all nodes
    workflow.add_node("init", init_node)
    workflow.add_node("compute", compute_node)
    workflow.add_node("lagna_verify", lagna_verify_node)
    workflow.add_node("observe", observe_node)
    workflow.add_node("rectify", rectify_node)
    workflow.add_node("validate", validate_node)
    workflow.add_node("research", research_node)
    workflow.add_node("predict", predict_node)
    workflow.add_node("deliver", deliver_node)
    workflow.add_node("learn", learn_node)

    # Set entry point
    workflow.set_entry_point("init")

    # INIT -> COMPUTE (always)
    workflow.add_edge("init", "compute")

    # COMPUTE -> LAGNA_VERIFY (always)
    workflow.add_edge("compute", "lagna_verify")

    # LAGNA_VERIFY -> OBSERVING or RECTIFYING
    workflow.add_conditional_edges(
        "lagna_verify",
        route_after_lagna_verify,
        {
            "observe": "observe",
            "rectify": "rectify"
        }
    )

    # OBSERVING -> VALIDATING or continue observing
    workflow.add_conditional_edges(
        "observe",
        route_after_observe,
        {
            "validate": "validate",
            "continue": "observe"
        }
    )

    # RECTIFYING -> re-COMPUTE with new time
    workflow.add_edge("rectify", "compute")

    # VALIDATING -> RESEARCHING or RECTIFYING or continue
    workflow.add_conditional_edges(
        "validate",
        route_after_validate,
        {
            "research": "research",
            "rectify": "rectify",
            "continue": "validate"
        }
    )

    # RESEARCHING -> PREDICTING
    workflow.add_edge("research", "predict")

    # PREDICTING -> DELIVERED
    workflow.add_edge("predict", "deliver")

    # DELIVERED -> END or back to RESEARCH
    workflow.add_conditional_edges(
        "deliver",
        route_after_predict,
        {
            "end": END,
            "research": "research"
        }
    )

    # LEARNING -> DELIVERED
    workflow.add_edge("learn", "deliver")

    # Compile with memory checkpointer
    checkpointer = MemorySaver()
    return workflow.compile(checkpointer=checkpointer)


# ============================================================================
# SESSION RUNNER
# ============================================================================

class SessionRunner:
    """
    High-level interface for running Nadi sessions.
    """

    def __init__(self):
        self.graph = None
        self._initialized = False

    def initialize(self):
        """Initialize the session graph."""
        if not self._initialized:
            self.graph = build_session_graph()
            self._initialized = True

    async def start_session(
        self,
        session_id: str,
        user_id: int,
        birth_date: str,
        birth_time: str,
        birth_place: str,
        reliability_source: str = "user_provided"
    ) -> Dict:
        """
        Start a new Nadi session.

        Args:
            session_id: Unique session identifier
            user_id: User ID
            birth_date: Date of birth (YYYY-MM-DD)
            birth_time: Time of birth (HH:MM)
            birth_place: Place of birth
            reliability_source: Source of birth data

        Returns:
            Initial state after INIT node
        """
        self.initialize()

        initial_state = create_initial_state(
            session_id=session_id,
            user_id=user_id,
            birth_date=birth_date,
            birth_time=birth_time,
            birth_place=birth_place,
            reliability_source=reliability_source
        )

        config = {"configurable": {"thread_id": session_id}}
        result = await self.graph.ainvoke(initial_state, config)

        return result

    async def process_response(
        self,
        session_id: str,
        user_response: Dict
    ) -> Dict:
        """
        Process user response and advance state machine.

        Args:
            session_id: Session identifier
            user_response: User's response data

        Returns:
            Updated state after processing
        """
        self.initialize()

        config = {"configurable": {"thread_id": session_id}}

        # Get current state
        state = self.graph.get_state(config)

        # Add user response to state
        state.values["user_responses"] = state.values.get("user_responses", []) + [user_response]

        # Process based on current state
        current_state = state.values.get("current_state", "INIT")

        if current_state == "LAGNA_VERIFY" and "lagna_responses" in user_response:
            # Process Lagna verification responses
            result = await process_lagna_response(state.values, user_response["lagna_responses"])
            state.values.update(result)

        # Continue graph execution
        result = await self.graph.ainvoke(state.values, config)

        return result

    def get_session_state(self, session_id: str) -> Optional[Dict]:
        """Get current state for a session."""
        if not self._initialized:
            return None

        config = {"configurable": {"thread_id": session_id}}
        state = self.graph.get_state(config)

        return state.values if state else None


# Global session runner instance
session_runner = SessionRunner()
