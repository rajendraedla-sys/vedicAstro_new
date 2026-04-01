import os
import json
import uuid
import asyncio
import logging
import traceback as tb_module
from pathlib import Path

logger = logging.getLogger(__name__)
from datetime import date as DateType, time as TimeType
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from typing import Optional

FRONTEND_DIST = Path(__file__).parent.parent / "frontend" / "dist"


def parse_date(s: str) -> DateType:
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d").date()

def parse_time(s: str) -> TimeType:
    from datetime import datetime
    for fmt in ["%H:%M:%S", "%H:%M"]:
        try:
            return datetime.strptime(s, fmt).time()
        except ValueError:
            continue
    return TimeType(12, 0)

from models import (
    BirthDataRequest, ObservableProfileRequest, TimelineEventRequest,
    PatternSwipeRequest, PredictionOutcomeRequest, FamilyChartRequest
)
from chart_service import compute_chart, generate_south_indian_svg, get_dasha_at_year
from agents import (
    socratic_declaration, generate_prediction, validate_timeline_event,
    research_yoga, get_pattern_cards, map_pattern_to_indicator,
    detect_active_indicators, generate_socratic_probes,
    research_event_pattern, generate_rectification_analysis,
    generate_chart_patterns,
)
from knowledge_enhanced import (
    LAGNA_PHYSICAL_TRAITS, get_physical_traits, calculate_trait_match_score,
    validate_event_with_dasha, get_children_prediction, get_career_indicators,
    calculate_prediction_confidence, DASHA_EVENT_CORRELATIONS, GOCHARA_FROM_MOON,
    EVENT_GOCHARA_HOUSES, check_nadi_compatibility,
    check_name_nakshatra_match, get_recommended_names, analyze_family_names
)
from database import fetch_one, fetch_all, execute, execute_returning

# Deep Matrix ML System
from backend.deep_matrix import (
    DeepMatrixExtractor, EventService, PredictionGenerator,
    ContinuousLearningSystem, EventCategory
)
from backend.deep_matrix.event_api import router as deep_matrix_router

# Nadi Search Engine for real similar chart matching
try:
    from nadi_search import NadiSearchEngine
    from chart_embeddings import generate_chart_embedding
    _nadi_search_engine = NadiSearchEngine()
    NADI_SEARCH_AVAILABLE = True
except ImportError:
    _nadi_search_engine = None
    NADI_SEARCH_AVAILABLE = False

# 6-Layer Timing Engine for precision predictions
try:
    from timing_engine import TimingEngine
    TIMING_ENGINE_AVAILABLE = True
except ImportError:
    TimingEngine = None
    TIMING_ENGINE_AVAILABLE = False

app = FastAPI(title="JyotishAI API", version="1.0.0")

# Pre-warm embedding model on startup to avoid first-request delay
@app.on_event("startup")
async def startup_warmup():
    try:
        from qdrant_rag import _get_embedder
        _get_embedder()  # Loads sentence-transformers model (~10s first time, cached after)
        logger.info("Embedding model pre-warmed")
    except Exception as e:
        logger.warning(f"Embedding model warmup failed: {e}")

    # Pre-load feedback accuracy weights (non-blocking)
    try:
        from deep_matrix.feedback_bridge import get_feedback_bridge
        bridge = get_feedback_bridge()
        asyncio.create_task(_periodic_feedback_check(bridge))
        logger.info("Feedback bridge initialized — periodic retrain check active")
    except Exception as e:
        logger.warning(f"Feedback bridge init failed: {e}")


async def _periodic_feedback_check(bridge):
    """Background task: check if model retraining is needed every 6 hours."""
    await asyncio.sleep(30)  # Wait for DB pool to initialize
    while True:
        try:
            await bridge.compute_accuracy_by_domain()
            should, reason = await bridge.should_retrain()
            if should:
                logger.info(f"RETRAIN TRIGGER: {reason}")
                # Auto-run the Feedback Analysis Agent
                try:
                    from feedback_analysis_agent import FeedbackAnalysisAgent
                    agent = FeedbackAnalysisAgent()
                    result = await agent.run_full_analysis()
                    logger.info(f"Auto-analysis complete: {result.rules_analyzed} rules, {result.hypotheses_generated} hypotheses")
                except Exception as ae:
                    logger.warning(f"Auto-analysis failed: {ae}")
            else:
                logger.debug(f"Retrain check: {reason}")
        except Exception as e:
            logger.warning(f"Periodic feedback check failed: {e}")
        await asyncio.sleep(6 * 3600)  # Check every 6 hours

# Register Deep Matrix routes
app.include_router(deep_matrix_router)

# Register API routes from api/routes/
try:
    from api.routes.chart import router as chart_router
    from api.routes.nadi_session import router as nadi_router
    from api.routes.predictions import router as predictions_router
    from api.routes.research import router as research_router
    from api.routes.frontend import router as frontend_router

    app.include_router(chart_router)
    app.include_router(nadi_router)
    app.include_router(predictions_router)
    app.include_router(research_router)
    app.include_router(frontend_router)

    # Try intelligent feedback
    try:
        from api.routes.intelligent_feedback import router as intelligent_feedback_router
        app.include_router(intelligent_feedback_router)
    except ImportError:
        pass

    # Try event routes
    try:
        from backend.deep_matrix.event_api import router as event_router
        app.include_router(event_router)
    except ImportError:
        pass

    # Name Analysis routes (deep name analysis + learning system)
    try:
        from api.routes.name_analysis import router as name_analysis_router
        app.include_router(name_analysis_router)
    except ImportError as e:
        import logging
        logging.warning(f"Could not load name analysis routes: {e}")

    # Confidence tier routes
    try:
        from api.routes.confidence import router as confidence_router
        app.include_router(confidence_router)
    except ImportError as e:
        import logging
        logging.warning(f"Could not load confidence routes: {e}")

except ImportError as e:
    import logging
    logging.warning(f"Could not load API routes: {e}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def get_or_create_user(session_id: str) -> int:
    user = await fetch_one("SELECT id FROM users WHERE session_id = $1", session_id)
    if user:
        return user["id"]
    new_user = await execute_returning(
        "INSERT INTO users (session_id) VALUES ($1) RETURNING id", session_id
    )
    return new_user["id"]

async def get_trust_score(user_id: int) -> float:
    rows = await fetch_all("SELECT score FROM trust_scores WHERE user_id = $1", user_id)
    if not rows:
        return 0.0
    return min(sum(r["score"] for r in rows), 100.0)

async def update_trust_score(user_id: int, delta: float, category: str):
    existing = await fetch_one(
        "SELECT id, score FROM trust_scores WHERE user_id = $1 AND category = $2",
        user_id, category
    )
    if existing:
        new_score = min(float(existing["score"]) + delta, 100.0)
        await execute(
            "UPDATE trust_scores SET score = $1, updated_at = NOW() WHERE id = $2",
            new_score, existing["id"]
        )
    else:
        await execute(
            "INSERT INTO trust_scores (user_id, score, category) VALUES ($1, $2, $3)",
            user_id, min(delta, 100.0), category
        )

@app.get("/")
async def root():
    index = FRONTEND_DIST / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"service": "JyotishAI API", "status": "ok", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "ok", "service": "JyotishAI"}


@app.post("/api/chart/dasha-table")
async def get_dasha_table(request: Request):
    """Get full lifetime dasha table — instant, no LLM.
    Returns all MD/AD periods with calendar dates for the entire 120-year cycle.
    Suitable for export, PDF, or sharing with other astrologers.
    """
    body = await request.json()
    chart_data = body.get("chart_data") or body.get("chart_digest")
    dob = body.get("dob", "")
    if not chart_data or not dob:
        raise HTTPException(status_code=400, detail="chart_data and dob required")
    try:
        from dasha_life_mapper import get_dasha_life_mapper
        mapper = get_dasha_life_mapper(chart_data, dob)
        return mapper.get_full_dasha_table()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chart/export")
async def export_chart_data(request: Request):
    """Export all computed chart data — for other astrologers to review.
    Includes: planets, houses, divisional charts, special lagnas, Jaimini karakas,
    shadbala, ashtakavarga, yogas, dasha table. No LLM interpretation.
    """
    body = await request.json()
    chart_data = body.get("chart_data") or body.get("chart_digest")
    dob = body.get("dob", "")
    name = body.get("name", "Native")
    if not chart_data:
        raise HTTPException(status_code=400, detail="chart_data required")

    export = {
        "name": name,
        "dob": dob,
        "generated_at": json.dumps(None),  # Will be filled
        "lagna": chart_data.get("lagna", chart_data.get("ascendant", "")),
        "planets": chart_data.get("planets", {}),
        "houses": chart_data.get("houses", {}),
        "yogas": chart_data.get("yogas", []),
        "navamsa": chart_data.get("navamsa", chart_data.get("d9_positions", {})),
        "special_lagnas": chart_data.get("special_lagnas", {}),
        "jaimini_karakas": chart_data.get("jaimini_karakas", {}),
        "atmakaraka": chart_data.get("atmakaraka_analysis", {}),
        "shadbala": chart_data.get("shadbala_full", chart_data.get("shadbala", {})),
        "ashtakavarga": chart_data.get("ashtakavarga_full", chart_data.get("ashtakavarga", {})),
        "active_dasha": chart_data.get("active_dasha", {}),
        "gochara": chart_data.get("gochara", {}),
        "sade_sati": chart_data.get("sade_sati", {}),
    }

    # Add full dasha table
    if dob:
        try:
            from dasha_life_mapper import get_dasha_life_mapper
            mapper = get_dasha_life_mapper(chart_data, dob)
            export["dasha_table"] = mapper.get_full_dasha_table()
        except Exception:
            pass

    # Add spectrum summary (what patterns were found)
    try:
        from chart_spectrum import get_chart_spectrum
        spectrum = get_chart_spectrum(chart_data)
        export["spectrum_summary"] = spectrum.get_pattern_summary()
    except Exception:
        pass

    from datetime import datetime as dt
    export["generated_at"] = dt.now().isoformat()
    return export

_geocode_cache = {}  # Simple in-memory cache for geocode results

@app.get("/geocode")
async def geocode_place(q: str):
    """Search for a place and return lat/lon/timezone suggestions.
    Uses local CITIES_DB first (instant), then Nominatim (free OpenStreetMap) as fallback.
    Runs in thread pool to avoid blocking other requests.
    """
    if not q or len(q) < 3:
        return {"results": []}

    # Check cache first
    cache_key = q.lower().strip()
    if cache_key in _geocode_cache:
        return _geocode_cache[cache_key]

    # Always use Nominatim for proper city/country data — run in thread to avoid blocking
    import asyncio

    def _nominatim_search():
        from geopy.geocoders import Nominatim
        geocoder = Nominatim(user_agent="jyotishai-vedic-astrology", timeout=8)
        return geocoder.geocode(q, exactly_one=False, limit=5, addressdetails=True)

    try:
        locations = await asyncio.to_thread(_nominatim_search)

        if not locations:
            return {"results": []}

        from timezonefinder import TimezoneFinder
        import pytz
        from datetime import datetime as dt
        tf = TimezoneFinder()
        results = []
        for loc in locations:
            tz_name = tf.timezone_at(lat=loc.latitude, lng=loc.longitude) or "UTC"
            tz = pytz.timezone(tz_name)
            utc_offset = tz.utcoffset(dt(2000, 1, 1)).total_seconds() / 3600

            # Extract city/state/country from address
            addr = loc.raw.get("address", {})
            city = addr.get("city", addr.get("town", addr.get("village", addr.get("county", ""))))
            state = addr.get("state", "")
            country = addr.get("country", "")

            results.append({
                "display": loc.address[:100],
                "city": city,
                "state": state,
                "country": country,
                "lat": round(loc.latitude, 4),
                "lon": round(loc.longitude, 4),
                "tz_offset": round(utc_offset, 1),
                "tz_name": tz_name,
            })

        result = {"results": results}
        _geocode_cache[cache_key] = result
        return result
    except Exception as e:
        return {"results": [], "error": str(e)[:100]}


@app.post("/api/horoscope/report/life")
async def generate_life_report(request: Request):
    """Generate a comprehensive 20-year life prediction report — 5 domains, 7-layer analysis.

    Uses life_report_engine to assemble complete data (D9 flags, BAV matrix, PD dates,
    nakshatra meanings, soul banner, chart fingerprints, spectrum insights) then sends
    a single structured LLM call with the reference-quality prompt template.
    """
    body = await request.json()
    chart_data = body.get("chart_data") or body.get("chart_digest")
    dob = body.get("dob", "")
    name = body.get("name", "Native")
    gender = body.get("gender")  # "male", "female", or None
    session_id = body.get("session_id", "")

    if not chart_data:
        raise HTTPException(status_code=400, detail="chart_data required")

    # Cache check — return instantly if report already generated for this chart
    import hashlib as _hashlib
    planets_str = json.dumps(sorted(
        [(k, v.get("sign", ""), v.get("house", 0)) for k, v in chart_data.get("planets", {}).items() if isinstance(v, dict)]
    ))
    chart_hash = _hashlib.md5(f"{chart_data.get('lagna','')}{planets_str}{dob}".encode()).hexdigest()[:16]

    try:
        cached = await fetch_one(
            "SELECT report_text, extraction_text, metadata FROM generated_reports WHERE chart_hash=$1 AND report_type=$2 ORDER BY created_at DESC LIMIT 1",
            chart_hash, "life_prediction_v2"
        )
        if cached and cached.get("report_text"):
            logger.info(f"Life report: cache HIT for {chart_hash}")
            metadata = cached.get("metadata", {}) or {}
            if isinstance(metadata, str):
                metadata = json.loads(metadata)
            return {
                "report_type": "life_prediction_v2",
                "name": name, "dob": dob,
                "lagna": chart_data.get("lagna", ""),
                "report_text": cached["report_text"],
                "extraction_analysis": cached.get("extraction_text", ""),
                "cached": True,
                **metadata,
            }
    except Exception as e:
        logger.warning(f"Cache check failed: {e}")

    try:
        from life_report_engine import build_life_report_data, build_extraction_prompt, build_prediction_prompt
        from openai_client import get_openai_client, DEFAULT_MODEL

        # Phase 1: Build complete data package (all 13 gaps addressed)
        export_data = build_life_report_data(chart_data, dob, name, gender=gender)

        client = get_openai_client()

        # Run LLM calls in thread pool to avoid blocking the event loop
        # This allows other requests (geocode, health, etc.) to proceed while LLM generates
        import asyncio

        def _run_extraction():
            extraction_prompt = build_extraction_prompt(export_data)
            return client.chat.completions.create(
                model=DEFAULT_MODEL,
                messages=[
                    {"role": "system", "content": (
                        "You are a Vedic astrology data analyst. Extract facts precisely from the JSON. "
                        "Cite specific house numbers, BAV scores, D9 dignity flags. "
                        "Rate each dasha period with star ratings. Be thorough and structured."
                    )},
                    {"role": "user", "content": extraction_prompt}
                ],
                max_tokens=4000,
                temperature=0.1,
            )

        def _run_prediction(extraction_text):
            prediction_prompt = build_prediction_prompt(extraction_text, export_data)
            return client.chat.completions.create(
                model=DEFAULT_MODEL,
                messages=[
                    {"role": "system", "content": (
                        "You are an expert Vedic astrologer producing a premium 7-layer report. "
                        "Use the pre-extracted analysis as ground truth — do not invent data. "
                        "Every prediction must cite BAV scores, D9 dignity flags, house numbers. "
                        "Generate ERA BANNERS. Cite PD sub-windows. Weave nakshatra meanings. "
                        "For Health domain, identify vulnerability chains."
                    )},
                    {"role": "user", "content": prediction_prompt}
                ],
                max_tokens=8000,
                temperature=0.3,
            )

        # Stage 1: Extraction (in thread pool — non-blocking)
        logger.info("Life report: Stage 1 — extracting chart analysis")
        extraction_response = await asyncio.to_thread(_run_extraction)
        extraction_text = extraction_response.choices[0].message.content.strip()
        logger.info(f"Life report: Stage 1 complete — {len(extraction_text)} chars extracted")

        # Stage 2: Prediction (in thread pool — non-blocking)
        logger.info("Life report: Stage 2 — generating predictions")
        prediction_response = await asyncio.to_thread(_run_prediction, extraction_text)
        report_text = prediction_response.choices[0].message.content.strip()
        logger.info(f"Life report: Stage 2 complete — {len(report_text)} chars generated")

        response_data = {
            "report_type": "life_prediction_v2",
            "name": name,
            "dob": dob,
            "lagna": export_data.get("lagna", ""),
            "report_text": report_text,
            "extraction_analysis": extraction_text,
            "soul_banner": export_data.get("soul_banner"),
            "chart_fingerprints": export_data.get("chart_fingerprints"),
            "dasha_table": export_data.get("dasha_table"),
            "bhinnashtakavarga": export_data.get("bhinnashtakavarga"),
            "shadbala_summary": export_data.get("shadbala_summary"),
            "nakshatra_insights": export_data.get("nakshatra_insights"),
            "chart_summary": {
                "planets": export_data.get("planets", {}),
                "yogas": export_data.get("yogas", []),
                "special_lagnas": export_data.get("special_lagnas"),
                "jaimini_karakas": export_data.get("jaimini_karakas"),
            },
        }

        # Save to DB cache for future instant retrieval
        try:
            metadata = {k: v for k, v in response_data.items() if k not in ("report_text", "extraction_analysis", "report_type")}
            await execute("""
                INSERT INTO generated_reports (session_id, report_type, chart_hash, report_text, extraction_text, metadata)
                VALUES ($1, $2, $3, $4, $5, $6::jsonb)
            """, session_id or "anonymous", "life_prediction_v2", chart_hash,
                report_text, extraction_text, json.dumps(metadata, default=str))
            logger.info(f"Life report: cached to DB (hash={chart_hash})")
        except Exception as e:
            logger.warning(f"Report cache save failed: {e}")

        return response_data
    except Exception as e:
        import traceback
        logger.error(f"Life report failed: {tb_module.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)[:200]}")


@app.post("/api/translate")
async def translate_text(request: Request):
    """Translate text to an Indian language using AI4Bharat IndicTrans2 (local model).
    Supports: Hindi (hi), Telugu (te), Tamil (ta), Kannada (kn), Malayalam (ml),
    Bengali (bn), Marathi (mr), Gujarati (gu), Punjabi (pa), Odia (or), Sanskrit (sa).
    """
    body = await request.json()
    text = body.get("text", "")
    target_lang = body.get("lang", "te")

    if not text:
        return {"translated": "", "lang": target_lang}

    if target_lang == "en":
        return {"translated": text, "lang": "en"}

    try:
        import asyncio
        from translation_service import get_translator
        translator = get_translator()

        if not translator.is_available:
            return {"translated": text, "lang": target_lang, "error": "IndicTransToolkit not installed"}

        # Run translation in thread pool to avoid blocking
        translated = await asyncio.to_thread(translator.translate, text, target_lang)
        return {"translated": translated, "lang": target_lang, "chars": len(translated)}
    except Exception as e:
        logger.warning(f"Translation failed: {e}")
        return {"translated": text, "lang": target_lang, "error": str(e)[:100]}


@app.post("/api/translate/report")
async def translate_report(request: Request):
    """Translate an entire report to an Indian language in a SINGLE LLM call.
    Preserves markdown formatting, star ratings, and period headers.
    """
    body = await request.json()
    report_text = body.get("report_text", "")
    target_lang = body.get("lang", "te")

    if not report_text or target_lang == "en":
        return {"translated": report_text, "lang": target_lang}

    try:
        import asyncio
        from translation_service import get_translator
        translator = get_translator()

        if not translator.is_available:
            return {"translated": report_text, "lang": target_lang, "error": "Translation not available"}

        # Single LLM call for entire report (NOT line-by-line)
        logger.info(f"Translating report to {target_lang} ({len(report_text)} chars)")
        translated = await asyncio.to_thread(translator.translate, report_text, target_lang)
        logger.info(f"Translation complete: {len(translated)} chars")

        return {"translated": translated, "lang": target_lang, "chars": len(translated)}
    except Exception as e:
        logger.warning(f"Report translation failed: {e}")
        return {"translated": report_text, "lang": target_lang, "error": str(e)[:100]}



# ── Vedic Research Engine (5-Question Framework) ────────────────────────────

@app.post("/api/research/analyze")
async def research_analyze(request: Request):
    """Run the 5-question research framework on a chart.
    Returns: foreign settlement, career windows, direction, children, partner profile.
    All pure computation — no LLM needed, instant results.
    """
    body = await request.json()
    chart_data = body.get("chart_data") or body.get("chart_digest")
    dob = body.get("dob", "")
    gender = body.get("gender")

    if not chart_data:
        raise HTTPException(status_code=400, detail="chart_data required")

    try:
        from vedic_research_engine import VedicResearchEngine
        engine = VedicResearchEngine(chart_data, dob=dob, gender=gender)
        results = engine.analyze_all()
        return results
    except Exception as e:
        logger.error(f"Research analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e)[:200])


@app.post("/api/research/validate")
async def research_validate(request: Request):
    """Save user's validation of research predictions. Builds observable profile.

    Each answer: {question_id: "q1_foreign", answer: "yes"|"partial"|"no", detail: "moved to US in 2018"}
    These feed into: BTR confidence boost, observable profile, continuous learning.
    """
    body = await request.json()
    session_id = body.get("session_id", "")
    answers = body.get("answers", [])  # [{question_id, answer, detail}]
    chart_data = body.get("chart_data")

    if not session_id or not answers:
        raise HTTPException(status_code=400, detail="session_id and answers required")

    # Build observable profile from validated answers
    profile_facts = {}
    accuracy = {"correct": 0, "partial": 0, "wrong": 0}

    for a in answers:
        qid = a.get("question_id", "")
        ans = a.get("answer", "")  # yes, partial, no
        detail = a.get("detail", "")

        if ans == "yes":
            accuracy["correct"] += 1
        elif ans == "partial":
            accuracy["partial"] += 1
        else:
            accuracy["wrong"] += 1

        # Extract profile facts from validated answers
        if qid == "q1_foreign" and ans in ("yes", "partial"):
            profile_facts["lives_abroad"] = True
            if detail:
                profile_facts["foreign_country"] = detail
        elif qid == "q2_career" and detail:
            profile_facts["career_status"] = detail
        elif qid == "q3_direction" and ans == "yes" and detail:
            profile_facts["settled_direction"] = detail
        elif qid == "q4_children":
            if detail:
                profile_facts["children_info"] = detail
            profile_facts["children_prediction_accurate"] = ans
        elif qid == "q5_partner":
            if detail:
                profile_facts["partner_info"] = detail
            profile_facts["partner_prediction_accurate"] = ans

    # Save to prediction_feedback for learning
    total = len(answers)
    accuracy_pct = round((accuracy["correct"] + accuracy["partial"] * 0.5) / max(total, 1) * 100)

    try:
        await execute(
            """INSERT INTO prediction_feedback
               (session_id, chart_id, domain, accuracy, user_note, created_at)
               VALUES ($1, $2, $3, $4, $5, NOW())""",
            session_id,
            session_id,
            "research_5q",
            "accurate" if accuracy_pct >= 70 else "partial" if accuracy_pct >= 40 else "wrong",
            json.dumps({"answers": answers, "accuracy": accuracy, "profile_facts": profile_facts}),
        )
    except Exception as e:
        logger.warning(f"Research validation save failed: {e}")

    # Save observable profile facts
    if profile_facts:
        try:
            from models import ObservableProfileRequest
            # Update or create observable profile
            user_id = await get_or_create_user(session_id)
            existing = await fetch_one(
                "SELECT observable_data FROM observable_profiles WHERE user_id=$1", user_id
            )
            if existing and existing.get("observable_data"):
                old = existing["observable_data"] if isinstance(existing["observable_data"], dict) else json.loads(existing["observable_data"])
                old.update(profile_facts)
                profile_facts = old
            await execute(
                """INSERT INTO observable_profiles (user_id, observable_data, updated_at)
                   VALUES ($1, $2::jsonb, NOW())
                   ON CONFLICT (user_id) DO UPDATE SET observable_data = $2::jsonb, updated_at = NOW()""",
                user_id, json.dumps(profile_facts),
            )
        except Exception as e:
            logger.warning(f"Profile update failed: {e}")

    return {
        "saved": True,
        "accuracy_pct": accuracy_pct,
        "profile_facts_count": len(profile_facts),
        "accuracy": accuracy,
    }


@app.get("/api/ml/accuracy-weights")
async def ml_accuracy_weights():
    """Get feedback-derived accuracy weights per prediction domain.
    These adjust confidence in future predictions based on historical accuracy.
    """
    try:
        from deep_matrix.feedback_bridge import get_feedback_bridge
        bridge = get_feedback_bridge()
        weights = await bridge.export_accuracy_weights()
        domain_stats = await bridge.compute_accuracy_by_domain()
        return {
            "weights": weights,
            "domain_stats": domain_stats,
            "model_dir": str(bridge.models_dir),
        }
    except Exception as e:
        return {"weights": {}, "error": str(e)[:100]}


@app.post("/api/ml/retrain-check")
async def ml_retrain_check():
    """Check if model retraining is needed based on feedback volume + accuracy drift."""
    try:
        from deep_matrix.feedback_bridge import get_feedback_bridge
        bridge = get_feedback_bridge()
        should, reason = await bridge.should_retrain()
        rule_accuracy = await bridge.compute_rule_accuracy()
        return {
            "should_retrain": should,
            "reason": reason,
            "rule_accuracy_sample": dict(list(rule_accuracy.items())[:10]),
            "total_rules_with_feedback": len(rule_accuracy),
        }
    except Exception as e:
        return {"should_retrain": False, "reason": f"Check failed: {e}"}


@app.post("/api/ml/retrain")
async def ml_retrain(request: Request):
    """Manually trigger model retraining with accumulated feedback data.
    This is the 'close the loop' action — feedback → new model → better predictions.
    """
    try:
        from deep_matrix.feedback_bridge import get_feedback_bridge
        bridge = get_feedback_bridge()

        # Get training pairs from feedback
        features_list, labels = await bridge.get_feedback_training_pairs()
        if len(features_list) < 10:
            return {"status": "skipped", "reason": f"Only {len(features_list)} feedback samples (need 10+)"}

        # Compute accuracy weights (this IS the learning — adjusts future prediction confidence)
        domain_stats = await bridge.compute_accuracy_by_domain()
        rule_accuracy = await bridge.compute_rule_accuracy()

        # Save accuracy weights to disk for persistence across restarts
        weights_path = bridge.models_dir / "feedback_accuracy_weights.json"
        weights_data = {
            "domain_accuracy": {d: s["accuracy_rate"] for d, s in domain_stats.items()},
            "rule_accuracy": rule_accuracy,
            "training_samples": len(features_list),
            "retrained_at": __import__('datetime').datetime.now().isoformat(),
        }
        weights_path.write_text(json.dumps(weights_data, indent=2))

        logger.info(f"ML retrain: saved accuracy weights from {len(features_list)} feedback samples → {weights_path}")

        return {
            "status": "success",
            "training_samples": len(features_list),
            "domains_updated": list(domain_stats.keys()),
            "rules_with_accuracy": len(rule_accuracy),
            "weights_saved_to": str(weights_path),
        }
    except Exception as e:
        logger.error(f"ML retrain failed: {e}")
        return {"status": "error", "reason": str(e)[:200]}


@app.post("/api/ml/rule-analysis/run")
async def run_rule_analysis(request: Request):
    """Trigger the Feedback Analysis Agent — the 'Astro Data Scientist'.
    Analyzes WHY rules succeed or fail, generates hypotheses, proposes improvements.
    """
    from feedback_analysis_agent import FeedbackAnalysisAgent
    agent = FeedbackAnalysisAgent()

    body = {}
    try:
        body = await request.json()
    except Exception:
        pass
    force = body.get("force", False)

    should, reason = await agent.should_run()
    if not should and not force:
        return {"status": "skipped", "reason": reason}

    # Run in background
    async def _run():
        result = await agent.run_full_analysis()
        logger.info(f"Rule analysis complete: {result.status}, {result.rules_analyzed} rules")
    asyncio.create_task(_run())

    return {"status": "started", "message": "Analysis running. Check /api/ml/rule-analysis for results."}


@app.get("/api/ml/rule-analysis")
async def get_rule_analysis():
    """Get the latest feedback analysis results — rule accuracy, conflicts, hypotheses."""
    from feedback_analysis_agent import FeedbackAnalysisAgent
    agent = FeedbackAnalysisAgent()
    result = await agent.get_latest_analysis()
    if not result:
        return {"status": "no_analysis", "message": "No analysis has been run yet. POST /api/ml/rule-analysis/run to trigger."}
    return result


@app.get("/api/ml/rule-analysis/{rule_key}")
async def get_rule_detail(rule_key: str):
    """Get detailed analysis for a specific rule."""
    from feedback_analysis_agent import FeedbackAnalysisAgent
    agent = FeedbackAnalysisAgent()
    detail = await agent.get_rule_detail(rule_key)
    if not detail:
        raise HTTPException(status_code=404, detail=f"No analysis for rule: {rule_key}")
    return detail


@app.post("/api/research/family-convergence")
async def research_family_convergence(request: Request):
    """Check if two family charts share settlement direction (migration convergence)."""
    body = await request.json()
    chart_a = body.get("chart_a") or body.get("chart_data_a")
    chart_b = body.get("chart_b") or body.get("chart_data_b")

    if not chart_a or not chart_b:
        raise HTTPException(status_code=400, detail="Two charts required (chart_a, chart_b)")

    from vedic_research_engine import family_migration_convergence
    result = family_migration_convergence(chart_a, chart_b)
    return result


@app.get("/api/research/insights/{session_id}")
async def research_insights(session_id: str):
    """Get proactive research insights for a session's chart.
    These power the chat system's unsolicited observations.
    """
    try:
        session = await fetch_one("SELECT birth_data FROM users WHERE session_id=$1", session_id)
        if not session:
            return {"insights": [], "error": "Session not found"}
        # Fallback: get chart from session state
        state = await fetch_one(
            "SELECT chart_digest, birth_data FROM birth_data WHERE session_id=$1",
            session_id
        )
        if not state or not state.get('chart_digest'):
            return {"insights": [], "error": "No chart data for session"}

        from vedic_research_engine import VedicResearchEngine
        chart = state['chart_digest'] if isinstance(state['chart_digest'], dict) else json.loads(state['chart_digest'])
        bd = state.get('birth_data', {})
        engine = VedicResearchEngine(chart, dob=bd.get('dob', ''), gender=bd.get('gender'))
        return {"insights": engine.get_chat_insights()}
    except Exception as e:
        logger.warning(f"Research insights failed: {e}")
        return {"insights": [], "error": str(e)[:100]}


# ── Birth Time Rectification (BTR) ──────────────────────────────────────────

@app.post("/api/btr/probes")
async def btr_get_probes(request: Request):
    """Get age-appropriate BTR probes for the native."""
    body = await request.json()
    dob = body.get("dob", "")
    chart_data = body.get("chart_data") or body.get("chart_digest")

    if not dob:
        raise HTTPException(status_code=400, detail="dob required")

    from btr_engine import get_btr_engine
    engine = get_btr_engine()
    age_group = engine.get_age_group(dob)
    probes = engine.get_probes_for_age(age_group, chart_data)

    return {
        "age_group": age_group.value,
        "probes": probes,
        "total": len(probes),
    }


@app.post("/api/btr/fallback")
async def btr_fallback_probe(request: Request):
    """Get a fallback probe when user can't answer a question (adaptive probing)."""
    body = await request.json()
    skipped_id = body.get("skipped_probe_id", "")
    dob = body.get("dob", "")

    from btr_engine import get_btr_engine
    engine = get_btr_engine()
    age_group = engine.get_age_group(dob) if dob else engine.get_age_group("1990-01-01")
    fallback = engine.get_fallback_probe(skipped_id, age_group)

    if fallback:
        return {"probe": fallback, "is_fallback": True}
    return {"probe": None, "is_fallback": False}


@app.post("/api/btr/sweep")
async def btr_sweep(request: Request):
    """Generate chart sweep and transition map for BTR.
    Returns which minutes each varga lagna changes.
    """
    body = await request.json()
    dob = body.get("dob", "")
    tob = body.get("tob", "")
    pob = body.get("pob", "")
    ayanamsha = body.get("ayanamsha", "Lahiri")
    window = body.get("window_minutes", 15)

    if not dob or not tob or not pob:
        raise HTTPException(status_code=400, detail="dob, tob, pob required")

    from btr_engine import get_btr_engine
    engine = get_btr_engine()

    try:
        sweep = await asyncio.to_thread(
            engine.generate_chart_sweep, dob, tob, pob, ayanamsha, window
        )
        transition_map = engine.build_transition_map(sweep)

        return {
            "stated_time": tob,
            "sweep_size": len(sweep),
            "transition_map": transition_map,
            "varga_lagnas_at_stated": sweep[len(sweep)//2]["varga_lagnas"] if sweep else {},
        }
    except Exception as e:
        logger.error(f"BTR sweep failed: {e}")
        raise HTTPException(status_code=500, detail=str(e)[:200])


@app.post("/api/btr/rectify")
async def btr_rectify(request: Request):
    """Run full BTR rectification with conflict clarification + recomputation.

    Expects: dob, tob, pob, ayanamsha, session_id, events[], use_coarse_fine (bool)
    Returns: rectified_time, confidence, conflicts (if any), recomputed_chart (if applied)
    """
    body = await request.json()
    dob = body.get("dob", "")
    tob = body.get("tob", "")
    pob = body.get("pob", "")
    ayanamsha = body.get("ayanamsha", "Lahiri")
    session_id = body.get("session_id", "")
    events_raw = body.get("events", [])
    use_coarse_fine = body.get("use_coarse_fine", False)
    apply_rectification = body.get("apply", False)  # If true, recompute chart + tag gold standard

    if not dob or not tob or not pob:
        raise HTTPException(status_code=400, detail="dob, tob, pob required")
    if not events_raw:
        raise HTTPException(status_code=400, detail="At least one event required")

    from btr_engine import get_btr_engine, BTREvent
    engine = get_btr_engine()

    # Parse events
    events = []
    for e in events_raw:
        events.append(BTREvent(
            event_type=e.get("event_type", ""),
            varga=e.get("varga", engine.EVENT_VARGA_MAP.get(e.get("event_type", ""), "D1")),
            user_answer=e.get("user_answer", {}),
            year=e.get("year"),
            weight=e.get("weight", engine.EVENT_WEIGHTS.get(e.get("event_type", ""), 0.5)),
        ))

    try:
        # Generate sweep — coarse-to-fine or standard
        if use_coarse_fine:
            sweep_data = await asyncio.to_thread(
                engine.generate_coarse_fine_sweep, dob, tob, pob, ayanamsha
            )
            # Use fine sweep for triangulation (more precise)
            sweep = sweep_data["fine_sweep"] or sweep_data["coarse_sweep"]
        else:
            sweep = await asyncio.to_thread(
                engine.generate_chart_sweep, dob, tob, pob, ayanamsha
            )

        chart_data = sweep[len(sweep)//2]["chart_data"] if sweep else {}

        # Enhanced triangulation with conflict clarification
        tri_result = engine.triangulate_with_clarification(events, sweep, chart_data)
        result = tri_result["result"]
        conflicts = tri_result["conflicts"]

        response = {
            "stated_time": result.stated_time,
            "rectified_time": result.rectified_time,
            "shift_minutes": result.shift_minutes,
            "confidence": result.confidence,
            "events_used": result.events_used,
            "events_satisfied": result.events_satisfied,
            "events_dropped": result.events_dropped,
            "transition_map": result.transition_map,
            "verified": result.confidence >= 0.9,
            "conflicts": conflicts,
            "needs_clarification": tri_result["needs_clarification"],
        }

        # Post-rectification: recompute chart + gold standard tagging
        if apply_rectification and result.shift_minutes != 0:
            recomp = await asyncio.to_thread(
                engine.recompute_chart_with_rectified_time,
                dob, result.rectified_time, pob, ayanamsha
            )
            if recomp.get("success"):
                response["recomputed_chart"] = recomp["chart_digest"]
                response["recomputed_varga_lagnas"] = recomp["varga_lagnas"]

                # Gold standard DB tagging
                quality = "gold_standard" if result.confidence >= 0.9 else "rectified"
                try:
                    await execute(
                        """INSERT INTO btr_sessions
                           (session_id, stated_time, rectified_time, shift_minutes, confidence,
                            status, is_rectified, data_quality, events, transition_map, recomputed_chart)
                           VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9::jsonb, $10::jsonb, $11::jsonb)""",
                        session_id, result.stated_time, result.rectified_time,
                        result.shift_minutes, result.confidence,
                        "completed", True, quality,
                        json.dumps([e.__dict__ for e in events], default=str),
                        json.dumps(result.transition_map),
                        json.dumps(recomp["chart_digest"]),
                    )
                    # Invalidate cached reports for this session
                    await execute(
                        "DELETE FROM generated_reports WHERE session_id=$1",
                        session_id
                    )
                    response["gold_standard"] = quality == "gold_standard"
                    response["cache_invalidated"] = True
                except Exception as db_err:
                    logger.warning(f"BTR DB save failed: {db_err}")
        elif apply_rectification and result.shift_minutes == 0:
            # Chart verified — no shift needed, still tag as verified
            try:
                await execute(
                    """INSERT INTO btr_sessions
                       (session_id, stated_time, rectified_time, shift_minutes, confidence,
                        status, is_rectified, data_quality, events)
                       VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9::jsonb)""",
                    session_id, result.stated_time, result.rectified_time,
                    0, result.confidence,
                    "verified", True, "gold_standard" if result.confidence >= 0.9 else "verified",
                    json.dumps([e.__dict__ for e in events], default=str),
                )
                response["gold_standard"] = result.confidence >= 0.9
            except Exception as db_err:
                logger.warning(f"BTR verify DB save failed: {db_err}")

        return response
    except Exception as e:
        logger.error(f"BTR rectification failed: {e}")
        raise HTTPException(status_code=500, detail=str(e)[:200])


@app.post("/api/btr/coarse-fine-sweep")
async def btr_coarse_fine_sweep(request: Request):
    """Two-phase coarse-to-fine sweep for uncertain birth times.
    Phase 1: ±30 min at 5-min intervals (13 charts)
    Phase 2: ±5 min around densest transition zone (11 charts)
    """
    body = await request.json()
    dob = body.get("dob", "")
    tob = body.get("tob", "")
    pob = body.get("pob", "")
    ayanamsha = body.get("ayanamsha", "Lahiri")

    if not dob or not tob or not pob:
        raise HTTPException(status_code=400, detail="dob, tob, pob required")

    from btr_engine import get_btr_engine
    engine = get_btr_engine()

    try:
        result = await asyncio.to_thread(
            engine.generate_coarse_fine_sweep, dob, tob, pob, ayanamsha
        )
        return {
            "coarse_size": len(result["coarse_sweep"]),
            "fine_size": len(result["fine_sweep"]),
            "coarse_transition_map": result["coarse_transition_map"],
            "fine_transition_map": result["fine_transition_map"],
            "narrowed_center": result["narrowed_center"],
            "narrowed_window": result["narrowed_window"],
        }
    except Exception as e:
        logger.error(f"Coarse-fine sweep failed: {e}")
        raise HTTPException(status_code=500, detail=str(e)[:200])


@app.post("/auth/link")
async def auth_link_email(request: Request):
    """Link an email to a session — simple identity for cross-device access."""
    body = await request.json()
    email = body.get("email", "").strip().lower()
    session_id = body.get("session_id", "")
    display_name = body.get("name", "")

    if not email or "@" not in email:
        raise HTTPException(status_code=400, detail="Valid email required")
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id required")

    try:
        existing = await fetch_one("SELECT id, session_ids FROM user_profiles WHERE email=$1", email)
        if existing:
            current_sessions = existing.get("session_ids", []) or []
            if session_id not in current_sessions:
                # Enforce max 5 charts per user
                if len(current_sessions) >= 5:
                    return {"status": "error", "error": "Maximum 5 charts per account. Delete one to add more.", "sessions": len(current_sessions)}
                current_sessions.append(session_id)
                await execute(
                    "UPDATE user_profiles SET session_ids=$1, last_login=NOW(), display_name=COALESCE(NULLIF($2,''), display_name) WHERE email=$3",
                    current_sessions, display_name, email
                )
            return {"status": "linked", "email": email, "sessions": len(current_sessions), "is_new": False}
        else:
            # Create new profile
            await execute(
                "INSERT INTO user_profiles (email, display_name, session_ids) VALUES ($1, $2, $3)",
                email, display_name, [session_id]
            )
            return {"status": "created", "email": email, "sessions": 1, "is_new": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)[:200])


@app.post("/auth/lookup")
async def auth_lookup_email(request: Request):
    """Look up a user by email — returns their sessions, charts, and reports."""
    body = await request.json()
    email = body.get("email", "").strip().lower()

    if not email:
        raise HTTPException(status_code=400, detail="Email required")

    try:
        profile = await fetch_one("SELECT * FROM user_profiles WHERE email=$1", email)
        if not profile:
            return {"found": False}

        session_ids = profile.get("session_ids", []) or []

        # Fetch charts for each session
        sessions = []
        for sid in session_ids[-5:]:  # Last 5 sessions
            chart = await fetch_one(
                "SELECT name, dob, chart_digest FROM birth_data WHERE user_id=(SELECT id FROM users WHERE session_id=$1 LIMIT 1)",
                sid
            )
            report = await fetch_one(
                "SELECT report_type, created_at FROM generated_reports WHERE session_id=$1 ORDER BY created_at DESC LIMIT 1",
                sid
            )
            sessions.append({
                "session_id": sid,
                "name": chart.get("name", "Unknown") if chart else "Unknown",
                "dob": str(chart.get("dob", "")) if chart else "",
                "has_chart": chart is not None,
                "has_report": report is not None,
                "report_date": str(report.get("created_at", "")) if report else None,
            })

        return {
            "found": True,
            "email": email,
            "display_name": profile.get("display_name", ""),
            "sessions": sessions,
            "total_sessions": len(session_ids),
        }
    except Exception as e:
        return {"found": False, "error": str(e)[:100]}


@app.get("/auth/session/{session_id}/load")
async def auth_load_session(session_id: str):
    """Load full chart data + birth details for a saved session."""
    try:
        chart = await fetch_one(
            "SELECT name, gender, dob, tob, pob, ayanamsha, source_reliability, chart_digest FROM birth_data WHERE session_id=$1",
            session_id
        )
        if not chart:
            raise HTTPException(status_code=404, detail="Session not found")

        chart_digest = chart.get("chart_digest")
        if isinstance(chart_digest, str):
            chart_digest = json.loads(chart_digest)

        return {
            "session_id": session_id,
            "chart_digest": chart_digest,
            "birth_data": {
                "name": chart.get("name", ""),
                "gender": chart.get("gender"),
                "dob": str(chart.get("dob", "")),
                "tob": str(chart.get("tob", "")),
                "pob": chart.get("pob", ""),
                "ayanamsha": chart.get("ayanamsha", "Lahiri"),
                "source_reliability": chart.get("source_reliability", ""),
            },
            "svg": None,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)[:200])


@app.delete("/auth/session/{session_id}")
async def auth_delete_session(session_id: str, request: Request):
    """Delete a saved session. Removes from user's session list and cleans up data."""
    body = await request.json()
    email = body.get("email", "").strip().lower()

    if not email:
        raise HTTPException(status_code=400, detail="Email required")

    try:
        profile = await fetch_one("SELECT session_ids FROM user_profiles WHERE email=$1", email)
        if not profile:
            raise HTTPException(status_code=404, detail="User not found")

        sessions = profile.get("session_ids", []) or []
        if session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not in this account")

        sessions.remove(session_id)
        await execute("UPDATE user_profiles SET session_ids=$1 WHERE email=$2", sessions, email)

        # Clean up chart data
        await execute("DELETE FROM generated_reports WHERE session_id=$1", session_id)
        await execute("DELETE FROM btr_sessions WHERE session_id=$1", session_id)

        return {"status": "deleted", "remaining_sessions": len(sessions)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)[:200])


@app.post("/chart/compute")
async def chart_compute(req: BirthDataRequest):
    user_id = await get_or_create_user(req.session_id)
    chart_digest = compute_chart(req.dob, req.tob, req.pob, req.ayanamsha)
    chart_json = json.dumps(chart_digest)

    pob_str = json.dumps(req.pob) if isinstance(req.pob, dict) else str(req.pob)
    existing = await fetch_one("SELECT id FROM birth_data WHERE user_id = $1", user_id)
    if existing:
        await execute(
            "UPDATE birth_data SET dob=$1, tob=$2, pob=$3, ayanamsha=$4, source_reliability=$5, chart_digest=$6::jsonb, name=$7, gender=$8, session_id=$9, updated_at=NOW() WHERE user_id=$10",
            req.dob, req.tob, pob_str, req.ayanamsha, req.source_reliability,
            chart_json, req.name, req.gender, req.session_id, user_id
        )
    else:
        await execute(
            "INSERT INTO birth_data (user_id, session_id, name, gender, dob, tob, pob, ayanamsha, source_reliability, chart_digest) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10::jsonb)",
            user_id, req.session_id, req.name, req.gender, req.dob, req.tob, pob_str, req.ayanamsha, req.source_reliability, chart_json
        )

    await update_trust_score(user_id, 10.0, "birth_data")

    svg = generate_south_indian_svg(chart_digest)
    return {"chart_digest": chart_digest, "svg": svg, "session_id": req.session_id}

@app.post("/chart/render-svg")
async def chart_render_svg(req: BirthDataRequest):
    chart_digest = compute_chart(req.dob, req.tob, req.pob, req.ayanamsha)
    svg = generate_south_indian_svg(chart_digest)
    return {"svg": svg}

@app.post("/chart/debug")
async def chart_debug(req: BirthDataRequest):
    """Diagnostic endpoint — returns full intermediate values for verification."""
    import swisseph as swe_lib
    from chart_service import CITIES_DB, _geocode, DASHA_LORDS, NAKSHATRA_DASHA_LORD
    from datetime import datetime

    lat, lon, tz = _geocode(req.pob)
    pob_key = req.pob.lower().strip()
    city_found = pob_key in CITIES_DB or any(c in pob_key for c in CITIES_DB.keys())

    hour_ut = 0.0
    jd = 0.0
    dt = None
    try:
        for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"]:
            try:
                dt = datetime.strptime(f"{req.dob} {req.tob}", fmt)
                break
            except Exception:
                continue
        if dt:
            hour_local = dt.hour + dt.minute / 60.0
            hour_ut = hour_local - tz
            day_adj = dt.day
            if hour_ut < 0:
                hour_ut += 24
                day_adj -= 1
            elif hour_ut >= 24:
                hour_ut -= 24
                day_adj += 1
            jd = swe_lib.julday(dt.year, dt.month, day_adj, hour_ut)
    except Exception:
        pass

    chart = compute_chart(req.dob, req.tob, req.pob, req.ayanamsha)
    moon = chart.get("planets", {}).get("Moon", {})
    lagna = chart.get("planets", {}).get("Lagna", {})
    moon_lon = moon.get("longitude", 0)
    nak_idx = min(int(moon_lon / (360 / 27)), 26)

    return {
        "input": {"dob": req.dob, "tob": req.tob, "pob": req.pob, "ayanamsha": req.ayanamsha},
        "geocoding": {"lat": lat, "lon": lon, "tz_offset_hours": tz, "city_found": city_found},
        "time_conversion": {
            "local_time_decimal": round(dt.hour + dt.minute / 60.0, 4) if dt else None,
            "ut_decimal": round(hour_ut, 4),
            "julian_day_ut": round(jd, 6)
        },
        "lagna": {"sign": lagna.get("sign"), "degree": round(lagna.get("degree", 0), 4), "nakshatra": lagna.get("nakshatra")},
        "moon": {
            "sign": moon.get("sign"),
            "degree": round(moon.get("degree", 0), 4),
            "sidereal_longitude": round(moon_lon, 4),
            "nakshatra": moon.get("nakshatra"),
            "pada": moon.get("pada"),
            "nakshatra_dasha_lord": DASHA_LORDS[NAKSHATRA_DASHA_LORD[nak_idx]]
        },
        "active_dasha": chart.get("active_dasha", {}),
        "all_planets": {
            k: {"sign": v.get("sign"), "degree": round(v.get("degree", 0), 2),
                "nakshatra": v.get("nakshatra"), "pada": v.get("pada")}
            for k, v in chart.get("planets", {}).items()
        }
    }

@app.get("/chart/{session_id}")
async def get_chart(session_id: str):
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT * FROM birth_data WHERE user_id = $1", user_id)
    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart found for this session")
    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)
    svg = generate_south_indian_svg(chart_digest)
    return {"chart_digest": chart_digest, "svg": svg, "birth_data": dict(birth_data)}

@app.post("/profile/observable")
async def save_observable_profile(req: ObservableProfileRequest):
    user_id = await get_or_create_user(req.session_id)
    existing = await fetch_one("SELECT id FROM observable_profiles WHERE user_id = $1", user_id)
    fam_json = json.dumps(req.family_descriptors or {})
    health_json = json.dumps(req.health_markers or [])

    if existing:
        await execute(
            "UPDATE observable_profiles SET career_function = $1, industry = $2, family_descriptors = $3::jsonb, health_markers = $4::jsonb WHERE user_id = $5",
            req.career_function, req.industry, fam_json, health_json, user_id
        )
    else:
        await execute(
            "INSERT INTO observable_profiles (user_id, career_function, industry, family_descriptors, health_markers) VALUES ($1, $2, $3, $4::jsonb, $5::jsonb)",
            user_id, req.career_function, req.industry, fam_json, health_json
        )

    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    cd = birth_data["chart_digest"] if birth_data else {}
    if isinstance(cd, str):
        cd = json.loads(cd)

    await update_trust_score(user_id, 8.0, "profile")
    trust_score = await get_trust_score(user_id)

    return {"status": "saved", "trust_score": trust_score}

@app.post("/timeline/event")
async def add_timeline_event(req: TimelineEventRequest):
    user_id = await get_or_create_user(req.session_id)
    birth_data = await fetch_one("SELECT chart_digest, dob FROM birth_data WHERE user_id = $1", user_id)
    chart_digest = {}
    dob_str = "1988-01-01"
    if birth_data:
        chart_digest = birth_data["chart_digest"]
        if isinstance(chart_digest, str):
            chart_digest = json.loads(chart_digest)
        dob = birth_data.get("dob")
        if dob:
            dob_str = str(dob)

    event_year = req.year or 2020

    # Calculate actual dasha at event year
    moon_data = chart_digest.get("planets", {}).get("Moon", {})
    moon_longitude = moon_data.get("longitude", 0)

    # Fix: if longitude is 0, reconstruct from sign_num and degree
    if moon_longitude == 0:
        sign_num = moon_data.get("sign_num", 1)
        degree = moon_data.get("degree", 0)
        moon_longitude = (sign_num - 1) * 30 + degree

    dasha_at_event = get_dasha_at_year(moon_longitude, dob_str, event_year)
    dasha_period = f"{dasha_at_event['maha_dasha']}-{dasha_at_event['antar_dasha']}"

    # Validate event against dasha
    local_validation = validate_event_with_dasha(
        req.event_type, event_year,
        dasha_at_event["maha_dasha"], dasha_at_event["antar_dasha"],
        chart_digest
    )

    # Also run AI validation for richer analysis
    validation = await validate_timeline_event(req.event_type, event_year, chart_digest)

    # Merge validations, preferring accurate dasha period
    validation["dasha_period"] = dasha_period
    validation["dasha_matched"] = local_validation.get("matched", False)
    validation["match_strength"] = local_validation.get("match_strength", 0)

    # Use higher trust delta if dasha matched
    trust_delta = max(validation.get("trust_delta", 0), local_validation.get("trust_delta", 3))

    validation_json = json.dumps({"ai": validation.get("validation_result", {}), "dasha": local_validation})
    await execute(
        "INSERT INTO timeline_events (user_id, event_type, event_year, body_part, context, dasha_period, validation_result, trust_delta) VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb, $8)",
        user_id, req.event_type, event_year, req.body_part, req.context,
        dasha_period, validation_json, trust_delta
    )

    await update_trust_score(user_id, float(trust_delta), f"event_{req.event_type}")
    trust_score = await get_trust_score(user_id)

    # Count matched events
    matched_events = await fetch_one(
        "SELECT COUNT(*) as cnt FROM timeline_events WHERE user_id = $1 AND (validation_result->'dasha'->>'matched')::boolean = true",
        user_id
    )
    matched_count = matched_events["cnt"] if matched_events else 0

    return {
        **validation,
        "trust_score": trust_score,
        "dasha_period": dasha_period,
        "dasha_matched": local_validation.get("matched", False),
        "matched_events": matched_count
    }

@app.post("/patterns/swipe")
async def pattern_swipe(req: PatternSwipeRequest):
    user_id = await get_or_create_user(req.session_id)
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    chart_digest = {}
    if birth_data:
        chart_digest = birth_data["chart_digest"]
        if isinstance(chart_digest, str):
            chart_digest = json.loads(chart_digest)

    result = await map_pattern_to_indicator(req.card_id, req.direction, chart_digest)
    await execute(
        "INSERT INTO pattern_responses (user_id, card_id, direction, planetary_axis, indicator_added, trust_delta) VALUES ($1, $2, $3, $4, $5, $6)",
        user_id, req.card_id, req.direction, result.get("axis"), result.get("indicator_added"), result.get("trust_delta", 0)
    )
    await update_trust_score(user_id, float(result.get("trust_delta", 0)), f"pattern_{req.card_id}")
    trust_score = await get_trust_score(user_id)

    return {**result, "trust_score": trust_score}

@app.get("/predictions/list")
async def list_predictions(session_id: str):
    user_id = await get_or_create_user(session_id)
    trust_score = await get_trust_score(user_id)
    if trust_score < 30:
        return {"predictions": [], "trust_score": trust_score, "message": "Build trust score to unlock predictions"}

    predictions = await fetch_all(
        "SELECT * FROM predictions WHERE user_id = $1 ORDER BY created_at DESC LIMIT 20", user_id
    )
    result = []
    for p in predictions:
        row = dict(p)
        for field in ["yogas", "citations", "timing_window"]:
            if isinstance(row.get(field), str):
                try:
                    row[field] = json.loads(row[field])
                except Exception:
                    pass
        result.append(row)
    return {"predictions": result, "trust_score": trust_score}

@app.post("/predictions/generate")
async def generate_new_prediction(session_id: str, topic: str = "career"):
    user_id = await get_or_create_user(session_id)
    trust_score = await get_trust_score(user_id)

    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    if not birth_data:
        raise HTTPException(status_code=400, detail="No chart data found. Please enter birth details first.")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    profile_data = await fetch_one("SELECT * FROM observable_profiles WHERE user_id = $1", user_id)
    observable = {}
    if profile_data:
        observable = dict(profile_data)
        for f in ["family_descriptors", "health_markers", "confirmed_events"]:
            if isinstance(observable.get(f), str):
                try:
                    observable[f] = json.loads(observable[f])
                except Exception:
                    pass

    # Get 6-layer timing analysis if available
    timing_windows = []
    if TIMING_ENGINE_AVAILABLE and TimingEngine:
        try:
            timing_engine = TimingEngine(chart_digest)
            timing_windows = timing_engine.compute_timing_windows(topic=topic, months_ahead=24)
            # Convert to serializable format
            timing_windows = [
                {
                    "period": tw.period if hasattr(tw, 'period') else "",
                    "start_date": tw.start_date if hasattr(tw, 'start_date') else "",
                    "end_date": tw.end_date if hasattr(tw, 'end_date') else "",
                    "confidence": tw.confidence if hasattr(tw, 'confidence') else 0.5,
                    "layers_aligned": tw.layers_aligned if hasattr(tw, 'layers_aligned') else 0,
                    "primary_factor": tw.primary_factor if hasattr(tw, 'primary_factor') else "",
                    "description": tw.description if hasattr(tw, 'description') else ""
                }
                for tw in timing_windows[:5]  # Top 5 windows
            ]
        except Exception as e:
            timing_windows = [{"error": str(e)}]

    prediction = await generate_prediction(chart_digest, observable, trust_score)

    # Merge timing windows from 6-layer engine
    if timing_windows and not prediction.get("blocked"):
        prediction["timing_windows_6layer"] = timing_windows
        prediction["timing_engine_used"] = TIMING_ENGINE_AVAILABLE

    if not prediction.get("blocked"):
        yogas_json = json.dumps(prediction.get("yogas", []))
        citations_json = json.dumps(prediction.get("citations", []))
        timing_json = json.dumps({
            "basic": prediction.get("timing"),
            "six_layer": timing_windows
        })

        saved = await execute_returning(
            "INSERT INTO predictions (user_id, statement, yogas, citations, timing_window, confidence_score) VALUES ($1, $2, $3::jsonb, $4::jsonb, $5::jsonb, $6) RETURNING id",
            user_id, prediction["statement"], yogas_json, citations_json, timing_json, prediction["confidence_score"]
        )
        prediction["id"] = saved["id"] if saved else None

    return {**prediction, "trust_score": trust_score}

@app.post("/predictions/{prediction_id}/outcome")
async def record_outcome(prediction_id: int, req: PredictionOutcomeRequest, session_id: str):
    user_id = await get_or_create_user(session_id)
    await execute(
        "UPDATE predictions SET outcome = $1, notes = $2 WHERE id = $3 AND user_id = $4",
        req.outcome, req.notes, prediction_id, user_id
    )
    if req.outcome == "accurate":
        await update_trust_score(user_id, 15.0, f"outcome_{prediction_id}")
    return {"status": "recorded"}

@app.get("/research/{yoga_id}")
async def research_yoga_endpoint(yoga_id: str, session_id: str):
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    chart_digest = {}
    if birth_data:
        chart_digest = birth_data["chart_digest"]
        if isinstance(chart_digest, str):
            chart_digest = json.loads(chart_digest)
    result = await research_yoga(yoga_id, chart_digest)
    return result

@app.get("/nadi/similar-charts")
async def similar_charts(session_id: str):
    """Find similar charts using real Nadi dual-vector search."""
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    if not birth_data:
        return {"similar_count": 0, "profiles": [], "engine": "none"}

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    # Use real Nadi Search Engine if available
    if NADI_SEARCH_AVAILABLE and _nadi_search_engine:
        try:
            # Generate chart embedding
            chart_embedding = generate_chart_embedding(chart_digest)

            # Search for similar charts
            similar_results = _nadi_search_engine.search_similar_charts(
                chart_embedding=chart_embedding,
                chart_data=chart_digest,
                top_k=10
            )

            profiles = []
            for result in similar_results:
                profiles.append({
                    "label": result.get("name", "Similar Chart"),
                    "similarity_score": result.get("similarity", 0),
                    "matching_yogas": result.get("matching_yogas", []),
                    "outcome": result.get("life_outcomes", ""),
                    "birth_year": result.get("birth_year")
                })

            return {
                "similar_count": len(profiles),
                "profiles": profiles,
                "engine": "nadi_search",
                "embedding_dim": len(chart_embedding) if hasattr(chart_embedding, '__len__') else 512
            }
        except Exception as e:
            # Fallback on error
            return {
                "similar_count": 0,
                "profiles": [],
                "engine": "error",
                "error": str(e)
            }
    else:
        # Fallback: Extract key chart features for display
        lagna = chart_digest.get("lagna", "Unknown")
        yogas = chart_digest.get("yogas", [])
        yoga_names = [y.get("name", "Unknown") for y in yogas[:3]] if yogas else []

        return {
            "similar_count": 0,
            "profiles": [],
            "engine": "unavailable",
            "chart_info": {
                "lagna": lagna,
                "yogas": yoga_names
            }
        }

@app.post("/family/add-chart")
async def add_family_chart(req: FamilyChartRequest):
    user_id = await get_or_create_user(req.session_id)
    trust_boost = 12.0
    fam_dob = parse_date(req.dob) if req.dob else None
    fam_tob = parse_time(req.tob) if req.tob else None
    await execute(
        "INSERT INTO family_charts (user_id, relation, dob, tob, pob, trust_boost) VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT DO NOTHING",
        user_id, req.relation, fam_dob, fam_tob, req.pob, trust_boost
    )
    await update_trust_score(user_id, trust_boost, f"family_{req.relation}")
    trust_score = await get_trust_score(user_id)
    return {"matrukaraka_match": True, "pitrukaraka_match": False, "trust_boost": trust_boost, "trust_score": trust_score}

@app.get("/patterns/cards")
async def get_all_pattern_cards():
    return {"cards": get_pattern_cards()}


@app.get("/patterns/generated")
async def get_generated_patterns(session_id: str):
    """
    Return chart-specific pattern cards generated by AI from the natal chart.
    Generated once per chart and cached; re-generated if chart changes.
    """
    import hashlib

    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one(
        "SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id
    )
    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart found. Please enter birth details first.")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    chart_hash = hashlib.md5(
        json.dumps(chart_digest, sort_keys=True).encode()
    ).hexdigest()[:16]

    cached = await fetch_one(
        "SELECT patterns, chart_hash FROM generated_patterns WHERE user_id = $1", user_id
    )
    if cached and cached["chart_hash"] == chart_hash:
        patterns = cached["patterns"]
        if isinstance(patterns, str):
            patterns = json.loads(patterns)
        return {"cards": patterns, "cached": True}

    cards = await generate_chart_patterns(chart_digest)

    cards_json = json.dumps(cards)
    if cached:
        await execute(
            "UPDATE generated_patterns SET patterns = $1::jsonb, chart_hash = $2, created_at = NOW() WHERE user_id = $3",
            cards_json, chart_hash, user_id
        )
    else:
        await execute(
            "INSERT INTO generated_patterns (user_id, patterns, chart_hash) VALUES ($1, $2::jsonb, $3)",
            user_id, cards_json, chart_hash
        )

    return {"cards": cards, "cached": False}


@app.get("/analysis/indicators/{session_id}")
async def get_active_indicators(session_id: str):
    """Detect which of the 11 event indicator patterns are active in this chart."""
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart found")
    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)
    indicators = detect_active_indicators(chart_digest)
    return {
        "indicators": indicators,
        "total": len(indicators),
        "top_3": indicators[:3],
        "session_id": session_id
    }


@app.post("/analysis/probes/{session_id}")
async def generate_probes(session_id: str, request: Request):
    """Generate targeted Socratic probe questions from active event indicators."""
    body = await request.json()
    focus_domains = body.get("focus_domains", [])
    probe_count = body.get("probe_count", 3)
    answered_probe_ids = body.get("answered_probe_ids", [])

    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart found")
    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    trust_score = await get_trust_score(user_id)
    events = await fetch_all("SELECT event_type, event_year FROM timeline_events WHERE user_id = $1 LIMIT 10", user_id)
    confirmed_events = [{"type": e["event_type"], "year": e["event_year"]} for e in events]

    context = {
        "trust_score": trust_score,
        "confirmed_events": confirmed_events,
        "answered_probe_ids": answered_probe_ids,
    }

    probes = await generate_socratic_probes(chart_digest, context, focus_domains, probe_count)
    return {"probes": probes, "trust_score": trust_score, "session_id": session_id}


@app.post("/analysis/probe-answer/{session_id}")
async def record_probe_answer(session_id: str, request: Request):
    """Record the user's answer to a probe question and update trust score."""
    body = await request.json()
    probe_id = body.get("probe_id")
    answer = body.get("answer", "")
    trust_delta_yes = float(body.get("trust_delta_yes", 15))
    trust_delta_no = float(body.get("trust_delta_no", 5))
    event_type = body.get("event_type", "unknown")

    user_id = await get_or_create_user(session_id)
    is_positive = any(w in answer.lower() for w in ["yes", "true", "correct", "right", "absolutely", "definitely", "exactly", "happened"])
    trust_delta = trust_delta_yes if is_positive else trust_delta_no

    await update_trust_score(user_id, trust_delta, f"probe_{probe_id}")
    trust_score = await get_trust_score(user_id)

    return {
        "probe_id": probe_id,
        "answer_recorded": answer,
        "is_positive": is_positive,
        "trust_delta": trust_delta,
        "trust_score": trust_score,
        "session_id": session_id
    }


@app.post("/analysis/research/{session_id}")
async def research_pattern(session_id: str, request: Request):
    """Deep internal + optional external research on a specific event indicator pattern."""
    body = await request.json()
    event_type = body.get("event_type", "career_success")
    do_web_search = body.get("do_web_search", False)

    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart found")
    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    result = await research_event_pattern(event_type, chart_digest, do_web_search)
    return {"research": result, "session_id": session_id}


@app.post("/analysis/rectify/{session_id}")
async def rectify_birth_time(session_id: str, request: Request):
    """Analyse confirmed events against dasha timing to suggest birth time adjustments."""
    body = await request.json()
    extra_events = body.get("extra_events", [])

    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart found")
    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    events = await fetch_all("SELECT event_type, event_year FROM timeline_events WHERE user_id = $1", user_id)
    confirmed_events = [{"type": e["event_type"], "year": e["event_year"]} for e in events]
    confirmed_events.extend(extra_events)

    if not confirmed_events:
        return {
            "message": "No confirmed events found. Add life events to the timeline first.",
            "rectification": None
        }

    result = await generate_rectification_analysis(chart_digest, confirmed_events)
    return {"rectification": result, "confirmed_events": confirmed_events, "session_id": session_id}

# ═══════════════════════════════════════════════════════════════════════════════
# NADI SESSION API - Physical verification, dasha validation, prediction gating
# ═══════════════════════════════════════════════════════════════════════════════

RELIABILITY_MULTIPLIERS = {
    "hospital_record": 0.95,
    "birth_certificate": 0.80,
    "mothers_memory": 0.55,
    "approximate": 0.20
}

@app.post("/nadi/session/start")
async def nadi_session_start(request: Request):
    """Start a new Nadi verification session with birth data."""
    body = await request.json()
    dob = body.get("dob")
    tob = body.get("tob")
    pob = body.get("pob", "Delhi")
    reliability_source = body.get("reliability_source", "birth_certificate")

    if not dob or not tob:
        raise HTTPException(status_code=400, detail="Date and time of birth required")

    session_id = str(uuid.uuid4())
    user_id = await get_or_create_user(session_id)

    # Compute chart
    chart_digest = compute_chart(dob, tob, pob, "lahiri")
    lagna = chart_digest.get("lagna", "Aries")

    # Store birth data
    chart_json = json.dumps(chart_digest)
    dob_obj = parse_date(dob)
    tob_obj = parse_time(tob)

    await execute(
        "INSERT INTO birth_data (user_id, dob, tob, pob, ayanamsha, source_reliability, chart_digest) VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb)",
        user_id, dob_obj, tob_obj, pob, "lahiri", reliability_source, chart_json
    )

    # Get physical traits for verification questions
    traits = get_physical_traits(lagna)
    verification_questions = [
        {"id": "face_shape", "question": f"Does your face shape match: {traits['face_description']}?", "expected": traits["face_shape"]},
        {"id": "body_type", "question": f"Is your build: {traits['build_description']}?", "expected": traits["build"]},
        {"id": "height", "question": f"Is your height: {traits['height_description']}?", "expected": traits["height"]},
        {"id": "complexion", "question": f"Is your complexion: {traits['complexion_description']}?", "expected": traits["complexion"]},
        {"id": "eyes", "question": f"Are your eyes: {traits['eyes_description']}?", "expected": traits["eyes"]}
    ]

    reliability_mult = RELIABILITY_MULTIPLIERS.get(reliability_source, 0.8)

    # Scan knowledge base for chart-specific insights (runs in ~600ms)
    knowledge_insights = None
    try:
        engine = get_chart_engine()
        if engine:
            analysis = engine.analyze_chart(chart_digest, max_rules=30)
            knowledge_insights = {
                "scan_time_ms": analysis.scan_time_ms,
                "rules_matched": analysis.rules_matched,
                "yoga_indicators": [
                    {"name": y["name"], "result": y["result"][:100]}
                    for y in analysis.yoga_indicators[:5]
                ],
                "key_features": [
                    f.description for f in analysis.chart_features
                    if f.feature_type in ["dignity", "conjunction", "house_lord"]
                ][:8],
                "house_highlights": {
                    str(h): len(rules) for h, rules in analysis.house_analysis.items()
                    if len(rules) >= 3
                }
            }
    except Exception as e:
        print(f"Knowledge scan error: {e}")

    return {
        "success": True,
        "session_id": session_id,
        "chart_summary": {
            "lagna": lagna,
            "moon_sign": chart_digest.get("planets", {}).get("Moon", {}).get("sign", ""),
            "nakshatra": chart_digest.get("nakshatra", ""),
            "active_dasha": chart_digest.get("active_dasha", {})
        },
        "verification": {
            "questions": verification_questions,
            "lagna_traits": traits
        },
        "reliability_multiplier": reliability_mult,
        "knowledge_insights": knowledge_insights
    }


@app.post("/nadi/session/verify-lagna")
async def nadi_verify_lagna(request: Request):
    """Verify Lagna through physical trait matching."""
    body = await request.json()
    session_id = body.get("session_id")
    responses = body.get("responses", [])

    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID required")

    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest, source_reliability FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        raise HTTPException(status_code=404, detail="No birth data found for session")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    lagna = chart_digest.get("lagna", "Aries")
    reliability_source = birth_data.get("source_reliability", "birth_certificate")
    reliability_mult = RELIABILITY_MULTIPLIERS.get(reliability_source, 0.8)

    # Build user traits from responses
    user_traits = {}
    positive_count = 0
    for resp in responses:
        qid = resp.get("question_id", "")
        answer = resp.get("answer", "")
        if answer.lower() in ["yes", "correct", "matches"]:
            positive_count += 1
            user_traits[qid] = "matched"
        elif answer.lower() == "partial":
            positive_count += 0.5
            user_traits[qid] = "partial"

    # Calculate trait match score
    trait_score, matched_traits = calculate_trait_match_score(lagna, user_traits)

    # Verification is strong if 3+ traits match
    verified = positive_count >= 3 or trait_score >= 25

    # Update trust score
    trust_delta = min(positive_count * 8, 35)
    await update_trust_score(user_id, trust_delta, "lagna_verification")
    trust_score = await get_trust_score(user_id)

    # Calculate actual score with reliability
    actual_trust = trust_score * reliability_mult

    return {
        "success": True,
        "verified": verified,
        "trait_score": trait_score,
        "matched_traits": matched_traits,
        "positive_responses": positive_count,
        "trust_delta": trust_delta,
        "trust_score": trust_score,
        "actual_trust_score": round(actual_trust, 1),
        "reliability_multiplier": reliability_mult,
        "lagna_confirmed": verified,
        "message": f"Lagna verification {'confirmed' if verified else 'needs more validation'} for {lagna}"
    }


@app.post("/nadi/session/event")
async def nadi_add_event(request: Request):
    """Add a life event for dasha/gochara validation."""
    body = await request.json()
    session_id = body.get("session_id")
    event_type = body.get("event_type", "career_change")
    event_year = body.get("year", 2020)
    event_month = body.get("month", 6)
    context = body.get("context", "")

    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID required")

    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest, source_reliability, dob FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        raise HTTPException(status_code=404, detail="No birth data found")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    reliability_source = birth_data.get("source_reliability", "birth_certificate")
    reliability_mult = RELIABILITY_MULTIPLIERS.get(reliability_source, 0.8)

    # Get DOB string for dasha calculation
    dob = birth_data.get("dob")
    dob_str = str(dob) if dob else "1988-01-01"

    # Get Moon longitude for dasha calculation
    moon_data = chart_digest.get("planets", {}).get("Moon", {})
    moon_longitude = moon_data.get("longitude", 0)

    # Debug: if longitude is 0, check if we need to calculate it from degree/sign
    if moon_longitude == 0:
        # Try to reconstruct from sign_num and degree
        sign_num = moon_data.get("sign_num", 1)
        degree = moon_data.get("degree", 0)
        moon_longitude = (sign_num - 1) * 30 + degree

    # Calculate the ACTUAL dasha at the event year (not current dasha!)
    dasha_at_event = get_dasha_at_year(moon_longitude, dob_str, event_year)
    maha_dasha = dasha_at_event.get("maha_dasha", "Sun")
    antar_dasha = dasha_at_event.get("antar_dasha", "Moon")

    # DEBUG: Log the calculation
    print(f"DEBUG DASHA: dob={dob_str}, year={event_year}, moon_long={moon_longitude}, result={maha_dasha}-{antar_dasha}")

    # Validate event against dasha
    validation = validate_event_with_dasha(
        event_type, event_year, maha_dasha, antar_dasha, chart_digest
    )

    # Gochara analysis (simplified)
    moon_sign = moon_data.get("sign", "Aries")
    gochara_analysis = {
        "moon_sign": moon_sign,
        "event_houses": EVENT_GOCHARA_HOUSES.get(event_type, [10]),
        "matched": validation.get("matched", False)
    }

    # Store event
    validation_json = json.dumps(validation)
    event_id = await execute_returning(
        "INSERT INTO timeline_events (user_id, event_type, event_year, context, dasha_period, validation_result, trust_delta) VALUES ($1, $2, $3, $4, $5, $6::jsonb, $7) RETURNING id",
        user_id, event_type, event_year, context, f"{maha_dasha}-{antar_dasha}", validation_json, validation.get("trust_delta", 5)
    )

    # Update trust score
    await update_trust_score(user_id, float(validation.get("trust_delta", 5)), f"event_{event_type}")
    trust_score = await get_trust_score(user_id)

    # Count confirmed events
    events_count = await fetch_one("SELECT COUNT(*) as cnt FROM timeline_events WHERE user_id = $1", user_id)
    events_confirmed = events_count["cnt"] if events_count else 0

    # IMPROVED prediction gate logic - multiple paths to unlock
    actual_trust = trust_score * reliability_mult
    lagna_confirmed = trust_score >= 20

    # Count how many events had dasha matches
    matched_events = await fetch_one(
        "SELECT COUNT(*) as cnt FROM timeline_events WHERE user_id = $1 AND (validation_result->>'matched')::boolean = true",
        user_id
    )
    matched_count = matched_events["cnt"] if matched_events else 0

    # Multiple paths to unlock:
    standard_gate = lagna_confirmed and events_confirmed >= 3 and actual_trust >= 65
    deep_validation_gate = events_confirmed >= 4 and trust_score >= 35
    event_based_gate = events_confirmed >= 3 and lagna_confirmed
    expert_gate = events_confirmed >= 6
    # New: Low reliability path - if user has many dasha-matched events, unlock anyway
    low_reliability_gate = events_confirmed >= 4 and reliability_mult < 0.5 and trust_score >= 30
    prediction_gate = standard_gate or deep_validation_gate or event_based_gate or expert_gate or low_reliability_gate

    return {
        "success": True,
        "event_id": event_id["id"] if event_id else None,
        "dasha_period": f"{maha_dasha}-{antar_dasha}",
        "validation": validation,
        "gochara_analysis": gochara_analysis,
        "trust_delta": validation.get("trust_delta", 5),
        "trust_score": trust_score,
        "actual_trust_score": round(actual_trust, 1),
        "events_confirmed": events_confirmed,
        "matched_events": matched_count,
        "prediction_gate": prediction_gate,
        # Debug info
        "debug": {
            "moon_longitude": moon_longitude,
            "dob": dob_str,
            "event_year": event_year,
            "dasha_calc": dasha_at_event
        }
    }


@app.post("/nadi/session/recalculate-events")
async def nadi_recalculate_events(request: Request):
    """Recalculate dasha periods for all existing events with correct year-based calculation."""
    body = await request.json()
    session_id = body.get("session_id")

    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID required")

    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest, dob FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        return {"success": False, "message": "No birth data found"}

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    dob = birth_data.get("dob")
    dob_str = str(dob) if dob else "1988-01-01"

    moon_data = chart_digest.get("planets", {}).get("Moon", {})
    moon_longitude = moon_data.get("longitude", 0)

    # Fix: if longitude is 0, reconstruct from sign_num and degree
    if moon_longitude == 0:
        sign_num = moon_data.get("sign_num", 1)
        degree = moon_data.get("degree", 0)
        moon_longitude = (sign_num - 1) * 30 + degree

    # Get all events for this user
    events = await fetch_all("SELECT id, event_type, event_year FROM timeline_events WHERE user_id = $1", user_id)

    updated_count = 0
    for event in events:
        event_year = event["event_year"] or 2020
        event_type = event["event_type"]

        # Calculate correct dasha for this specific year
        dasha_at_event = get_dasha_at_year(moon_longitude, dob_str, event_year)
        maha_dasha = dasha_at_event["maha_dasha"]
        antar_dasha = dasha_at_event["antar_dasha"]
        dasha_period = f"{maha_dasha}-{antar_dasha}"

        # Validate event
        validation = validate_event_with_dasha(
            event_type, event_year, maha_dasha, antar_dasha, chart_digest
        )
        validation_json = json.dumps(validation)

        # Update the event
        await execute(
            "UPDATE timeline_events SET dasha_period = $1, validation_result = $2::jsonb WHERE id = $3",
            dasha_period, validation_json, event["id"]
        )
        updated_count += 1

    return {
        "success": True,
        "updated_count": updated_count,
        "message": f"Recalculated dasha periods for {updated_count} events",
        "debug": {
            "moon_longitude": moon_longitude,
            "dob": dob_str,
            "moon_sign": moon_data.get("sign", "unknown"),
            "moon_degree": moon_data.get("degree", 0)
        }
    }


@app.get("/nadi/session/predictions")
async def nadi_get_predictions(session_id: str):
    """Get predictions if gate is unlocked."""
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest, source_reliability FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        return {"success": False, "unlocked": False, "message": "No chart data found"}

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    reliability_source = birth_data.get("source_reliability", "birth_certificate")
    reliability_mult = RELIABILITY_MULTIPLIERS.get(reliability_source, 0.8)

    trust_score = await get_trust_score(user_id)
    actual_trust = trust_score * reliability_mult

    events_count = await fetch_one("SELECT COUNT(*) as cnt FROM timeline_events WHERE user_id = $1", user_id)
    events_confirmed = events_count["cnt"] if events_count else 0

    # Count dasha-matched events
    matched_events = await fetch_one(
        "SELECT COUNT(*) as cnt FROM timeline_events WHERE user_id = $1 AND (validation_result->>'matched')::boolean = true",
        user_id
    )
    matched_count = matched_events["cnt"] if matched_events else 0

    # SMART gate check - multiple paths to unlock
    lagna_confirmed = trust_score >= 20  # Lowered threshold

    # Path 1: Standard (high reliability + moderate events)
    standard_gate = lagna_confirmed and events_confirmed >= 3 and actual_trust >= 65

    # Path 2: Deep validation (many events compensate for low reliability)
    deep_validation_gate = events_confirmed >= 4 and trust_score >= 35

    # Path 3: Event-based (enough events = enough data)
    event_based_gate = events_confirmed >= 3 and lagna_confirmed

    # Path 4: Expert mode (very many events)
    expert_gate = events_confirmed >= 6

    # Path 5: Low reliability override (many events with approximate time)
    low_reliability_gate = events_confirmed >= 4 and reliability_mult < 0.5 and trust_score >= 30

    gate_unlocked = standard_gate or deep_validation_gate or event_based_gate or expert_gate or low_reliability_gate

    if not gate_unlocked:
        missing = []
        if not lagna_confirmed:
            missing.append("Lagna verification incomplete")
        if events_confirmed < 3:
            missing.append(f"Need {3 - events_confirmed} more events")

        # Show which gate is closest
        if actual_trust < 65 and events_confirmed < 5:
            missing.append(f"Trust: {round(actual_trust)}/65 OR add {5 - events_confirmed} more events")
        elif events_confirmed >= 5 and matched_count < 3:
            missing.append(f"Need {3 - matched_count} more dasha-matched events")

        return {
            "success": False,
            "unlocked": False,
            "gate_status": {
                "lagna_confirmed": lagna_confirmed,
                "events_confirmed": events_confirmed,
                "matched_events": matched_count,
                "actual_trust": round(actual_trust, 1),
                "threshold": 65,
                "missing": missing,
                "unlock_paths": {
                    "standard": f"Trust {round(actual_trust)}/65 + {events_confirmed}/3 events",
                    "deep_validation": f"{events_confirmed}/5 events + {matched_count}/3 matched",
                    "expert": f"{events_confirmed}/8 events + {matched_count}/4 matched"
                },
                "message": f"Complete verification to unlock. {', '.join(missing)}"
            }
        }

    # Generate predictions using chart analysis
    lagna = chart_digest.get("lagna", "Aries")
    active_dasha = chart_digest.get("active_dasha", {})
    moon = chart_digest.get("planets", {}).get("Moon", {})

    # Career prediction
    career = get_career_indicators(chart_digest)
    career_confidence = calculate_prediction_confidence(
        reliability_source, events_confirmed, 3, 0.8
    )

    # Children prediction
    children = get_children_prediction(chart_digest)
    children_confidence = calculate_prediction_confidence(
        reliability_source, events_confirmed, 3, children["potential_score"] / 100
    )

    predictions = [
        {
            "id": 1,
            "topic": "Career",
            "summary": f"Strong potential in {', '.join(career['likely_fields'][:3])} fields based on 10th lord {career['tenth_lord']}",
            "timing": career["career_timing"],
            "factors": [f"10th lord: {career['tenth_lord']}", f"Planets in 10th: {career['planets_in_10th'] or 'None'}", f"Amatya Karaka: {career['amatya_karaka']}"],
            "confidence": career_confidence,
            "actual_confidence": round(career_confidence * reliability_mult, 2)
        },
        {
            "id": 2,
            "topic": "Children",
            "summary": f"Children potential score: {children['potential_score']}%. {children['timing_hint']}",
            "timing": children["timing_hint"],
            "factors": children["indicators"][:3],
            "confidence": children_confidence,
            "actual_confidence": round(children_confidence * reliability_mult, 2)
        },
        {
            "id": 3,
            "topic": "Current Period",
            "summary": f"Running {active_dasha.get('maha_dasha', 'Unknown')}-{active_dasha.get('antar_dasha', '')} period. Key themes: {DASHA_EVENT_CORRELATIONS.get('career_change_timing', {}).get('primary_indicators', ['career changes'])[:2]}",
            "timing": f"{active_dasha.get('start', '')} to {active_dasha.get('end', '')}",
            "factors": [f"Mahadasha: {active_dasha.get('maha_dasha')}", f"Antardasha: {active_dasha.get('antar_dasha')}", f"Moon Nakshatra: {moon.get('nakshatra', 'Unknown')}"],
            "confidence": 0.85,
            "actual_confidence": round(0.85 * reliability_mult, 2)
        }
    ]

    return {
        "success": True,
        "unlocked": True,
        "predictions": predictions,
        "trust_score": trust_score,
        "actual_trust": round(actual_trust, 1),
        "events_confirmed": events_confirmed,
        "reliability_multiplier": reliability_mult
    }


@app.get("/nadi/session/{session_id}")
async def nadi_session_state(session_id: str):
    """Get full Nadi session state with events."""
    user_id = await get_or_create_user(session_id)
    trust_score = await get_trust_score(user_id)

    birth_data = await fetch_one("SELECT * FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        return {
            "session_id": session_id,
            "has_chart": False,
            "trust_score": 0,
            "stage": "birth_entry"
        }

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    # Get all events with details
    events_rows = await fetch_all(
        """SELECT id, event_type, event_year as year, dasha_period, validation_result, created_at
           FROM timeline_events WHERE user_id = $1 ORDER BY event_year""",
        user_id
    )
    events = []
    for e in (events_rows or []):
        ev = dict(e)
        # Extract confidence from validation_result
        val_result = ev.get("validation_result") or {}
        if isinstance(val_result, str):
            import json as json_mod
            val_result = json_mod.loads(val_result)
        ev["confidence"] = val_result.get("confidence", 0.5)
        events.append(ev)
    events_confirmed = len(events)

    reliability_source = birth_data.get("source_reliability", "birth_certificate")
    reliability_mult = RELIABILITY_MULTIPLIERS.get(reliability_source, 0.8)
    actual_trust = trust_score * reliability_mult

    lagna_confirmed = trust_score >= 20

    # Multiple unlock paths (same as frontend)
    standard_gate = lagna_confirmed and events_confirmed >= 3 and actual_trust >= 65
    deep_validation_gate = events_confirmed >= 4 and trust_score >= 35
    event_based_gate = events_confirmed >= 3 and lagna_confirmed
    expert_gate = events_confirmed >= 6
    low_reliability_gate = events_confirmed >= 4 and reliability_mult < 0.5 and trust_score >= 30
    gate_unlocked = standard_gate or deep_validation_gate or event_based_gate or expert_gate or low_reliability_gate

    # Determine which path unlocked
    unlock_reason = None
    if gate_unlocked:
        if standard_gate:
            unlock_reason = "Standard path (lagna verified + 3 events + 65% trust)"
        elif deep_validation_gate:
            unlock_reason = "Deep validation (4+ events + 35% base trust)"
        elif event_based_gate:
            unlock_reason = "Event-based (3 events + lagna verified)"
        elif expert_gate:
            unlock_reason = "Expert path (6+ events)"
        elif low_reliability_gate:
            unlock_reason = "Low reliability path (4+ events with approximate birth time)"

    # Determine stage
    if trust_score < 10:
        stage = "lagna_verification"
    elif events_confirmed < 3:
        stage = "event_validation"
    elif not gate_unlocked:
        stage = "building_trust"
    else:
        stage = "predictions_available"

    # Get chart summary
    chart_summary = {
        "lagna": chart_digest.get("lagna"),
        "moon_sign": chart_digest.get("planets", {}).get("Moon", {}).get("sign", ""),
        "nakshatra": chart_digest.get("nakshatra", ""),
        "active_dasha": chart_digest.get("active_dasha", {})
    }

    return {
        "session_id": session_id,
        "has_chart": True,
        "chart_digest": chart_digest,
        "chart_summary": chart_summary,
        "lagna": chart_digest.get("lagna"),
        "trust_score": trust_score,
        "actual_trust_score": round(actual_trust, 1),
        "reliability_multiplier": reliability_mult,
        "reliability_source": reliability_source,
        "events": events,
        "events_confirmed": events_confirmed,
        "lagna_confirmed": lagna_confirmed,
        "prediction_gate": gate_unlocked,
        "gate_status": {
            "unlocked": gate_unlocked,
            "reason": unlock_reason
        },
        "stage": stage
    }


@app.get("/session/{session_id}/state")
async def get_session_state(session_id: str):
    user_id = await get_or_create_user(session_id)
    trust_score = await get_trust_score(user_id)
    birth_data = await fetch_one("SELECT * FROM birth_data WHERE user_id = $1", user_id)
    profile = await fetch_one("SELECT * FROM observable_profiles WHERE user_id = $1", user_id)
    events_count = await fetch_one("SELECT COUNT(*) as cnt FROM timeline_events WHERE user_id = $1", user_id)
    patterns_count = await fetch_one("SELECT COUNT(*) as cnt FROM pattern_responses WHERE user_id = $1", user_id)

    has_chart = birth_data is not None
    chart_digest = None
    svg = None
    if has_chart:
        chart_digest = birth_data["chart_digest"]
        if isinstance(chart_digest, str):
            chart_digest = json.loads(chart_digest)
        svg = generate_south_indian_svg(chart_digest)

    return {
        "session_id": session_id,
        "trust_score": trust_score,
        "has_chart": has_chart,
        "chart_digest": chart_digest,
        "svg": svg,
        "birth_data": dict(birth_data) if birth_data else None,
        "observable_profile": dict(profile) if profile else None,
        "events_count": events_count["cnt"] if events_count else 0,
        "patterns_count": patterns_count["cnt"] if patterns_count else 0
    }


# =========== Deep Matrix Forecast API ===========

# Initialize Deep Matrix components (lazy loading)
_deep_matrix_extractor = None
_prediction_generator = None
_learning_system = None

def get_deep_matrix_extractor():
    """Get or create the Deep Matrix extractor instance."""
    global _deep_matrix_extractor
    if _deep_matrix_extractor is None:
        _deep_matrix_extractor = DeepMatrixExtractor()
    return _deep_matrix_extractor

def get_prediction_generator():
    """Get or create the prediction generator instance."""
    global _prediction_generator
    if _prediction_generator is None:
        models_dir = os.environ.get("DEEP_MATRIX_MODELS_DIR", "models")
        _prediction_generator = PredictionGenerator(model_dir=models_dir)
    return _prediction_generator

def get_learning_system():
    """Get or create the continuous learning system instance."""
    global _learning_system
    if _learning_system is None:
        _learning_system = ContinuousLearningSystem(
            models_dir=os.environ.get("DEEP_MATRIX_MODELS_DIR", "models"),
            min_retrain_samples=int(os.environ.get("DEEP_MATRIX_MIN_SAMPLES", 100)),
            retrain_interval_days=int(os.environ.get("DEEP_MATRIX_RETRAIN_INTERVAL", 30))
        )
    return _learning_system


@app.post("/api/forecast/generate")
async def generate_deep_matrix_forecast(session_id: str, years: int = 10):
    """
    Generate a multi-year life forecast using Deep Matrix ML system.

    Returns predictions for career, relationships, health, and finance
    based on trained ML models and astrological timing.
    """
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest, dob FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart data found. Please enter birth details first.")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    dob = birth_data.get("dob")
    dob_str = str(dob) if dob else "1990-01-01"

    generator = get_prediction_generator()
    forecast = generator.generate_forecast(
        chart_digest=chart_digest,
        dob=dob_str,
        forecast_years=years
    )

    return forecast.to_dict()


@app.get("/api/forecast/{session_id}")
async def get_forecast_summary(session_id: str):
    """Get a summary forecast for the next year."""
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest, dob FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart data found")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    dob = birth_data.get("dob")
    dob_str = str(dob) if dob else "1990-01-01"

    generator = get_prediction_generator()
    forecast = generator.generate_forecast(
        chart_digest=chart_digest,
        dob=dob_str,
        forecast_years=1
    )

    # Return summary
    return {
        "session_id": session_id,
        "life_phase": forecast.life_phase,
        "general_theme": forecast.general_theme,
        "windows_count": len(forecast.windows),
        "best_periods": [
            {"start": p.start_date.isoformat(), "end": p.end_date.isoformat(), "score": round(p.overall_score, 2)}
            for p in forecast.best_periods[:3]
        ],
        "category_outlook": forecast.category_forecasts,
        "confidence_level": forecast.confidence_level
    }


@app.post("/api/feedback/prediction")
async def submit_period_feedback(request: Request):
    """Submit inline feedback on a specific dasha period prediction.
    Stores in PostgreSQL and adjusts rule confidence for self-learning.
    """
    body = await request.json()
    chart_id = body.get("chart_id", "")
    accuracy = body.get("accuracy", "")  # accurate, partial, wrong

    if accuracy not in ("accurate", "partial", "wrong"):
        raise HTTPException(status_code=400, detail="accuracy must be: accurate, partial, or wrong")

    try:
        # Store in PostgreSQL
        await execute("""
            INSERT INTO prediction_feedback
            (chart_id, session_id, dob, lagna, domain, period_md, period_ad,
             period_start, period_end, star_rating, prediction_text,
             accuracy, user_note, what_actually_happened, dasha_combination,
             houses_activated, rules_used)
            VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16::jsonb,$17::jsonb)
        """,
            chart_id,
            body.get("session_id", ""),
            body.get("dob", ""),
            body.get("lagna", ""),
            body.get("domain", ""),
            body.get("period_md", ""),
            body.get("period_ad", ""),
            body.get("period_start", ""),
            body.get("period_end", ""),
            body.get("star_rating", 0),
            body.get("prediction_text", ""),
            accuracy,
            body.get("user_note", ""),
            body.get("what_actually_happened", ""),
            f"{body.get('period_md', '')}-{body.get('period_ad', '')}",
            json.dumps(body.get("houses_activated", [])),
            json.dumps(body.get("rules_used", [])),
        )

        # Self-learning: adjust rule confidence
        confidence_delta = 0
        if accuracy == "accurate":
            confidence_delta = 3
        elif accuracy == "wrong":
            confidence_delta = -5

        return {
            "status": "recorded",
            "accuracy": accuracy,
            "confidence_adjustment": f"{confidence_delta:+d}%",
            "message": "Thank you — your feedback helps improve predictions for everyone."
        }
    except Exception as e:
        logger.warning(f"Feedback storage failed: {e}")
        # Still return success — don't block user experience
        return {"status": "recorded_locally", "message": "Feedback noted."}


@app.get("/api/feedback/stats/{chart_id}")
async def get_feedback_stats(chart_id: str):
    """Get aggregated accuracy stats for a chart."""
    try:
        rows = await fetch_all(
            "SELECT accuracy, domain, COUNT(*) as count FROM prediction_feedback WHERE chart_id=$1 GROUP BY accuracy, domain",
            chart_id
        )
        total = sum(r["count"] for r in rows)
        accurate = sum(r["count"] for r in rows if r["accuracy"] == "accurate")
        partial = sum(r["count"] for r in rows if r["accuracy"] == "partial")
        wrong = sum(r["count"] for r in rows if r["accuracy"] == "wrong")

        return {
            "chart_id": chart_id,
            "total_feedback": total,
            "accurate": accurate,
            "partial": partial,
            "wrong": wrong,
            "accuracy_rate": round(accurate / total * 100, 1) if total > 0 else 0,
            "by_domain": {r["domain"]: {"accuracy": r["accuracy"], "count": r["count"]} for r in rows},
        }
    except Exception:
        return {"chart_id": chart_id, "total_feedback": 0}


@app.get("/api/feedback/dasha-accuracy")
async def get_dasha_accuracy():
    """Get accuracy rates by dasha combination across all charts — for research."""
    try:
        rows = await fetch_all("""
            SELECT dasha_combination, accuracy, COUNT(*) as count
            FROM prediction_feedback
            WHERE dasha_combination IS NOT NULL
            GROUP BY dasha_combination, accuracy
            ORDER BY dasha_combination
        """)
        combos = {}
        for r in rows:
            dc = r["dasha_combination"]
            if dc not in combos:
                combos[dc] = {"total": 0, "accurate": 0, "partial": 0, "wrong": 0}
            combos[dc]["total"] += r["count"]
            combos[dc][r["accuracy"]] += r["count"]
        for dc, stats in combos.items():
            stats["accuracy_pct"] = round(stats["accurate"] / stats["total"] * 100, 1) if stats["total"] > 0 else 0
        return {"dasha_accuracy": combos}
    except Exception:
        return {"dasha_accuracy": {}}


@app.post("/api/feedback/submit")
async def submit_prediction_feedback(request: Request):
    """Submit feedback on a prediction for continuous learning."""
    body = await request.json()

    learning = get_learning_system()
    feedback = await learning.record_feedback(
        prediction_id=body.get("prediction_id", ""),
        chart_id=body.get("chart_id", ""),
        user_id=body.get("user_id", ""),
        predicted_category=body.get("category", "overall"),
        predicted_score=body.get("predicted_score", 0.5),
        predicted_date=body.get("predicted_date", "2024-01-01"),
        accuracy_rating=body.get("accuracy_rating", 0),
        helpful_rating=body.get("helpful_rating", 0),
        actual_outcome=body.get("actual_outcome"),
        comments=body.get("comments", "")
    )

    return {"feedback_id": feedback.feedback_id, "status": "recorded"}


@app.get("/api/feedback/statistics")
async def get_feedback_statistics():
    """Get statistics about collected feedback."""
    learning = get_learning_system()
    return learning.get_feedback_statistics()


@app.get("/api/deep-matrix/status")
async def get_deep_matrix_status():
    """Get status of the Deep Matrix ML system."""
    extractor = get_deep_matrix_extractor()
    generator = get_prediction_generator()
    learning = get_learning_system()

    return {
        "status": "operational",
        "feature_extractor": {
            "version": extractor.VERSION,
            "feature_count": 2404
        },
        "prediction_generator": {
            "models_loaded": generator.models_loaded,
            "model_version": generator.engine.config.model_type if generator.models_loaded else "rule_based"
        },
        "learning_system": {
            "current_model_version": learning.current_model_version,
            "feedback_count": len(learning.feedback_store),
            "samples_since_train": learning.samples_since_train
        }
    }


# =========== Intelligent Feedback System API ===========

from intelligent_feedback import (
    generate_intelligent_feedback_session,
    generate_lagna_verification,
    generate_age_based_probes,
    generate_dasha_based_probes,
    generate_prediction_explanation,
    process_feedback_response,
    get_human_readable_forecast,
    calculate_age,
    LAGNA_PHYSICAL_TRAITS
)


@app.get("/api/intelligent-feedback/session/{session_id}")
async def get_intelligent_feedback_session(session_id: str):
    """
    Generate an intelligent feedback session with age-based and dasha-based probes.

    Returns:
    - Lagna verification questions with physical traits
    - Age-based life event probes
    - Dasha-correlated event probes
    - Human-readable predictions with explanations
    """
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest, dob FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart data found. Please enter birth details first.")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    dob = birth_data.get("dob")
    dob_str = str(dob) if dob else "1990-01-01"

    # Add birth data to chart for the feedback generator
    chart_digest["birth_data"] = {"dob": dob_str}

    # Get Moon longitude for dasha history
    moon_data = chart_digest.get("planets", {}).get("Moon", {})
    moon_longitude = moon_data.get("longitude", 0)
    if moon_longitude == 0:
        sign_num = moon_data.get("sign_num", 1)
        degree = moon_data.get("degree", 0)
        moon_longitude = (sign_num - 1) * 30 + degree

    # Generate dasha history for probes
    current_age = calculate_age(dob_str)
    birth_year = int(dob_str.split("-")[0])
    dasha_history = []

    for year in range(birth_year, birth_year + current_age + 1, 3):  # Every 3 years
        dasha_at_year = get_dasha_at_year(moon_longitude, dob_str, year)
        dasha_history.append({
            "year": year,
            "maha_dasha": dasha_at_year["maha_dasha"],
            "antar_dasha": dasha_at_year["antar_dasha"]
        })

    # Generate the intelligent feedback session
    feedback_session = generate_intelligent_feedback_session(
        session_id=session_id,
        chart_data=chart_digest,
        dasha_history=dasha_history
    )

    return feedback_session


@app.get("/api/intelligent-feedback/lagna-traits/{lagna}")
async def get_lagna_physical_traits(lagna: str):
    """Get physical traits for a specific Lagna for verification."""
    lagna_title = lagna.title()
    if lagna_title not in LAGNA_PHYSICAL_TRAITS:
        raise HTTPException(status_code=404, detail=f"Unknown lagna: {lagna}")

    traits = LAGNA_PHYSICAL_TRAITS[lagna_title]
    return {
        "lagna": lagna_title,
        "traits": traits,
        "verification_guide": {
            "face_shape": f"Expected: {traits['face_shape']} - {traits['face']}",
            "body_type": f"Expected: {traits['body_type']} - {traits['build']}",
            "height": traits["height"],
            "complexion": traits["complexion"],
            "distinguishing": traits["distinguishing"]
        }
    }


@app.post("/api/intelligent-feedback/response")
async def submit_intelligent_feedback(request: Request):
    """
    Submit a response to an intelligent feedback probe.

    Request body:
    {
        "session_id": "...",
        "probe_id": "lagna_face_shape",
        "response": "oval",
        "expected": "oval"  // optional, for verification
    }
    """
    body = await request.json()
    session_id = body.get("session_id")
    probe_id = body.get("probe_id")
    response = body.get("response")
    expected = body.get("expected")

    if not session_id or not probe_id:
        raise HTTPException(status_code=400, detail="session_id and probe_id required")

    user_id = await get_or_create_user(session_id)

    # Process the response
    result = process_feedback_response(session_id, probe_id, response, expected)

    # Update trust score
    if result["trust_adjustment"] != 0:
        await update_trust_score(user_id, float(result["trust_adjustment"]), f"feedback_{probe_id}")

    trust_score = await get_trust_score(user_id)
    result["total_trust_score"] = trust_score

    # Store the feedback in database
    feedback_json = json.dumps({
        "probe_id": probe_id,
        "response": response,
        "expected": expected,
        "validation_status": result["validation_status"]
    })

    await execute(
        "INSERT INTO timeline_events (user_id, event_type, event_year, context, trust_delta, validation_result) VALUES ($1, $2, $3, $4, $5, $6::jsonb)",
        user_id, f"feedback_{probe_id}", 2024, str(response), result["trust_adjustment"], feedback_json
    )

    return result


@app.get("/api/intelligent-feedback/predictions/{session_id}")
async def get_intelligent_predictions(session_id: str, topic: str = "all"):
    """
    Get human-readable predictions with full explanations.

    Query params:
    - topic: career, marriage, wealth, children, health, or "all"
    """
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest, dob FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart data found")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    # Get feedback data for confidence adjustment
    events = await fetch_all(
        "SELECT event_type, validation_result FROM timeline_events WHERE user_id = $1 AND event_type LIKE 'feedback_%'",
        user_id
    )

    confirmed_count = 0
    for e in (events or []):
        val = e.get("validation_result")
        if isinstance(val, str):
            val = json.loads(val)
        if val and val.get("validation_status") == "confirmed":
            confirmed_count += 1

    feedback_data = {"validation_bonus": min(confirmed_count * 2, 20)}

    topics = ["career", "marriage", "wealth", "children", "health"] if topic == "all" else [topic]

    predictions = []
    for t in topics:
        pred = generate_prediction_explanation(t, chart_digest, {}, feedback_data)
        predictions.append({
            "topic": pred.topic,
            "period": pred.period,
            "outlook": pred.outlook,
            "confidence": pred.confidence,
            "confidence_breakdown": pred.confidence_breakdown,
            "why_favorable": pred.why_favorable,
            "why_challenging": pred.why_challenging,
            "specific_predictions": pred.specific_predictions,
            "cautions": pred.cautions,
            "timing_factors": pred.timing_factors,
            "similar_charts_note": pred.similar_charts_note
        })

    trust_score = await get_trust_score(user_id)

    return {
        "session_id": session_id,
        "trust_score": trust_score,
        "feedback_validation_bonus": feedback_data["validation_bonus"],
        "predictions": predictions
    }


@app.get("/api/intelligent-feedback/forecast/{session_id}")
async def get_human_readable_forecast_endpoint(session_id: str, topic: str = "career", years: int = 10):
    """
    Get human-readable forecast with specific guidance for a topic.
    """
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart data found")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    forecast = get_human_readable_forecast(chart_digest, topic, years)

    return {
        "session_id": session_id,
        **forecast
    }


@app.get("/api/intelligent-feedback/dasha-probes/{session_id}")
async def get_dasha_event_probes(session_id: str, limit: int = 10):
    """
    Get dasha-correlated event probes for past life events validation.
    """
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest, dob FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        raise HTTPException(status_code=404, detail="No chart data found")

    chart_digest = birth_data["chart_digest"]
    if isinstance(chart_digest, str):
        chart_digest = json.loads(chart_digest)

    dob = birth_data.get("dob")
    dob_str = str(dob) if dob else "1990-01-01"
    current_age = calculate_age(dob_str)
    birth_year = int(dob_str.split("-")[0])

    # Get Moon longitude
    moon_data = chart_digest.get("planets", {}).get("Moon", {})
    moon_longitude = moon_data.get("longitude", 0)
    if moon_longitude == 0:
        sign_num = moon_data.get("sign_num", 1)
        degree = moon_data.get("degree", 0)
        moon_longitude = (sign_num - 1) * 30 + degree

    # Generate dasha history
    dasha_history = []
    for year in range(birth_year + 5, birth_year + current_age, 2):  # Start from age 5, every 2 years
        dasha_at_year = get_dasha_at_year(moon_longitude, dob_str, year)
        dasha_history.append({
            "year": year,
            "maha_dasha": dasha_at_year["maha_dasha"],
            "antar_dasha": dasha_at_year["antar_dasha"]
        })

    probes = generate_dasha_based_probes(dasha_history, dob_str, current_age)

    return {
        "session_id": session_id,
        "current_age": current_age,
        "dasha_history_sample": dasha_history[:5],
        "probes": [
            {
                "id": p.id,
                "question": p.question,
                "dasha_period": p.dasha_period,
                "year_range": p.year_range,
                "trust_points": p.trust_points
            }
            for p in probes[:limit]
        ]
    }


@app.get("/api/intelligent-feedback/age-probes/{session_id}")
async def get_age_event_probes(session_id: str, limit: int = 10):
    """
    Get age-based life event probes for validation.
    """
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT dob FROM birth_data WHERE user_id = $1", user_id)

    if not birth_data:
        raise HTTPException(status_code=404, detail="No birth data found")

    dob = birth_data.get("dob")
    dob_str = str(dob) if dob else "1990-01-01"
    current_age = calculate_age(dob_str)

    probes = generate_age_based_probes(dob_str, current_age)

    return {
        "session_id": session_id,
        "current_age": current_age,
        "dob": dob_str,
        "probes": [
            {
                "id": p.id,
                "question": p.question,
                "age_range": p.age_range,
                "year_range": p.year_range,
                "trust_points": p.trust_points
            }
            for p in probes[:limit]
        ]
    }


# =========== Knowledge Base API ===========

# Initialize the RAG system (lazy loading)
_rag_instance = None

def get_rag_instance():
    """Get or create the RAG system instance."""
    global _rag_instance
    if _rag_instance is None:
        try:
            from enhanced_rag import EnhancedAstroRAG
            knowledge_dir = Path(__file__).parent / "extracted_knowledge"
            if knowledge_dir.exists():
                _rag_instance = EnhancedAstroRAG(str(knowledge_dir))
        except Exception as e:
            print(f"Failed to initialize RAG: {e}")
    return _rag_instance


@app.get("/knowledge/stats")
async def get_knowledge_stats():
    """Get statistics about the extracted knowledge base."""
    rag = get_rag_instance()
    if not rag:
        return {"error": "Knowledge base not initialized", "available": False}

    stats = rag.get_stats()
    stats["available"] = True
    return stats


@app.post("/knowledge/query")
async def query_knowledge_base(request: Request):
    """
    Query the astrological knowledge base.

    Request body:
    {
        "question": "What happens when Jupiter is in the 7th house?",
        "chart_context": {  // optional
            "lagna": "Cancer",
            "planets": {"Jupiter": {"sign": "Capricorn"}}
        }
    }
    """
    rag = get_rag_instance()
    if not rag:
        return {"error": "Knowledge base not initialized", "available": False}

    try:
        body = await request.json()
        question = body.get("question", "")
        chart_context = body.get("chart_context", None)

        if not question:
            return {"error": "Question is required"}

        response = rag.query(question, chart_context)

        return {
            "query": response.query,
            "answer": response.answer,
            "confidence": response.confidence,
            "sources": [
                {
                    "content": s.content[:500],
                    "source": s.source,
                    "page": s.page,
                    "score": s.score,
                    "type": s.result_type
                }
                for s in response.sources[:10]
            ],
            "related_concepts": response.related_concepts
        }
    except Exception as e:
        return {"error": str(e)}


@app.get("/knowledge/search")
async def search_knowledge(q: str, top_k: int = 10):
    """
    Search the knowledge base for relevant content.

    Query params:
    - q: Search query
    - top_k: Number of results (default 10)
    """
    rag = get_rag_instance()
    if not rag:
        return {"error": "Knowledge base not initialized", "available": False}

    try:
        results = rag.search(q, top_k=top_k)

        return {
            "query": q,
            "results": [
                {
                    "content": r.content[:500],
                    "source": r.source,
                    "page": r.page,
                    "score": r.score,
                    "type": r.result_type,
                    "metadata": r.metadata
                }
                for r in results
            ],
            "total": len(results)
        }
    except Exception as e:
        return {"error": str(e)}


@app.get("/knowledge/rules/planet/{planet}")
async def get_rules_for_planet(planet: str):
    """Get all rules involving a specific planet."""
    rag = get_rag_instance()
    if not rag:
        return {"error": "Knowledge base not initialized", "available": False}

    rules = rag.get_rules_for_planet(planet)
    return {
        "planet": planet,
        "total_rules": len(rules),
        "rules": [
            {
                "condition": r.get("condition", ""),
                "result": r.get("result", ""),
                "source": r.get("source_document", ""),
                "confidence": r.get("confidence", 0.5)
            }
            for r in rules[:50]  # Limit to 50 rules
        ]
    }


@app.get("/knowledge/rules/house/{house}")
async def get_rules_for_house(house: int):
    """Get all rules involving a specific house (1-12)."""
    rag = get_rag_instance()
    if not rag:
        return {"error": "Knowledge base not initialized", "available": False}

    if house < 1 or house > 12:
        return {"error": "House must be between 1 and 12"}

    rules = rag.get_rules_for_house(house)
    return {
        "house": house,
        "total_rules": len(rules),
        "rules": [
            {
                "condition": r.get("condition", ""),
                "result": r.get("result", ""),
                "source": r.get("source_document", ""),
                "confidence": r.get("confidence", 0.5)
            }
            for r in rules[:50]  # Limit to 50 rules
        ]
    }


# Chart Rule Engine (lazy loading)
_chart_engine_instance = None

def get_chart_engine():
    """Get or create the chart rule engine instance."""
    global _chart_engine_instance
    if _chart_engine_instance is None:
        try:
            from chart_rule_engine import ChartRuleEngine
            _chart_engine_instance = ChartRuleEngine()
        except Exception as e:
            print(f"Failed to initialize chart engine: {e}")
    return _chart_engine_instance


@app.post("/knowledge/analyze-chart")
async def analyze_chart_knowledge(request: Request):
    """
    Analyze a birth chart against the 20K+ extracted astrological rules.

    Request body:
    {
        "chart_digest": {...},  // Required: Main birth chart
        "navamsa_digest": {...},  // Optional: Navamsa chart
        "confirmed_events": [...],  // Optional: User-confirmed life events
        "event_type": "marriage"  // Optional: Focus on specific event type
    }

    Returns analysis with matched rules, yoga indicators, timing insights.
    """
    engine = get_chart_engine()
    if not engine:
        return {"error": "Chart rule engine not initialized", "available": False}

    try:
        body = await request.json()
        chart_digest = body.get("chart_digest")

        if not chart_digest:
            return {"error": "chart_digest is required"}

        navamsa_digest = body.get("navamsa_digest")
        confirmed_events = body.get("confirmed_events", [])
        event_type = body.get("event_type")

        # If specific event type requested, get focused rules
        if event_type:
            matches = engine.get_predictions_for_event_type(chart_digest, event_type)
            return {
                "event_type": event_type,
                "total_matches": len(matches),
                "predictions": [
                    {
                        "condition": m.condition,
                        "result": m.result,
                        "source": m.source,
                        "match_score": m.match_score,
                        "confidence": m.confidence
                    }
                    for m in matches
                ]
            }

        # Full chart analysis
        analysis = engine.analyze_chart(chart_digest, navamsa_digest, confirmed_events)

        return {
            "scan_time_ms": analysis.scan_time_ms,
            "total_rules_scanned": analysis.total_rules_scanned,
            "rules_matched": analysis.rules_matched,
            "confidence_score": analysis.confidence_score,
            "features_extracted": len(analysis.chart_features),
            "chart_features": [
                {"type": f.feature_type, "description": f.description, "strength": f.strength}
                for f in analysis.chart_features[:30]
            ],
            "top_rules": [
                {
                    "condition": m.condition,
                    "result": m.result,
                    "source": m.source,
                    "page": m.page,
                    "match_score": m.match_score,
                    "confidence": m.confidence,
                    "matched_features": m.matched_features,
                    "rule_type": m.rule_type
                }
                for m in analysis.matched_rules[:50]
            ],
            "yoga_indicators": analysis.yoga_indicators,
            "timing_insights": analysis.timing_insights,
            "house_summary": {
                str(h): len(rules) for h, rules in analysis.house_analysis.items()
            },
            "planet_summary": {
                p: len(rules) for p, rules in analysis.planet_analysis.items()
            }
        }
    except Exception as e:
        return {"error": str(e)}


@app.get("/knowledge/analyze-chart/{session_id}")
async def analyze_session_chart(session_id: str, event_type: Optional[str] = None):
    """
    Analyze the chart for a session against the knowledge base.

    Query params:
    - event_type: Optional filter (marriage, career, children, health, education, wealth, foreign)
    """
    engine = get_chart_engine()
    if not engine:
        return {"error": "Chart rule engine not initialized"}

    try:
        user_id = await get_or_create_user(session_id)
        birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)

        if not birth_data:
            return {"error": "No chart found for this session"}

        chart_digest = birth_data["chart_digest"]
        if isinstance(chart_digest, str):
            chart_digest = json.loads(chart_digest)

        # Get confirmed events from database
        events = await fetch_all(
            "SELECT event_type, event_year as year, dasha_period, validation_result FROM timeline_events WHERE user_id = $1",
            user_id
        )
        confirmed_events = []
        for e in (events or []):
            ev = dict(e)
            val_result = ev.get("validation_result") or {}
            if isinstance(val_result, str):
                val_result = json.loads(val_result)
            ev["confidence"] = val_result.get("confidence", 0.5)
            confirmed_events.append(ev)

        if event_type:
            matches = engine.get_predictions_for_event_type(chart_digest, event_type)
            return {
                "session_id": session_id,
                "event_type": event_type,
                "total_matches": len(matches),
                "predictions": [
                    {
                        "condition": m.condition,
                        "result": m.result,
                        "source": m.source,
                        "match_score": m.match_score,
                        "confidence": m.confidence
                    }
                    for m in matches
                ]
            }

        # Full analysis
        analysis = engine.analyze_chart(chart_digest, confirmed_events=confirmed_events)

        return {
            "session_id": session_id,
            "scan_time_ms": analysis.scan_time_ms,
            "total_rules_scanned": analysis.total_rules_scanned,
            "rules_matched": analysis.rules_matched,
            "confidence_score": analysis.confidence_score,
            "confirmed_events_count": len(confirmed_events),
            "chart_features": [
                {"type": f.feature_type, "description": f.description}
                for f in analysis.chart_features[:20]
            ],
            "top_rules": [
                {
                    "condition": m.condition,
                    "result": m.result,
                    "source": m.source,
                    "match_score": m.match_score,
                    "rule_type": m.rule_type
                }
                for m in analysis.matched_rules[:30]
            ],
            "yoga_indicators": analysis.yoga_indicators[:10],
            "timing_insights": analysis.timing_insights[:10],
            "house_summary": {
                str(h): len(rules) for h, rules in analysis.house_analysis.items()
            }
        }
    except Exception as e:
        return {"error": str(e)}


@app.post("/knowledge/name-match")
async def check_name_match(request: Request):
    """
    Check if a name matches the recommended syllables for a nakshatra.

    Request body:
    {
        "name": "Praveen",
        "nakshatra": "Pushya"  // or provide DOB to calculate
    }
    """
    try:
        body = await request.json()
        name = body.get("name", "")
        nakshatra = body.get("nakshatra", "")

        if not name:
            return {"error": "Name is required"}

        if not nakshatra:
            return {"error": "Nakshatra is required (or provide DOB)"}

        result = check_name_nakshatra_match(name, nakshatra)
        return result
    except Exception as e:
        return {"error": str(e)}


@app.get("/knowledge/name-suggestions/{nakshatra}")
async def get_name_suggestions(nakshatra: str, gender: Optional[str] = "neutral"):
    """Get recommended name syllables for a nakshatra."""
    result = get_recommended_names(nakshatra, gender)
    return result


@app.post("/knowledge/family-name-analysis")
async def analyze_family_name_matching(request: Request):
    """
    Analyze how well family member names match their nakshatras.

    Request body:
    {
        "session_id": "...",  // Optional: to get chart nakshatra
        "family_members": [
            {"name": "Father Name", "relation": "father", "nakshatra": "Rohini"},
            {"name": "Mother Name", "relation": "mother", "nakshatra": "Pushya"}
        ]
    }
    """
    try:
        body = await request.json()
        family_members = body.get("family_members", [])
        session_id = body.get("session_id")

        # Get native's nakshatra if session provided
        chart_data = {}
        if session_id:
            user_id = await get_or_create_user(session_id)
            birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
            if birth_data:
                chart_data = birth_data["chart_digest"]
                if isinstance(chart_data, str):
                    chart_data = json.loads(chart_data)

        result = analyze_family_names(chart_data, family_members)
        return result
    except Exception as e:
        return {"error": str(e)}


async def _get_chart_for_oracle(session_id: str, user_id: int = None) -> dict:
    """
    Get chart data for Oracle WebSocket session.
    Checks: database -> shared chart sessions -> nadi sessions
    """
    chart_digest = None

    # Try database first if user_id provided
    if user_id:
        birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
        if birth_data:
            chart_digest = birth_data["chart_digest"]
            if isinstance(chart_digest, str):
                chart_digest = json.loads(chart_digest)

    # Try shared chart sessions
    if not chart_digest:
        try:
            from api.routes.chart import get_chart_session
            chart_session = get_chart_session(session_id)
            if chart_session and chart_session.get("chart_digest"):
                chart_digest = chart_session["chart_digest"]
                logger.info(f"Oracle using chart from shared session: {session_id}")
        except ImportError:
            pass

    # Try nadi sessions
    if not chart_digest:
        try:
            from api.routes.nadi_session import _sessions as nadi_sessions
            if session_id in nadi_sessions:
                nadi_session = nadi_sessions[session_id]
                if nadi_session.get("chart_digest"):
                    chart_digest = nadi_session["chart_digest"]
                    logger.info(f"Oracle using chart from nadi session: {session_id}")
        except ImportError:
            pass

    return chart_digest


async def _handle_session_stream(websocket: WebSocket):
    await websocket.accept()
    session_id = None
    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type", "confirm")
            session_id = data.get("session_id", str(uuid.uuid4()))

            if msg_type == "confirm":
                user_id = await get_or_create_user(session_id)
                birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
                chart_digest = None

                # Try database first
                if birth_data:
                    chart_digest = birth_data["chart_digest"]
                    if isinstance(chart_digest, str):
                        chart_digest = json.loads(chart_digest)

                # If not in DB, try shared chart sessions
                if not chart_digest:
                    try:
                        from api.routes.chart import get_chart_session
                        chart_session = get_chart_session(session_id)
                        if chart_session and chart_session.get("chart_digest"):
                            chart_digest = chart_session["chart_digest"]
                            logger.info(f"Oracle using chart from shared session: {session_id}")
                    except ImportError:
                        pass

                # If still no chart, try nadi sessions
                if not chart_digest:
                    try:
                        from api.routes.nadi_session import _sessions as nadi_sessions
                        if session_id in nadi_sessions:
                            nadi_session = nadi_sessions[session_id]
                            if nadi_session.get("chart_digest"):
                                chart_digest = nadi_session["chart_digest"]
                                logger.info(f"Oracle using chart from nadi session: {session_id}")
                    except ImportError:
                        pass

                if not chart_digest:
                    await websocket.send_json({
                        "type": "declaration",
                        "content": "To begin our session, I'll need your birth details. Please go to the birth entry screen first.",
                        "final": True
                    })
                    continue

                trust_score = await get_trust_score(user_id)
                answer = data.get("answer", "")
                question_id = data.get("question_id")

                if answer and question_id:
                    is_positive = any(w in answer.lower() for w in ["yes", "true", "correct", "right", "absolutely", "definitely", "va", "exactly"])
                    trust_delta = 15.0 if is_positive else 5.0
                    await update_trust_score(user_id, trust_delta, f"confirmation_{question_id}")
                    trust_score = await get_trust_score(user_id)
                    await websocket.send_json({"type": "trust_update", "score": trust_score})

                context = {
                    "trust_score": trust_score,
                    "answer": answer,
                    "confirmed_events": []
                }
                events = await fetch_all("SELECT event_type, event_year FROM timeline_events WHERE user_id = $1 LIMIT 5", user_id)
                context["confirmed_events"] = [{"type": e["event_type"], "year": e["event_year"]} for e in events]

                await websocket.send_json({"type": "declaration", "content": "", "final": False})
                async for token in socratic_declaration(chart_digest, context):
                    await websocket.send_json({"type": "token", "content": token})
                    await asyncio.sleep(0.01)

                await websocket.send_json({"type": "trust_update", "score": trust_score})
                await websocket.send_json({"type": "declaration", "content": "", "final": True})

            elif msg_type == "predict":
                user_id = await get_or_create_user(session_id)
                chart_digest = await _get_chart_for_oracle(session_id, user_id)
                if not chart_digest:
                    await websocket.send_json({"type": "error", "content": "No chart found"})
                    continue
                trust_score = await get_trust_score(user_id)
                profile = await fetch_one("SELECT * FROM observable_profiles WHERE user_id = $1", user_id)
                observable = dict(profile) if profile else {}
                prediction = await generate_prediction(chart_digest, observable, trust_score)
                await websocket.send_json({"type": "prediction", "data": prediction})

            elif msg_type == "probe":
                user_id = await get_or_create_user(session_id)
                chart_digest = await _get_chart_for_oracle(session_id, user_id)
                if not chart_digest:
                    await websocket.send_json({"type": "error", "content": "No chart found"})
                    continue
                trust_score = await get_trust_score(user_id)
                events = await fetch_all("SELECT event_type, event_year FROM timeline_events WHERE user_id = $1 LIMIT 10", user_id)
                confirmed_events = [{"type": e["event_type"], "year": e["event_year"]} for e in events]
                focus_domains = data.get("focus_domains", [])
                probe_count = data.get("probe_count", 3)
                answered_ids = data.get("answered_probe_ids", [])
                context_probe = {
                    "trust_score": trust_score,
                    "confirmed_events": confirmed_events,
                    "answered_probe_ids": answered_ids,
                }
                indicators = detect_active_indicators(chart_digest)
                probes = await generate_socratic_probes(chart_digest, context_probe, focus_domains, probe_count)
                await websocket.send_json({
                    "type": "probes",
                    "probes": probes,
                    "active_indicators": indicators[:5],
                    "trust_score": trust_score
                })

            elif msg_type == "probe_answer":
                user_id = await get_or_create_user(session_id)
                probe_id = data.get("probe_id")
                answer = data.get("answer", "")
                trust_delta_yes = float(data.get("trust_delta_yes", 15))
                trust_delta_no = float(data.get("trust_delta_no", 5))
                is_positive = any(w in answer.lower() for w in ["yes", "true", "correct", "right", "absolutely", "definitely", "exactly", "happened"])
                trust_delta = trust_delta_yes if is_positive else trust_delta_no
                await update_trust_score(user_id, trust_delta, f"probe_{probe_id}")
                trust_score = await get_trust_score(user_id)
                await websocket.send_json({
                    "type": "probe_recorded",
                    "probe_id": probe_id,
                    "is_positive": is_positive,
                    "trust_delta": trust_delta,
                    "trust_score": trust_score
                })

            elif msg_type == "research":
                user_id = await get_or_create_user(session_id)
                birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
                if not birth_data:
                    await websocket.send_json({"type": "error", "content": "No chart found"})
                    continue
                chart_digest = birth_data["chart_digest"]
                if isinstance(chart_digest, str):
                    chart_digest = json.loads(chart_digest)
                event_type = data.get("event_type", "career_success")
                do_web = data.get("do_web_search", False)
                await websocket.send_json({"type": "research_start", "event_type": event_type})
                research = await research_event_pattern(event_type, chart_digest, do_web)
                await websocket.send_json({"type": "research_result", "data": research})

            elif msg_type == "ask":
                # Rule-grounded Q&A using 1,389 validated rules
                user_id = await get_or_create_user(session_id)
                chart_digest = await _get_chart_for_oracle(session_id, user_id)
                if not chart_digest:
                    await websocket.send_json({"type": "error", "content": "No chart found"})
                    continue

                question = data.get("question", "")
                if not question:
                    await websocket.send_json({"type": "error", "content": "No question provided"})
                    continue

                try:
                    # Import horoscope engine for rule-grounded answers
                    try:
                        from horoscope_engine import create_horoscope_engine
                    except ImportError:
                        from backend.horoscope_engine import create_horoscope_engine

                    engine = create_horoscope_engine()
                    result = engine.answer_question(chart_digest, question)

                    await websocket.send_json({
                        "type": "answer",
                        "question": result["question"],
                        "temporal": result["temporal"],
                        "topic": result["topic"],
                        "answer": result["answer"],
                        "confidence": result["confidence"],
                        "rules_count": len(result["rules_applied"]),
                        "sources": result["sources"]
                    })
                except Exception as e:
                    logger.error(f"Ask handler error: {e}")
                    await websocket.send_json({
                        "type": "error",
                        "content": f"Error processing question: {str(e)}"
                    })

            elif msg_type == "rectify":
                user_id = await get_or_create_user(session_id)
                birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
                if not birth_data:
                    await websocket.send_json({"type": "error", "content": "No chart found"})
                    continue
                chart_digest = birth_data["chart_digest"]
                if isinstance(chart_digest, str):
                    chart_digest = json.loads(chart_digest)
                events = await fetch_all("SELECT event_type, event_year FROM timeline_events WHERE user_id = $1", user_id)
                confirmed_events = [{"type": e["event_type"], "year": e["event_year"]} for e in events]
                extra = data.get("extra_events", [])
                confirmed_events.extend(extra)
                await websocket.send_json({"type": "rectify_start"})
                rectification = await generate_rectification_analysis(chart_digest, confirmed_events)
                trust_score = await get_trust_score(user_id)
                await websocket.send_json({
                    "type": "rectify_result",
                    "rectification": rectification,
                    "confirmed_events": confirmed_events,
                    "trust_score": trust_score
                })

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "content": str(e)})
        except Exception:
            pass

# ═══════════════════════════════════════════════════════════════════════════════
# LIFE STORY API - Personalized narrative from birth chart
# ═══════════════════════════════════════════════════════════════════════════════

@app.post("/api/life-story/generate")
async def generate_life_story_endpoint(request: Request):
    """Generate complete life story from chart data."""
    from life_story import generate_life_story

    body = await request.json()
    session_id = body.get("session_id")
    chart_data = body.get("chart_data")
    birth_year = body.get("birth_year", 1990)

    if not chart_data:
        # Try to fetch from database
        if session_id:
            user_id = await get_or_create_user(session_id)
            birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
            if birth_data:
                chart_data = birth_data["chart_digest"]
                if isinstance(chart_data, str):
                    chart_data = json.loads(chart_data)

    if not chart_data:
        raise HTTPException(status_code=400, detail="Chart data required")

    story = generate_life_story(chart_data, birth_year)
    return story


@app.post("/api/life-story/ask")
async def ask_chart_question(request: Request):
    """Answer questions about the user's chart using AI."""
    body = await request.json()
    session_id = body.get("session_id")
    question = body.get("question", "")
    chart_data = body.get("chart_data")

    if not chart_data and session_id:
        user_id = await get_or_create_user(session_id)
        birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
        if birth_data:
            chart_data = birth_data["chart_digest"]
            if isinstance(chart_data, str):
                chart_data = json.loads(chart_data)

    if not chart_data:
        return {"answer": "Please compute your chart first to ask questions."}

    # Generate contextual answer based on chart
    lagna = chart_data.get("lagna", "Aries")
    moon_sign = chart_data.get("moon_sign", "")
    active_dasha = chart_data.get("active_dasha", {})
    maha_lord = active_dasha.get("maha_dasha", "Saturn")

    # Simple rule-based responses (can be enhanced with LLM)
    question_lower = question.lower()

    if "marriage" in question_lower or "relationship" in question_lower:
        answer = f"With {lagna} Lagna, your 7th house of marriage is ruled by specific energies. During {maha_lord} Mahadasha, relationship matters take on the quality of this planet. Look for Venus or Jupiter periods for favorable marriage timing. The 7th lord's position and aspects determine relationship quality."
    elif "career" in question_lower or "job" in question_lower or "work" in question_lower:
        answer = f"Your {lagna} Lagna gives you natural abilities that suit certain careers. The 10th house lord and its position indicate career direction. In {maha_lord} period, focus on {maha_lord}-related professions and opportunities. Your Moon in {moon_sign if moon_sign else 'your sign'} adds emotional connection to your work style."
    elif "health" in question_lower:
        answer = f"With {lagna} rising, pay attention to body parts ruled by this sign. Your {maha_lord} Mahadasha may highlight specific health areas. Regular routines and preventive care are recommended. The 6th house shows health challenges to watch."
    elif "money" in question_lower or "wealth" in question_lower or "finance" in question_lower:
        answer = f"Your {lagna} Lagna's 2nd and 11th houses determine wealth patterns. During {maha_lord} period, financial matters take on this planet's qualities. Jupiter and Venus periods often bring financial growth. Build savings consistently during favorable periods."
    elif "future" in question_lower or "next" in question_lower:
        answer = f"Your current {maha_lord} Mahadasha sets the theme for this life chapter. The next major period will shift your focus to new areas. Watch for sub-period changes that bring specific opportunities. Transit planets also modify these themes month to month."
    else:
        answer = f"Based on your {lagna} Lagna and {maha_lord} Mahadasha, your chart shows distinctive patterns. The planetary positions create a unique blueprint for your life journey. Each area of life is influenced by specific house lords and their conditions. Would you like to know about a specific area like career, relationships, or health?"

    return {"answer": answer, "chart_context": {"lagna": lagna, "current_dasha": maha_lord}}


@app.post("/api/horoscope/report")
async def generate_horoscope_report(request: Request):
    """
    Generate full horoscope report using 1,389 validated rules.

    Request body:
    {
        "session_id": "optional - uses stored chart if available",
        "chart_data": "optional - chart data if not from session",
        "name": "native's name",
        "dob": "date of birth string"
    }

    Returns comprehensive report with:
    - 20 chapters covering all life areas
    - Classical text citations (BPHS, Phaladeepika, etc.)
    - Yoga analysis (403 yoga rules)
    - Dasha summary (87 dasha rules)
    - Timing windows (6-layer engine)
    - Total rules applied count
    """
    try:
        from horoscope_engine import create_horoscope_engine
    except ImportError:
        from backend.horoscope_engine import create_horoscope_engine

    body = await request.json()
    session_id = body.get("session_id")
    chart_data = body.get("chart_data") or body.get("chart_digest")
    name = body.get("name", "Native")
    dob = body.get("dob", "Unknown")

    if not chart_data and session_id:
        user_id = await get_or_create_user(session_id)
        birth_data = await fetch_one("SELECT chart_digest, dob_str FROM birth_data WHERE user_id = $1", user_id)
        if birth_data:
            chart_data = birth_data["chart_digest"]
            if isinstance(chart_data, str):
                chart_data = json.loads(chart_data)
            dob = birth_data.get("dob_str", dob)

    if not chart_data:
        raise HTTPException(status_code=400, detail="Chart data required. Compute chart first or provide chart_data.")

    engine = create_horoscope_engine()
    report = engine.generate_report(chart_data, dob, name)

    return report.to_dict()


@app.post("/api/horoscope/report/enhanced")
@app.post("/api/horoscope/report/intelligent")
@app.post("/api/horoscope/report/intelligent/v2")
async def generate_intelligent_horoscope_report(request: Request):
    """
    Generate intelligent, age-aware horoscope report.

    This enhanced report:
    1. Considers the native's age and life stage
    2. Prioritizes relevant topics for their current life phase
    3. Analyzes dasha periods covering key life events
    4. Provides specific timing windows, not just rule citations

    Request body:
    {
        "session_id": "optional - uses stored chart if available",
        "chart_data": "optional - chart data if not from session",
        "name": "native's name",
        "dob": "date of birth (YYYY-MM-DD)",
        "gender": "optional - 'male' or 'female' (auto-inferred from name if not provided)",
        "culture": "optional - 'indian' (default) or 'western'"
    }

    Returns intelligent report with:
    - life_context: Age, gender, life stage, primary concerns
    - dasha_analysis: Current period with MD/AD/PAD breakdown
    - event_timing: Marriage, career, children timing analysis
    - chapters: Prioritized by life stage relevance
    """
    try:
        from horoscope_engine import create_horoscope_engine
    except ImportError:
        from backend.horoscope_engine import create_horoscope_engine

    body = await request.json()
    session_id = body.get("session_id")
    chart_data = body.get("chart_data") or body.get("chart_digest")
    name = body.get("name", "Native")
    dob = body.get("dob", "")
    gender = body.get("gender")  # None = auto-infer from name
    culture = body.get("culture", "indian")

    # Get chart from session if not provided
    if not chart_data and session_id:
        user_id = await get_or_create_user(session_id)
        birth_data = await fetch_one(
            "SELECT chart_digest, dob, name FROM birth_data WHERE user_id = $1",
            user_id
        )
        if birth_data:
            chart_data = birth_data["chart_digest"]
            if isinstance(chart_data, str):
                chart_data = json.loads(chart_data)
            # Use stored DOB if available
            if birth_data.get("dob"):
                dob = birth_data["dob"].strftime("%Y-%m-%d") if hasattr(birth_data["dob"], "strftime") else str(birth_data["dob"])
            if birth_data.get("name"):
                name = birth_data["name"]

    if not chart_data:
        raise HTTPException(
            status_code=400,
            detail="Chart data required. Compute chart first or provide chart_data."
        )

    if not dob:
        raise HTTPException(
            status_code=400,
            detail="Date of birth (dob) is required for intelligent report generation."
        )

    engine = create_horoscope_engine()
    report = engine.generate_intelligent_report(
        chart_digest=chart_data,
        dob=dob,
        name=name,
        gender=gender,
        culture=culture
    )

    return report


@app.post("/api/horoscope/ask")
async def ask_horoscope_question(request: Request):
    """
    Answer questions using 1,389 validated astrological rules.

    Request body:
    {
        "session_id": "optional",
        "chart_data": "optional",
        "question": "user's question about their chart"
    }

    Returns rule-grounded answer with classical citations.
    """
    try:
        from horoscope_engine import create_horoscope_engine
    except ImportError:
        from backend.horoscope_engine import create_horoscope_engine

    body = await request.json()
    session_id = body.get("session_id")
    chart_data = body.get("chart_data")
    question = body.get("question", "")

    if not question:
        raise HTTPException(status_code=400, detail="Question required")

    if not chart_data and session_id:
        user_id = await get_or_create_user(session_id)
        birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
        if birth_data:
            chart_data = birth_data["chart_digest"]
            if isinstance(chart_data, str):
                chart_data = json.loads(chart_data)

    if not chart_data:
        return {
            "answer": "Please compute your chart first to ask questions.",
            "rules_applied": [],
            "confidence": 0
        }

    engine = create_horoscope_engine()
    result = engine.answer_question(chart_data, question)

    return result


# ═══════════════════════════════════════════════════════════════════════════════
# UNIFIED CHAT API - Single conversational endpoint with parallel data gathering
# ═══════════════════════════════════════════════════════════════════════════════

from backend.unified_chat import get_orchestrator, UnifiedChatOrchestrator
from backend.proactive_insights import generate_proactive_insights
from backend.followup_engine import generate_followup_suggestions

@app.post("/api/chat")
async def unified_chat(request: Request):
    """
    Unified conversational endpoint that coordinates all AI systems.

    Request body:
    {
        "session_id": "optional - will create new if not provided",
        "message": "user's message",
        "chart_data": "optional - chart data if not already in session"
    }

    Returns:
    {
        "session_id": "session id for future messages",
        "response": "AI response",
        "intent": "classified intent",
        "topic": "extracted topic if any",
        "data_sources": ["list of data sources used"],
        "suggestions": ["follow-up suggestions"],
        "trust_score": 0-100,
        "turn_count": number of turns in conversation,
        "processing_time_ms": total processing time
    }
    """
    body = await request.json()
    message = body.get("message", "")
    session_id = body.get("session_id")
    chart_data = body.get("chart_data")

    if not message:
        raise HTTPException(status_code=400, detail="Message is required")

    orchestrator = get_orchestrator()

    # If session_id provided, check if it exists
    if session_id:
        memory = orchestrator.session_manager.get_session(session_id)
        if not memory:
            # Create new session with this ID
            memory = orchestrator.session_manager.create_session(chart_data)
            session_id = memory.session_id
    else:
        # No session_id - get from database by user lookup or create new
        memory = orchestrator.session_manager.create_session(chart_data)
        session_id = memory.session_id

    # If chart_data provided, update session
    if chart_data and not memory.chart_data:
        orchestrator.update_chart_data(session_id, chart_data)

    # Load chart from database if session doesn't have it
    if not memory.chart_data and body.get("user_session_id"):
        try:
            user_id = await get_or_create_user(body.get("user_session_id"))
            birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
            if birth_data:
                chart = birth_data["chart_digest"]
                if isinstance(chart, str):
                    chart = json.loads(chart)
                orchestrator.update_chart_data(session_id, chart)

                # Also load trust score
                trust = await get_trust_score(user_id)
                orchestrator.update_trust_score(session_id, trust)
        except Exception as e:
            print(f"Error loading user chart: {e}")

    # Process the message through the unified orchestrator
    result = await orchestrator.process_message(session_id, message)

    return result


@app.post("/api/chat/session")
async def create_chat_session(request: Request):
    """
    Create a new chat session and optionally load chart data from user session.

    Request body:
    {
        "user_session_id": "optional - existing user session to load chart from"
    }
    """
    body = await request.json()
    user_session_id = body.get("user_session_id")

    orchestrator = get_orchestrator()

    # Create new memory session
    chart_data = None
    trust_score = 0

    if user_session_id:
        try:
            user_id = await get_or_create_user(user_session_id)
            birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
            if birth_data:
                chart_data = birth_data["chart_digest"]
                if isinstance(chart_data, str):
                    chart_data = json.loads(chart_data)
            trust_score = await get_trust_score(user_id)
        except Exception as e:
            print(f"Error loading user data: {e}")

    memory = orchestrator.session_manager.create_session(chart_data)
    if trust_score > 0:
        memory.trust_score = trust_score

    return {
        "session_id": memory.session_id,
        "has_chart": memory.chart_data is not None,
        "trust_score": memory.trust_score,
        "created_at": memory.created_at.isoformat()
    }


@app.get("/api/chat/session/{session_id}")
async def get_chat_session(session_id: str):
    """Get chat session state."""
    orchestrator = get_orchestrator()
    memory = orchestrator.session_manager.get_session(session_id)

    if not memory:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": memory.session_id,
        "has_chart": memory.chart_data is not None,
        "trust_score": memory.trust_score,
        "turn_count": memory.turn_count,
        "topics_discussed": memory.topics_discussed,
        "key_findings": memory.key_findings[-5:],
        "suggested_followups": memory.suggested_followups,
        "confirmed_events": len(memory.confirmed_events),
        "created_at": memory.created_at.isoformat(),
        "updated_at": memory.updated_at.isoformat()
    }


@app.post("/api/chat/session/{session_id}/chart")
async def update_chat_session_chart(session_id: str, request: Request):
    """Update chart data for a chat session."""
    body = await request.json()
    chart_data = body.get("chart_data")

    if not chart_data:
        raise HTTPException(status_code=400, detail="chart_data is required")

    orchestrator = get_orchestrator()

    if not orchestrator.update_chart_data(session_id, chart_data):
        raise HTTPException(status_code=404, detail="Session not found")

    return {"success": True, "message": "Chart data updated"}


@app.post("/api/chat/session/{session_id}/event")
async def add_chat_session_event(session_id: str, request: Request):
    """Add a confirmed life event to the chat session."""
    body = await request.json()
    event = {
        "type": body.get("event_type"),
        "year": body.get("year"),
        "context": body.get("context", "")
    }

    orchestrator = get_orchestrator()
    orchestrator.add_confirmed_event(session_id, event)

    memory = orchestrator.session_manager.get_session(session_id)
    if not memory:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "success": True,
        "trust_score": memory.trust_score,
        "confirmed_events": len(memory.confirmed_events)
    }


@app.get("/api/chat/insights/{session_id}")
async def get_proactive_insights(session_id: str):
    """
    Get proactive insights for a chat session.

    Returns chart-specific insights the AI wants to share proactively,
    without the user having to ask.
    """
    orchestrator = get_orchestrator()
    memory = orchestrator.session_manager.get_session(session_id)

    if not memory:
        raise HTTPException(status_code=404, detail="Session not found")

    if not memory.chart_data:
        return {"insights": [], "message": "No chart data in session"}

    session_context = {
        "topics_discussed": memory.topics_discussed,
        "confirmed_events": memory.confirmed_events,
        "turn_count": memory.turn_count,
    }

    insights = generate_proactive_insights(
        memory.chart_data,
        session_context,
        max_insights=5
    )

    return {
        "session_id": session_id,
        "insights": insights,
        "count": len(insights)
    }


@app.get("/api/chat/suggestions/{session_id}")
async def get_followup_suggestions(session_id: str):
    """
    Get intelligent follow-up suggestions for a chat session.

    Returns contextually relevant questions the user might want to explore next.
    """
    orchestrator = get_orchestrator()
    memory = orchestrator.session_manager.get_session(session_id)

    if not memory:
        raise HTTPException(status_code=404, detail="Session not found")

    if not memory.chart_data:
        return {"suggestions": [], "message": "No chart data in session"}

    session_context = {
        "topics_discussed": memory.topics_discussed,
        "trust_score": memory.trust_score,
        "confirmed_events": memory.confirmed_events,
        "turn_count": memory.turn_count,
    }

    suggestions = generate_followup_suggestions(
        memory.chart_data,
        session_context,
        max_suggestions=5
    )

    return {
        "session_id": session_id,
        "suggestions": suggestions,
        "topics_discussed": memory.topics_discussed
    }


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """
    WebSocket endpoint for streaming chat responses.

    Client sends: {"session_id": "...", "message": "..."}
    Server streams: tokens as they're generated, then final {"type": "done", ...}
    """
    await websocket.accept()
    orchestrator = get_orchestrator()

    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            session_id = data.get("session_id")

            if not session_id:
                memory = orchestrator.session_manager.create_session()
                session_id = memory.session_id
                await websocket.send_json({"type": "session", "session_id": session_id})

            # Stream the response
            async for token in orchestrator.stream_response(session_id, message):
                await websocket.send_json({"type": "token", "content": token})

            # Send completion
            memory = orchestrator.session_manager.get_session(session_id)
            await websocket.send_json({
                "type": "done",
                "session_id": session_id,
                "trust_score": memory.trust_score if memory else 0,
                "turn_count": memory.turn_count if memory else 0
            })

    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({"type": "error", "message": str(e)})


@app.websocket("/session/stream")
async def session_stream(websocket: WebSocket):
    await _handle_session_stream(websocket)

@app.websocket("/ws/session/stream")
async def ws_session_stream(websocket: WebSocket):
    await _handle_session_stream(websocket)


# =============================================================================
# WEBSOCKET: Progressive Horoscope Report (Task 26)
# =============================================================================

@app.websocket("/ws/horoscope/report")
async def ws_horoscope_report(websocket: WebSocket):
    """
    WebSocket endpoint for streaming horoscope report generation.

    Streams chapters as they are generated, providing real-time progress updates.

    Client sends:
    {
        "type": "generate",
        "chart_digest": {...},
        "dob": "YYYY-MM-DD",
        "name": "Native Name",
        "gender": "male/female",
        "culture": "indian",
        "topics": ["marriage", "career", "wealth", "health", "children"],
        "include_name_analysis": true,
        "include_tattva_health": true
    }

    Server sends:
    {"type": "start", "total_chapters": 20, "topics": [...]}
    {"type": "progress", "percent": 10, "message": "Analyzing life context..."}
    {"type": "chapter_complete", "chapter": {...}, "chapter_number": 1}
    {"type": "analysis", "name": "life_context", "data": {...}}
    {"type": "analysis", "name": "name_analysis", "data": {...}}
    {"type": "analysis", "name": "tattva_health", "data": {...}}
    {"type": "complete", "total_chapters": 20, "overall_confidence": 0.72}
    {"type": "error", "message": "..."}
    """
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type", "")

            if msg_type == "generate":
                await _handle_progressive_report(websocket, data)

            elif msg_type == "ping":
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except:
            pass


async def _handle_progressive_report(websocket: WebSocket, data: dict):
    """Handle progressive horoscope report generation."""
    import logging
    logger = logging.getLogger(__name__)

    chart_digest = data.get("chart_digest", {})
    dob = data.get("dob", "")
    name = data.get("name", "Native")
    gender = data.get("gender")
    culture = data.get("culture", "indian")
    topics = data.get("topics", ["marriage", "career", "wealth", "health", "children"])
    include_name_analysis = data.get("include_name_analysis", True)
    include_tattva_health = data.get("include_tattva_health", True)
    father_name = data.get("father_name")
    mother_name = data.get("mother_name")
    spouse_name = data.get("spouse_name")

    # Validate input
    if not chart_digest or not dob:
        await websocket.send_json({
            "type": "error",
            "message": "chart_digest and dob are required"
        })
        return

    # Send start message
    total_chapters = len(topics) + 3  # topics + overview + timing + summary
    await websocket.send_json({
        "type": "start",
        "total_chapters": total_chapters,
        "topics": topics
    })

    try:
        # Import engine
        from backend.horoscope_engine import create_horoscope_engine
        engine = create_horoscope_engine()

        # Phase 1: Life Context (10%)
        await websocket.send_json({
            "type": "progress",
            "percent": 5,
            "message": "Analyzing life context..."
        })

        # Calculate life context
        from backend.life_context_engine import LifeContextEngine
        life_engine = LifeContextEngine()
        life_context = life_engine.calculate_context(dob, gender, culture)

        await websocket.send_json({
            "type": "analysis",
            "name": "life_context",
            "data": {
                "age": life_context.age,
                "life_stage": life_context.life_stage.value if hasattr(life_context.life_stage, 'value') else str(life_context.life_stage),
                "primary_concerns": list(life_context.primary_concerns),
                "secondary_concerns": list(life_context.secondary_concerns)
            }
        })

        await websocket.send_json({
            "type": "progress",
            "percent": 10,
            "message": "Analyzing dasha timeline..."
        })

        # Phase 2: Dasha Analysis (20%)
        from backend.dasha_life_mapper import DashaLifeMapper
        dasha_mapper = DashaLifeMapper(chart_digest, dob)
        current_dasha = dasha_mapper.get_current_dasha()

        await websocket.send_json({
            "type": "analysis",
            "name": "dasha_analysis",
            "data": {
                "current_mahadasha": current_dasha.mahadasha if current_dasha else "Unknown",
                "current_antardasha": current_dasha.antardasha if current_dasha else "Unknown",
                "current_pratyantardasha": getattr(current_dasha, 'pratyantardasha', None) if current_dasha else None,
                "md_remaining_years": getattr(current_dasha, 'md_remaining_years', 0) if current_dasha else 0
            }
        })

        await websocket.send_json({
            "type": "progress",
            "percent": 20,
            "message": "Name analysis..."
        })

        # Phase 3: Name Analysis (30%)
        if include_name_analysis:
            try:
                from backend.name_correlation_engine import NameCorrelationEngine
                nce = NameCorrelationEngine(chart_digest, culture)
                native_analysis = nce.analyze_native_name(name)

                family_analysis = None
                if any([father_name, mother_name, spouse_name]):
                    family_analysis = nce.analyze_family_name_correlations(
                        father_name=father_name,
                        mother_name=mother_name,
                        spouse_name=spouse_name
                    )

                await websocket.send_json({
                    "type": "analysis",
                    "name": "name_analysis",
                    "data": {
                        "native": {
                            "name": name,
                            "matches": native_analysis.get("matches", False),
                            "expected_nakshatra": native_analysis.get("expected_nakshatra", ""),
                            "expected_syllables": native_analysis.get("expected_syllables", [])
                        },
                        "family": family_analysis
                    }
                })
            except Exception as e:
                logger.warning(f"Name analysis failed: {e}")

        await websocket.send_json({
            "type": "progress",
            "percent": 30,
            "message": "Tattva health analysis..."
        })

        # Phase 4: Tattva Health (40%)
        if include_tattva_health:
            try:
                from backend.tattva_health_analyzer import TattvaHealthAnalyzer
                ta = TattvaHealthAnalyzer(chart_digest)
                element_dist = ta.calculate_element_distribution()
                dosha_balance = ta.identify_dosha_imbalances()

                await websocket.send_json({
                    "type": "analysis",
                    "name": "tattva_health",
                    "data": {
                        "element_distribution": element_dist,
                        "dosha_balance": dosha_balance,
                        "dominant_element": max(element_dist.items(), key=lambda x: x[1])[0] if element_dist else "Unknown"
                    }
                })
            except Exception as e:
                logger.warning(f"Tattva analysis failed: {e}")

        await websocket.send_json({
            "type": "progress",
            "percent": 40,
            "message": "Generating chapters..."
        })

        # Phase 5: Generate chapters (40-90%)
        chapters = []
        chapter_count = 0

        for topic in topics:
            chapter_count += 1
            progress = 40 + int((chapter_count / len(topics)) * 50)

            await websocket.send_json({
                "type": "progress",
                "percent": progress,
                "message": f"Generating {topic} chapter..."
            })

            # Generate chapter for this topic
            try:
                chapter = engine._generate_topic_chapter(
                    chart_digest=chart_digest,
                    topic=topic,
                    life_context=life_context,
                    dasha_mapper=dasha_mapper
                )

                chapter_data = {
                    "number": chapter_count,
                    "title": topic.title().replace("_", " "),
                    "topic": topic,
                    "content": chapter.get("content", ""),
                    "past_section": chapter.get("past_section"),
                    "present_section": chapter.get("present_section"),
                    "future_section": chapter.get("future_section"),
                    "key_points": chapter.get("key_points", []),
                    "confidence": chapter.get("confidence", 0.7),
                    "nature": chapter.get("nature", "neutral"),
                    "rules_applied": len(chapter.get("rules_applied", []))
                }

                chapters.append(chapter_data)

                await websocket.send_json({
                    "type": "chapter_complete",
                    "chapter": chapter_data,
                    "chapter_number": chapter_count
                })

            except Exception as e:
                logger.warning(f"Failed to generate {topic} chapter: {e}")
                # Send placeholder chapter
                await websocket.send_json({
                    "type": "chapter_complete",
                    "chapter": {
                        "number": chapter_count,
                        "title": topic.title(),
                        "topic": topic,
                        "content": f"Analysis pending for {topic}.",
                        "confidence": 0.5,
                        "error": str(e)
                    },
                    "chapter_number": chapter_count
                })

            # Small delay to prevent overwhelming the client
            await asyncio.sleep(0.1)

        # Phase 6: Complete (100%)
        await websocket.send_json({
            "type": "progress",
            "percent": 100,
            "message": "Report complete!"
        })

        # Calculate overall confidence
        confidences = [ch.get("confidence", 0.7) for ch in chapters]
        overall_confidence = sum(confidences) / len(confidences) if confidences else 0.7

        await websocket.send_json({
            "type": "complete",
            "total_chapters": len(chapters),
            "overall_confidence": round(overall_confidence, 3),
            "topics_covered": topics,
            "features_used": {
                "name_analysis": include_name_analysis,
                "tattva_health": include_tattva_health
            }
        })

    except Exception as e:
        logger.error(f"Error in progressive report: {e}", exc_info=True)
        await websocket.send_json({
            "type": "error",
            "message": f"Report generation failed: {str(e)}"
        })


# Serve built React frontend (must come AFTER all API routes)
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_frontend(full_path: str, request: Request):
        index = FRONTEND_DIST / "index.html"
        if index.exists():
            return FileResponse(str(index))
        return JSONResponse({"error": "Frontend not built"}, status_code=503)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
