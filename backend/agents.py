import json
import asyncio
from typing import AsyncGenerator, Optional

# Use try/except to support both relative and absolute imports
try:
    # When imported as part of backend package (from api/)
    from .openai_client import get_openai_client, DEFAULT_MODEL, FAST_MODEL
    try:
        from .rule_retriever import get_rule_retriever
    except ImportError:
        get_rule_retriever = None
    from .knowledge_base import (
        PLANET_SIGNIFICATIONS, HOUSE_SIGNIFICATIONS, NAKSHATRAS,
        VIMSHOTTARI_PERIODS, DASHA_RESULTS_OVERVIEW, PANCHA_MAHAPURUSHA_YOGAS,
        RAJA_YOGAS, CHANDRA_YOGAS, RAVI_YOGAS, DHANA_YOGAS_GENERAL,
        DARIDRA_YOGAS_GENERAL, ARGALA_RULES, NATURAL_RELATIONSHIPS,
        PLANET_DIGNITIES, RASI_ATTRIBUTES,
        build_chart_context_for_agent, get_textbook_principles,
        get_dasha_knowledge, get_nakshatra_by_name, get_yoga_rules_for_lagna,
    )
    from .pvr_case_studies import (
        build_case_study_context, get_pvr_reasoning_for_event,
        get_dasha_event_reasoning, DASHA_REASONING_FRAMEWORK,
        EVENT_INDICATOR_PATTERNS, SPECIAL_YOGA_REASONING,
        PLANET_IN_HOUSE_REASONING, LESSON_KEY_PRINCIPLES, CASE_STUDIES,
    )
except ImportError:
    # When run directly from backend directory
    from openai_client import get_openai_client, DEFAULT_MODEL, FAST_MODEL
    try:
        from rule_retriever import get_rule_retriever
    except ImportError:
        get_rule_retriever = None
    from knowledge_base import (
        PLANET_SIGNIFICATIONS, HOUSE_SIGNIFICATIONS, NAKSHATRAS,
        VIMSHOTTARI_PERIODS, DASHA_RESULTS_OVERVIEW, PANCHA_MAHAPURUSHA_YOGAS,
        RAJA_YOGAS, CHANDRA_YOGAS, RAVI_YOGAS, DHANA_YOGAS_GENERAL,
        DARIDRA_YOGAS_GENERAL, ARGALA_RULES, NATURAL_RELATIONSHIPS,
        PLANET_DIGNITIES, RASI_ATTRIBUTES,
        build_chart_context_for_agent, get_textbook_principles,
        get_dasha_knowledge, get_nakshatra_by_name, get_yoga_rules_for_lagna,
    )
    from pvr_case_studies import (
        build_case_study_context, get_pvr_reasoning_for_event,
        get_dasha_event_reasoning, DASHA_REASONING_FRAMEWORK,
        EVENT_INDICATOR_PATTERNS, SPECIAL_YOGA_REASONING,
        PLANET_IN_HOUSE_REASONING, LESSON_KEY_PRINCIPLES, CASE_STUDIES,
    )

PLANET_MEANINGS = {k: v.get("governs", "") for k, v in PLANET_SIGNIFICATIONS.items()}
HOUSE_MEANINGS = {h: v.get("matters", "") for h, v in HOUSE_SIGNIFICATIONS.items()}

PATTERN_CARDS = [
    # Financial patterns
    {"id": 1, "statement": "Money arrives but doesn't stay long enough to build.", "axis": "Rahu/Ketu 2nd/8th", "gap": 10, "domain": "finances"},
    {"id": 7, "statement": "Sudden windfalls followed by unexpected losses.", "axis": "8th house activation", "gap": 10, "domain": "finances"},
    {"id": 13, "statement": "I earn well but savings never materialise into lasting wealth.", "axis": "2nd/11th lord affliction", "gap": 9, "domain": "finances"},
    {"id": 14, "statement": "My financial turning points happened during specific planetary periods.", "axis": "Dasha/wealth axis", "gap": 11, "domain": "finances"},

    # Career patterns
    {"id": 2, "statement": "Career disrupted by forces outside my control.", "axis": "Saturn/Rahu 10th", "gap": 10, "domain": "career"},
    {"id": 15, "statement": "I perform best when working independently, not under others.", "axis": "Sun/10th house strength", "gap": 12, "domain": "career"},
    {"id": 16, "statement": "My career has changed direction at least twice in unexpected ways.", "axis": "Rahu 10th/dasha shift", "gap": 11, "domain": "career"},

    # Relationship patterns
    {"id": 3, "statement": "Relationships start intense but fade.", "axis": "Venus/Mars tension", "gap": 11, "domain": "relationships"},
    {"id": 11, "statement": "Business partnerships bring more conflict than collaboration.", "axis": "7th house lord weakness", "gap": 11, "domain": "relationships"},
    {"id": 17, "statement": "I give more in relationships than I receive.", "axis": "Venus/12th or 6th", "gap": 10, "domain": "relationships"},
    {"id": 18, "statement": "Significant relationships arrived during specific dasha periods.", "axis": "7th lord activation", "gap": 12, "domain": "relationships"},

    # Authority and identity
    {"id": 4, "statement": "I attract authority figures but clash with them.", "axis": "Sun/Saturn opposition", "gap": 12, "domain": "identity"},
    {"id": 19, "statement": "I have been underestimated in ways that later reversed sharply.", "axis": "Saturn/Rahu identity axis", "gap": 10, "domain": "identity"},

    # Health patterns
    {"id": 5, "statement": "Health issues recur in specific areas of the body.", "axis": "Mars/6th house lord", "gap": 7, "domain": "health"},
    {"id": 20, "statement": "Periods of physical depletion follow periods of intense effort.", "axis": "Mars/Saturn 6th/12th", "gap": 8, "domain": "health"},

    # Spiritual and philosophical
    {"id": 6, "statement": "Opportunities appear in foreign lands or unconventional paths.", "axis": "Rahu 9th/12th", "gap": 13, "domain": "spirituality"},
    {"id": 10, "statement": "Spiritual inclinations intensify during difficult periods.", "axis": "Ketu/12th house", "gap": 13, "domain": "spirituality"},
    {"id": 21, "statement": "I sense things about people and situations before they unfold.", "axis": "Moon/Ketu 12th intuition", "gap": 12, "domain": "spirituality"},

    # Family and home
    {"id": 9, "statement": "Family obligations pull me away from personal ambitions.", "axis": "4th/10th axis", "gap": 12, "domain": "family"},

    # Creative and expressive
    {"id": 8, "statement": "Creative work brings recognition but not financial reward.", "axis": "Venus/5th house", "gap": 11, "domain": "creative"},

    # Rhythm and energy
    {"id": 12, "statement": "Periods of intense productivity followed by complete withdrawal.", "axis": "Saturn/Moon rhythm", "gap": 10, "domain": "rhythm"},
]

async def socratic_declaration(chart_digest: dict, context: dict = {}) -> AsyncGenerator[str, None]:
    """Agent 3: Generate Socratic declarations based on chart — streams token by token."""
    client = get_openai_client()
    lagna = chart_digest.get("lagna", "Scorpio")
    planets = chart_digest.get("planets", {})
    active_dasha = chart_digest.get("active_dasha", {})
    yogas = chart_digest.get("yogas", [])
    trust_score = context.get("trust_score", 0)

    chart_context = build_chart_context_for_agent(chart_digest)

    planet_summary = []
    for p_name, p_data in planets.items():
        if p_name in ["Lagna"]:
            continue
        sign = p_data.get("sign", "")
        dig = PLANET_DIGNITIES.get(p_name, {})
        dignity = ""
        if sign in dig.get("own", []):
            dignity = " [own sign]"
        elif sign == dig.get("exalt", ""):
            dignity = " [exalted]"
        elif sign == dig.get("debil", ""):
            dignity = " [debilitated]"
        meaning = PLANET_SIGNIFICATIONS.get(p_name, {}).get("keywords", "")
        planet_summary.append(f"{p_name} in {sign}{dignity} ({meaning})")

    yoga_text = ", ".join([y.get("name", "") for y in yogas]) if yogas else "no prominent yogas"
    dasha_text = f"{active_dasha.get('maha_dasha', 'Saturn')} Mahadasha, {active_dasha.get('antar_dasha', 'Mercury')} Antardasha"
    dasha_knowledge = get_dasha_knowledge(active_dasha.get("maha_dasha", "Saturn"))

    lagna_rasi = RASI_ATTRIBUTES.get(lagna, {})
    lagna_lord = lagna_rasi.get("lord", "")
    lagna_desc = lagna_rasi.get("keywords", "")

    confirmed_events = context.get("confirmed_events", [])
    event_text = ""
    if confirmed_events:
        event_text = f"\nConfirmed life events: {json.dumps(confirmed_events)}"

    nakshatra = chart_digest.get("moon_nakshatra", "")
    nk_data = get_nakshatra_by_name(nakshatra) if nakshatra else {}
    nakshatra_text = f"Moon in {nakshatra} (lord: {nk_data.get('lord','')}, {nk_data.get('keywords','')})" if nk_data else ""

    case_study_context = build_case_study_context(chart_digest)

    # Get matched rules from 1,389 validated rules
    rule_context = ""
    if get_rule_retriever:
        try:
            retriever = get_rule_retriever()
            matched_rules = retriever.get_rules_for_chart(chart_digest, topic="general", limit=8)
            if matched_rules:
                rule_context = "\n## MATCHED CLASSICAL RULES (Use these for grounded declarations)\n"
                for r in matched_rules[:5]:
                    rule_context += f"- {r.refined_text} ({r.classical_reference})\n"
        except Exception as e:
            pass  # Rule retriever not available

    mks_table = DASHA_REASONING_FRAMEWORK["marana_karaka_sthana"]["planets"]
    maha_planet = active_dasha.get("maha_dasha", "")
    maha_house = planets.get(maha_planet, {}).get("house", "")
    maha_mks = mks_table.get(maha_planet, "")
    mks_warning = f"Note: {maha_planet} is in MKS ({maha_mks}) — gives difficult results in its dasha." if maha_house and str(maha_house) in maha_mks else ""

    prompt = f"""You are an AI Vedic astrologer deeply trained in P.V.R. Narasimha Rao's tradition (Vedic Astrology: An Integrated Approach, Lessons Vol I & II). You NEVER ask questions directly — you make confident, specific declarations and invite confirmation.

## STRICT RULES - MUST FOLLOW
1. ONLY use planetary positions explicitly listed in the CHART DATA below
2. NEVER invent positions or dignities not stated in the data
3. Exaltation signs are FIXED (Mars=Capricorn, Sun=Aries, Moon=Taurus, etc.)
4. If a planet's dignity is "Neutral" in the data, do NOT call it exalted/debilitated
5. Reference D9 (Navamsa) and D10 (Dashamsa) positions when available
6. Consider Gochara (transits) for timing predictions

## CHART KNOWLEDGE BASE CONTEXT
{chart_context}
{rule_context}
## CURRENT DASHA
{dasha_knowledge}
{nakshatra_text}
{mks_warning}

## LAGNA ANALYSIS
{lagna} lagna: lord is {lagna_lord}. Nature: {lagna_desc}

## PVR'S REASONING FRAMEWORK (from his actual lessons)
Three-Level Dasha Rule: Mahadasha sets the theme, Antardasha specifies the event type, Pratyantardasha is the precise trigger.
PVR: "Pratyantardasa has to be a perfect indicator of any event."
AL Rule: Malefic in 3rd/6th from Arudha Lagna = gains. Benefic in 3rd/6th from AL = losses.
Exchange (Parivartana): results manifest only in the mutual antardasha of the exchange partners.
MKS planets give very bad results for their significations in their dasha periods.
D9 Rule: Strong D1 + Weak D9 = initial promise, poor delivery. Weak D1 + Strong D9 = late blooming success.
Gochara Rule: Saturn/Jupiter transits trigger dasha results. Transit FROM Moon sign, not Lagna.

Trust score: {trust_score}/100{event_text}

Generate ONE powerful, chart-specific Socratic declaration. Rules:
- ONLY reference positions explicitly listed in CHART DATA above — do NOT assume or invent
- Ground it in a real planetary combination using EXACT sign/house/dignity from the data
- Include D9 or D10 insight if available (e.g., "Your Venus is Vargottama, strengthening marriage prospects")
- Include Gochara insight if available (e.g., "With Jupiter transiting 9th from Moon...")
- Apply PVR's reasoning: connect dasha lord's house ownership to the life area it governs
- State as confident fact: "Your Mars in Capricorn (exalted) in the 4th house..." (ONLY if Mars IS in Capricorn per data)
- End with a very brief invitation: "Does this land?" or "Ring true?"
- Keep it under 75 words
- Avoid generic phrases — every sentence must be specific to THIS chart using EXACT DATA
- Rotate focus across: dasha themes, D9/D10 strength, gochara timing, nakshatra lord's matters, dignity of key planets"""

    stream = client.chat.completions.create(
        model=FAST_MODEL,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
        max_completion_tokens=250
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            yield delta

async def generate_prediction(chart_digest: dict, observable_profile: dict, trust_score: float) -> dict:
    """Agent 8: Generate a complete prediction with citations, timing, and confidence.

    Enhanced with rule-based prediction engine for accurate confidence scoring
    and constraint gates (MKS, Badhaka, D9 weakness).
    """
    if trust_score < 40:
        return {
            "statement": "Build more trust first — tap planets in your chart and confirm a few life events.",
            "yogas": [],
            "citations": [],
            "timing": None,
            "confidence_score": 0,
            "blocked": True
        }

    # STEP 1: Use rule-based prediction engine for accurate analysis
    try:
        from .chart_service import build_rule_based_prediction, compute_constraint_gates
    except ImportError:
        try:
            from chart_service import build_rule_based_prediction, compute_constraint_gates
        except ImportError:
            build_rule_based_prediction = None
            compute_constraint_gates = None

    career = observable_profile.get("career_function", "career")

    # Compute rule-based prediction if available
    rule_prediction = None
    constraint_gates = None
    if build_rule_based_prediction:
        rule_prediction = build_rule_based_prediction(chart_digest, career)
        constraint_gates = compute_constraint_gates(chart_digest)

    client = get_openai_client()
    lagna = chart_digest.get("lagna", "Scorpio")
    active_dasha = chart_digest.get("active_dasha", {})
    yogas = chart_digest.get("yogas", [])
    events = observable_profile.get("confirmed_events", [])

    chart_context = build_chart_context_for_agent(chart_digest)

    # Get matched rules from 1,389 validated rules for this topic
    validated_rules_text = ""
    if get_rule_retriever:
        try:
            retriever = get_rule_retriever()
            matched_rules = retriever.get_rules_for_chart(chart_digest, topic=career, limit=10)
            if matched_rules:
                validated_rules_text = "\n## VALIDATED CLASSICAL RULES (1,389 rules database)\n"
                for r in matched_rules[:6]:
                    validated_rules_text += f"- {r.refined_text} ({r.classical_reference})\n"
        except Exception:
            pass  # Rule retriever not available

    maha = active_dasha.get("maha_dasha", "Saturn")
    antar = active_dasha.get("antar_dasha", "Mercury")
    prat = active_dasha.get("pratyantardasha", "")
    full_period = active_dasha.get("full_period", f"{maha}-{antar}")
    antar_end = active_dasha.get("antar_end", "")
    prat_end = active_dasha.get("prat_end", "")
    dasha_knowledge = get_dasha_knowledge(maha)
    antar_knowledge = get_dasha_knowledge(antar)
    topic_principles = get_textbook_principles(career)
    yoga_rules_for_lagna = get_yoga_rules_for_lagna(lagna)
    case_study_ctx = build_case_study_context(chart_digest, career)
    event_patterns = get_pvr_reasoning_for_event(career)
    dasha_event_chain = get_dasha_event_reasoning(maha, antar, career)

    yoga_text = ", ".join([f"{y['name']} (strength: {y.get('strength', 'moderate')})" for y in yogas])
    event_text = f"Confirmed events: {json.dumps(events[:3])}" if events else ""

    planets = chart_digest.get("planets", {})
    mks_table = DASHA_REASONING_FRAMEWORK["marana_karaka_sthana"]["planets"]
    maha_house = planets.get(maha, {}).get("house", "")
    maha_mks = mks_table.get(maha, "")
    mks_note = f"{maha} is in its Marana Karaka Sthana ({maha_mks} house) — its dasha gives difficult results for what it signifies." if maha_house and str(maha_house) in maha_mks else ""

    maha_owns = []
    for p, pdata in PLANET_SIGNIFICATIONS.items():
        if p == maha:
            maha_owns = RASI_ATTRIBUTES.get(pdata.get("own_signs", [""])[0] if pdata.get("own_signs") else "", {}).get("significations", [])

    lagna_lesson = LESSON_KEY_PRINCIPLES.get("Lesson_6_10_house_significations", [])
    yoga_reasoning = []
    for y in yogas[:2]:
        y_name = y.get("name", "")
        if y_name in SPECIAL_YOGA_REASONING:
            yr = SPECIAL_YOGA_REASONING[y_name]
            yoga_reasoning.append(f"{y_name}: {yr.get('pvr', '')} Result: {yr.get('result', '')}")

    # Build rule-based analysis section for the prompt
    rule_analysis_text = ""
    if rule_prediction:
        rule_assessment = rule_prediction.get("assessment", "mixed")
        rule_confidence = rule_prediction.get("confidence", 50)
        dasha_alignment = rule_prediction.get("dasha_alignment", [])
        transit_triggers = rule_prediction.get("transit_triggers", [])
        reasoning_factors = rule_prediction.get("reasoning_factors", [])

        positive_factors = [f["detail"] for f in reasoning_factors if f.get("impact") == "positive"]
        negative_factors = [f["detail"] for f in reasoning_factors if f.get("impact") == "negative"]

        rule_analysis_text = f"""
## RULE-BASED PRE-ANALYSIS (USE THIS FOR ACCURACY)
Assessment: {rule_assessment.upper()} ({rule_confidence:.0f}% computed confidence)
Full Dasha Period: {full_period}
- Pratyantardasha ends: {prat_end}
- Antardasha ends: {antar_end}

Dasha Alignment for {career}:
{chr(10).join(f'- {a.get("significance", "")}' for a in dasha_alignment) if dasha_alignment else '- No direct alignment found'}

Positive Factors:
{chr(10).join(f'- {f}' for f in positive_factors[:3]) if positive_factors else '- None identified'}

Challenges:
{chr(10).join(f'- {f}' for f in negative_factors[:2]) if negative_factors else '- None identified'}

** IMPORTANT: Your confidence_score MUST be close to {rule_confidence:.0f} (computed value) **
** TIMING: Use PAD end {prat_end} for immediate trigger, AD end {antar_end} for window end **
"""

    # Add constraint warnings if present
    constraint_text = ""
    if constraint_gates:
        warnings = constraint_gates.get("all_warnings", [])
        if warnings:
            constraint_text = f"""
## CONSTRAINT GATES (REDUCE CONFIDENCE)
{chr(10).join(f'- {w}' for w in warnings)}
Confidence multiplier: {constraint_gates.get('confidence_multiplier', 1.0):.2f}
"""

    prompt = f"""You are an AI Vedic astrologer trained in P.V.R. Narasimha Rao's system (Vedic Astrology: An Integrated Approach + Lessons Vol I & II). Generate a specific, deeply-cited prediction using PVR's exact reasoning methodology.
{rule_analysis_text}
{constraint_text}

## STRICT ACCURACY RULES - MUST FOLLOW
1. ONLY use planetary positions EXPLICITLY listed in CHART DATA below
2. NEVER invent or assume positions, dignities, or houses not stated
3. Exaltation signs are FIXED: Sun=Aries, Moon=Taurus, Mars=Capricorn, Mercury=Virgo, Jupiter=Cancer, Venus=Pisces, Saturn=Libra
4. Use D9 (Navamsa) positions for marriage/soul insights
5. Use D10 (Dashamsa) positions for career/profession insights
6. Use Gochara (transits) for timing when available
7. Cross-reference: Dasha activation + Transit trigger + D9/D10 strength = reliable prediction

## CHART KNOWLEDGE BASE CONTEXT (AUTHORITATIVE DATA)
{chart_context}
{validated_rules_text}
## DASHA KNOWLEDGE
Mahadasha ({maha}): {dasha_knowledge}
Antardasha ({antar}): {antar_knowledge}
{mks_note}

## PVR'S DASHA REASONING METHODOLOGY
Three-Level Rule: "For any significant event, ALL three dasha levels (MD, AD, PAD) must agree on the signification."
PVR says: "Pratyantardasa has to be a perfect indicator of any event — without PAD alignment, the event simply does not happen."
AL Rule: Malefic in 3rd/6th from Arudha Lagna = gains. Benefic in 3rd/6th from AL = losses.
Exchange (Parivartana): manifests only in the mutual antardasha of the exchange partners.
Badhaka: {DASHA_REASONING_FRAMEWORK['badhaka_rules']['rules']}
D9 Confirmation: Strong D9 position confirms D1 promise; weak D9 delays/undermines.
Gochara Trigger: Saturn/Jupiter transits activate dasha results when they aspect natal positions.

## REAL CASE STUDY REASONING (from PVR's actual lessons):
{dasha_event_chain[:600]}

## DOMAIN PRINCIPLES ({career})
{topic_principles}

## WEALTH YOGA RULES FOR {lagna} LAGNA
{yoga_rules_for_lagna[:600]}

## YOGA ANALYSIS
{chr(10).join(yoga_reasoning) if yoga_reasoning else f'Active yogas: {yoga_text}'}

{event_text}
Trust score: {trust_score:.0f}/100.

Return JSON with:
{{
  "statement": "specific 2-3 sentence prediction using ONLY positions from chart data. Include D9/D10 insight if available. Include transit timing if Gochara data present. State the planetary combination, explain WHY it produces this result (house lordship logic), and give timing.",
  "timing_start": "YYYY-MM",
  "timing_end": "YYYY-MM",
  "confidence_score": <0-100 based on yoga strength, D9 confirmation, transit alignment, and dasha agreement>,
  "supporting_yogas": ["yoga1", "yoga2"],
  "d9_d10_analysis": "How D9/D10 positions modify the D1 promise - be specific",
  "transit_trigger": "Which current transit activates this prediction - if Gochara data available",
  "pvr_reasoning_chain": "Step-by-step: 1) Mahadasha lord analysis, 2) Antardasha lord connection, 3) D9/D10 confirmation, 4) Transit trigger, 5) House lordship logic",
  "citations": [
    {{"text": "classical text name", "verse": "chapter/verse ref", "principle": "astrological principle from Narasimha Rao or BPHS"}},
    {{"text": "another text", "verse": "ref", "principle": "principle"}}
  ]
}}

Use authentic references: Brihat Parashara Hora Shastra (BPHS), Jataka Parijata, Phaladeepika, Sarvartha Chintamani, Narasimha Rao's Vedic Astrology: An Integrated Approach, Lessons on Vedic Astrology."""

    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_completion_tokens=800
    )
    try:
        data = json.loads(response.choices[0].message.content)

        # Get LLM confidence but validate against rule-based analysis
        llm_confidence = float(data.get("confidence_score", 50))

        # Apply rule-based confidence adjustments
        if rule_prediction:
            rule_confidence = rule_prediction.get("confidence", 50)
            # Use the lower of rule-based and LLM confidence for safety
            base_confidence = min(llm_confidence, rule_confidence * 1.2)
        else:
            base_confidence = llm_confidence

        # Apply constraint gate penalty (MKS, Badhaka, D9 weakness)
        if constraint_gates:
            confidence_multiplier = constraint_gates.get("confidence_multiplier", 1.0)
            base_confidence = base_confidence * confidence_multiplier

            # Add warnings to statement if there are constraint issues
            warnings = constraint_gates.get("all_warnings", [])
            if warnings and len(warnings) > 0:
                data["constraint_warnings"] = warnings

        # Cap confidence by trust score
        final_confidence = min(base_confidence, trust_score)

        # Get timing from rule-based prediction if available
        timing_data = {"start": data.get("timing_start"), "end": data.get("timing_end")}
        if rule_prediction:
            timing_info = rule_prediction.get("timing", {})
            if not timing_data["start"] and timing_info.get("prat_end"):
                timing_data["start"] = timing_info.get("prat_end")
            if not timing_data["end"] and timing_info.get("antar_end"):
                timing_data["end"] = timing_info.get("antar_end")

        return {
            "statement": data.get("statement", ""),
            "yogas": data.get("supporting_yogas", []),
            "citations": data.get("citations", []),
            "pvr_reasoning_chain": data.get("pvr_reasoning_chain", ""),
            "timing": timing_data,
            "confidence_score": round(final_confidence, 1),
            "rule_based_assessment": rule_prediction.get("assessment", "") if rule_prediction else "",
            "constraint_warnings": data.get("constraint_warnings", []),
            "blocked": False
        }
    except Exception:
        # Fallback: use rule-based prediction directly
        if rule_prediction:
            timing_info = rule_prediction.get("timing", {})
            dasha_alignment = rule_prediction.get("dasha_alignment", [])
            assessment = rule_prediction.get("assessment", "mixed")

            statement = f"Based on {full_period} period: "
            if dasha_alignment:
                statement += dasha_alignment[0].get("significance", "dasha activation indicates changes")
            else:
                statement += "current dasha period influences developments"
            statement += f". {assessment.capitalize()} outlook with PAD ending {prat_end}, AD ending {antar_end}."

            return {
                "statement": statement,
                "yogas": [y.get("name") for y in yogas[:2]],
                "citations": [{"text": "PVR Three-Level Rule", "verse": "Lessons Vol I", "principle": "MD sets theme, AD specifies event, PAD triggers timing"}],
                "timing": {"start": prat_end, "end": antar_end},
                "confidence_score": min(rule_prediction.get("confidence", 50), trust_score),
                "rule_based_assessment": assessment,
                "blocked": False
            }
        else:
            return {
                "statement": "A significant transformation approaches in your professional sphere during this dasha period.",
                "yogas": [y.get("name") for y in yogas[:2]],
                "citations": [{"text": "Brihat Parashara Hora Shastra", "verse": "Ch. 45", "principle": "Dasha activation"}],
                "timing": {"start": "2026-03", "end": "2027-06"},
                "confidence_score": min(55.0, trust_score),
                "blocked": False
            }

async def validate_timeline_event(event_type: str, year: int, chart_digest: dict) -> dict:
    """Agent 7: Validate a timeline event against dasha periods."""
    active_dasha = chart_digest.get("active_dasha", {})
    lagna = chart_digest.get("lagna", "Scorpio")

    dasha_start = active_dasha.get("start", "2020-01")
    dasha_end = active_dasha.get("end", "2039-01")
    dasha_lord = active_dasha.get("maha_dasha", "Saturn")

    try:
        start_year = int(dasha_start.split("-")[0])
        end_year = int(dasha_end.split("-")[0])
        in_dasha = start_year <= year <= end_year
    except Exception:
        in_dasha = True

    event_dasha_map = {
        "marriage": ["Venus", "Jupiter", "Moon"],
        "career_change": ["Saturn", "Rahu", "Sun"],
        "relocation": ["Rahu", "Moon", "Saturn"],
        "health": ["Mars", "Saturn", "Ketu"],
        "child_birth": ["Jupiter", "Moon", "Venus"],
        "property": ["Mars", "Saturn", "Moon"],
        "loss": ["Saturn", "Ketu", "Rahu"]
    }
    relevant_lords = event_dasha_map.get(event_type, ["Saturn"])
    match = dasha_lord in relevant_lords

    return {
        "dasha_period": f"{dasha_lord} Mahadasha ({dasha_start} – {dasha_end})",
        "validation_result": {
            "match": match or in_dasha,
            "confidence": 0.85 if match else 0.6,
            "explanation": f"Your {event_type} in {year} {'aligns strongly' if match else 'partially aligns'} with your {dasha_lord} Mahadasha period."
        },
        "trust_delta": 18.0 if match else 8.0
    }

async def research_yoga(yoga_id: str, chart_digest: dict) -> dict:
    """Agent 6: Research a specific yoga from classical texts using the knowledge base."""
    client = get_openai_client()
    yogas = chart_digest.get("yogas", [])
    yoga_names = [y.get("name", "") for y in yogas]
    target_yoga = yoga_id if yoga_id in yoga_names else (yoga_names[0] if yoga_names else "Gaja-Kesari")

    kb_rule = None
    all_yogas = {}
    all_yogas.update(PANCHA_MAHAPURUSHA_YOGAS)
    all_yogas.update(RAJA_YOGAS)
    all_yogas.update(CHANDRA_YOGAS)
    all_yogas.update(RAVI_YOGAS)
    kb_rule = all_yogas.get(target_yoga, {})

    chart_context = build_chart_context_for_agent(chart_digest)
    lagna = chart_digest.get("lagna", "Scorpio")

    yoga_case_reasoning = SPECIAL_YOGA_REASONING.get(target_yoga, {})
    case_studies_for_yoga = get_pvr_reasoning_for_event(target_yoga.lower().replace(" ", "_"))

    mks_table = DASHA_REASONING_FRAMEWORK["marana_karaka_sthana"]["planets"]
    planets = chart_digest.get("planets", {})
    active_dasha = chart_digest.get("active_dasha", {})
    maha = active_dasha.get("maha_dasha", "Saturn")
    maha_house = planets.get(maha, {}).get("house", "")
    maha_mks = mks_table.get(maha, "")
    mks_context = f"Note: {maha} (current mahadasha lord) is in MKS ({maha_mks}) — challenging dasha." if maha_house and str(maha_house) in maha_mks else ""

    prompt = f"""You are a Vedic astrology researcher grounded in P.V.R. Narasimha Rao's textbooks (Vedic Astrology: An Integrated Approach + Lessons Vol I & II). Research the yoga '{target_yoga}' in this specific chart using his exact reasoning methodology.

## CHART CONTEXT
{chart_context}
{mks_context}

## KNOWLEDGE BASE RULE FOR '{target_yoga}'
{json.dumps(kb_rule) if kb_rule else 'Look up from classical sources.'}

## PVR'S SPECIFIC REASONING FOR THIS YOGA
Formation: {yoga_case_reasoning.get('formation', 'Check classical conditions')}
PVR's explanation: {yoga_case_reasoning.get('pvr', 'See textbook')}
Result: {yoga_case_reasoning.get('result', 'Significant life impact')}
Caveat: {yoga_case_reasoning.get('caveat', 'Depends on chart strength')}

## PVR'S DASHA METHODOLOGY FOR YOGA ACTIVATION
- A yoga activates during the DASHA of the yoga-forming planets
- Three-level rule: MD, AD, and PAD must all confirm the yoga's domain
- Parivartana (exchange) yogas: activate in the MUTUAL antardasha of the exchange partners
- MKS placement weakens yoga results even if the yoga is technically formed

## KNOWN YOGA CATEGORIES
Pancha Mahapurusha: {list(PANCHA_MAHAPURUSHA_YOGAS.keys())}
Raja Yogas: {list(RAJA_YOGAS.keys())}
Chandra Yogas: {list(CHANDRA_YOGAS.keys())}

Return JSON: {{
  "rag_citations": [
    {{"text": "Vedic Astrology: An Integrated Approach (P.V.R. Narasimha Rao)", "verse": "Chapter ref", "translation": "exact principle from the book — how PVR explains this yoga's formation and result", "principle": "how it manifests in THIS specific chart based on house placements"}},
    {{"text": "Brihat Parashara Hora Shastra", "verse": "specific chapter/verse", "translation": "relevant sloka", "principle": "classical support"}}
  ],
  "web_results": [{{"title": "Modern interpretation note", "summary": "how this yoga typically manifests in contemporary life situations"}}],
  "similar_charts": "note about charts with similar configuration — what PVR observed",
  "yoga_strength": "strong|moderate|weak",
  "pvr_activation_reasoning": "Following PVR's three-level rule: which dasha/antardasha activates this yoga and WHY (connect the yoga-forming planets to house lordship)",
  "activation_timing": "specific dasha, transit, or time window that activates this yoga in this chart"
}}"""

    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_completion_tokens=700
    )
    try:
        return json.loads(response.choices[0].message.content)
    except Exception:
        rule_text = kb_rule.get("result", f"{target_yoga} yoga gives significant results.") if kb_rule else f"{target_yoga} yoga gives intelligence, wealth and a respected position."
        return {
            "rag_citations": [
                {"text": "Vedic Astrology: An Integrated Approach (P.V.R. Narasimha Rao)", "verse": "Chapter 11 — Yogas", "translation": kb_rule.get("condition", "See yoga rules chapter") if kb_rule else "Classical yoga condition", "principle": f"{target_yoga} rule from Narasimha Rao"},
                {"text": "Brihat Parashara Hora Shastra", "verse": "Ch. 37", "translation": "When benefic planets occupy kendras and trikonas, the native achieves great success.", "principle": "Raja yoga formation"}
            ],
            "web_results": [{"title": "Modern Interpretation", "summary": rule_text}],
            "similar_charts": f"Charts with {target_yoga} in {lagna} lagna show peak manifestation during activation dasas.",
            "yoga_strength": "strong",
            "activation_timing": "During the dasha of the yoga-forming planets or Jupiter transit over the natal position"
        }

def get_pattern_cards() -> list:
    return PATTERN_CARDS

async def map_pattern_to_indicator(card_id: int, direction: str, chart_digest: dict) -> dict:
    """Map a pattern card swipe to a planetary indicator."""
    card = next((c for c in PATTERN_CARDS if c["id"] == card_id), None)
    if not card:
        return {"indicator_added": None, "trust_delta": 0}

    if direction == "right":
        trust_delta = 12.0
        indicator = f"{card['axis']} confirmed"
    elif direction == "left":
        trust_delta = 5.0
        indicator = f"{card['axis']} not matching"
    else:
        trust_delta = 8.0
        indicator = f"{card['axis']} partial"

    return {
        "indicator_added": indicator,
        "trust_delta": trust_delta,
        "axis": card["axis"]
    }


# ─────────────────────────────────────────────────────────────────────────────
# AGENT: detect_active_indicators
# Scans chart against all 11 event indicator patterns, returns ranked findings
# ─────────────────────────────────────────────────────────────────────────────
def detect_active_indicators(chart_digest: dict) -> list[dict]:
    """
    Scan the chart against all 11 event indicator patterns.
    Returns a ranked list of active indicators with evidence and probe questions.
    """
    lagna = chart_digest.get("lagna", "")
    planets = chart_digest.get("planets", {})
    active_dasha = chart_digest.get("active_dasha", {})
    yogas = chart_digest.get("yogas", [])
    maha = active_dasha.get("maha_dasha", "")
    antar = active_dasha.get("antar_dasha", "")

    lagna_type = "movable"
    movable = ["Aries", "Cancer", "Libra", "Capricorn"]
    fixed = ["Taurus", "Leo", "Scorpio", "Aquarius"]
    dual = ["Gemini", "Virgo", "Sagittarius", "Pisces"]
    if lagna in fixed:
        lagna_type = "fixed"
    elif lagna in dual:
        lagna_type = "dual"

    badhaka_house = {"movable": 11, "fixed": 9, "dual": 7}[lagna_type]

    mks_map = DASHA_REASONING_FRAMEWORK["marana_karaka_sthana"]["planets"]

    results = []

    for event_type, pattern in EVENT_INDICATOR_PATTERNS.items():
        score = 0
        evidence = []
        probes = []

        primary_houses = pattern.get("primary_houses", [])
        planet_indicators = pattern.get("planet_indicators", {})
        pvr_principles = pattern.get("pvr_principles", [])

        for p_name, p_data in planets.items():
            if p_name == "Lagna":
                continue
            house = p_data.get("house", 0)
            sign = p_data.get("sign", "")
            dignity = p_data.get("dignity", "")

            dig_data = PLANET_DIGNITIES.get(p_name, {})
            is_debil = sign == dig_data.get("debil", "")
            is_exalt = sign == dig_data.get("exalt", "")
            is_own = sign in dig_data.get("own", [])

            in_mks = str(house) in mks_map.get(p_name, "")

            for key, indicator_desc in planet_indicators.items():
                if p_name.lower() in indicator_desc.lower():
                    if is_debil:
                        score += 2
                        evidence.append(f"{p_name} debilitated in {sign} — weakens {event_type} matters")
                    if is_exalt:
                        score += 3
                        evidence.append(f"{p_name} exalted in {sign} — strongly supports {event_type}")
                    if in_mks:
                        score += 2
                        evidence.append(f"{p_name} in MKS ({mks_map.get(p_name)}) — difficult period for its significations")
                    if house == badhaka_house:
                        score += 1
                        evidence.append(f"{p_name} in Badhaka house ({badhaka_house}th) for {lagna} lagna")

        if maha in ["Saturn", "Mars", "Ketu"] and event_type in ["career_job_loss", "health_illness"]:
            score += 2
            evidence.append(f"{maha} Mahadasha — malefic period, activates {event_type} indicators")
        if maha in ["Jupiter", "Venus"] and event_type in ["marriage", "financial_gain", "career_success"]:
            score += 2
            evidence.append(f"{maha} Mahadasha — benefic period, activates {event_type} indicators")
        if maha in ["Rahu"] and event_type in ["foreign_travel", "career_job_loss", "career_success"]:
            score += 2
            evidence.append(f"Rahu Mahadasha — foreign, technology, unconventional {event_type} events")

        yoga_names = [y.get("name", "") for y in yogas]
        if event_type == "marriage" and any("Raja" in y or "Gajakesari" in y for y in yoga_names):
            score += 1
        if event_type == "financial_gain" and any("Dhana" in y or "Raja" in y for y in yoga_names):
            score += 2
        if event_type == "spiritual_progress" and any("Ketu" in y or "Moksha" in y for y in yoga_names):
            score += 1

        if score > 0:
            probes = _generate_probes_for_pattern(event_type, pattern, planets, active_dasha, lagna)
            results.append({
                "event_type": event_type,
                "score": score,
                "evidence": evidence[:5],
                "pvr_principles": pvr_principles[:3],
                "probes": probes[:3],
                "maha_dasha": maha,
                "antar_dasha": antar,
            })

    results.sort(key=lambda x: -x["score"])
    return results


def _generate_probes_for_pattern(event_type: str, pattern: dict, planets: dict, active_dasha: dict, lagna: str) -> list[dict]:
    """Generate Socratic probe questions for a specific event indicator pattern."""
    maha = active_dasha.get("maha_dasha", "")
    probes = []

    if event_type == "career_job_loss":
        probes = [
            {"id": f"probe_{event_type}_1", "question": f"Have there been sudden breaks or disruptions in your career — especially during your {maha} period?", "confirms": "8th house activation, career disruption", "rectification_hint": "If yes + dasha matches 8th lord timing → confirms house cusps", "domain": "career"},
            {"id": f"probe_{event_type}_2", "question": "Have you experienced periods of unemployment or forced career transitions?", "confirms": "8th or 3rd house career breaks", "rectification_hint": "Timing of break vs antardasha start helps rectify to within 2-3 months", "domain": "career"},
            {"id": f"probe_{event_type}_3", "question": "Did a career disruption open an unexpected new door for you?", "confirms": "Vipareeta Raja Yoga (6th lord in 12th)", "rectification_hint": "Reversal timing = when 6th lord period started", "domain": "career"},
        ]
    elif event_type == "career_success":
        probes = [
            {"id": f"probe_{event_type}_1", "question": f"During your {maha} period, did you receive a significant promotion, recognition, or authority?", "confirms": "10th house / 9th lord in 10th activation", "rectification_hint": "Promotion month vs antardasha start narrows birth time", "domain": "career"},
            {"id": f"probe_{event_type}_2", "question": "Have people in positions of authority or government consistently supported your professional goals?", "confirms": "Sun strong / Indraamsa / 10th lord well-placed", "rectification_hint": "If yes + Sun's dasha aligns → confirms Sun's house", "domain": "career"},
            {"id": f"probe_{event_type}_3", "question": "Did you find it easier to get recognition when working independently versus in a team?", "confirms": "Sun/10th house strength vs AL ruler", "rectification_hint": None, "domain": "career"},
        ]
    elif event_type == "foreign_travel":
        probes = [
            {"id": f"probe_{event_type}_1", "question": "Have you lived or worked in a foreign country for more than one year?", "confirms": "9th + 12th house activation, foreign settlement", "rectification_hint": "Year of settling abroad vs 9th lord dasha start refines birth time", "domain": "travel"},
            {"id": f"probe_{event_type}_2", "question": f"Did your move or major foreign opportunity happen during a {maha} period or just before?", "confirms": "Dasha lord connected to 9th/12th houses", "rectification_hint": "Exact month of move vs antardasha start = key rectification point", "domain": "travel"},
            {"id": f"probe_{event_type}_3", "question": "Was travel or relocation a recurring theme — something that shaped your life direction more than once?", "confirms": "Rahu or 9th lord prominent in natal chart", "rectification_hint": None, "domain": "travel"},
        ]
    elif event_type == "marriage":
        probes = [
            {"id": f"probe_{event_type}_1", "question": "When did your significant relationship begin — do you recall the approximate year?", "confirms": "7th house / Venus / UL activation in dasha", "rectification_hint": "Marriage year + dasha calculation is PVR's primary rectification tool", "domain": "relationships"},
            {"id": f"probe_{event_type}_2", "question": "Did your most important relationship arrive when your life circumstances were changing significantly?", "confirms": "7th lord + dasha lord connection", "rectification_hint": None, "domain": "relationships"},
            {"id": f"probe_{event_type}_3", "question": "Has the quality of your closest partnership felt like a true reflection of your deeper nature?", "confirms": "D9 Navamsa 7th house quality", "rectification_hint": None, "domain": "relationships"},
        ]
    elif event_type == "divorce_separation":
        probes = [
            {"id": f"probe_{event_type}_1", "question": "Have you experienced a significant break or separation in a primary relationship?", "confirms": "Venus-Mars affliction in D9, 6th lord activation", "rectification_hint": "Separation month vs Mars antardasha start is a strong rectification point", "domain": "relationships"},
            {"id": f"probe_{event_type}_2", "question": "Did conflicts in relationships tend to escalate suddenly and become difficult to resolve?", "confirms": "Mars as 6th lord in D9 aspecting Venus", "rectification_hint": None, "domain": "relationships"},
            {"id": f"probe_{event_type}_3", "question": "Was there a court or legal dimension to any major relationship challenge?", "confirms": "A6 in D9 activated (quarrels, litigation in marriage)", "rectification_hint": None, "domain": "relationships"},
        ]
    elif event_type == "financial_gain":
        probes = [
            {"id": f"probe_{event_type}_1", "question": "Have there been periods in your life when money arrived in significant, unexpected amounts?", "confirms": "11th lord activation, Dhana yoga active", "rectification_hint": "Windfall year vs dasha helps confirm 2nd/11th house cusps", "domain": "finances"},
            {"id": f"probe_{event_type}_2", "question": "Does your financial situation tend to improve most when you work independently or take initiative?", "confirms": "3rd lord or 10th lord argala on 2nd house", "rectification_hint": None, "domain": "finances"},
            {"id": f"probe_{event_type}_3", "question": "Have investments or speculative ventures yielded significant returns for you?", "confirms": "5th lord + 11th lord connection; benefic in 5th", "rectification_hint": None, "domain": "finances"},
        ]
    elif event_type == "financial_loss":
        probes = [
            {"id": f"probe_{event_type}_1", "question": "Have you experienced a sudden or significant financial setback that altered your life direction?", "confirms": "8th house / 12th house activation, Badhaka in dasha", "rectification_hint": "Financial crisis month is a strong dasha rectification point", "domain": "finances"},
            {"id": f"probe_{event_type}_2", "question": "Do you find that money tends to flow out as quickly as it comes in?", "confirms": "12th lord strong or 2nd lord in 12th; A11 afflicted", "rectification_hint": None, "domain": "finances"},
            {"id": f"probe_{event_type}_3", "question": "Have business partnerships resulted in financial losses more than once?", "confirms": "7th house affliction affecting 2nd house (7th from 8th = 2nd)", "rectification_hint": None, "domain": "finances"},
        ]
    elif event_type == "health_illness":
        probes = [
            {"id": f"probe_{event_type}_1", "question": "Have you experienced a significant health crisis or surgery — particularly in the last major dasha period?", "confirms": "6th/8th house activation, Mars involvement", "rectification_hint": "Surgery or hospitalisation date vs 8th lord dasha start = precise rectification", "domain": "health"},
            {"id": f"probe_{event_type}_2", "question": "Do certain health issues recur in a cyclical pattern, flaring up at specific times in your life?", "confirms": "Chronic 6th/8th pattern; Ketu involvement", "rectification_hint": None, "domain": "health"},
            {"id": f"probe_{event_type}_3", "question": "Have you ever had health issues that doctors found difficult to diagnose or explain clearly?", "confirms": "Ketu or 8th lord with Moon — mysterious, hidden problems", "rectification_hint": None, "domain": "health"},
        ]
    elif event_type == "spiritual_progress":
        probes = [
            {"id": f"probe_{event_type}_1", "question": "Has a period of significant difficulty in your life led to a deeper spiritual or philosophical awakening?", "confirms": "Ketu + 12th lord; 9th house activated in Saturn/Ketu dasha", "rectification_hint": None, "domain": "spirituality"},
            {"id": f"probe_{event_type}_2", "question": "Do you feel drawn to practices, teachers, or knowledge systems that are outside mainstream culture?", "confirms": "Rahu/Ketu prominent; 9th + 12th house strength", "rectification_hint": None, "domain": "spirituality"},
            {"id": f"probe_{event_type}_3", "question": "Have specific rituals, mantras, or prayers had a noticeably positive effect on your life circumstances?", "confirms": "5th house (mantra, past merit) + Jupiter strong", "rectification_hint": None, "domain": "spirituality"},
        ]
    elif event_type == "education":
        probes = [
            {"id": f"probe_{event_type}_1", "question": "Did you pursue higher or specialised education beyond what was typical for your family background?", "confirms": "9th house strong; 4th + 9th lords connected to dasha", "rectification_hint": "Year of completing degree vs dasha helps confirm 9th house cusp", "domain": "education"},
            {"id": f"probe_{event_type}_2", "question": "Has self-directed learning or unconventional study been more meaningful than formal education for you?", "confirms": "Rahu in 9th or Mercury prominent; 5th house strength", "rectification_hint": None, "domain": "education"},
            {"id": f"probe_{event_type}_3", "question": "Did you experience interruptions or delays in your formal education?", "confirms": "Saturn or Ketu influencing 4th or 9th house in dasha", "rectification_hint": "Year of interruption vs Saturn antardasha narrows birth time", "domain": "education"},
        ]
    elif event_type == "death_of_relative":
        probes = [
            {"id": f"probe_{event_type}_1", "question": "Did the loss of a significant family member coincide with a major period change in your dasha sequence?", "confirms": "8th from relevant house lord active in dasha", "rectification_hint": "Death of parent or sibling vs dasha is PVR's strongest rectification tool", "domain": "family"},
            {"id": f"probe_{event_type}_2", "question": "Were there health challenges in a parent or elder family member during your current major planetary period?", "confirms": "12th from 9th (father) or 12th from 4th (mother) activated", "rectification_hint": None, "domain": "family"},
        ]

    return probes


# ─────────────────────────────────────────────────────────────────────────────
# AGENT: generate_socratic_probes
# Streams targeted probe questions to the user based on chart's active indicators
# ─────────────────────────────────────────────────────────────────────────────
async def generate_socratic_probes(
    chart_digest: dict,
    context: dict = {},
    focus_domains: list[str] = [],
    probe_count: int = 3
) -> list[dict]:
    """
    Agent: Generate targeted Socratic probe questions based on active event indicators.
    Questions are designed for:
    1. Confirming or denying the chart's event pattern signals (trust score gating)
    2. Birth time rectification (when confirmed events can be cross-referenced with dasha timing)
    3. Deeper analysis of the native's life themes

    Returns a list of probe objects ready to send to the frontend.
    """
    client = get_openai_client()
    active_indicators = detect_active_indicators(chart_digest)
    lagna = chart_digest.get("lagna", "Scorpio")
    active_dasha = chart_digest.get("active_dasha", {})
    maha = active_dasha.get("maha_dasha", "Saturn")
    antar = active_dasha.get("antar_dasha", "Mercury")
    trust_score = context.get("trust_score", 0)
    confirmed_events = context.get("confirmed_events", [])
    answered_probe_ids = context.get("answered_probe_ids", [])

    chart_context = build_chart_context_for_agent(chart_digest)

    if focus_domains:
        active_indicators = [i for i in active_indicators if i["event_type"] in focus_domains]

    top_indicators = active_indicators[:4]

    candidate_probes = []
    for indicator in top_indicators:
        for probe in indicator.get("probes", []):
            if probe["id"] not in answered_probe_ids:
                candidate_probes.append({
                    **probe,
                    "event_type": indicator["event_type"],
                    "score": indicator["score"],
                    "evidence": indicator["evidence"][:2],
                })

    if not candidate_probes:
        return []

    candidate_text = json.dumps(candidate_probes[:8], indent=2)

    prompt = f"""You are an AI Vedic astrologer trained in P.V.R. Narasimha Rao's Socratic methodology. Select and refine the BEST {probe_count} questions from these candidates to ask the native.

## CHART CONTEXT
{chart_context}

## CURRENT DASHA
{maha} Mahadasha, {antar} Antardasha
Trust score: {trust_score}/100

## ALREADY CONFIRMED
{json.dumps(confirmed_events[:5])}

## CANDIDATE PROBE QUESTIONS
{candidate_text}

Select the {probe_count} most useful probes for this specific chart. For each, refine the question to be:
- Specific to THIS chart (mention the actual planet, dasha period, or house if relevant)
- Non-leading — not obvious that you want a yes
- Natural sounding — like a skilled astrologer asking in conversation
- Useful for EITHER confirming the pattern OR helping with birth time rectification

Return JSON:
{{
  "probes": [
    {{
      "id": "use the same probe id",
      "question": "refined question tailored to THIS chart",
      "event_type": "same as candidate",
      "confirms": "what a yes/no answer tells us about the chart",
      "rectification_value": "how this answer helps refine birth time (or null)",
      "domain": "career|relationships|finances|health|travel|spirituality|family|education",
      "trust_delta_yes": <10-20 points for positive confirmation>,
      "trust_delta_no": <3-8 points for denial — still informative>
    }}
  ]
}}"""

    response = client.chat.completions.create(
        model=FAST_MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_completion_tokens=800
    )
    try:
        data = json.loads(response.choices[0].message.content)
        return data.get("probes", candidate_probes[:probe_count])
    except Exception:
        return candidate_probes[:probe_count]


# ─────────────────────────────────────────────────────────────────────────────
# AGENT: research_event_pattern
# Internal deep-dive + optional external web search on a specific event pattern
# ─────────────────────────────────────────────────────────────────────────────
async def research_event_pattern(
    event_type: str,
    chart_digest: dict,
    do_web_search: bool = False
) -> dict:
    """
    Agent: Comprehensive research on a specific event indicator pattern for this chart.
    - Internal: cross-references knowledge base, case studies, PVR principles
    - External: optional web search for classical text references and modern interpretations
    Returns a structured research report.
    """
    client = get_openai_client()
    pattern = EVENT_INDICATOR_PATTERNS.get(event_type, {})
    lagna = chart_digest.get("lagna", "Scorpio")
    planets = chart_digest.get("planets", {})
    active_dasha = chart_digest.get("active_dasha", {})
    maha = active_dasha.get("maha_dasha", "Saturn")
    antar = active_dasha.get("antar_dasha", "Mercury")
    yogas = chart_digest.get("yogas", [])

    chart_context = build_chart_context_for_agent(chart_digest)
    case_study_ctx = build_case_study_context(chart_digest, event_type)
    pvr_patterns = get_pvr_reasoning_for_event(event_type)
    dasha_chain = get_dasha_event_reasoning(maha, antar, event_type)

    active_indicators = detect_active_indicators(chart_digest)
    matching = next((i for i in active_indicators if i["event_type"] == event_type), {})
    evidence = matching.get("evidence", [])
    score = matching.get("score", 0)

    probes = _generate_probes_for_pattern(event_type, pattern, planets, active_dasha, lagna)

    web_results = []
    if do_web_search:
        try:
            search_query = f"Vedic astrology {event_type.replace('_', ' ')} Narasimha Rao classical"
            search_prompt = f"""As a Vedic astrology research assistant, provide 2-3 classical text references and 1 modern interpretation for: {event_type.replace('_', ' ')} indicators in Vedic astrology. Format as JSON list of objects with: title, source, principle, relevance."""
            search_response = client.chat.completions.create(
                model=FAST_MODEL,
                messages=[{"role": "user", "content": search_prompt}],
                response_format={"type": "json_object"},
                max_completion_tokens=400
            )
            search_data = json.loads(search_response.choices[0].message.content)
            web_results = search_data.get("results", search_data.get("references", []))
        except Exception:
            web_results = []

    prompt = f"""You are a Vedic astrology researcher grounded in P.V.R. Narasimha Rao's methodology. Produce a comprehensive research report on the event pattern '{event_type.replace('_', ' ')}' for this specific chart.

## CHART CONTEXT
{chart_context}

## CURRENT DASHA
{maha} Mahadasha → {antar} Antardasha

## EVENT PATTERN: {event_type.replace('_', ' ').upper()}
Primary houses: {pattern.get('primary_houses', [])}
PVR principles:
{chr(10).join('• ' + p for p in pattern.get('pvr_principles', []))}

## CHART EVIDENCE FOR THIS PATTERN (score: {score})
{chr(10).join('• ' + e for e in evidence) if evidence else '• No direct evidence found — pattern may not be strongly active'}

## REAL CASE STUDY REASONING FROM PVR'S BOOKS
{dasha_chain[:800]}

## PVR CASE STUDY CONTEXT
{case_study_ctx[:600]}

Generate a research report as JSON:
{{
  "pattern_active": true/false,
  "activation_score": {score},
  "summary": "2-3 sentence summary of how this pattern manifests in this specific chart",
  "chart_evidence": ["specific planetary combination 1 from this chart", "specific combination 2"],
  "pvr_principles_applied": ["PVR principle 1 as it applies to THIS chart", "principle 2"],
  "dasha_timing": "when in this native's dasha sequence this pattern is most likely to activate",
  "case_study_parallel": "which of PVR's real cases most parallels this native's chart configuration",
  "rectification_opportunities": ["event/question that would help refine birth time", "another one"],
  "classical_citations": [
    {{"text": "source name", "principle": "specific verse/principle that applies"}},
    {{"text": "source name", "principle": "principle"}}
  ],
  "remedies_if_negative": "if this pattern indicates difficulties, what PVR would suggest",
  "probe_questions": ["most important follow-up question for this native", "second question"]
}}"""

    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_completion_tokens=900
    )
    try:
        data = json.loads(response.choices[0].message.content)
        return {
            **data,
            "event_type": event_type,
            "web_results": web_results,
            "raw_evidence": evidence,
            "pvr_pattern_indicators": pattern.get("pvr_principles", []),
            "suggested_probes": probes[:3],
        }
    except Exception:
        return {
            "event_type": event_type,
            "pattern_active": score > 0,
            "activation_score": score,
            "summary": f"The {event_type.replace('_', ' ')} pattern {'shows activity' if score > 0 else 'does not show strong activity'} in this chart.",
            "chart_evidence": evidence[:3],
            "pvr_principles_applied": pattern.get("pvr_principles", [])[:3],
            "dasha_timing": f"Watch for activation in {maha} Mahadasha, particularly in {antar} Antardasha",
            "case_study_parallel": "Similar configuration to charts in Lessons Vol I (Lesson 20)",
            "rectification_opportunities": [p["question"] for p in probes[:2]],
            "classical_citations": [{"text": "Brihat Parashara Hora Shastra", "principle": "As the dasha lord connects to the bhava, so its matters come to fruition"}],
            "remedies_if_negative": "Strengthen the house lord through its planet's deity worship",
            "probe_questions": [p["question"] for p in probes[:2]],
            "web_results": web_results,
            "raw_evidence": evidence,
            "pvr_pattern_indicators": pattern.get("pvr_principles", []),
            "suggested_probes": probes[:3],
        }


# ─────────────────────────────────────────────────────────────────────────────
# AGENT: generate_rectification_analysis
# Analyses confirmed events against dasha timing to suggest birth time adjustments
# ─────────────────────────────────────────────────────────────────────────────
async def generate_rectification_analysis(
    chart_digest: dict,
    confirmed_events: list[dict]
) -> dict:
    """
    Agent: Compare confirmed life events against dasha periods to suggest
    birth time rectification. Uses PVR's methodology:
    - Marriage year → 7th lord/Venus dasha
    - Job loss → 8th lord dasha
    - Foreign travel → 9th lord dasha
    - Death of parent → 8th from 9th (father) or 8th from 4th (mother) dasha
    """
    client = get_openai_client()
    chart_context = build_chart_context_for_agent(chart_digest)
    lagna = chart_digest.get("lagna", "Scorpio")
    active_dasha = chart_digest.get("active_dasha", {})
    maha = active_dasha.get("maha_dasha", "Saturn")

    all_dashas = chart_digest.get("dashas", {})
    dasha_text = json.dumps(all_dashas, default=str)[:1200] if all_dashas else "Dasha sequence not available"

    event_mapping = {
        "marriage": "7th lord or Venus (men)/Jupiter (women) should be active as MD or AD lord",
        "career_change": "10th lord, Saturn, Rahu, or Sun should be active",
        "relocation": "9th lord, 12th lord, or Rahu should be active",
        "child_birth": "5th lord, Jupiter (karaka for children) should be active",
        "property": "4th lord, Mars should be active",
        "loss": "8th lord, Saturn, Ketu should be active",
        "health": "6th lord, Mars (for surgery), Ketu (for mysterious illness) should be active",
        "education": "4th or 9th lord should be active",
        "foreign_travel": "9th lord, 12th lord, Rahu should be active",
        "death_of_parent": "12th from 9th (father = 12th lord) or 12th from 4th (mother = 7th lord) should be active",
    }

    events_with_expected = []
    for ev in confirmed_events:
        ev_type = ev.get("type", "unknown")
        ev_year = ev.get("year", "unknown")
        expected_lord = event_mapping.get(ev_type, "Relevant house lord should be active")
        events_with_expected.append({
            "event_type": ev_type,
            "year": ev_year,
            "expected_dasha_lord": expected_lord
        })

    prompt = f"""You are P.V.R. Narasimha Rao's student analyzing birth time rectification. Use the confirmed events to evaluate whether the calculated dasha sequence matches, and suggest birth time adjustments.

## CHART CONTEXT (birth time as given)
{chart_context}

## CALCULATED DASHA SEQUENCE
{dasha_text}

## CONFIRMED LIFE EVENTS WITH EXPECTED DASHA LORDS
{json.dumps(events_with_expected, indent=2)}

## PVR'S RECTIFICATION METHODOLOGY
- Marriage year: 7th lord or Venus (men)/Jupiter (women) must be MD or AD
- Job loss/sudden change: 8th lord must be active (MD or AD)
- Foreign settlement: 9th + 12th lords must both be connected to active dasha
- Birth of child: 5th lord + Jupiter must be in MD or AD sequence
- Death of father: 12th from 9th (=8th house) lord must be active
- If event doesn't match the expected dasha lord → birth time may need adjustment (earlier/later)
- Even 2-4 minutes earlier/later can shift Lagna sign or key house cusps

## KEY PRINCIPLE
"Pratyantardasha must be a perfect indicator of the event. If confirmed events don't match the dasha, adjust birth time until they do." — PVR's core rectification method

Return JSON:
{{
  "events_analysis": [
    {{"event": "event_type year", "expected_lord": "who should be active", "actual_lord_active": "who was actually active then", "match": true/false, "notes": "PVR-style explanation"}}
  ],
  "overall_match_percentage": <0-100>,
  "birth_time_assessment": "good match|needs adjustment|poor match",
  "suggested_adjustment": "e.g. '3-5 minutes earlier' or 'birth time looks accurate' or 'try 10 minutes later'",
  "adjustment_reasoning": "which specific events didn't align and why shifting would help",
  "most_useful_next_event": "what confirmed event would be most useful to nail down birth time further",
  "confidence": <0-100>
}}"""

    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_completion_tokens=800
    )
    try:
        return json.loads(response.choices[0].message.content)
    except Exception:
        return {
            "events_analysis": [],
            "overall_match_percentage": 50,
            "birth_time_assessment": "needs more confirmed events",
            "suggested_adjustment": "Add more confirmed life events to improve rectification accuracy",
            "adjustment_reasoning": "PVR's method requires at least 3 confirmed events with known years",
            "most_useful_next_event": "Marriage, job change, or foreign travel year",
            "confidence": 30
        }


# ── Planet-house pattern template library ────────────────────────────────────
# Each entry: (domain, statement, detail_template)
# {planet}, {sign}, {house}, {dignity}, {dasha} are substituted at runtime.
_PATTERN_TEMPLATES = {
    # SUN placements
    ("Sun", 1):  ("identity",      "I am at my most alive when I lead — authority feels natural, not forced.", "Sun in your 1st house makes self-expression and leadership the core of identity. Its {dignity}placement in {sign} colours the style of that authority."),
    ("Sun", 2):  ("finances",      "My sense of self is deeply tangled with what I earn and accumulate.", "Sun in the 2nd ties ego-fulfilment to financial status. The {dignity}{sign} placement shapes whether this brings pride or pressure."),
    ("Sun", 3):  ("creative",      "I write, speak, or create in bursts — recognition often follows unexpectedly.", "Sun in the 3rd drives expressive ability and sibling dynamics. {sign} gives the style; {dignity}placement the ease or effort."),
    ("Sun", 4):  ("family",        "Home and lineage carry a weight that shapes every major decision I make.", "Sun in the 4th roots identity in homeland, mother, and property. The {dignity}{sign} position determines whether this nourishes or constrains."),
    ("Sun", 5):  ("creative",      "Creative and intellectual output is where I feel most completely myself.", "Sun in the 5th thrives through children, intellect, and creative acts. {dignity}Sun in {sign} amplifies or strains that natural flair."),
    ("Sun", 6):  ("health",        "I am most energised when facing obstacles — comfort makes me restless.", "Sun in the 6th gives drive through adversity: service, health work, or competition. The {dignity}{sign} quality defines the arena."),
    ("Sun", 7):  ("relationships", "Partnerships — romantic or professional — draw out both my best and my blind spots.", "Sun in the 7th projects identity onto others. Strong {dignity}Sun in {sign} can dominate partners or attract powerful ones."),
    ("Sun", 8):  ("identity",      "I have reinvented myself more than once after something broke completely open.", "Sun in the 8th brings transformation through crisis. {dignity}Sun in {sign} determines whether upheaval leads to mastery or ongoing instability."),
    ("Sun", 9):  ("spirituality",  "My sense of meaning comes from philosophy, travel, or a lineage of ideas I carry forward.", "Sun in the 9th places purpose in belief, higher learning, and far horizons. {dignity}placement in {sign} shapes the spiritual authority."),
    ("Sun", 10): ("career",        "Public recognition and professional status matter to me more than I usually admit.", "Sun in the 10th is the signature of a career-driven identity. {dignity}Sun in {sign} determines whether status arrives naturally or through sustained effort."),
    ("Sun", 11): ("finances",      "My largest gains come through networks and collective effort, not solo work.", "Sun in the 11th ties fulfilment to goals, elder siblings, and community. {dignity}in {sign} shows whether income through groups flows freely or requires negotiation."),
    ("Sun", 12): ("spirituality",  "My deepest work happens behind the scenes — visibility has always felt complicated.", "Sun in the 12th retreats from the spotlight. {dignity}placement in {sign} can mean hidden power, foreign connections, or a need to release ego."),

    # MOON placements
    ("Moon", 1):  ("identity",      "My moods and instincts are on full display — people read me before I speak.", "Moon in the 1st makes the emotional body the face presented to the world. {sign} and {dignity}condition of Moon shape the emotional climate others perceive."),
    ("Moon", 2):  ("finances",      "Financial security is tied to emotional security — one rarely exists without the other.", "Moon in the 2nd links emotional wellbeing to food, savings, and family wealth. {dignity}Moon in {sign} shows whether that security comes easily or requires cultivation."),
    ("Moon", 3):  ("creative",      "I process the world by writing, talking, or moving through it constantly.", "Moon in the 3rd channels emotion into communication and short journeys. {sign} and {dignity}placement determine whether expression flows or becomes scattered."),
    ("Moon", 4):  ("family",        "Home is where I regenerate — without a stable base, everything else frays.", "Moon in the 4th is its natural house of comfort, mother, and roots. {dignity}in {sign} shows the quality of that foundational security."),
    ("Moon", 5):  ("relationships", "My emotional investments in people and creativity run far deeper than I show.", "Moon in the 5th ties feeling to romance, children, and creative output. {dignity}Moon in {sign} shows whether this emotional depth brings joy or anxiety."),
    ("Moon", 6):  ("health",        "Stress settles in the body quickly — emotional overwhelm and physical symptoms track each other.", "Moon in the 6th sensitises the nervous system and digestive health to emotional states. {dignity}in {sign} shapes the vulnerability or resilience of that connection."),
    ("Moon", 7):  ("relationships", "The quality of my closest relationships determines the quality of my inner life.", "Moon in the 7th pours emotional needs into partnerships. {dignity}Moon in {sign} shapes whether those bonds feel nurturing or draining."),
    ("Moon", 8):  ("identity",      "I sense things below the surface — in people, in situations — before they surface.", "Moon in the 8th gives psychic sensitivity and emotional depth. {dignity}in {sign} determines whether this intuition is a resource or an unsettling weight."),
    ("Moon", 9):  ("spirituality",  "I find emotional safety in ideas, beliefs, and the feeling of an expanding horizon.", "Moon in the 9th ties security to philosophy, teachers, and travel. {dignity}Moon in {sign} shows whether those ideals sustain or create restlessness."),
    ("Moon", 10): ("career",        "Public life and career recognition carry a deep emotional charge for me.", "Moon in the 10th makes professional standing emotionally significant. {dignity}in {sign} determines whether public life nourishes or depletes."),
    ("Moon", 11): ("finances",      "Belonging to a community of purpose gives me a sense of safety nothing else replicates.", "Moon in the 11th finds emotional sustenance in networks, ideals, and collective gains. {dignity}Moon in {sign} shows whether those networks are stable."),
    ("Moon", 12): ("spirituality",  "My inner world is vast — solitude restores what social life gradually exhausts.", "Moon in the 12th retreats into the inner life, dreams, and quiet. {dignity}in {sign} shapes whether this withdrawal is restorative or isolating."),

    # SATURN placements
    ("Saturn", 1):  ("identity",    "I have earned everything by working harder and longer than most people expect.", "Saturn in the 1st demands discipline as the price of selfhood. {dignity}Saturn in {sign} determines whether that discipline becomes armour or authentic authority."),
    ("Saturn", 2):  ("finances",    "Wealth builds slowly and late — but once it arrives, it tends to stay.", "Saturn in the 2nd delays but does not deny financial accumulation. {dignity}in {sign} shows whether the delay brings patience or prolonged scarcity."),
    ("Saturn", 4):  ("family",      "My relationship with my roots — home, parents, origins — has required real work to make peace with.", "Saturn in the 4th creates distance or duty around home and mother. {dignity}in {sign} shapes whether that becomes a burden or a bedrock of strength."),
    ("Saturn", 5):  ("creative",    "Creative expression has felt blocked or late to arrive — when it comes, it's substantial.", "Saturn in the 5th restricts spontaneous expression and delays children. {dignity}in {sign} determines whether that restriction eventually produces mastery."),
    ("Saturn", 6):  ("health",      "I function best with structure, routine, and a very specific approach to rest.", "Saturn in the 6th rewards disciplined work habits and creates a methodical approach to health. {dignity}in {sign} refines the area of greatest effort."),
    ("Saturn", 7):  ("relationships","My partnerships have required patience — they ripen slowly but run very deep.", "Saturn in the 7th delays or adds weight to partnerships. {dignity}in {sign} determines whether relationships become foundations or tests."),
    ("Saturn", 8):  ("identity",    "I have had to face endings and losses that forced a complete reconstruction of what I thought I was.", "Saturn in the 8th demands transformation through sustained effort. {dignity}in {sign} shapes whether that process yields depth or prolonged stagnation."),
    ("Saturn", 10): ("career",      "Career has been a long, slow climb — but the foundations I have built are durable.", "Saturn in the 10th is a classic placement for sustained professional achievement after delay. {dignity}in {sign} determines the style and arena of that ascent."),
    ("Saturn", 11): ("finances",    "Large gains come late and through sustained effort within networks — not sudden windfalls.", "Saturn in the 11th delays the fulfilment of major goals and income from groups. {dignity}in {sign} shapes whether that patience eventually produces security."),
    ("Saturn", 12): ("spirituality","Solitude, service, and withdrawal from material ambition have always called to me.", "Saturn in the 12th turns naturally toward renunciation, retreat, and foreign lands. {dignity}in {sign} determines whether this calling liberates or isolates."),

    # MARS placements
    ("Mars", 1):  ("identity",      "I lead with action — analysis rarely delays me the way it delays others.", "Mars in the 1st creates a direct, competitive, and physically energetic presence. {dignity}in {sign} shapes whether that drive is disciplined or impulsive."),
    ("Mars", 3):  ("creative",      "I pursue what I want with unusual persistence — the word 'quit' arrives last.", "Mars in the 3rd fuels communication, courage, and short-term effort. {dignity}in {sign} determines whether that persistence becomes skill or confrontation."),
    ("Mars", 4):  ("family",        "Home and family have seen the most intense versions of me — for better and for worse.", "Mars in the 4th brings energy and conflict into domestic life. {dignity}in {sign} shapes whether that intensity becomes protecting or destabilising."),
    ("Mars", 6):  ("health",        "Effort comes naturally — I am more likely to overdo than to underperform.", "Mars in the 6th excels in service, health work, and disciplined effort. {dignity}in {sign} determines whether stamina or injury is the recurring theme."),
    ("Mars", 7):  ("relationships", "My closest partnerships carry an unmistakable charge — they are never placid.", "Mars in the 7th brings passion and conflict into partnerships. {dignity}in {sign} shapes whether that charge fuels attraction or friction."),
    ("Mars", 8):  ("identity",      "My capacity to survive pressure and rebuild from nothing is something I have tested more than once.", "Mars in the 8th operates through crisis, courage, and hidden force. {dignity}in {sign} determines whether that force becomes transformation or destruction."),
    ("Mars", 10): ("career",        "I pursue professional goals with a drive that people around me find difficult to match.", "Mars in the 10th creates an ambitious, action-oriented career signature. {dignity}in {sign} shapes the arena and style of that ambition."),
    ("Mars", 11): ("finances",      "Financial gains come through effort and initiative within groups — rarely passively.", "Mars in the 11th drives income through assertive networking and entrepreneurial instinct. {dignity}in {sign} shapes whether that drive builds alliances or alienates them."),

    # VENUS placements
    ("Venus", 1):  ("identity",     "My appearance, aesthetic, and social ease create impressions I often underestimate.", "Venus in the 1st gives charm, artistic sensibility, and social grace as natural assets. {dignity}in {sign} refines or complicates how those gifts are used."),
    ("Venus", 2):  ("finances",     "I have a talent for attracting money and beautiful things — keeping them requires different skills.", "Venus in the 2nd brings an ease with accumulation and aesthetic wealth. {dignity}in {sign} determines whether that ease produces lasting value or comfortable spending."),
    ("Venus", 4):  ("family",       "Home means beauty, harmony, and comfort — disorder in my living space registers as disorder in my mind.", "Venus in the 4th seeks aesthetic and emotional harmony at the domestic level. {dignity}in {sign} shapes whether that need is easily satisfied or always just out of reach."),
    ("Venus", 5):  ("creative",     "Creative work, romance, and play are deeply intertwined for me — rarely separate.", "Venus in the 5th brings romantic idealism and artistic output together. {dignity}in {sign} determines whether those expressions flourish or carry ongoing frustration."),
    ("Venus", 6):  ("health",       "My body responds well to beauty, pleasure, and rest — deprivation makes me unwell.", "Venus in the 6th creates sensitivity around health through overindulgence or service. {dignity}in {sign} shapes whether aesthetic care becomes a healing practice or an avoidance."),
    ("Venus", 7):  ("relationships","Partnerships are my native element — I come alive in the presence of a significant other.", "Venus in the 7th is the classic placement for partnership orientation. {dignity}in {sign} determines whether relationships arrive with ease and depth or complications."),
    ("Venus", 8):  ("relationships","Intense, transformative connections are the ones that teach me the most — and cost the most.", "Venus in the 8th draws deeply intimate, sometimes turbulent bonds. {dignity}in {sign} shapes whether those connections bring genuine transformation or repeated loss."),
    ("Venus", 10): ("career",       "My professional life has benefited from creative ability, aesthetics, or working with people.", "Venus in the 10th creates a career signature involving beauty, art, diplomacy, or people. {dignity}in {sign} determines whether that creates lasting reputation or fluctuation."),
    ("Venus", 11): ("finances",     "Financial gains often come through my social network or creative reputation, rarely alone.", "Venus in the 11th ties income and fulfilment to groups, friends, and alliances. {dignity}in {sign} shapes the ease or friction in those collective gains."),
    ("Venus", 12): ("spirituality", "Love and beauty draw me inward — toward the hidden, the private, and the transcendent.", "Venus in the 12th seeks connection in solitude, spiritual devotion, or foreign settings. {dignity}in {sign} shapes whether that interiority deepens or becomes loneliness."),

    # JUPITER placements
    ("Jupiter", 1):  ("identity",   "Optimism and generosity are default settings for me — though sometimes I expand too readily.", "Jupiter in the 1st gives a philosophical, expansive presence. {dignity}in {sign} shapes whether that generosity becomes wisdom or overextension."),
    ("Jupiter", 2):  ("finances",   "I have a quiet confidence that enough will arrive — and it usually does, eventually.", "Jupiter in the 2nd expands wealth, speech, and family values. {dignity}in {sign} determines whether abundance flows freely or requires right use."),
    ("Jupiter", 4):  ("family",     "There is a quality of protection and abundance in my family background, even when obscured.", "Jupiter in the 4th blesses home, mother, and origins. {dignity}in {sign} shapes whether that blessing is self-evident or hidden in the family's wounds."),
    ("Jupiter", 5):  ("creative",   "Children, creativity, and intellect expand my sense of what life is for.", "Jupiter in the 5th brings growth through progeny, learning, and creative investment. {dignity}in {sign} determines whether that expansion is generative or scattered."),
    ("Jupiter", 7):  ("relationships","My partnerships — at their best — have been genuinely expansive: I grow in them.", "Jupiter in the 7th draws wise, generous partners or multiple significant bonds. {dignity}in {sign} shapes whether those connections uplift or bring complacency."),
    ("Jupiter", 9):  ("spirituality","A philosophical or spiritual framework gives my life its deepest sense of direction.", "Jupiter in the 9th — its natural house — amplifies wisdom, travel, and faith. {dignity}in {sign} determines whether those ideals ground or become dogmatic."),
    ("Jupiter", 10): ("career",     "My career path has carried a sense of purpose beyond just earning — meaning matters.", "Jupiter in the 10th creates a career oriented toward wisdom, teaching, or public service. {dignity}in {sign} shapes whether that purpose arrives with ease or after sustained effort."),
    ("Jupiter", 11): ("finances",   "Large gains and meaningful alliances have arrived at key points — though rarely on my schedule.", "Jupiter in the 11th expands income through networks, goals, and elder siblings. {dignity}in {sign} determines the ease and scale of those expansions."),

    # RAHU placements
    ("Rahu", 1):  ("identity",      "I have always felt pulled toward reinvention — the version of me others knew last is rarely the current one.", "Rahu in the 1st drives relentless self-transformation and ambition for distinctiveness. Its sign {sign} colours what kind of identity the soul is hungry to inhabit."),
    ("Rahu", 2):  ("finances",      "The appetite for accumulation is real — but satisfaction after getting rarely lasts long.", "Rahu in the 2nd amplifies desire for wealth and speech but creates insatiability. {sign} shapes the arena where that hunger operates most intensely."),
    ("Rahu", 4):  ("family",        "My roots have felt complicated, foreign, or as if the home I seek is not the one I was born into.", "Rahu in the 4th disrupts or intensifies the relationship to home, mother, and psychological security. {sign} shapes the nature of that disruption."),
    ("Rahu", 5):  ("creative",      "Creative and speculative impulses run strong — I am drawn to unorthodox approaches to expression.", "Rahu in the 5th amplifies creative risk, speculation, and unconventional approaches to romance and children. {sign} defines the channel for that amplification."),
    ("Rahu", 7):  ("relationships", "My most significant partnerships have arrived through unusual, unexpected, or unconventional paths.", "Rahu in the 7th drives attraction to unusual partners or foreign connections. {sign} shapes the nature of those karmic bonds."),
    ("Rahu", 9):  ("spirituality",  "My sense of meaning has pushed beyond the tradition I was born into — toward something less charted.", "Rahu in the 9th creates philosophical hunger and sometimes unorthodox spiritual paths. {sign} shapes the direction of that search."),
    ("Rahu", 10): ("career",        "Career ambition runs very deep — recognition and unusual paths to achievement are recurring themes.", "Rahu in the 10th drives powerful ambition and attraction to unconventional careers. {sign} shapes the arena where that drive is most concentrated."),
    ("Rahu", 11): ("finances",      "Large, unexpected gains have arrived at certain periods — but predictability in income has proven elusive.", "Rahu in the 11th amplifies desire for network-driven gains and extraordinary goals. {sign} shapes the source and nature of those windfalls."),
    ("Rahu", 12): ("spirituality",  "Foreign lands, hidden spaces, or spiritual retreat have drawn me at key turning points.", "Rahu in the 12th creates karmic fascination with the foreign, the hidden, and the transcendent. {sign} shapes whether that manifests as spiritual depth or escapism."),

    # KETU placements
    ("Ketu", 1):  ("identity",      "Something about my sense of self has always felt partially detached — watching rather than just being.", "Ketu in the 1st creates a quality of spiritual witness in the personality. {sign} shapes the form that detachment takes and the gifts it brings."),
    ("Ketu", 4):  ("family",        "My family roots feel more like something to make peace with than something to draw from.", "Ketu in the 4th creates detachment from home and mother-figures. {sign} shapes whether that produces serene rootlessness or unresolved grief."),
    ("Ketu", 5):  ("creative",      "Creativity and intellect carry a quality of renunciation — as if I have visited this place before.", "Ketu in the 5th brings past-life mastery to creative and intellectual domains. {sign} shapes the specific form of that subtle expertise."),
    ("Ketu", 7):  ("relationships", "My deepest partnerships carry the feeling of an unfinished conversation from somewhere beyond this life.", "Ketu in the 7th creates karmic intensity in close relationships. {sign} shapes whether that creates depth of understanding or cycles of completion."),
    ("Ketu", 8):  ("identity",      "I have always had a peripheral relationship with death, crisis, and the hidden — it does not frighten me the way it does others.", "Ketu in the 8th brings past-life familiarity with the occult, death, and transformation. {sign} shapes the nature of that quiet equanimity."),
    ("Ketu", 9):  ("spirituality",  "Organised religion and received doctrine have never quite fit — my spiritual path is distinctly my own.", "Ketu in the 9th creates detachment from conventional belief systems. {sign} shapes whether that produces wisdom or a search without resolution."),
    ("Ketu", 11): ("finances",      "Material gains and large goals feel less compelling than the journey itself — I detach from outcomes.", "Ketu in the 11th creates indifference to the standard measures of worldly success. {sign} shapes whether that detachment becomes liberation or neglect."),
    ("Ketu", 12): ("spirituality",  "Solitude and inner withdrawal come naturally — they have always felt more like home than the outer world does.", "Ketu in the 12th creates a natural pull toward moksha, meditation, and withdrawal. {sign} shapes whether that produces genuine spiritual depth or avoidance."),

    # MERCURY placements
    ("Mercury", 1):  ("identity",   "The way I think and communicate is a core part of how others know me.", "Mercury in the 1st makes intellect and verbal agility central to identity. {dignity}in {sign} determines whether that sharpness serves or scatters the personality."),
    ("Mercury", 2):  ("finances",   "I earn through skills of the mind — writing, analysis, or intelligent speech.", "Mercury in the 2nd ties financial flow to intellectual skill and communication. {dignity}in {sign} shapes whether that talent creates steady income or fluctuating returns."),
    ("Mercury", 3):  ("creative",   "Communication, writing, and learning have always been effortless channels for me.", "Mercury in the 3rd — its natural house of expression — sharpens skill in writing, speaking, and quick learning. {dignity}in {sign} shapes the style and domain of that aptitude."),
    ("Mercury", 4):  ("family",     "My mind is rarely quiet at home — I process emotions by thinking them through.", "Mercury in the 4th brings analytical energy into domestic life and family communication. {dignity}in {sign} determines whether that creates clarity or restlessness at the emotional core."),
    ("Mercury", 5):  ("creative",   "Intellectual creativity and communication are areas where I have consistently distinguished myself.", "Mercury in the 5th creates aptitude for writing, teaching, and creative intellectual expression. {dignity}in {sign} shapes the quality and ease of that output."),
    ("Mercury", 6):  ("health",     "Analytical thinking and problem-solving under pressure are real strengths — the details rarely escape me.", "Mercury in the 6th excels in health analysis, service roles, and adversarial reasoning. {dignity}in {sign} shapes the particular sharpness of that faculty."),
    ("Mercury", 7):  ("relationships","Intellectual compatibility is non-negotiable in any partnership that matters to me.", "Mercury in the 7th places thought and communication at the centre of partnership. {dignity}in {sign} shapes whether that need is easily met or chronically frustrated."),
    ("Mercury", 8):  ("identity",   "I have a mind that naturally moves toward what is hidden, complex, or beneath the surface.", "Mercury in the 8th gives aptitude for research, psychology, and occult inquiry. {dignity}in {sign} determines whether that depth becomes a resource or an obsession."),
    ("Mercury", 9):  ("spirituality","Philosophy, teaching, and long-form learning have always drawn me more than quick answers.", "Mercury in the 9th creates a philosophical, wide-ranging intelligence. {dignity}in {sign} shapes whether that breadth becomes genuine wisdom or diffuseness."),
    ("Mercury", 10): ("career",     "Communication, teaching, analysis, or writing has shaped the arc of my professional life.", "Mercury in the 10th creates a career built on intellectual skill and communication. {dignity}in {sign} shapes the specific arena where that capacity is most visible."),
    ("Mercury", 11): ("finances",   "Financial gains often come through intellectual skills applied within networks or groups.", "Mercury in the 11th ties income to communication, trading, and group intellectual activity. {dignity}in {sign} determines the ease and scale of those gains."),
    ("Mercury", 12): ("spirituality","My richest thinking happens in solitude — the mind becomes clearest when the world is quiet.", "Mercury in the 12th draws the intellect inward toward meditation, research in isolation, or foreign languages. {dignity}in {sign} shapes whether that introversion is productive or fragmenting."),

    # JUPITER additional placements
    ("Jupiter", 3):  ("creative",   "I expand through teaching, writing, and sharing ideas — giving knowledge away multiplies it.", "Jupiter in the 3rd brings generosity in communication and growth through siblings and short journeys. {dignity}in {sign} shapes whether that expansiveness becomes wisdom or overstatement."),
    ("Jupiter", 6):  ("health",     "I find meaning in service and health work — helping others is genuinely energising.", "Jupiter in the 6th expands through service, healing, and disciplined effort. {dignity}in {sign} shapes whether that service becomes a calling or brings complacency."),
    ("Jupiter", 8):  ("identity",   "Deep philosophical inquiry and transformation are areas where my mind naturally goes.", "Jupiter in the 8th expands through crisis, research, and hidden knowledge. {dignity}in {sign} shapes whether that produces genuine philosophical depth or avoidance of the surface world."),
    ("Jupiter", 12): ("spirituality","Spiritual life, retreat, and expansive inner experience have always felt more real to me than most outer pursuits.", "Jupiter in the 12th — sometimes called 'moksha karaka' — expands through withdrawal, spiritual practice, and foreign settings. {dignity}in {sign} shapes whether that pull liberates or disperses energy."),

    # MARS additional placements
    ("Mars", 2):  ("finances",   "I pursue financial goals with unusual drive — scarcity has rarely been comfortable for me.", "Mars in the 2nd brings competitive energy to accumulation and family. {dignity}in {sign} shapes whether that drive produces confident earning or impulsive spending."),
    ("Mars", 5):  ("creative",   "Creative and speculative impulses arrive with unusual force — I commit to creative ideas completely.", "Mars in the 5th drives creative ambition, bold romantic gestures, and competitive intellectual effort. {dignity}in {sign} determines whether that force is generative or reckless."),
    ("Mars", 9):  ("spirituality","I pursue philosophical and spiritual questions with the same intensity I bring to everything else.", "Mars in the 9th drives action through belief, adventure, and the pursuit of higher truth. {dignity}in {sign} shapes whether that intensity becomes an inspiring quest or dogmatic assertion."),
    ("Mars", 12): ("spirituality","Solitary work, foreign environments, or invisible effort produce my best results.", "Mars in the 12th channels drive into hidden effort, foreign lands, and spiritual struggle. {dignity}in {sign} determines whether that produces disciplined renunciation or energy leakage."),

    # SATURN additional placements
    ("Saturn", 3):  ("creative",   "Persistent, sustained effort over time is how I produce anything I am genuinely proud of.", "Saturn in the 3rd demands steady application in communication and creative effort. {dignity}in {sign} shapes whether that persistence produces mastery or frustration."),
    ("Saturn", 8):  ("identity",   "Transformation has been a recurring theme — and not always by choice.", "Saturn in the 8th brings prolonged encounters with endings, crises, and deep structural change. {dignity}in {sign} shapes whether that produces enduring depth or chronic anxiety about loss."),
    ("Saturn", 9):  ("spirituality","My philosophical framework has been hard-won — I do not take inherited beliefs on trust.", "Saturn in the 9th creates a serious, disciplined relationship with belief, law, and higher learning. {dignity}in {sign} shapes whether that produces genuine philosophical rigour or spiritual aridity."),

    # RAHU additional placements
    ("Rahu", 3):  ("creative",   "I am drawn to communication, writing, or media in unconventional and ambitious ways.", "Rahu in the 3rd amplifies hunger in communication, creative media, and sibling dynamics. {sign} shapes the nature of that amplification."),
    ("Rahu", 5):  ("creative",   "Unconventional creative risk-taking and speculative instincts have been consistent themes.", "Rahu in the 5th drives towards unorthodox creative expression, speculation, and romance. {sign} shapes the arena of that hunger."),
    ("Rahu", 6):  ("health",     "I have an unusual drive to overcome obstacles and adversaries — difficulty is oddly motivating.", "Rahu in the 6th amplifies competitiveness and drive in service, health, and adversarial domains. {sign} shapes the form of that unconventional effort."),
    ("Rahu", 8):  ("identity",   "Crisis, the hidden, and the taboo have been recurring fascinations — I have never been afraid of depth.", "Rahu in the 8th creates obsessive interest in transformation, research, and the occult. {sign} shapes where that intensity is concentrated."),

    # KETU additional placements
    ("Ketu", 2):  ("finances",   "Financial accumulation has often felt less pressing than other people seem to find it.", "Ketu in the 2nd creates detachment from wealth and family values. {sign} shapes whether that produces liberating simplicity or neglect of material security."),
    ("Ketu", 3):  ("creative",   "Some creative and communicative skills feel almost pre-installed — I did not have to learn them from scratch.", "Ketu in the 3rd brings past-life mastery to communication and creative expression. {sign} shapes the form of that innate aptitude."),
    ("Ketu", 6):  ("health",     "Illness, service, and adversity have carried something strangely familiar — as if I have been here before.", "Ketu in the 6th brings past-life experience with health, service, and overcoming obstacles. {sign} shapes whether that familiarity becomes mastery or complacency."),
    ("Ketu", 10): ("career",     "Career ambition has carried a quality of detachment — as if the outer markers of success matter less than the work itself.", "Ketu in the 10th creates disinterest in conventional career prestige. {sign} shapes whether that becomes spiritual autonomy in work or professional drift."),
}

# Dasha-period templates
_DASHA_TEMPLATES = {
    "Sun":     ("career",       "My current period is bringing identity and authority to the foreground — how I am seen matters more than usual.", "Sun mahadasha activates ambition, leadership, and recognition. The house Sun occupies in this chart defines the arena of that activation."),
    "Moon":    ("rhythm",       "This period amplifies emotional sensitivity — my inner life is unusually close to the surface right now.", "Moon mahadasha heightens emotional intelligence, home matters, and the relationship with mother figures. The house Moon occupies shapes the specific domain."),
    "Mars":    ("career",       "I am in a period of intensified action — projects that require sustained drive are favoured.", "Mars mahadasha brings energy, ambition, and competitive drive to the foreground. The house Mars occupies defines the arena of that assertion."),
    "Rahu":    ("identity",     "Something is pulling me toward unfamiliar territory right now — the old self feels insufficient.", "Rahu mahadasha accelerates ambition, disruption, and attraction to the unconventional. What house Rahu occupies shows where that hunger is concentrated."),
    "Jupiter": ("spirituality", "This period carries an expansive quality — growth through wisdom, teachers, or philosophical depth.", "Jupiter mahadasha tends toward expansion, grace, and meaningful connection. Its house shows where abundance is flowing most."),
    "Saturn":  ("career",       "This period rewards sustained effort and punishes shortcuts — discipline is the only currency that works right now.", "Saturn mahadasha is the great refiner. It delays and demands but ultimately produces durable results in the house it occupies."),
    "Mercury": ("creative",     "Communication, analysis, and intellectual work are especially productive channels in this period.", "Mercury mahadasha favours learning, writing, trade, and analytical skill. Its house shows the specific domain of that sharpness."),
    "Ketu":    ("spirituality", "Something is releasing its grip right now — what I once pursued feels less essential than I thought.", "Ketu mahadasha activates renunciation, spiritual depth, and past-life themes. Its house shows where the letting-go is concentrated."),
    "Venus":   ("relationships","Relationships, aesthetics, and comfort are central themes right now — I am drawn toward beauty and connection.", "Venus mahadasha amplifies partnership, creativity, and material pleasure. Its house shows where that current is flowing."),
}


async def generate_chart_patterns(chart_digest: dict) -> list:
    """
    Generate 10-12 chart-specific pattern cards from natal positions.
    Uses a deterministic template library keyed by (planet, house) — instant,
    always correct, no AI call required at this stage.
    Each card references ACTUAL planetary placements from this chart.
    """
    lagna   = chart_digest.get("lagna", "")
    planets = chart_digest.get("planets", {})
    dasha   = chart_digest.get("active_dasha", {})
    maha    = dasha.get("maha_dasha", "")

    DIGNITY_LABELS = {
        "exalted":      "exalted ",
        "debilitated":  "debilitated ",
        "own":          "own-sign ",
        "moolatrikona": "moolatrikona ",
    }

    cards      = []
    domain_count: dict[str, int] = {}
    card_id    = 1

    # First pass: priority order — most chart-significant first
    priority = ["Saturn","Rahu","Moon","Sun","Ketu","Jupiter","Mars","Venus","Mercury"]

    for pname in priority:
        if len(cards) >= 12:
            break
        pd = planets.get(pname, {})
        if not pd:
            continue
        house   = pd.get("house", 0)
        sign    = pd.get("sign", "")
        dignity = pd.get("dignity", "") or ""
        dig_lbl = DIGNITY_LABELS.get(dignity, "")

        tmpl = _PATTERN_TEMPLATES.get((pname, house))
        if not tmpl:
            continue

        domain, stmt, detail_tmpl = tmpl

        # Allow at most 2 cards per domain (to ensure variety)
        if domain_count.get(domain, 0) >= 2:
            continue

        detail = detail_tmpl.format(
            planet=pname, sign=sign, house=house,
            dignity=dig_lbl, dasha=maha
        )
        cards.append({
            "id":        card_id,
            "domain":    domain,
            "statement": stmt,
            "axis":      f"{pname} H{house} {sign}{(' [' + dignity + ']') if dignity else ''}",
            "detail":    detail,
        })
        domain_count[domain] = domain_count.get(domain, 0) + 1
        card_id += 1

    # Add one dasha-period card if we have a template for it
    if maha and maha in _DASHA_TEMPLATES and len(cards) < 12:
        maha_pd   = planets.get(maha, {})
        maha_house = maha_pd.get("house", "?")
        maha_sign  = maha_pd.get("sign", "")
        domain, stmt, detail = _DASHA_TEMPLATES[maha]
        cards.append({
            "id":        card_id,
            "domain":    domain,
            "statement": stmt,
            "axis":      f"{maha} Mahadasha | H{maha_house} {maha_sign}",
            "detail":    detail,
        })

    return cards
