import os
import json
import uuid
import asyncio
from pathlib import Path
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
from chart_service import compute_chart, generate_south_indian_svg
from agents import (
    socratic_declaration, generate_prediction, validate_timeline_event,
    research_yoga, get_pattern_cards, map_pattern_to_indicator,
    detect_active_indicators, generate_socratic_probes,
    research_event_pattern, generate_rectification_analysis,
    generate_chart_patterns,
)
from database import fetch_one, fetch_all, execute, execute_returning

app = FastAPI(title="JyotishAI API", version="1.0.0")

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

@app.post("/chart/compute")
async def chart_compute(req: BirthDataRequest):
    user_id = await get_or_create_user(req.session_id)
    chart_digest = compute_chart(req.dob, req.tob, req.pob, req.ayanamsha)
    chart_json = json.dumps(chart_digest)

    dob_obj = parse_date(req.dob)
    tob_obj = parse_time(req.tob)
    existing = await fetch_one("SELECT id FROM birth_data WHERE user_id = $1", user_id)
    if existing:
        await execute(
            "UPDATE birth_data SET dob = $1, tob = $2, pob = $3, ayanamsha = $4, source_reliability = $5, chart_digest = $6::jsonb, name = $7, updated_at = NOW() WHERE user_id = $8",
            dob_obj, tob_obj, req.pob, req.ayanamsha, req.source_reliability,
            chart_json, req.name, user_id
        )
    else:
        await execute(
            "INSERT INTO birth_data (user_id, name, dob, tob, pob, ayanamsha, source_reliability, chart_digest) VALUES ($1, $2, $3, $4, $5, $6, $7, $8::jsonb)",
            user_id, req.name, dob_obj, tob_obj, req.pob, req.ayanamsha, req.source_reliability, chart_json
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
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    chart_digest = {}
    if birth_data:
        chart_digest = birth_data["chart_digest"]
        if isinstance(chart_digest, str):
            chart_digest = json.loads(chart_digest)

    validation = await validate_timeline_event(req.event_type, req.year or 2020, chart_digest)

    validation_json = json.dumps(validation.get("validation_result", {}))
    await execute(
        "INSERT INTO timeline_events (user_id, event_type, event_year, body_part, context, dasha_period, validation_result, trust_delta) VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb, $8)",
        user_id, req.event_type, req.year, req.body_part, req.context,
        validation.get("dasha_period"), validation_json, validation.get("trust_delta", 0)
    )

    await update_trust_score(user_id, float(validation.get("trust_delta", 0)), f"event_{req.event_type}")
    trust_score = await get_trust_score(user_id)

    return {**validation, "trust_score": trust_score}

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
async def generate_new_prediction(session_id: str):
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

    prediction = await generate_prediction(chart_digest, observable, trust_score)
    if not prediction.get("blocked"):
        yogas_json = json.dumps(prediction.get("yogas", []))
        citations_json = json.dumps(prediction.get("citations", []))
        timing_json = json.dumps(prediction.get("timing"))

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
    user_id = await get_or_create_user(session_id)
    birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
    if not birth_data:
        return {"similar_count": 0, "profiles": []}
    return {
        "similar_count": 14,
        "profiles": [
            {"label": "Similar profile A", "matching_yogas": ["Gaja-Kesari"], "outcome": "Career breakthrough at 35"},
            {"label": "Similar profile B", "matching_yogas": ["Hamsa"], "outcome": "Entrepreneurship in 30s"},
        ]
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

                if not birth_data:
                    await websocket.send_json({
                        "type": "declaration",
                        "content": "To begin our session, I'll need your birth details. Please go to the birth entry screen first.",
                        "final": True
                    })
                    continue

                chart_digest = birth_data["chart_digest"]
                if isinstance(chart_digest, str):
                    chart_digest = json.loads(chart_digest)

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
                birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
                if not birth_data:
                    await websocket.send_json({"type": "error", "content": "No chart found"})
                    continue
                chart_digest = birth_data["chart_digest"]
                if isinstance(chart_digest, str):
                    chart_digest = json.loads(chart_digest)
                trust_score = await get_trust_score(user_id)
                profile = await fetch_one("SELECT * FROM observable_profiles WHERE user_id = $1", user_id)
                observable = dict(profile) if profile else {}
                prediction = await generate_prediction(chart_digest, observable, trust_score)
                await websocket.send_json({"type": "prediction", "data": prediction})

            elif msg_type == "probe":
                user_id = await get_or_create_user(session_id)
                birth_data = await fetch_one("SELECT chart_digest FROM birth_data WHERE user_id = $1", user_id)
                if not birth_data:
                    await websocket.send_json({"type": "error", "content": "No chart found"})
                    continue
                chart_digest = birth_data["chart_digest"]
                if isinstance(chart_digest, str):
                    chart_digest = json.loads(chart_digest)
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

@app.websocket("/session/stream")
async def session_stream(websocket: WebSocket):
    await _handle_session_stream(websocket)

@app.websocket("/ws/session/stream")
async def ws_session_stream(websocket: WebSocket):
    await _handle_session_stream(websocket)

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
