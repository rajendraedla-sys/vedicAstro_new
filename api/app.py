"""
FastAPI Application

Main application factory and setup for the JyotishAI API.
"""

from typing import Optional
from contextlib import asynccontextmanager
from datetime import datetime, timezone
import logging
import asyncio
import sys
import os

# Add backend directory to path for proper imports
_backend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'backend')
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from fastapi import FastAPI, Request, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi

from .config import APIConfig, get_config


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Application state
class AppState:
    """Application state container."""

    def __init__(self):
        self.config: Optional[APIConfig] = None
        self.startup_time: Optional[datetime] = None
        self.request_count: int = 0


app_state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    app_state.config = get_config()
    app_state.startup_time = datetime.now(timezone.utc)
    logger.info(f"JyotishAI API starting up...")
    logger.info(f"Debug mode: {app_state.config.debug}")

    yield

    # Shutdown
    logger.info("JyotishAI API shutting down...")


def create_app(config: Optional[APIConfig] = None) -> FastAPI:
    """
    Create and configure the FastAPI application.

    Args:
        config: Optional configuration override

    Returns:
        Configured FastAPI application
    """
    if config is None:
        config = get_config()

    app = FastAPI(
        title=config.api_title,
        description=config.api_description,
        version=config.api_version,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json"
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_credentials=config.cors_allow_credentials,
        allow_methods=config.cors_allow_methods,
        allow_headers=config.cors_allow_headers
    )

    # Add request logging middleware
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        if config.log_requests:
            app_state.request_count += 1
            logger.info(f"Request: {request.method} {request.url.path}")

        response = await call_next(request)
        return response

    # Add exception handlers
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "message": exc.detail,
                    "code": exc.status_code
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled exception: {exc}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "message": "Internal server error",
                    "code": 500
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        )

    # Register routes
    _register_routes(app)

    # Custom OpenAPI schema
    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema

        openapi_schema = get_openapi(
            title=config.api_title,
            version=config.api_version,
            description=config.api_description,
            routes=app.routes
        )

        openapi_schema["info"]["x-logo"] = {
            "url": "https://example.com/logo.png"
        }

        app.openapi_schema = openapi_schema
        return app.openapi_schema

    app.openapi = custom_openapi

    return app


async def _handle_oracle_websocket(websocket: WebSocket):
    """Handle Oracle streaming WebSocket with full AI analysis using real backend agents."""
    await websocket.accept()
    trust_score = 10
    confirmed_events = []

    # Import backend agents
    socratic_declaration = None
    generate_prediction = None
    generate_socratic_probes = None
    detect_active_indicators = None

    try:
        from backend.agents import (
            socratic_declaration,
            generate_prediction,
            generate_socratic_probes,
            detect_active_indicators
        )
        logger.info("Successfully imported backend agents for Oracle")
    except ImportError as e:
        logger.warning(f"Could not import agents: {e}")

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type", "confirm")
            session_id = data.get("session_id")

            if not session_id:
                await websocket.send_json({
                    "type": "error",
                    "content": "Session ID required"
                })
                continue

            # Get chart data from session storage
            chart_digest = None

            # Try shared chart sessions
            try:
                from .routes.chart import get_chart_session
                chart_session = get_chart_session(session_id)
                if chart_session and chart_session.get("chart_digest"):
                    chart_digest = chart_session["chart_digest"]
            except ImportError:
                pass

            # Try nadi sessions
            if not chart_digest:
                try:
                    from .routes.nadi_session import _sessions as nadi_sessions
                    if session_id in nadi_sessions:
                        nadi_session = nadi_sessions[session_id]
                        if nadi_session.get("chart_digest"):
                            chart_digest = nadi_session["chart_digest"]
                            # Get trust score and events from nadi session
                            trust_score = nadi_session.get("trust_score", 10)
                            events = nadi_session.get("events", [])
                            confirmed_events = [{"type": e.get("type"), "year": e.get("year")} for e in events]
                except ImportError:
                    pass

            if not chart_digest:
                await websocket.send_json({
                    "type": "declaration",
                    "content": "I need your birth chart to begin. Please enter your birth details first.",
                    "final": True
                })
                continue

            # Use AI agents for deep analysis
            if msg_type == "confirm":
                answer = data.get("answer", "")
                context = {
                    "trust_score": trust_score,
                    "answer": answer,
                    "confirmed_events": confirmed_events
                }

                # Detect if user is asking a question instead of confirming
                answer_lower = answer.lower().strip() if answer else ""
                is_question = (
                    answer_lower.endswith("?") or
                    answer_lower.startswith(("when", "how", "what", "why", "where", "which", "will", "can", "should", "is", "are", "do", "does", "tell", "predict")) or
                    any(phrase in answer_lower for phrase in [
                        "tell me", "predict", "forecast", "my future", "get job", "get married",
                        "career", "marriage", "money", "health", "child", "travel", "abroad",
                        "job", "work", "promotion", "salary", "business"
                    ])
                )

                logger.info(f"Oracle received: '{answer}' | is_question={is_question}")

                # If user is asking a question, answer it instead of generating a declaration
                if is_question and answer:
                    logger.info(f"Processing as QUESTION: {answer}")
                    try:
                        answer_response = await _answer_user_question(
                            chart_digest, answer, trust_score, confirmed_events
                        )
                        logger.info(f"Question answered successfully, length={len(answer_response)}")
                        await websocket.send_json({"type": "answer", "content": "", "final": False})
                        for word in answer_response.split():
                            await websocket.send_json({"type": "token", "content": word + " "})
                            await asyncio.sleep(0.02)
                        await websocket.send_json({"type": "answer", "content": answer_response, "final": True})
                        await websocket.send_json({"type": "trust_update", "score": trust_score})
                        continue  # Skip normal declaration flow
                    except Exception as e:
                        logger.error(f"Question answering error: {e}", exc_info=True)
                        # Send error message to user instead of falling through
                        await websocket.send_json({
                            "type": "answer",
                            "content": f"Based on your chart, I'm analyzing your question about '{answer}'. Your current {chart_digest.get('active_dasha', {}).get('maha_dasha', 'Saturn')}-{chart_digest.get('active_dasha', {}).get('antar_dasha', 'Mercury')} dasha period influences the timing of events. Please rephrase your question for more specific insights.",
                            "final": True
                        })
                        continue

                # Update trust based on response (for confirmations)
                if answer and not is_question:
                    positive = any(w in answer_lower for w in ["yes", "true", "correct", "right", "absolutely", "partially"])
                    trust_delta = 12 if positive else 4
                    trust_score = min(100, trust_score + trust_delta)
                    await websocket.send_json({"type": "trust_update", "score": trust_score})

                    # Update nadi session if exists
                    try:
                        from .routes.nadi_session import _sessions as nadi_sessions
                        if session_id in nadi_sessions:
                            nadi_sessions[session_id]["trust_score"] = trust_score
                    except:
                        pass

                # Use real AI-powered socratic declaration
                if socratic_declaration:
                    try:
                        await websocket.send_json({"type": "declaration", "content": "", "final": False})
                        async for token in socratic_declaration(chart_digest, context):
                            await websocket.send_json({"type": "token", "content": token})
                            await asyncio.sleep(0.01)
                        await websocket.send_json({"type": "declaration", "content": "", "final": True})
                    except Exception as e:
                        logger.error(f"Socratic declaration error: {e}")
                        # Fallback
                        declaration = await _generate_deep_declaration(chart_digest, context)
                        await websocket.send_json({"type": "declaration", "content": "", "final": False})
                        for word in declaration.split():
                            await websocket.send_json({"type": "token", "content": word + " "})
                            await asyncio.sleep(0.02)
                        await websocket.send_json({"type": "declaration", "content": "", "final": True})
                else:
                    # Fallback to enhanced local analysis
                    declaration = await _generate_deep_declaration(chart_digest, context)
                    await websocket.send_json({"type": "declaration", "content": "", "final": False})
                    for word in declaration.split():
                        await websocket.send_json({"type": "token", "content": word + " "})
                        await asyncio.sleep(0.02)
                    await websocket.send_json({"type": "declaration", "content": "", "final": True})

                await websocket.send_json({"type": "trust_update", "score": trust_score})

            elif msg_type == "predict":
                # Generate prediction if trust threshold met
                if trust_score >= 65:
                    if generate_prediction:
                        try:
                            prediction = await generate_prediction(chart_digest, {}, trust_score)
                            await websocket.send_json({"type": "prediction", "data": prediction})
                        except Exception as e:
                            logger.error(f"Prediction error: {e}")
                            prediction = _generate_local_prediction(chart_digest, trust_score)
                            await websocket.send_json({"type": "prediction", "data": prediction})
                    else:
                        prediction = _generate_local_prediction(chart_digest, trust_score)
                        await websocket.send_json({"type": "prediction", "data": prediction})
                else:
                    await websocket.send_json({
                        "type": "prediction",
                        "data": {
                            "blocked": True,
                            "statement": f"Trust score {trust_score}/65 - continue verification to unlock predictions"
                        }
                    })

            elif msg_type == "probe":
                # Generate probes for specific life areas
                if generate_socratic_probes:
                    try:
                        focus_domains = data.get("focus_domains", [])
                        probe_count = data.get("probe_count", 3)
                        probes = await generate_socratic_probes(chart_digest, context, focus_domains, probe_count)
                        await websocket.send_json({"type": "probes", "probes": probes})
                    except Exception as e:
                        logger.error(f"Probe generation error: {e}")
                        await websocket.send_json({"type": "probes", "probes": []})

            elif msg_type == "question" or msg_type == "ask":
                # Handle user's free-form questions
                user_question = data.get("question", data.get("content", ""))
                if user_question:
                    try:
                        # Generate answer using chart context
                        answer_response = await _answer_user_question(
                            chart_digest, user_question, trust_score, confirmed_events
                        )
                        # Stream the answer
                        await websocket.send_json({"type": "answer", "content": "", "final": False})
                        for word in answer_response.split():
                            await websocket.send_json({"type": "token", "content": word + " "})
                            await asyncio.sleep(0.02)
                        await websocket.send_json({"type": "answer", "content": answer_response, "final": True})
                    except Exception as e:
                        logger.error(f"Question answering error: {e}")
                        await websocket.send_json({
                            "type": "answer",
                            "content": f"I couldn't process your question. Please try rephrasing it.",
                            "final": True
                        })

    except WebSocketDisconnect:
        logger.info("Oracle WebSocket disconnected")
    except Exception as e:
        logger.error(f"Oracle WebSocket error: {e}")
        try:
            await websocket.send_json({"type": "error", "content": str(e)})
        except:
            pass


async def _answer_user_question(chart_digest: dict, question: str, trust_score: float, confirmed_events: list) -> str:
    """
    Answer user's free-form questions using chart data and AI.
    Questions like "when can I get job", "will I get married", etc.

    Uses ASTROLOGICAL REASONING ENGINE for proper Vedic analysis,
    then LLM for narrative formatting.
    """
    try:
        from backend.knowledge_base import build_chart_context_for_agent
        from backend.openai_client import get_openai_client, DEFAULT_MODEL
        from backend.astro_reasoning_engine import get_astrological_reasoning
    except ImportError:
        try:
            from backend.chart_service import build_rule_based_prediction
            # Fallback to old system if reasoning engine not available
            logger.warning("Reasoning engine not available, using simple rules")
        except ImportError:
            return _generate_question_fallback(chart_digest, question)

    # Detect question topic
    question_lower = question.lower()
    topic = "general"
    if any(w in question_lower for w in ["job", "career", "work", "promotion", "business", "profession"]):
        topic = "career"
    elif any(w in question_lower for w in ["marriage", "marry", "spouse", "wife", "husband", "relationship", "love"]):
        topic = "marriage"
    elif any(w in question_lower for w in ["money", "wealth", "finance", "income", "salary", "rich"]):
        topic = "wealth"
    elif any(w in question_lower for w in ["health", "illness", "disease", "body", "sick"]):
        topic = "health"
    elif any(w in question_lower for w in ["child", "children", "baby", "pregnant", "son", "daughter"]):
        topic = "children"
    elif any(w in question_lower for w in ["travel", "abroad", "foreign", "visa", "immigration", "relocat", "settl"]):
        topic = "travel"
    elif any(w in question_lower for w in ["education", "study", "exam", "degree", "college", "university"]):
        topic = "education"
    elif any(w in question_lower for w in ["property", "house", "land", "home", "real estate"]):
        topic = "property"

    # STEP 1: Use Knowledge-Enriched Reasoning Engine (proper Vedic analysis + extracted rules)
    try:
        # Try enriched reasoning first (uses 16k+ extracted rules)
        from backend.knowledge_enriched_reasoning import get_enriched_reasoning
        reasoning = get_enriched_reasoning(chart_digest, topic, question)
        enrichment_count = len(reasoning.get('knowledge_enrichments', []))
        logger.info(f"Enriched reasoning: topic={topic}, confidence={reasoning['confidence']}, assessment={reasoning['assessment']}, enrichments={enrichment_count}")
    except ImportError:
        # Fallback to base reasoning
        reasoning = get_astrological_reasoning(chart_digest, topic, question)
        logger.info(f"Base reasoning: topic={topic}, confidence={reasoning['confidence']}, assessment={reasoning['assessment']}")
    except Exception as e:
        logger.error(f"Reasoning engine failed: {e}, falling back to simple rules")
        from backend.chart_service import build_rule_based_prediction
        rule_prediction = build_rule_based_prediction(chart_digest, topic)
        reasoning = {
            "assessment": rule_prediction.get("assessment", "mixed"),
            "confidence": rule_prediction.get("confidence", 50),
            "timing": f"AD ends {rule_prediction.get('timing', {}).get('antar_end', '')}",
            "narrative": "",
            "reasoning_steps": []
        }

    # Extract key information from reasoning engine
    confidence = reasoning.get("confidence", 50)
    assessment = reasoning.get("assessment", "mixed")
    timing_str = reasoning.get("timing", "")
    reasoning_steps = reasoning.get("reasoning_steps", [])
    narrative = reasoning.get("narrative", "")
    current_dasha = reasoning.get("current_dasha", chart_digest.get("active_dasha", {}).get("full_period", ""))

    # Get timing from chart
    dasha = chart_digest.get("active_dasha", {})
    antar_end = dasha.get("antar_end", "")
    prat_end = dasha.get("prat_end", "")
    antar_days = dasha.get("antar_days_remaining", 0)
    prat_days = dasha.get("prat_days_remaining", 0)

    # Build reasoning summary from steps
    positive_steps = [s for s in reasoning_steps if s.get("impact") == "supports"]
    negative_steps = [s for s in reasoning_steps if s.get("impact") == "opposes"]

    # Get knowledge enrichments (from 16k+ extracted rules)
    enrichments = reasoning.get('knowledge_enrichments', [])
    classical_texts = []
    dasha_karakas = []

    for e in enrichments:
        if e.get('type') == 'planet_effect':
            classical_texts.append(f"{e['planet']} in {e['house']}th: {e['effect'][:80]}")
        elif e.get('type') == 'dasha_karaka':
            dasha_karakas.append(f"{e['planet']}: {', '.join(e.get('karakas', [])[:3])}")

    classical_section = ""
    if classical_texts:
        classical_section = f"""
CLASSICAL TEXT REFERENCES:
{chr(10).join(f'- {t}' for t in classical_texts[:3])}
"""

    karaka_section = ""
    if dasha_karakas:
        karaka_section = f"""
DASHA LORD KARAKAS:
{chr(10).join(f'- {k}' for k in dasha_karakas)}
"""

    reasoning_summary = f"""
## ASTROLOGICAL REASONING (COMPUTED USING PVR METHODOLOGY + CLASSICAL TEXTS)
Topic: {topic.upper()}
Lagna: {reasoning.get('lagna', chart_digest.get('lagna', 'Unknown'))}
Current Dasha: {current_dasha}
Overall Assessment: {assessment.upper()} ({confidence:.0f}% confidence)

Timing:
- Pratyantardasha ends: {prat_end} ({prat_days} days remaining) - immediate trigger
- Antardasha ends: {antar_end} ({antar_days} days remaining) - broader window

SUPPORTING FACTORS ({len(positive_steps)} found):
{chr(10).join(f'- {s["rule"]}: {s["result"]}' for s in positive_steps[:5]) if positive_steps else '- None identified'}

CHALLENGES ({len(negative_steps)} found):
{chr(10).join(f'- {s["rule"]}: {s["result"]}' for s in negative_steps[:3]) if negative_steps else '- None identified'}
{classical_section}{karaka_section}
KEY REASONING CHAIN:
{chr(10).join(f'{i+1}. {s["condition"]} => {s["result"]}' for i, s in enumerate(reasoning_steps[:6]))}
"""

    client = get_openai_client()
    chart_context = build_chart_context_for_agent(chart_digest)

    # STEP 2: Use LLM ONLY for narrative formatting, NOT for logical reasoning
    prompt = f"""You are a Vedic astrologer presenting your analysis to the user.

## USER'S QUESTION
"{question}"

{reasoning_summary}

## YOUR TASK
Present the ASTROLOGICAL REASONING above as a clear, conversational response.

RULES:
1. MUST state the confidence: "{confidence:.0f}% confidence"
2. MUST mention the assessment: "{assessment}"
3. MUST include specific timing: PAD ends {prat_end}, AD ends {antar_end}
4. MUST reference the key reasoning factors (dasha placement, aspects, etc.)
5. Keep response 4-6 sentences
6. Be specific about WHY (e.g., "Mercury placed in 10th house activates career")
7. DO NOT invent planets or positions not in the analysis

NEVER invent planetary positions. Use ONLY the data provided."""

    logger.info(f"Reasoning engine analysis: topic={topic}, confidence={confidence}, assessment={assessment}, steps={len(reasoning_steps)}")
    try:
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_completion_tokens=400,
            temperature=0.4  # Lower temperature for consistent, factual output
        )
        answer = response.choices[0].message.content.strip()
        logger.info(f"LLM formatted response received: {len(answer)} chars")
        return answer
    except Exception as e:
        logger.error(f"LLM error formatting answer: {e}", exc_info=True)
        # Fallback: Return the reasoning narrative directly
        if narrative:
            return narrative
        return f"Based on {current_dasha} dasha analysis for {topic}: {assessment} outlook with {confidence:.0f}% confidence. Timing: {timing_str}."


def _generate_question_fallback(chart_digest: dict, question: str, topic: str = "general") -> str:
    """Generate a chart-specific fallback answer when LLM is unavailable."""
    active_dasha = chart_digest.get("active_dasha", {})
    maha = active_dasha.get("maha_dasha", "Saturn")
    antar = active_dasha.get("antar_dasha", "Mercury")
    prat = active_dasha.get("pratyantardasha", "")
    antar_end = active_dasha.get("antar_end", "")
    prat_end = active_dasha.get("prat_end", "")
    full_period = active_dasha.get("full_period", f"{maha}-{antar}")
    planets = chart_digest.get("planets", {})
    lagna = chart_digest.get("lagna", "Unknown")

    # Get relevant planet positions for the topic
    jupiter_house = planets.get("Jupiter", {}).get("house", 1)
    saturn_house = planets.get("Saturn", {}).get("house", 1)

    if topic == "career" or any(w in question.lower() for w in ["job", "career", "work", "promotion"]):
        return f"Based on your {lagna} lagna chart with {full_period} dasha running: Career opportunities strengthen when the 10th house lord is activated. Saturn in house {saturn_house} indicates discipline in work matters. Jupiter in house {jupiter_house} brings expansion. Current pratyantardasha ends {prat_end}, antardasha ends {antar_end}. Watch for developments around these transition points."

    elif topic == "marriage" or any(w in question.lower() for w in ["marriage", "marry", "spouse"]):
        return f"For marriage timing with your {lagna} lagna: The 7th house and Venus (house {planets.get('Venus', {}).get('house', 7)}) are crucial. Your {full_period} dasha influences relationships. Marriage prospects improve when dasha lords connect to the 7th house or Venus. Pratyantardasha ends {prat_end}, antardasha ends {antar_end} - key timing periods."

    elif topic == "wealth" or any(w in question.lower() for w in ["money", "wealth", "finance"]):
        return f"Wealth indications for {lagna} lagna with {maha} Mahadasha: The 2nd and 11th houses govern income. Jupiter in house {jupiter_house} influences financial growth. Current period {full_period} affects accumulation. Pratyantardasha ends {prat_end}, antardasha ends {antar_end}."

    elif any(w in question.lower() for w in ["when"]):
        return f"Timing analysis for your {lagna} chart: Current period {full_period}. Pratyantardasha ({prat}) ends {prat_end} - watch for immediate triggers. Antardasha ({antar}) ends {antar_end} - broader timing window. Events manifest when dasha lords activate relevant houses and transits align."

    else:
        return f"Analyzing your {lagna} lagna chart with {full_period}: Your question relates to matters governed by specific houses and their lords. Pratyantardasha ends {prat_end}, antardasha ends {antar_end}. Jupiter in house {jupiter_house} and Saturn in house {saturn_house} shape major themes."


def _generate_rule_based_answer(rule_prediction: dict, question: str, topic: str) -> str:
    """
    Generate a human-readable answer directly from rule-based prediction data.
    Used when LLM is unavailable.
    """
    timing = rule_prediction.get("timing", {})
    confidence = rule_prediction.get("confidence", 50)
    assessment = rule_prediction.get("assessment", "mixed")
    dasha_alignment = rule_prediction.get("dasha_alignment", [])
    transit_triggers = rule_prediction.get("transit_triggers", [])
    reasoning_factors = rule_prediction.get("reasoning_factors", [])

    full_period = timing.get("current_period", "Unknown")
    antar_end = timing.get("antar_end", "")
    prat_end = timing.get("prat_end", "")
    antar_days = timing.get("antar_days_remaining", 0)
    prat_days = timing.get("prat_days_remaining", 0)

    # Count positive and negative factors
    positive_count = len([f for f in reasoning_factors if f.get("impact") == "positive"])
    negative_count = len([f for f in reasoning_factors if f.get("impact") == "negative"])

    # Build response based on assessment
    if assessment == "favorable":
        outlook = "The outlook is positive"
    elif assessment == "challenging":
        outlook = "There are some challenges to navigate"
    else:
        outlook = "The picture is mixed"

    # Build timing statement
    if antar_days > 180:
        timing_note = f"The current antardasha continues until {antar_end}"
    elif antar_days > 0:
        timing_note = f"Note that antardasha changes in {antar_days} days ({antar_end})"
    else:
        timing_note = f"Watch for changes around {prat_end}"

    # Build factor summary
    if positive_count > 0 and dasha_alignment:
        alignment_detail = dasha_alignment[0].get("significance", "dasha alignment supports this area")
        factors_note = f"Key supporting factor: {alignment_detail}."
    elif negative_count > positive_count:
        factors_note = "Some caution is advised during this period."
    else:
        factors_note = "Continue efforts while being mindful of timing."

    # Construct the answer
    answer = f"Regarding your question about {topic}: {outlook} with {confidence:.0f}% confidence based on {positive_count} supporting factors. "
    answer += f"You're currently running {full_period}. {timing_note}. {factors_note}"

    # Add transit info if available
    favorable_transits = [t for t in transit_triggers if t.get("is_favorable")]
    if favorable_transits:
        planet = favorable_transits[0].get("planet", "Jupiter")
        house = favorable_transits[0].get("house_from_moon", 0)
        answer += f" {planet} transiting {house}th from Moon supports progress."

    return answer


async def _generate_deep_declaration(chart_digest: dict, context: dict) -> str:
    """Generate meaningful Nadi-style declarations with testable statements."""
    lagna = chart_digest.get("lagna", "Unknown")
    planets = chart_digest.get("planets", {})
    active_dasha = chart_digest.get("active_dasha", {})
    yogas = chart_digest.get("yogas", [])
    trust_score = context.get("trust_score", 0)
    answer = context.get("answer", "")
    events = context.get("confirmed_events", [])
    turn = len(events) + (1 if answer else 0)

    # Planet data
    moon = planets.get("Moon", {})
    sun = planets.get("Sun", {})
    mars = planets.get("Mars", {})
    jupiter = planets.get("Jupiter", {})
    saturn = planets.get("Saturn", {})
    venus = planets.get("Venus", {})
    rahu = planets.get("Rahu", {})
    ketu = planets.get("Ketu", {})
    mercury = planets.get("Mercury", {})

    maha = active_dasha.get("maha_dasha", "Sun")
    antar = active_dasha.get("antar_dasha", "Moon")

    # Get house positions
    sun_house = sun.get("house", 1)
    moon_house = moon.get("house", 1)
    mars_house = mars.get("house", 1)
    saturn_house = saturn.get("house", 1)
    jupiter_house = jupiter.get("house", 1)
    venus_house = venus.get("house", 1)
    rahu_house = rahu.get("house", 1)

    # Derive meaningful statements based on actual planetary positions
    statements = []

    # Father relationship (Sun + 9th house)
    if sun_house in [6, 8, 12]:
        statements.append(("Your relationship with your father has been challenging or distant. There may have been early separation or differences.", "father"))
    elif sun_house == 9 or sun_house == 10:
        statements.append(("Your father has been influential in shaping your career or values. He may be in a respectable position.", "father"))

    # Mother relationship (Moon + 4th house)
    if moon_house in [6, 8, 12]:
        statements.append(("Your mother's health or your emotional connection with her has faced difficulties.", "mother"))
    elif moon_house == 4 or moon_house == 1:
        statements.append(("You have a strong bond with your mother. She has been a source of emotional support.", "mother"))

    # Siblings (Mars + 3rd house)
    if mars_house == 3:
        statements.append(("You likely have younger siblings, and there's competition or dynamic energy in that relationship.", "siblings"))
    elif mars_house in [6, 8, 12]:
        statements.append(("Relationships with siblings may involve conflicts or distance.", "siblings"))

    # Career pattern (10th lord + Saturn)
    tenth_lord = _get_house_lord(lagna, 10)
    if saturn_house == 10 or tenth_lord == "Saturn":
        statements.append(("Your career involves slow but steady progress. Recognition comes after sustained effort, often after age 30-35.", "career"))
    if jupiter_house == 10 or tenth_lord == "Jupiter":
        statements.append(("You're suited for teaching, consulting, finance, or advisory roles. Wisdom and guidance are part of your work.", "career"))
    if mercury.get("house") == 10 or tenth_lord == "Mercury":
        statements.append(("Communication, writing, technology, or business skills define your profession.", "career"))

    # Marriage timing (Venus + 7th house)
    seventh_lord = _get_house_lord(lagna, 7)
    if venus_house in [1, 7] or seventh_lord == "Venus":
        statements.append(("Marriage or significant partnership likely came or will come at a natural time, possibly in your mid-to-late twenties.", "marriage"))
    if saturn_house == 7 or (saturn_house in [1, 4, 7, 10] and seventh_lord == "Saturn"):
        statements.append(("Marriage may have been delayed or involved someone older or more mature. Commitment is taken seriously.", "marriage"))
    if rahu_house == 7:
        statements.append(("Your spouse may be from a different background, or unconventional circumstances surrounded your partnership.", "marriage"))

    # Wealth pattern (2nd house, 11th house)
    if jupiter_house in [2, 11] or jupiter_house == 5:
        statements.append(("You have potential for accumulating wealth, especially through wisdom-based or advisory work.", "wealth"))
    if saturn_house in [2, 11]:
        statements.append(("Wealth comes through hard work and persistence. Financial stability improves with age.", "wealth"))

    # Current dasha effects
    dasha_statements = {
        "Saturn": "This period demands patience. Delays are possible but outcomes are lasting.",
        "Jupiter": "Expansion, learning, and positive developments are favored now.",
        "Mars": "Energy is high but watch for conflicts. Good for taking initiative.",
        "Venus": "Relationships, creativity, and comfort improve. Good for marriage or artistic pursuits.",
        "Mercury": "Communication, business, and intellectual pursuits are highlighted.",
        "Moon": "Emotional changes, travel, and public dealings are prominent.",
        "Sun": "Authority, career recognition, and father-related matters come to focus.",
        "Rahu": "Unconventional opportunities arise. Foreign connections or technology may feature.",
        "Ketu": "Spiritual growth, letting go of past patterns, and introspection are themes."
    }

    if not answer:
        # First interaction - make specific testable statements
        if statements:
            main_statement = statements[0]
            declaration = f"{main_statement[0]}\n\n"

            if len(statements) > 1:
                declaration += f"Additionally, {statements[1][0].lower()}\n\n"

            # Add dasha context
            declaration += f"Currently in {maha}-{antar} period: {dasha_statements.get(maha, 'Significant changes are underway.')}\n\n"
            declaration += "Is this accurate for your life?"
        else:
            # Fallback with general but meaningful observation
            declaration = f"With {lagna} lagna, you approach life with "
            lagna_traits = {
                "Aries": "initiative and courage, but may be impatient",
                "Taurus": "steadiness and desire for security",
                "Gemini": "curiosity and versatility in your interests",
                "Cancer": "emotional depth and attachment to home/family",
                "Leo": "confidence and desire for recognition",
                "Virgo": "analytical mind and attention to detail",
                "Libra": "balance-seeking nature and relationship focus",
                "Scorpio": "intensity and transformative experiences",
                "Sagittarius": "optimism and love for learning/travel",
                "Capricorn": "ambition and practical approach to goals",
                "Aquarius": "independent thinking and humanitarian ideals",
                "Pisces": "intuition and spiritual sensitivity"
            }
            declaration += f"{lagna_traits.get(lagna, 'distinctive qualities')}.\n\n"
            declaration += f"Your current {maha}-{antar} dasha brings: {dasha_statements.get(maha, 'transformation')}\n\n"
            declaration += "Does this match your experience?"

    else:
        positive = any(w in answer.lower() for w in ["yes", "true", "correct", "right", "absolutely", "accurate"])

        if positive:
            trust_score = context.get("trust_score", 10)

            # Move to next layer of analysis
            if trust_score < 30:
                # Ask about specific life event for validation
                declaration = "Good. Now let me verify timing.\n\n"
                declaration += "Think of a major event in your life - job change, marriage, child's birth, property purchase, or health issue.\n\n"
                declaration += "In which year did this happen? This helps me confirm the chart's accuracy for predictions."

            elif trust_score < 50:
                # Analyze dasha patterns
                declaration = f"The {maha} mahadasha you're in began around {active_dasha.get('start', 'recently')}.\n\n"
                declaration += f"During this period: {dasha_statements.get(maha, 'Changes are unfolding.')}\n\n"

                # Make prediction based on antardasha
                declaration += f"In the current {antar} sub-period, "
                if antar in ["Jupiter", "Venus"]:
                    declaration += "favorable developments in relationships or finances are indicated."
                elif antar in ["Saturn", "Rahu"]:
                    declaration += "challenges may arise but lead to eventual growth."
                elif antar in ["Mars", "Sun"]:
                    declaration += "energy and initiative bring results, but manage conflicts."
                else:
                    declaration += "steady progress continues."

                declaration += "\n\nShall I focus on career, relationships, health, or finances?"

            else:
                # Ready for predictions
                declaration = "Your chart accuracy is established.\n\n"
                declaration += "I can now offer specific predictions.\n\n"
                declaration += "Which area concerns you most: career growth, marriage/relationships, health, wealth, or children?"

        else:
            # User said no - ask for correction
            declaration = "I appreciate your honesty.\n\n"
            declaration += "Please tell me:\n"
            declaration += "1. Your profession or main work\n"
            declaration += "2. Your marital status and approximate marriage year if applicable\n"
            declaration += "3. One significant event from the past 5 years\n\n"
            declaration += "This helps me understand where the chart's expression differs from textbook interpretations."

    return declaration


def _get_house_lord(lagna: str, house: int) -> str:
    """Get the lord of a house based on lagna."""
    signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
             "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    lords = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
        "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
        "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
    }
    try:
        lagna_idx = signs.index(lagna)
        house_sign = signs[(lagna_idx + house - 1) % 12]
        return lords.get(house_sign, "Unknown")
    except:
        return "Unknown"


def _generate_local_prediction(chart_digest: dict, trust_score: float) -> dict:
    """Generate a prediction locally without AI."""
    planets = chart_digest.get("planets", {})
    active_dasha = chart_digest.get("active_dasha", {})
    lagna = chart_digest.get("lagna", "Unknown")

    maha = active_dasha.get("maha_dasha", "Sun")
    antar = active_dasha.get("antar_dasha", "Moon")

    # Determine prediction focus based on dasha lords
    career_planets = ["Sun", "Saturn", "Mercury"]
    relationship_planets = ["Venus", "Moon", "Jupiter"]

    if maha in career_planets or antar in career_planets:
        topic = "career"
        statement = f"The {maha}-{antar} period activates career themes. Professional developments and authority matters come into focus."
    elif maha in relationship_planets or antar in relationship_planets:
        topic = "relationship"
        statement = f"The {maha}-{antar} period brings relationship matters to the forefront. Connections and partnerships are highlighted."
    else:
        topic = "general"
        statement = f"The {maha}-{antar} dasha period brings transformation and growth opportunities."

    return {
        "id": f"pred_{datetime.now().timestamp()}",
        "topic": topic,
        "statement": statement,
        "confidence_score": min(85, 50 + trust_score * 0.5),
        "timing": {
            "start": active_dasha.get("antar_start", "Current"),
            "end": active_dasha.get("antar_end", "Ongoing")
        },
        "yogas": [y.get("name") for y in chart_digest.get("yogas", [])[:2]],
        "citations": [
            {"text": "BPHS", "principle": f"{maha} dasha lord activation"}
        ]
    }


async def _handle_chat_websocket(websocket: WebSocket):
    """Handle Chat WebSocket for unified orchestrator."""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            session_id = data.get("session_id")

            # Simple echo response for now
            await websocket.send_json({
                "type": "token",
                "content": f"Received: {message}"
            })
            await websocket.send_json({
                "type": "done",
                "session_id": session_id
            })

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"Chat WebSocket error: {e}")


def _register_routes(app: FastAPI):
    """Register all API routes."""
    # Import and include routers
    from .routes.predictions import router as predictions_router
    from .routes.research import router as research_router
    from .routes.chart import router as chart_router
    from .routes.frontend import router as frontend_router
    from .routes.nadi_session import router as nadi_router
    from .routes.horoscope import router as horoscope_router

    app.include_router(predictions_router)
    app.include_router(research_router)
    app.include_router(chart_router)
    app.include_router(frontend_router)
    app.include_router(nadi_router)
    app.include_router(horoscope_router)

    # Deep Matrix ML routes
    try:
        from backend.deep_matrix.event_api import router as event_router
        from .routes.deep_matrix import router as deep_matrix_router
        app.include_router(event_router)
        app.include_router(deep_matrix_router)
        logger.info("Deep Matrix routes registered successfully")
    except ImportError as e:
        logger.warning(f"Deep Matrix routes not available: {e}")

    # Intelligent Feedback routes
    try:
        from .routes.intelligent_feedback import router as intelligent_feedback_router
        app.include_router(intelligent_feedback_router)
        logger.info("Intelligent Feedback routes registered successfully")
    except ImportError as e:
        logger.warning(f"Intelligent Feedback routes not available: {e}")

    @app.get("/", tags=["Root"])
    async def root():
        """Root endpoint with API information."""
        return {
            "name": "JyotishAI API",
            "version": get_config().api_version,
            "description": "Vedic Astrology Prediction API",
            "docs": "/docs",
            "health": "/health"
        }

    @app.get("/health", tags=["Health"])
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "uptime_seconds": _get_uptime_seconds(),
            "request_count": app_state.request_count
        }

    @app.get("/info", tags=["Info"])
    async def api_info():
        """Get API information and capabilities."""
        return {
            "name": "JyotishAI API",
            "version": get_config().api_version,
            "capabilities": {
                "prediction_topics": [
                    "career", "relationship", "wealth",
                    "health", "education", "spiritual",
                    "children", "travel", "timing", "general"
                ],
                "output_formats": ["json", "markdown", "html", "plain"],
                "features": [
                    "single_topic_prediction",
                    "multi_topic_prediction",
                    "chart_analysis",
                    "famous_chart_comparison",
                    "classical_text_search",
                    "research_integration"
                ]
            },
            "endpoints": {
                "prediction": "/api/v1/predict",
                "research": "/api/v1/research",
                "charts": "/api/v1/charts"
            }
        }

    # WebSocket endpoints for Oracle streaming
    @app.websocket("/session/stream")
    async def session_stream(websocket: WebSocket):
        await _handle_oracle_websocket(websocket)

    @app.websocket("/ws/session/stream")
    async def ws_session_stream(websocket: WebSocket):
        await _handle_oracle_websocket(websocket)

    @app.websocket("/ws/chat")
    async def ws_chat(websocket: WebSocket):
        await _handle_chat_websocket(websocket)

    @app.get("/api/v1/topics", tags=["Reference"])
    async def list_topics():
        """List available prediction topics."""
        return {
            "topics": [
                {
                    "id": "career",
                    "name": "Career & Profession",
                    "description": "Professional success, work environment, career growth",
                    "key_houses": [1, 2, 6, 10, 11],
                    "key_planets": ["Sun", "Saturn", "Mercury", "Jupiter"]
                },
                {
                    "id": "relationship",
                    "name": "Relationships & Marriage",
                    "description": "Marriage, partnerships, romantic relationships",
                    "key_houses": [1, 5, 7, 8, 12],
                    "key_planets": ["Venus", "Jupiter", "Moon", "Mars"]
                },
                {
                    "id": "wealth",
                    "name": "Wealth & Finance",
                    "description": "Financial matters, prosperity, wealth accumulation",
                    "key_houses": [1, 2, 5, 9, 11],
                    "key_planets": ["Jupiter", "Venus", "Mercury", "Moon"]
                },
                {
                    "id": "health",
                    "name": "Health & Vitality",
                    "description": "Physical and mental health, vitality",
                    "key_houses": [1, 6, 8, 12],
                    "key_planets": ["Sun", "Moon", "Mars", "Saturn"]
                },
                {
                    "id": "education",
                    "name": "Education & Learning",
                    "description": "Academic success, learning, knowledge",
                    "key_houses": [2, 4, 5, 9],
                    "key_planets": ["Mercury", "Jupiter", "Moon"]
                },
                {
                    "id": "spiritual",
                    "name": "Spiritual Growth",
                    "description": "Spirituality, moksha, inner development",
                    "key_houses": [5, 8, 9, 12],
                    "key_planets": ["Jupiter", "Ketu", "Moon", "Sun"]
                },
                {
                    "id": "timing",
                    "name": "Timing Analysis",
                    "description": "Dasha periods, transits, event timing",
                    "key_houses": "All",
                    "key_planets": "All"
                }
            ]
        }


def _get_uptime_seconds() -> float:
    """Get application uptime in seconds."""
    if app_state.startup_time is None:
        return 0.0

    delta = datetime.now(timezone.utc) - app_state.startup_time
    return delta.total_seconds()


# Default app instance
app = create_app()
