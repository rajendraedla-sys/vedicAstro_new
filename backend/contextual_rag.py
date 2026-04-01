"""
Contextual RAG — The Reasoning Layer for JyotishAI Reports.

7-phase pipeline per topic:
  1. ANCHOR: Compute dominant factors + life state → narrative anchor
  2. RETRIEVE: Chart-specific Qdrant queries (rules + PDF chunks)
  3. RANK+FILTER: Dasha-weighted ranking + noise suppression + life-stage filter
  4. REASON: Conflict resolution + meta-confidence check
  5. TRANSLATE: Multi-layer event model + negative predictions + intensity
  6. TIME: Event window narrowing + transition effects
  7. FORMAT: Reasoning scaffold for LLM

Usage:
    retriever = get_contextual_retriever()
    knowledge = retriever.fetch(chart, "career", dasha_data, life_context)
    # knowledge.scaffold → inject into LLM prompt
"""

import logging
import os
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# ── Constants ─────────────────────────────────────────────────────────────────

SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}
SIGN_ORDER = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
              "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

TOPIC_HOUSES = {
    "career": [10, 6, 2, 11], "marriage": [7, 2, 11], "wealth": [2, 11, 5, 9],
    "children": [5, 9], "health": [1, 6, 8], "education": [4, 5, 9],
    "spiritual": [9, 12], "career_peak": [10, 6], "wealth_accumulation": [2, 11],
    "children_welfare": [5, 9], "career_preparation": [10, 4], "personality_development": [1, 5],
    "career_growth": [10, 11], "wealth_building": [2, 11],
}
TOPIC_KARAKAS = {
    "career": ["Sun", "Saturn", "Mercury"], "marriage": ["Venus", "Jupiter"],
    "wealth": ["Jupiter", "Venus", "Mercury"], "children": ["Jupiter"],
    "health": ["Sun", "Moon"], "education": ["Mercury", "Jupiter"],
}

# ── Life State Inference ──────────────────────────────────────────────────────

DASHA_LIFE_STATES = {
    "Rahu": {
        "youth": {"state": "exploration_confusion", "desc": "restless exploration, multiple interests, identity seeking",
                  "emotional": "uncertain, curious, anxious about direction"},
        "middle": {"state": "unconventional_push", "desc": "career obsession, foreign opportunities, sudden shifts",
                   "emotional": "driven, impatient, risk-taking"},
        "mature": {"state": "legacy_innovation", "desc": "building through unconventional means",
                   "emotional": "defiant, visionary"},
    },
    "Moon": {
        "youth": {"state": "emotional_development", "desc": "emotional sensitivity, relationship focus, creative awakening",
                  "emotional": "sensitive, attachment-seeking, moody"},
        "middle": {"state": "nurturing_phase", "desc": "home/family priority, public-facing, property focus",
                   "emotional": "protective, empathetic, stable-seeking"},
        "mature": {"state": "emotional_wisdom", "desc": "nurturing others, health awareness",
                   "emotional": "wise, compassionate, settled"},
    },
    "Saturn": {
        "youth": {"state": "early_responsibility", "desc": "forced maturity, heavy duties, delayed gratification",
                  "emotional": "burdened, disciplined, serious beyond age"},
        "middle": {"state": "authority_building", "desc": "career consolidation, structural achievements",
                   "emotional": "focused, patient, sometimes lonely"},
        "mature": {"state": "wisdom_harvest", "desc": "legacy, spiritual grounding, mentorship",
                   "emotional": "peaceful, detached, authoritative"},
    },
    "Jupiter": {
        "youth": {"state": "educational_expansion", "desc": "academic growth, mentor figures, optimism",
                  "emotional": "hopeful, philosophically curious"},
        "middle": {"state": "wealth_wisdom", "desc": "financial growth, children, teaching, spiritual deepening",
                   "emotional": "generous, principled, expansive"},
        "mature": {"state": "guru_phase", "desc": "advisory roles, philanthropy, knowledge sharing",
                   "emotional": "benevolent, contented"},
    },
    "Mars": {
        "youth": {"state": "competitive_drive", "desc": "high energy, sports/tech, competitive spirit",
                  "emotional": "impatient, action-craving, confident"},
        "middle": {"state": "property_career_push", "desc": "property acquisition, leadership assertion",
                   "emotional": "aggressive, decisive, territorial"},
        "mature": {"state": "physical_independence", "desc": "health focus, independence, decisive action",
                   "emotional": "direct, no-nonsense"},
    },
    "Mercury": {
        "youth": {"state": "intellectual_awakening", "desc": "academic excellence, communication skills, business ideas",
                  "emotional": "curious, analytical, restless mind"},
        "middle": {"state": "business_communication", "desc": "entrepreneurship, IT career, writing/teaching",
                   "emotional": "calculating, versatile, adaptable"},
        "mature": {"state": "advisory_mentorship", "desc": "consulting, financial planning, teaching",
                   "emotional": "measured, wise in speech"},
    },
    "Venus": {
        "youth": {"state": "romantic_creative", "desc": "romantic exploration, artistic expression, social popularity",
                  "emotional": "loving, pleasure-seeking, idealistic"},
        "middle": {"state": "relationship_luxury", "desc": "marriage stability, comfort building, artistic achievement",
                   "emotional": "harmonious, indulgent, beauty-seeking"},
        "mature": {"state": "aesthetic_refinement", "desc": "partnership harmony, cultural engagement",
                   "emotional": "refined, peaceful, satisfied"},
    },
    "Sun": {
        "youth": {"state": "confidence_building", "desc": "identity formation, father influence, leadership emergence",
                  "emotional": "proud, self-defining, authority-seeking"},
        "middle": {"state": "career_authority", "desc": "public recognition, government connections, leadership",
                   "emotional": "confident, commanding, visible"},
        "mature": {"state": "spiritual_authority", "desc": "legacy, vitality focus, wisdom sharing",
                   "emotional": "dignified, generous, self-assured"},
    },
    "Ketu": {
        "youth": {"state": "direction_confusion", "desc": "confusion about purpose, spiritual pull, academic disruption",
                  "emotional": "detached, confused, introspective"},
        "middle": {"state": "career_detachment", "desc": "letting go, past karma resolution, unexpected turns",
                   "emotional": "surrendering, minimalist, searching"},
        "mature": {"state": "liberation_path", "desc": "spiritual liberation, mystical experiences",
                   "emotional": "transcendent, indifferent to material"},
    },
}


def infer_life_state(age: int, md_lord: str, ad_lord: str) -> Dict:
    bracket = "youth" if age < 30 else "middle" if age < 55 else "mature"
    md_state = DASHA_LIFE_STATES.get(md_lord, {}).get(bracket, {})
    ad_state = DASHA_LIFE_STATES.get(ad_lord, {}).get(bracket, {})
    return {
        "age": age,
        "bracket": bracket,
        "md_state": md_state.get("state", "transitional"),
        "md_description": md_state.get("desc", ""),
        "md_emotional": md_state.get("emotional", ""),
        "ad_state": ad_state.get("state", ""),
        "ad_description": ad_state.get("desc", ""),
        "ad_emotional": ad_state.get("emotional", ""),
        "combined": f"{md_lord} MD ({md_state.get('desc', '')}) + {ad_lord} AD ({ad_state.get('desc', '')})",
    }


# ── Narrative Anchor ──────────────────────────────────────────────────────────

ANCHOR_MODES = {
    "career": "practical", "career_peak": "practical", "career_growth": "practical",
    "career_preparation": "practical", "wealth": "practical", "wealth_accumulation": "practical",
    "wealth_building": "practical", "education": "practical", "health": "practical",
    "marriage": "psychological", "children": "predictive", "children_welfare": "predictive",
    "spiritual": "psychological", "personality_development": "psychological",
}


def generate_narrative_anchor(life_state: Dict, topic: str, dominant_planets: list) -> str:
    mode = ANCHOR_MODES.get(topic, "practical")
    age = life_state.get("age", 0)
    md = life_state.get("md_description", "")
    ad = life_state.get("ad_description", "")
    emotional = life_state.get("ad_emotional", life_state.get("md_emotional", ""))
    dom = dominant_planets[0] if dominant_planets else "unknown"
    dom_name = dom.planet if hasattr(dom, "planet") else str(dom)

    if mode == "psychological":
        return (
            f"At age {age}, you're in a phase of {ad or md}. "
            f"Emotionally, this period brings {emotional}. "
            f"Your dominant influence is {dom_name}, which shapes how you experience this."
        )
    elif mode == "predictive":
        return (
            f"Over the next 18 months, with {life_state.get('combined', '')}, "
            f"expect developments primarily through {dom_name}'s influence. "
            f"The timing window is shaped by your current dasha activation."
        )
    else:  # practical
        return (
            f"At age {age}, your {topic.replace('_', ' ')} direction is shaped by {life_state.get('combined', '')}. "
            f"The primary driver is {dom_name}. "
            f"This is a {'building' if age < 35 else 'consolidation' if age < 50 else 'harvesting'} phase."
        )


# ── Event Translation ─────────────────────────────────────────────────────────

def translate_to_multi_layer_event(
    classical_meaning: str, age: int, topic: str, md_lord: str, ad_lord: str
) -> Dict:
    """Convert classical meaning → trigger→event→behavior→outcome→long_term."""
    meaning_lower = classical_meaning.lower()

    # Age-aware event mapping
    if age < 25:
        career_event = "internship or first job entry"
        marriage_event = "relationship exploration, NOT commitment"
        wealth_event = "first income, financial independence begins"
    elif age < 40:
        career_event = "promotion, role change, or business scaling"
        marriage_event = "marriage timing active, partnership deepening"
        wealth_event = "investment returns, property acquisition"
    else:
        career_event = "leadership recognition, legacy building"
        marriage_event = "partnership stability or second relationship"
        wealth_event = "wealth consolidation, retirement planning"

    # Pattern matching for common classical phrases
    if any(w in meaning_lower for w in ["gain", "wealth", "prosperity", "fortune"]):
        event = wealth_event
        behavior = "focused effort on financial growth"
        outcome = "gradual improvement in material security"
    elif any(w in meaning_lower for w in ["marriage", "spouse", "partner", "7th"]):
        event = marriage_event
        behavior = "increased social interaction, relationship focus"
        outcome = "clarity about partnership needs"
    elif any(w in meaning_lower for w in ["career", "profession", "10th", "authority"]):
        event = career_event
        behavior = "professional ambition, networking"
        outcome = "career direction becomes clearer"
    elif any(w in meaning_lower for w in ["delay", "obstacle", "struggle", "difficulty"]):
        event = "challenges requiring patience"
        behavior = "frustration management, perseverance needed"
        outcome = "strength built through difficulty"
    elif any(w in meaning_lower for w in ["travel", "foreign", "abroad"]):
        event = "international opportunity or cultural exposure"
        behavior = "openness to new environments"
        outcome = "expanded worldview, potential relocation"
    else:
        event = f"developments in {topic.replace('_', ' ')}"
        behavior = "adaptive response to changing circumstances"
        outcome = "gradual evolution"

    return {
        "trigger": f"{md_lord}-{ad_lord} dasha activates {topic.replace('_', ' ')} themes",
        "event": event,
        "behavior": behavior,
        "outcome": outcome,
        "long_term": f"Choices made now shape {topic.replace('_', ' ')} trajectory for the next 5-7 years",
    }


# ── Negative Predictions ─────────────────────────────────────────────────────

def generate_negative_predictions(
    chart: dict, topic: str, age: int, md_lord: str, ad_lord: str, dominant_houses: list
) -> List[str]:
    negatives = []
    target_houses = TOPIC_HOUSES.get(topic, [])
    lagna = chart.get("lagna", chart.get("ascendant", ""))
    planets = chart.get("planets", {})

    def _houses_ruled(planet):
        if planet in ("Rahu", "Ketu"):
            return []
        houses = []
        if lagna in SIGN_ORDER:
            lagna_idx = SIGN_ORDER.index(lagna)
            for sign, lord in SIGN_LORDS.items():
                if lord == planet:
                    sign_idx = SIGN_ORDER.index(sign)
                    h = ((sign_idx - lagna_idx) % 12) + 1
                    houses.append(h)
        return houses

    md_houses = _houses_ruled(md_lord)
    ad_houses = _houses_ruled(ad_lord)
    md_connected = any(h in target_houses for h in md_houses)
    ad_connected = any(h in target_houses for h in ad_houses)

    # Also check: yogakaraka connection, Rahu/Ketu in target houses, planets IN target houses
    from chart_reasoning import YOGAKARAKA
    yk = YOGAKARAKA.get(lagna, "")
    yk_connected = yk and any(h in target_houses for h in _houses_ruled(yk))

    rahu_house = planets.get("Rahu", {}).get("house", 0) if isinstance(planets.get("Rahu"), dict) else 0
    ketu_house = planets.get("Ketu", {}).get("house", 0) if isinstance(planets.get("Ketu"), dict) else 0
    rahu_ketu_in_target = rahu_house in target_houses or ketu_house in target_houses

    # Planets sitting in target houses
    planets_in_target = any(
        isinstance(d, dict) and d.get("house") in target_houses
        for p, d in planets.items() if p not in ("Lagna",)
    )

    # Only generate negative if NOTHING connects — not just dasha lords
    if not md_connected and not ad_connected and not yk_connected and not rahu_ketu_in_target and not planets_in_target:
        negatives.append(
            f"{topic.replace('_', ' ').title()} has minimal activation — "
            f"dasha lords, yogakaraka, and nodes do not connect to {topic} houses {target_houses}."
        )

    # Age-based suppressions
    if topic == "marriage" and age < 22:
        negatives.append("Marriage timing is premature at this age — focus on personal development first.")
    if topic in ("career", "career_peak") and age < 18:
        negatives.append("Career peak is not expected at this age — this is a preparation/education phase.")
    if topic == "children" and age < 24:
        negatives.append("Children timing is early — this period is about self-development, not parenthood.")

    return negatives[:2]


# ── Conflict Resolution ──────────────────────────────────────────────────────

def resolve_conflicts(results: list, chart: dict) -> Tuple[list, List[str]]:
    """Separate positive vs negative results, resolve by priority: dasha > transit > shadbala > dignity."""
    positive = [r for r in results if _is_positive(r.get("text", ""))]
    negative = [r for r in results if not _is_positive(r.get("text", ""))]

    resolutions = []
    if positive and negative:
        pos_best = max(positive, key=lambda r: r.get("score", 0))
        neg_best = max(negative, key=lambda r: r.get("score", 0))

        if pos_best.get("score", 0) > neg_best.get("score", 0) + 0.1:
            resolutions.append(f"Positive factor dominates (score {pos_best['score']:.2f} vs {neg_best['score']:.2f})")
        elif neg_best.get("score", 0) > pos_best.get("score", 0) + 0.1:
            resolutions.append(f"Challenging factor dominates (score {neg_best['score']:.2f} vs {pos_best['score']:.2f})")
        else:
            resolutions.append("Balanced forces — outcome depends on personal choices and transit timing")

    return results, resolutions


def _is_positive(text: str) -> bool:
    pos = ["favorable", "success", "gain", "prosperity", "good", "excellent", "strong", "benefit", "auspicious"]
    neg = ["delay", "obstacle", "struggle", "loss", "difficult", "malefic", "weak", "separation"]
    t = text.lower()
    return sum(1 for w in pos if w in t) > sum(1 for w in neg if w in t)


# ── Transition Effects ────────────────────────────────────────────────────────

TRANSITION_MAP = {
    ("Moon", "Mars"): "emotional processing → action-oriented drive. Decisions that felt impossible become urgent.",
    ("Moon", "Rahu"): "emotional stability → restless seeking. Identity questions resurface.",
    ("Venus", "Sun"): "comfort/romance → career ambition. Relationship takes backseat to authority-seeking.",
    ("Venus", "Saturn"): "pleasure → discipline. Fun period ends, responsibility begins.",
    ("Saturn", "Mercury"): "heavy responsibility → intellectual agility. Mind sharpens, communication improves.",
    ("Rahu", "Jupiter"): "obsessive pursuit → principled expansion. Direction finally clarifies.",
    ("Jupiter", "Saturn"): "expansion → contraction. Growth slows, consolidation required.",
    ("Mars", "Rahu"): "direct action → unconventional paths. Energy redirects to foreign/unusual areas.",
    ("Sun", "Moon"): "public authority → private emotions. Focus shifts inward.",
    ("Mercury", "Ketu"): "intellectual activity → spiritual/confused period. Mind turns philosophical.",
    ("Ketu", "Venus"): "detachment → comfort-seeking. Material desires resurface after ascetic phase.",
}


def get_transition_effect(current_ad: str, next_ad: str = "") -> str:
    if not next_ad:
        return ""
    effect = TRANSITION_MAP.get((current_ad, next_ad))
    if effect:
        return f"When {current_ad} AD ends and {next_ad} AD begins: {effect}"
    return f"Transition from {current_ad} to {next_ad} AD brings a shift in focus and emotional tone."


# ── Behavioral Remedies ───────────────────────────────────────────────────────

BEHAVIORAL_REMEDIES = {
    "emotional_instability": "Establish fixed routine: consistent sleep schedule, daily journaling, avoid impulsive decisions. Limit social media and comparison.",
    "career_confusion": "Do informational interviews in 3 different fields. Try 30-day trial projects. Seek a mentor, not just advice.",
    "relationship_obsession": "Set clear boundaries. Delay major commitments until AD changes. Focus on self-development before partnership.",
    "financial_risk": "No speculation until transit passes. Build 6-month emergency fund. Avoid lending or joint investments.",
    "health_neglect": "Schedule annual checkup. Start 20-min daily exercise. Monitor stress indicators.",
    "academic_pressure": "Focus on understanding over grades. Take breaks every 90 minutes. Seek study groups, not isolation.",
    "spiritual_confusion": "Read one classical text per month. Meditate 10 min daily. Don't follow gurus blindly.",
    "anger_conflict": "Practice 10-second pause before responding. Channel energy into physical activity. Avoid confrontation on Mars-ruled days.",
}


def get_situational_remedy(life_state: Dict, topic: str) -> str:
    md_state = life_state.get("md_state", "")
    ad_state = life_state.get("ad_state", "")

    if "confusion" in md_state or "confusion" in ad_state:
        return BEHAVIORAL_REMEDIES.get("career_confusion", "")
    if "emotional" in ad_state or "emotional" in md_state:
        return BEHAVIORAL_REMEDIES.get("emotional_instability", "")
    if topic == "wealth":
        return BEHAVIORAL_REMEDIES.get("financial_risk", "")
    if topic in ("marriage", "children"):
        return BEHAVIORAL_REMEDIES.get("relationship_obsession", "")
    if topic == "health":
        return BEHAVIORAL_REMEDIES.get("health_neglect", "")
    return ""


# ── Confidence Scoring ────────────────────────────────────────────────────────

def compute_confidence(
    n_agreeing: int, n_conflicting: int, dasha_connected: bool, transit_support: bool
) -> Tuple[str, str]:
    signals = n_agreeing + (1 if dasha_connected else 0) + (1 if transit_support else 0)
    conflicts = n_conflicting

    if signals >= 3 and conflicts == 0:
        return "HIGH", "Multiple signals agree with no contradictions"
    elif signals >= 2 and conflicts <= 1:
        return "MODERATE", f"{signals} supporting signals, {conflicts} minor contradiction"
    else:
        return "LOW", f"Insufficient agreement ({signals} support, {conflicts} conflict)"


# ── Main Pipeline ─────────────────────────────────────────────────────────────

@dataclass
class ContextualKnowledge:
    narrative_anchor: str = ""
    life_state: Dict = field(default_factory=dict)
    classical_rules: List[Dict] = field(default_factory=list)
    classical_passages: List[Dict] = field(default_factory=list)
    event_model: Dict = field(default_factory=dict)
    negative_predictions: List[str] = field(default_factory=list)
    conflict_resolutions: List[str] = field(default_factory=list)
    transition_effect: str = ""
    behavioral_remedy: str = ""
    confidence: str = "MODERATE"
    confidence_reason: str = ""
    scaffold: str = ""  # Complete formatted block for LLM
    queries_used: List[str] = field(default_factory=list)


class ContextualKnowledgeRetriever:
    def __init__(self):
        self._available = False
        try:
            from qdrant_rag import get_qdrant_rag
            self.rag = get_qdrant_rag()
            self._available = self.rag.available if self.rag else False
        except Exception:
            self.rag = None

    @property
    def available(self) -> bool:
        return self._available

    def fetch(
        self,
        chart: dict,
        topic: str,
        dasha_data: dict = None,
        life_context=None,
        dominant_planets: list = None,
    ) -> ContextualKnowledge:
        """Complete 7-phase pipeline for one topic."""
        result = ContextualKnowledge()
        planets = chart.get("planets", {})
        lagna = chart.get("lagna", chart.get("ascendant", ""))
        dasha = dasha_data or {}
        md_lord = dasha.get("current_maha_dasha", dasha.get("mahadasha", {}).get("lord", ""))
        ad_lord = dasha.get("current_antar_dasha", dasha.get("antardasha", {}).get("lord", ""))
        age = 35
        if life_context:
            age = getattr(life_context, "current_age", 0) or (life_context.get("current_age", 35) if isinstance(life_context, dict) else 35)

        # --- PHASE 1: ANCHOR ---
        life_state = infer_life_state(age, md_lord or "Saturn", ad_lord or "Mercury")
        result.life_state = life_state

        doms = dominant_planets or []
        result.narrative_anchor = generate_narrative_anchor(life_state, topic, doms)

        # --- PHASE 2: RETRIEVE (via Chart Spectrum — deep matrix analysis) ---
        top_rules = []
        top_chunks = []
        try:
            from chart_spectrum import get_chart_spectrum
            spectrum = get_chart_spectrum(chart)
            spectrum_entries = spectrum.filter_by_topic(topic, top_k=15)
            result.queries_used = [f"spectrum: {spectrum.get_pattern_summary().get('total_patterns', 0)} patterns analyzed"]

            # Separate rules vs chunks and apply dasha-weighted ranking
            raw_results = []
            for entry in spectrum_entries:
                raw_results.append({
                    "text": entry.text,
                    "score": entry.score,
                    "source": entry.source,
                    "type": "rule" if len(entry.text) < 500 else "chunk",
                    "classical_reference": entry.source,
                    "pattern": entry.pattern,
                    "pattern_type": entry.pattern_type,
                })

            ranked = self._dasha_weighted_rank_dicts(raw_results, chart, topic, md_lord, ad_lord, age)
            top_rules = [r for r in ranked if r.get("type") == "rule"][:3]
            top_chunks = [r for r in ranked if r.get("type") == "chunk"][:2]

            # Also get the formatted spectrum for the scaffold
            result._spectrum_text = spectrum.format_for_llm(topic, max_tokens=2000)
        except Exception as e:
            logger.warning(f"Chart spectrum unavailable: {e}, falling back to direct queries")
            # Fallback: original query-based approach
            queries = self._build_queries(chart, topic, md_lord, ad_lord, lagna, age)
            result.queries_used = queries
            raw_rules = []
            raw_chunks = []
            if self._available and self.rag:
                for q in queries:
                    try:
                        raw_rules.extend(self.rag.search_rules(q, top_k=8))
                        raw_chunks.extend(self.rag.search_chunks(q, top_k=4))
                    except Exception:
                        pass
            ranked = self._dasha_weighted_rank(raw_rules + raw_chunks, chart, topic, md_lord, ad_lord, age)
            top_rules = [r for r in ranked if r.get("type") == "rule"][:3]
        top_chunks = [r for r in ranked if r.get("type") == "chunk"][:2]
        result.classical_rules = top_rules
        result.classical_passages = top_chunks

        # --- PHASE 4: REASON ---
        all_results = top_rules + top_chunks
        _, resolutions = resolve_conflicts(all_results, chart)
        result.conflict_resolutions = resolutions

        # --- PHASE 5: TRANSLATE ---
        best_text = top_rules[0]["text"] if top_rules else top_chunks[0]["text"] if top_chunks else ""
        result.event_model = translate_to_multi_layer_event(best_text, age, topic, md_lord, ad_lord)
        result.negative_predictions = generate_negative_predictions(chart, topic, age, md_lord, ad_lord, [])

        # --- PHASE 6: TIME ---
        result.transition_effect = get_transition_effect(ad_lord)
        result.behavioral_remedy = get_situational_remedy(life_state, topic)

        # Confidence
        n_pos = sum(1 for r in all_results if _is_positive(r.get("text", "")))
        n_neg = len(all_results) - n_pos
        target_houses = TOPIC_HOUSES.get(topic, [])
        md_connected = any(h in target_houses for h in self._houses_ruled(lagna, md_lord))
        transit_support = bool(chart.get("gochara"))
        result.confidence, result.confidence_reason = compute_confidence(n_pos, n_neg, md_connected, transit_support)

        # --- PHASE 7: FORMAT ---
        result.scaffold = self._build_scaffold(result, topic)

        return result

    def _build_queries(self, chart, topic, md_lord, ad_lord, lagna, age) -> List[str]:
        """Build comprehensive queries covering ALL key chart patterns.

        12 query types ensuring no important pattern is missed:
        1. House lord placement (main topic house)
        2. Yogakaraka planet + topic (HIGHEST PRIORITY if exists)
        3. Rahu in house (ALWAYS — foreign/tech/unconventional)
        4. Ketu in house (ALWAYS — detachment/analytical/spiritual)
        5. Karaka planet placement
        6. Dasha lords + topic
        7. Stellium detection (3+ planets in one house)
        8. Retrograde planets
        9. Combustion effects
        10. D9/D10 divisional
        11. Lagna-specific interpretation
        12. Age-specific context
        """
        queries = []
        planets = chart.get("planets", {})
        t = topic.split("_")[0]  # Normalize "career_peak" → "career"
        target_houses = TOPIC_HOUSES.get(topic, TOPIC_HOUSES.get("career", [10]))

        # Helper: get sign for house number
        def _house_sign(h):
            if lagna in SIGN_ORDER:
                return SIGN_ORDER[(SIGN_ORDER.index(lagna) + h - 1) % 12]
            return ""

        # Q1: House lord placement for main topic house
        for h in target_houses[:2]:
            sign = _house_sign(h)
            lord = SIGN_LORDS.get(sign, "")
            ld = planets.get(lord, {})
            if isinstance(ld, dict) and ld.get("sign"):
                queries.append(f"Lord of {h}th house {lord} in {ld.get('house', '')}th house {ld.get('sign', '')} {t}")

        # Q2: YOGAKARAKA query (CRITICAL — if exists, this is the most important)
        from chart_reasoning import YOGAKARAKA
        yk = YOGAKARAKA.get(lagna)
        if yk and yk in planets:
            ykd = planets[yk]
            if isinstance(ykd, dict):
                queries.append(f"{yk} yogakaraka {lagna} lagna in {ykd.get('sign', '')} {ykd.get('house', '')}th house {t}")

        # Q3: Rahu placement (ALWAYS query — foreign/tech/unconventional)
        rahu = planets.get("Rahu", {})
        if isinstance(rahu, dict) and rahu.get("house"):
            queries.append(f"Rahu in {rahu['house']}th house {rahu.get('sign', '')} foreign technology unconventional {t}")

        # Q4: Ketu placement (ALWAYS query — detachment/analytical/spiritual)
        ketu = planets.get("Ketu", {})
        if isinstance(ketu, dict) and ketu.get("house"):
            queries.append(f"Ketu in {ketu['house']}th house {ketu.get('sign', '')} detachment analytical {t}")

        # Q5: Karaka planet placement
        karakas = TOPIC_KARAKAS.get(t, ["Sun"])
        for k in karakas[:1]:
            pd = planets.get(k, {})
            if isinstance(pd, dict) and pd.get("sign"):
                q = f"{k} in {pd['sign']} {pd.get('house', '')}th house"
                if pd.get("dignity"):
                    q += f" {pd['dignity']}"
                queries.append(q + f" {t}")

        # Q6: Dasha lords + topic
        if md_lord:
            q = f"{md_lord} Mahadasha"
            if ad_lord:
                q += f" {ad_lord} Antardasha"
            queries.append(q + f" {t} effects results")

        # Q7: Stellium detection (3+ planets in one house)
        house_counts = {}
        for p, d in planets.items():
            if isinstance(d, dict) and d.get("house") and p != "Lagna":
                h = d["house"]
                house_counts.setdefault(h, []).append(p)
        for h, plist in house_counts.items():
            if len(plist) >= 3:
                queries.append(f"stellium {len(plist)} planets in {h}th house {_house_sign(h)} {' '.join(plist[:4])} {t}")

        # Q8: Retrograde planets
        retro = [p for p, d in planets.items() if isinstance(d, dict) and d.get("retrograde")]
        if retro:
            for rp in retro[:1]:
                rd = planets[rp]
                queries.append(f"{rp} retrograde in {rd.get('house', '')}th house {rd.get('sign', '')} {t}")

        # Q9: Combust planets (Mercury/Venus near Sun)
        sun_long = planets.get("Sun", {}).get("longitude", 0)
        if sun_long:
            for cp in ["Mercury", "Venus", "Mars", "Jupiter"]:
                cpd = planets.get(cp, {})
                cp_long = cpd.get("longitude", 0)
                if cp_long:
                    dist = abs(cp_long - sun_long)
                    if dist > 180: dist = 360 - dist
                    if dist < 15:
                        queries.append(f"{cp} combust near Sun {t} effects weakened")
                        break  # Only most combust planet

        # Q10: D9/D10 divisional
        if t in ("career", "wealth", "education"):
            queries.append(f"Dashamsa D10 {lagna} lagna {t} profession technical")
        if t in ("marriage", "children", "spiritual"):
            queries.append(f"Navamsa D9 {lagna} lagna {t} spouse quality")

        # Return top 10 queries (more coverage than before)
        return queries[:10]

    def _dasha_weighted_rank_dicts(self, results: List[Dict], chart, topic, md_lord, ad_lord, age) -> List[Dict]:
        """Rank dict results (from spectrum) using dasha-weighted scoring."""
        lagna_str = chart.get("lagna", chart.get("ascendant", ""))
        lagna = lagna_str.lower()
        target_houses = TOPIC_HOUSES.get(topic, [])
        from chart_reasoning import YOGAKARAKA
        yogakaraka = YOGAKARAKA.get(lagna_str, "")

        for r in results:
            t = r.get("text", "").lower()
            base = r.get("score", 0.3)

            dasha_boost = 0.20 if (md_lord and md_lord.lower() in t) else 0
            dasha_boost += 0.15 if (ad_lord and ad_lord.lower() in t) else 0
            yk_boost = 0.20 if (yogakaraka and yogakaraka.lower() in t) else 0
            house_boost = sum(0.08 for h in target_houses if f"{h}th" in t or f"house {h}" in t)
            lagna_boost = 0.05 if lagna in t else 0

            r["score"] = base + dasha_boost + yk_boost + house_boost + lagna_boost

            if dasha_boost == 0 and yk_boost == 0 and house_boost == 0:
                r["score"] *= 0.4

        results.sort(key=lambda x: -x.get("score", 0))

        # Deduplicate
        seen = set()
        unique = []
        for r in results:
            key = r["text"][:80].lower()
            if key not in seen:
                seen.add(key)
                unique.append(r)
        return unique

    def _dasha_weighted_rank(self, results, chart, topic, md_lord, ad_lord, age) -> List[Dict]:
        planets_in_chart = set(chart.get("planets", {}).keys())
        lagna_str = chart.get("lagna", chart.get("ascendant", ""))
        lagna = lagna_str.lower()
        target_houses = TOPIC_HOUSES.get(topic, [])
        shadbala = chart.get("shadbala", {})
        planets = chart.get("planets", {})

        # Pre-compute: yogakaraka and key planet houses
        from chart_reasoning import YOGAKARAKA
        yogakaraka = YOGAKARAKA.get(lagna_str, "")
        rahu_house = planets.get("Rahu", {}).get("house", 0) if isinstance(planets.get("Rahu"), dict) else 0
        ketu_house = planets.get("Ketu", {}).get("house", 0) if isinstance(planets.get("Ketu"), dict) else 0

        scored = []
        for r in results:
            text = r.text if hasattr(r, "text") else r.get("text", "")
            base = r.score if hasattr(r, "score") else r.get("score", 0.3)
            t = text.lower()
            is_rule = (r.result_type if hasattr(r, "result_type") else r.get("result_type", "")) == "rule"

            # Dasha match (0.30) — Rahu/Ketu get boost even without lordship
            dasha_boost = 0
            if md_lord and md_lord.lower() in t:
                dasha_boost += 0.20
            if ad_lord and ad_lord.lower() in t:
                dasha_boost += 0.15
            # Rahu/Ketu: if they're in a target house, boost rules mentioning them
            if "rahu" in t and rahu_house in target_houses:
                dasha_boost += 0.15
            if "ketu" in t and ketu_house in target_houses:
                dasha_boost += 0.15

            # Yogakaraka boost (0.20) — rules about yogakaraka are ALWAYS important
            yk_boost = 0
            if yogakaraka and yogakaraka.lower() in t:
                yk_boost = 0.20

            # Strength match (0.15)
            strength_boost = 0
            for p in planets_in_chart:
                if p.lower() in t:
                    sb = shadbala.get(p, 0)
                    if isinstance(sb, dict):
                        sb = sb.get("total_rupas", 0) / 10
                    elif isinstance(sb, (int, float)):
                        sb = sb / 20
                    if sb > 6:
                        strength_boost += 0.08

            # House match (0.15)
            house_boost = 0
            for h in target_houses:
                if f"{h}th" in t or f"house {h}" in t or f"h{h}" in t:
                    house_boost += 0.08

            # Planet in chart (0.10)
            planet_boost = sum(0.03 for p in planets_in_chart if p.lower() in t)

            # Lagna match (0.05)
            lagna_boost = 0.05 if lagna in t else 0

            score = base + dasha_boost + yk_boost + strength_boost + house_boost + planet_boost + lagna_boost

            # SUPPRESSION: only if NONE of the chart signals match
            # But do NOT suppress Rahu/Ketu or yogakaraka rules
            if dasha_boost == 0 and strength_boost == 0 and yk_boost == 0 and house_boost == 0:
                score *= 0.4  # Less aggressive than 0.3

            # Life-stage filter
            if age < 22 and "marriage" in t and topic != "marriage":
                score *= 0.2
            if age > 55 and "education" in t and topic != "education":
                score *= 0.2

            scored.append({
                "text": text,
                "score": score,
                "source": r.source if hasattr(r, "source") else r.get("source", ""),
                "type": "rule" if is_rule else "chunk",
                "classical_reference": r.classical_reference if hasattr(r, "classical_reference") else r.get("classical_reference", ""),
            })

        scored.sort(key=lambda x: -x["score"])

        # Deduplicate
        seen = set()
        unique = []
        for s in scored:
            key = s["text"][:80].lower()
            if key not in seen:
                seen.add(key)
                unique.append(s)

        return unique

    def _houses_ruled(self, lagna, planet):
        if not planet or planet in ("Rahu", "Ketu") or lagna not in SIGN_ORDER:
            return []
        lagna_idx = SIGN_ORDER.index(lagna)
        houses = []
        for sign, lord in SIGN_LORDS.items():
            if lord == planet:
                h = ((SIGN_ORDER.index(sign) - lagna_idx) % 12) + 1
                houses.append(h)
        return houses

    def _build_scaffold(self, knowledge: ContextualKnowledge, topic: str) -> str:
        parts = []

        # Narrative anchor
        parts.append(f"CORE STORY: {knowledge.narrative_anchor}")

        # Deep spectrum analysis (if available — preferred over simple rules)
        spectrum_text = getattr(knowledge, '_spectrum_text', '')
        if spectrum_text:
            parts.append(f"\n{spectrum_text}")
        elif knowledge.classical_rules or knowledge.classical_passages:
            parts.append("\n=== CLASSICAL KNOWLEDGE (use as SUPPORTING EVIDENCE only) ===")
            for r in knowledge.classical_rules:
                ref = f" [{r.get('classical_reference', '')}]" if r.get("classical_reference") else ""
                parts.append(f"  - {r['text'][:250]}{ref}")
            for c in knowledge.classical_passages:
                parts.append(f"  - \"{c['text'][:300]}\" [Source: {c.get('source', 'classical text')}]")

        # Event model
        em = knowledge.event_model
        if em:
            parts.append(f"\n=== PREDICTED EVENT CHAIN ===")
            parts.append(f"  Trigger: {em.get('trigger', '')}")
            parts.append(f"  Event: {em.get('event', '')}")
            parts.append(f"  Behavior: {em.get('behavior', '')}")
            parts.append(f"  Outcome: {em.get('outcome', '')}")
            parts.append(f"  Long-term: {em.get('long_term', '')}")

        # Negative predictions
        if knowledge.negative_predictions:
            parts.append(f"\n=== WHAT WILL NOT HAPPEN ===")
            for n in knowledge.negative_predictions:
                parts.append(f"  - {n}")

        # Conflict resolutions
        if knowledge.conflict_resolutions:
            parts.append(f"\n=== CONFLICT RESOLUTION ===")
            for r in knowledge.conflict_resolutions:
                parts.append(f"  - {r}")

        # Transition
        if knowledge.transition_effect:
            parts.append(f"\n=== UPCOMING TRANSITION ===")
            parts.append(f"  {knowledge.transition_effect}")

        # Remedy
        if knowledge.behavioral_remedy:
            parts.append(f"\n=== BEHAVIORAL REMEDY ===")
            parts.append(f"  {knowledge.behavioral_remedy}")

        # Confidence
        parts.append(f"\n=== PREDICTION CONFIDENCE: {knowledge.confidence} ===")
        parts.append(f"  Reason: {knowledge.confidence_reason}")

        # Token budget check (~4 chars per token, max 1200 tokens = 4800 chars)
        result = "\n".join(parts)
        if len(result) > 4800:
            result = result[:4800] + "\n... (compressed to fit token budget)"

        return result


# ── Singleton ─────────────────────────────────────────────────────────────────

_instance = None

def get_contextual_retriever() -> ContextualKnowledgeRetriever:
    global _instance
    if _instance is None:
        _instance = ContextualKnowledgeRetriever()
    return _instance
