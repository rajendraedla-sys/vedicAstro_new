"""
Life Report Engine — Assembles complete chart data for reference-quality 20-year report.

Addresses all 13 gaps:
  Data Layer:  D9 flags per planet, BAV matrix, PD dates
  Reasoning:   Nakshatra meanings, soul banner, chart fingerprints, vulnerability chains
  Presentation: 5 domains, era banners, cross-period causality, star rating scale

This module does NOT generate the report — it prepares the complete data package
and prompt that the LLM uses to produce the final report.
"""

import json
import logging
from datetime import date, datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


def build_life_report_data(chart_data: dict, dob: str, name: str = "Native", gender: str = None) -> Dict:
    """Build the complete data package for the life report LLM call.

    Returns a dict with ALL computed data ready for JSON serialization:
    - planets with D9 flags per planet
    - full BAV matrix (bhinnashtakavarga)
    - full dasha table with PD dates
    - nakshatra meanings for key planets
    - soul banner
    - chart fingerprints per domain
    - spectrum insights for 5 domains
    """
    lagna = chart_data.get("lagna", chart_data.get("ascendant", ""))
    planets = chart_data.get("planets", {})

    # Determine gender — explicit or inferred from name
    if not gender:
        try:
            from life_context_engine import LifeContextEngine
            engine = LifeContextEngine()
            ctx = engine.get_life_context(dob=dob, name=name)
            gender = ctx.gender.value if ctx.gender else "unknown"
        except Exception:
            gender = "unknown"

    export = {
        "name": name,
        "gender": gender,
        "dob": dob,
        "lagna": lagna,
        "yogas": chart_data.get("yogas", []),
        "active_dasha": chart_data.get("active_dasha", {}),
        "special_lagnas": chart_data.get("special_lagnas", {}),
        "jaimini_karakas": chart_data.get("jaimini_karakas", {}),
        "atmakaraka_analysis": chart_data.get("atmakaraka_analysis", {}),
    }

    # ── GAP 1: Planets with D9 flags per planet ──
    export["planets"] = _build_planets_with_d9(chart_data)

    # ── GAP 2: Full BAV matrix ──
    export["bhinnashtakavarga"], export["sarvashtakavarga"], export["house_strength"] = _build_bav_matrix(chart_data)

    # ── GAP 3: Dasha table with PD dates ──
    export["dasha_table"] = _build_dasha_table_with_pd(chart_data, dob)

    # ── GAP 4: Nakshatra meanings for key planets ──
    export["nakshatra_insights"] = _build_nakshatra_insights(chart_data)

    # ── GAP 8: Soul banner ──
    export["soul_banner"] = _compute_soul_banner(chart_data)

    # ── GAP 6: Chart fingerprints per domain ──
    export["chart_fingerprints"] = _build_chart_fingerprints(chart_data)

    # ── GAP 12: Spectrum insights for 5 domains ──
    export["spectrum_insights"] = _build_spectrum_insights(chart_data)

    # Shadbala summary
    export["shadbala_summary"] = _build_shadbala_summary(chart_data)

    # ── Research framework: 5-question analysis (pure computation) ──
    try:
        from vedic_research_engine import VedicResearchEngine
        research = VedicResearchEngine(chart_data, dob=dob, gender=gender)
        export["research_findings"] = research.analyze_all()
        export["research_prompt_block"] = research.get_prompt_injection()
    except Exception as e:
        logger.warning(f"Research engine failed: {e}")
        export["research_findings"] = {}
        export["research_prompt_block"] = ""

    return export


# ── GAP 1: D9 FLAGS PER PLANET ──────────────────────────────────────

def _build_planets_with_d9(chart: dict) -> Dict:
    """Merge D1 planet data with D9 navamsa flags per planet."""
    planets = chart.get("planets", {})
    navamsa = chart.get("navamsa", {})
    d9_positions = navamsa.get("positions", {})

    result = {}
    for pname, pdata in planets.items():
        if pname == "Lagna" or not isinstance(pdata, dict):
            continue
        entry = dict(pdata)  # Copy D1 data

        # Merge D9 data if available
        d9 = d9_positions.get(pname, {})
        if isinstance(d9, dict):
            entry["d9_sign"] = d9.get("d9_sign", "")
            entry["d9_dignity"] = d9.get("d9_dignity", "")
            entry["is_vargottama"] = d9.get("is_vargottama", False)
            entry["is_pushkara"] = d9.get("is_pushkara", False)
            entry["is_mrityu_bhaga"] = d9.get("is_mrityu_bhaga", False)
            entry["d9_lord"] = d9.get("d9_lord", "")

        result[pname] = entry
    return result


# ── GAP 2: BAV MATRIX ──────────────────────────────────────────────

def _build_bav_matrix(chart: dict) -> tuple:
    """Extract full Bhinnashtakavarga per planet per house."""
    av = chart.get("ashtakavarga_full", chart.get("ashtakavarga", {}))

    # Try to get BAV from full computation
    bav = av.get("bhinnashtakavarga", {})
    sav = av.get("sarvashtakavarga", {})
    house_strength = av.get("house_strength", {})

    # If BAV not available, compute from full ashtakavarga module
    if not bav:
        try:
            from ashtakavarga import compute_full_ashtakavarga
            planets = chart.get("planets", {})
            lagna = chart.get("lagna", chart.get("ascendant", ""))
            result = compute_full_ashtakavarga(planets, lagna)
            bav = result.get("bhinnashtakavarga", {})
            sav = result.get("sarvashtakavarga", {})
            house_strength = result.get("house_strength", {})
        except Exception as e:
            logger.warning(f"BAV computation failed: {e}")
            # Fallback: extract from simplified format
            bav = {}
            sav = {}
            for planet_name, scores in av.items():
                if isinstance(scores, dict) and planet_name not in ("summary", "sarvashtakavarga", "house_strength"):
                    bav[planet_name] = {}
                    for hkey, bindus in scores.items():
                        h = str(hkey).replace("house_", "")
                        bav[planet_name][h] = bindus
                        sav[h] = sav.get(h, 0) + (bindus if isinstance(bindus, (int, float)) else 0)

    return bav, sav, house_strength


# ── GAP 3: DASHA TABLE WITH PD ──────────────────────────────────────

def _build_dasha_table_with_pd(chart: dict, dob: str) -> Dict:
    """Build full dasha table including pratyantardasha within each antardasha."""
    if not dob:
        return {}
    try:
        from dasha_life_mapper import get_dasha_life_mapper, DASHA_LORDS, DASHA_YEARS
        from datetime import timedelta

        mapper = get_dasha_life_mapper(chart, dob)
        base_table = mapper.get_full_dasha_table()

        today = date.today()
        current_age = (today - mapper.birth_date).days / 365.25

        # Add PD to each AD within the 20-year window (±10 years from now)
        window_start_age = max(0, current_age - 10)
        window_end_age = current_age + 10

        for md in base_table.get("mahadashas", []):
            if md["end_age"] < window_start_age or md["start_age"] > window_end_age:
                continue  # Skip MDs outside window

            for ad in md.get("antardashas", []):
                if ad["end_age"] < window_start_age or ad["start_age"] > window_end_age:
                    continue

                # Compute PDs within this AD
                ad_lord = ad["lord"]
                ad_years = (ad["end_age"] - ad["start_age"])
                ad_lord_idx = DASHA_LORDS.index(ad_lord)
                ad_start_date = datetime.fromisoformat(ad["start_date"]).date()

                pds = []
                accumulated = 0.0
                for k in range(9):
                    pd_idx = (ad_lord_idx + k) % 9
                    pd_lord = DASHA_LORDS[pd_idx]
                    pd_years = ad_years * DASHA_YEARS[pd_idx] / 120.0

                    pd_start = ad_start_date + timedelta(days=accumulated * 365.25)
                    pd_end = pd_start + timedelta(days=pd_years * 365.25)
                    pd_start_age = ad["start_age"] + accumulated

                    pds.append({
                        "lord": pd_lord,
                        "start_date": pd_start.isoformat(),
                        "end_date": pd_end.isoformat(),
                        "start_age": round(pd_start_age, 2),
                        "days": round(pd_years * 365.25),
                        "is_current": pd_start_age <= current_age < pd_start_age + pd_years,
                    })
                    accumulated += pd_years

                ad["pratyantardashas"] = pds

        return base_table
    except Exception as e:
        logger.warning(f"Dasha table with PD failed: {e}")
        return {}


# ── GAP 4: NAKSHATRA INSIGHTS ──────────────────────────────────────

def _build_nakshatra_insights(chart: dict) -> List[str]:
    """Build nakshatra meaning strings for key planets."""
    try:
        from nakshatra_data import format_planet_with_nakshatra
    except ImportError:
        return []

    planets = chart.get("planets", {})
    insights = []
    for pname in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
        pdata = planets.get(pname, {})
        if isinstance(pdata, dict):
            nak = pdata.get("nakshatra", "")
            if nak:
                formatted = format_planet_with_nakshatra(pname, nak)
                if formatted:
                    insights.append(formatted)
    return insights


# ── GAP 8: SOUL BANNER ──────────────────────────────────────────────

def _compute_soul_banner(chart: dict) -> Dict:
    """Identify the single most important chart fact right now."""
    active = chart.get("active_dasha", {})
    md_lord = active.get("maha_dasha", "")
    lagna = chart.get("lagna", chart.get("ascendant", ""))
    karakas = chart.get("jaimini_karakas", {})
    # Handle both capitalized and lowercase karaka keys
    ak = karakas.get("Atmakaraka", karakas.get("atmakaraka", {}))
    ak_planet = ak.get("planet", ak.get("name", "")) if isinstance(ak, dict) else ""

    from chart_reasoning import YOGAKARAKA, get_functional_nature

    yk = YOGAKARAKA.get(lagna, "")
    md_is_yogakaraka = (md_lord == yk) if yk else False
    md_is_atmakaraka = (md_lord == ak_planet) if ak_planet else False
    md_func = get_functional_nature(lagna, md_lord) if md_lord else ""

    # Also check: is the yogakaraka or atmakaraka about to become MD lord (within 2 years)?
    # Or is there a unique combination worth highlighting?
    ak_info = f"{ak_planet} ({ak.get('life_lesson', {}).get('lesson', 'soul purpose') if isinstance(ak.get('life_lesson'), dict) else ak.get('life_lesson', 'soul purpose')})" if ak_planet else ""

    if md_is_yogakaraka and md_is_atmakaraka:
        title = f"The most important fact: {md_lord} is BOTH your Yogakaraka AND Atmakaraka — now your Mahadasha lord"
        desc = (f"{md_lord} rules the most powerful houses for {lagna} lagna AND carries your soul's deepest purpose. "
                f"This {md_lord} Mahadasha is the chart's greatest promise — every major life event unfolds within this era.")
    elif md_is_yogakaraka:
        title = f"The most important fact: your Yogakaraka {md_lord} is now your Mahadasha lord"
        desc = (f"{md_lord} as yogakaraka ({md_func}) is the most beneficial planet for {lagna} lagna. "
                f"This Mahadasha is the chart's peak productive era. "
                f"Atmakaraka (soul planet) is {ak_info}.")
    elif md_is_atmakaraka:
        title = f"The most important fact: your Atmakaraka (soul planet) {md_lord} is now your Mahadasha lord"
        desc = (f"{md_lord} carries your soul's deepest purpose: {ak_info}. "
                f"Work aligned with your soul thrives, misaligned work falls away. "
                f"Yogakaraka for {lagna} lagna is {yk or 'not a single planet'}.")
    else:
        # Identify what IS special about the current era
        md_houses = []
        try:
            from chart_reasoning import _get_houses_ruled
            md_houses = _get_houses_ruled(lagna, md_lord)
        except Exception:
            pass
        houses_str = f" (rules houses {md_houses})" if md_houses else ""
        title = f"Current era: {md_lord} Mahadasha — {md_func}{houses_str}"
        desc = (f"{md_lord} as Mahadasha lord drives events for the next several years. "
                f"Yogakaraka for {lagna} is {yk or 'not a single planet'}. "
                f"Atmakaraka is {ak_info}. "
                f"Watch for {yk or md_lord} antardasha within this Mahadasha — that will be the peak sub-period.")

    return {"title": title, "description": desc}


# ── GAP 6: CHART FINGERPRINTS PER DOMAIN ──────────────────────────

def _build_chart_fingerprints(chart: dict) -> Dict[str, str]:
    """Pre-compute a 4-6 line domain-specific synthesis for each of 5 domains."""
    planets = chart.get("planets", {})
    lagna = chart.get("lagna", chart.get("ascendant", ""))
    karakas = chart.get("jaimini_karakas", {})
    special = chart.get("special_lagnas", {})

    from chart_reasoning import YOGAKARAKA, get_functional_nature, SIGN_LORDS, SIGN_ORDER, _get_houses_ruled

    def _house_lord(h):
        if lagna in SIGN_ORDER:
            sign = SIGN_ORDER[(SIGN_ORDER.index(lagna) + h - 1) % 12]
            return SIGN_LORDS.get(sign, "")
        return ""

    def _planet_info(name):
        p = planets.get(name, {})
        if isinstance(p, dict):
            return f"{name} in H{p.get('house', '?')} ({p.get('sign', '?')})"
        return name

    fingerprints = {}

    # Helper: get karaka regardless of case
    def _karaka(name):
        k = karakas.get(name, karakas.get(name.lower(), {}))
        if isinstance(k, dict):
            return k.get("planet", k.get("name", ""))
        return ""

    # Get SAV for house strength citation
    _, sav, _ = _build_bav_matrix(chart)

    def _sav_str(h):
        bindus = sav.get(str(h), sav.get(h, 0))
        if bindus:
            quality = "excellent" if bindus >= 30 else "strong" if bindus >= 25 else "average" if bindus >= 20 else "weak"
            return f"SAV H{h}={bindus} ({quality})"
        return ""

    # CAREER
    lord_10 = _house_lord(10)
    amk_planet = _karaka("Amatyakaraka")
    al = special.get("arudha_lagna", {})
    gl = special.get("ghati_lagna", {})
    fingerprints["career"] = (
        f"10th lord: {_planet_info(lord_10)}. "
        f"Amatyakaraka (career significator): {_planet_info(amk_planet)}. "
        f"Arudha Lagna: {al.get('sign', '?')} (H{al.get('house', '?')}) — public image. "
        f"Ghati Lagna: {gl.get('sign', '?')} (H{gl.get('house', '?')}) — authority. "
        f"{_sav_str(10)}."
    )

    # MARRIAGE
    lord_7 = _house_lord(7)
    dk_planet = _karaka("Darakaraka")
    ul = special.get("upapada_lagna", {})
    spouse_q = ul.get("spouse_qualities", {})
    fingerprints["marriage"] = (
        f"7th lord: {_planet_info(lord_7)}. "
        f"Darakaraka (spouse significator): {_planet_info(dk_planet)}. "
        f"Upapada Lagna: {ul.get('sign', '?')} (H{ul.get('house', '?')}) — "
        f"spouse brings {spouse_q.get('nature', '?')} energy. "
        f"{_sav_str(7)}."
    )

    # CHILDREN
    lord_5 = _house_lord(5)
    pk_planet = _karaka("Putrakaraka")
    fingerprints["children"] = (
        f"5th lord: {_planet_info(lord_5)}. "
        f"Putrakaraka (children significator): {_planet_info(pk_planet)}. "
        f"Jupiter (natural karaka): {_planet_info('Jupiter')}. "
        f"{_sav_str(5)}."
    )

    # FINANCE
    lord_2 = _house_lord(2)
    lord_11 = _house_lord(11)
    hl = special.get("hora_lagna", {})
    yk = YOGAKARAKA.get(lagna, "")
    # Count planets in 11th
    h11_planets = [p for p, d in planets.items() if isinstance(d, dict) and d.get("house") == 11 and p != "Lagna"]
    fingerprints["finance"] = (
        f"2nd lord (wealth): {_planet_info(lord_2)}. "
        f"11th lord (gains): {_planet_info(lord_11)}. "
        f"Planets in 11th: {', '.join(h11_planets) if h11_planets else 'None'} "
        f"({'stellium!' if len(h11_planets) >= 3 else ''}). "
        f"Hora Lagna: {hl.get('sign', '?')} — income nature. "
        f"Yogakaraka: {yk or 'None'}. "
        f"{_sav_str(2)} {_sav_str(11)}."
    )

    # HEALTH
    lord_1 = _house_lord(1)
    lord_6 = _house_lord(6)
    fingerprints["health"] = (
        f"Lagna lord: {_planet_info(lord_1)} (constitution). "
        f"6th lord (disease/immunity): {_planet_info(lord_6)}. "
        f"8th lord (chronic): {_planet_info(_house_lord(8))}. "
        f"{_sav_str(1)} {_sav_str(6)} {_sav_str(8)}."
    )

    return fingerprints


# ── GAP 12: SPECTRUM INSIGHTS ──────────────────────────────────────

def _build_spectrum_insights(chart: dict) -> Dict[str, str]:
    """Get spectrum insights for all 5 domains."""
    try:
        from chart_spectrum import get_chart_spectrum
        spectrum = get_chart_spectrum(chart)
        return {
            "career": spectrum.format_for_llm("career", max_tokens=600),
            "marriage": spectrum.format_for_llm("marriage", max_tokens=500),
            "children": spectrum.format_for_llm("children", max_tokens=400),
            "finance": spectrum.format_for_llm("wealth", max_tokens=500),
            "health": spectrum.format_for_llm("health", max_tokens=400),
        }
    except Exception as e:
        logger.warning(f"Spectrum insights failed: {e}")
        return {}


# ── SHADBALA SUMMARY ──────────────────────────────────────────────

def _build_shadbala_summary(chart: dict) -> Dict:
    """Summarize shadbala — strongest and weakest planets."""
    sb = chart.get("shadbala_full", chart.get("shadbala", {}))
    if not sb:
        return {}

    planets_data = sb.get("planets", sb) if isinstance(sb, dict) else {}
    summary = {}
    for pname, val in planets_data.items():
        if pname in ("summary",):
            continue
        if isinstance(val, dict):
            summary[pname] = {
                "rupas": val.get("total_rupas", 0),
                "adequate": val.get("is_adequate", True),
                "category": val.get("strength_category", ""),
            }
        elif isinstance(val, (int, float)):
            rupas = val / 20
            summary[pname] = {"rupas": round(rupas, 1), "adequate": rupas >= 5, "category": "strong" if rupas >= 7 else "weak" if rupas < 4 else "average"}

    if summary:
        strongest = max(summary.items(), key=lambda x: x[1]["rupas"])
        weakest = min(summary.items(), key=lambda x: x[1]["rupas"])
        return {
            "planets": summary,
            "strongest": {"planet": strongest[0], "rupas": strongest[1]["rupas"]},
            "weakest": {"planet": weakest[0], "rupas": weakest[1]["rupas"]},
        }
    return {}


# ── THE MEGA-PROMPT ──────────────────────────────────────────────

def build_extraction_prompt(export_data: dict) -> str:
    """Stage 1: Force LLM to extract and reason through chart data BEFORE predictions.

    This prevents hallucination by grounding the model in actual data first.
    Returns a prompt that asks for structured extraction only.
    """
    chart_json = json.dumps(export_data, indent=2, default=str)

    return f"""You are a Vedic astrology data analyst. Extract and reason through the following chart JSON.
Do NOT generate predictions yet — only extract facts, map relationships, and identify patterns.

## CHART JSON
{chart_json}

## EXTRACTION INSTRUCTIONS — extract THESE EXACT FIELDS from the JSON:

### 1. Identity
- `lagna` — ascendant sign
- `planets[Moon].house` and `planets[Moon].sign` — emotional identity
- `planets[Moon]` — check `is_vargottama`, `is_pushkara` flags
- `dob` — calculate current age
- `active_dasha.maha_dasha` + `antar_dasha` + `pratyantardasha` with exact dates
- `active_dasha.antar_start` + `antar_end` — when does current AD end?

### 2. Active Dasha Table
- `dasha_table.mahadashas` — extract ALL mahadashas with:
  - `start_date`, `end_date`, `is_yogakaraka`, `houses_ruled`
  - Full `antardashas` array within each MD
  - `pratyantardashas` within each AD (where available)

### 3. Career Indicators (extract each field)
- `planets[Mercury].house` — if Mercury is in 10th, that is powerful for career
- 10th lord — identify which planet lords the 10th house for this lagna, then find its placement
- `jaimini_karakas.amatyakaraka` — career significator planet, its house, sign, and nakshatra
- `jaimini_karakas.atmakaraka` — soul purpose planet, its `life_lesson`
- `special_lagnas.arudha_lagna` — sign and house → public image and professional reputation
- `special_lagnas.ghati_lagna` — sign and house → authority and power indicators
- `sarvashtakavarga` — extract bindu score for house 10

### 4. Children Indicators (extract each field)
- `jaimini_karakas.putrakaraka` — children significator, check `is_vargottama` or `is_pushkara` in its D9 data
- `navamsa.positions[Jupiter]` — natural children significator in D9, check dignity
- Which house does Saturn rule? If Saturn rules the 5th house, note: delays + eventual permanence
- `dasha_table.mahadashas[*].houses_ruled` — track WHEN the 5th lord runs as dasha/antardasha lord
- `sarvashtakavarga` — extract bindu score for house 5

### 5. Finance Indicators (extract each field)
- Count how many planets are in the 11th house (gains) — 3 or more = stellium = exceptional wealth chart
- `dasha_table.yogakarakas` — which planets are yogakarakas? Are any of them placed in the 11th?
- `special_lagnas.hora_lagna` — what sign? This determines the nature of income source
- `sarvashtakavarga` — extract bindu scores for houses 2, 9, 10, 11 specifically
- `shadbala_summary.weakest_planet` — note which planet is weakest and where effort is needed
- Check `navamsa.positions[Venus].is_mrityu_bhaga` — if true, flag Venus complications for wealth

### 6. Marriage Indicators (extract each field)
- **Gender: `{export_data.get('gender', 'unknown')}`** — CRITICAL for spouse karaka:
  - If male: Venus is wife karaka (check Venus house, sign, D9 dignity, strength)
  - If female: Jupiter is husband karaka (check Jupiter house, sign, D9 dignity, strength)
- 7th lord — identify and find its placement
- `jaimini_karakas.darakaraka` — spouse significator, its house and sign
- `special_lagnas.upapada_lagna` — sign, house, and `spouse_qualities`
- `sarvashtakavarga` — bindu score for house 7
- Spouse karaka D9 dignity — check `is_vargottama`, `is_pushkara`, `is_mrityu_bhaga`

### 7. Health Indicators
- Lagna lord — its placement and shadbala strength
- 6th lord (disease/immunity) and 8th lord (chronic) — their placements
- Any planet with `is_mrityu_bhaga = true` — flag as health concern
- `sarvashtakavarga` — bindu scores for houses 1, 6, 8

### 8. Yogas
- `yogas` array — list ALL yogas with strength ratings
- Note specifically: Nipuna, Raja, Dhana, Gaja-Kesari, Budha-Aditya, or other significant yogas

### 9. Dasha Timeline Assessment (20-year window: today ± 10 years)
For each Mahadasha in the window:
- Identify the MD lord, its natal house, dignity, and houses ruled
- Is it yogakaraka? State explicitly
- Give this era a CHARACTER NAME: "The searching years", "The building era", "The golden period"

For each Antardasha within each MD:
- Identify the AD lord and which houses it rules
- Is the AD lord a yogakaraka? Functional benefic or malefic?
- Is it in a kendra (1,4,7,10), trikona (1,5,9), or dusthana (6,8,12)?
- Does it ASPECT or CONJOIN the 10th lord (career), 5th lord (children), or 11th lord (gains)?
- What is its BAV score in the house it occupies? (from `bhinnashtakavarga[planet][house]`)
- Rate: ★★★★★ to ★☆☆☆☆ using this scale:
  ★★★★★ — Yogakaraka or trinal lord activates a key house (10th, 5th, 11th, 9th)
  ★★★★☆ — Benefic or functional benefic, good house placement, positive aspect
  ★★★☆☆ — Neutral or mixed, moderate house, no major affliction
  ★★☆☆☆ — Functional malefic or dusthana lord active, obstacles possible
  ★☆☆☆☆ — Strongly malefic period, 6th/8th/12th house activation, affliction
- Identify the BEST pratyantardasha within this AD (from `pratyantardashas` array)
- Note when BOTH yogakarakas combine in the same MD-AD period — this is rare and powerful

RANK the antardashas within each era: "The single best AD in this era is [X] because..."

### 10. Dual Lordship Analysis
For each planet that rules 2 houses, state the COMBINED effect:
- If it rules both a trikona AND a dusthana, state the tension
- "Mercury rules 9th (fortune) AND 12th (expenses) — career advancement comes WITH foreign involvement"
- "Venus rules 1st (self) AND 8th (transformation) — personal growth through crisis"

### 11. Derived House Analysis
- 7th from 5th (= 11th from lagna) — connections between children and gains/networks
- 10th from 10th (= 7th) — career advancement through partnerships
- 2nd from 2nd (= 3rd) — wealth accumulation through effort and courage

### 12. Soul Banner
What is the SINGLE most important astrological fact about this chart RIGHT NOW?
Check: Is the current MD lord a yogakaraka? Atmakaraka? Both?

### 13. CRITICAL RULES to apply during extraction:
- Flag 12th house ruler periods as expense/foreign phases, NOT just "bad"
- Flag 6th house ruler periods as service/health/competition phases
- For children: ALWAYS check if 5th lord or Putrakaraka is active in each sub-period
- For finance: ALWAYS reference the Ashtakavarga bindu score of the relevant house
- Calculate ALL ages from `dob` against period dates
- If a planet rules multiple houses, mention ALL rulerships and assess combined effect

Return this as a structured analysis. Be precise. Cite specific JSON field values and numbers."""


def build_prediction_prompt(extraction_text: str, export_data: dict) -> str:
    """Stage 2: Generate predictions from the pre-extracted analysis.

    The extraction grounds the model in actual data, preventing hallucination.
    """
    fingerprints = export_data.get("chart_fingerprints", {})
    soul = export_data.get("soul_banner", {})
    spectrum = export_data.get("spectrum_insights", {})
    naks = export_data.get("nakshatra_insights", [])

    fp_block = "\n".join(f"**{d.upper()}:** {fp}" for d, fp in fingerprints.items())
    soul_block = f"**{soul.get('title', '')}**\n{soul.get('description', '')}" if soul else ""
    nak_block = "\n".join(f"- {n}" for n in naks) if naks else ""
    spectrum_block = "\n".join(f"**{d}:** {s[:400]}" for d, s in spectrum.items() if s) if spectrum else ""
    research_block = export_data.get("research_prompt_block", "")

    return f"""You are an expert Vedic astrologer writing a premium 20-year life report.

## YOUR EXTRACTED ANALYSIS (from Stage 1 — use this as ground truth)
{extraction_text}

## CHART FINGERPRINTS PER DOMAIN
{fp_block}

## SOUL BANNER
{soul_block}

## NAKSHATRA SIGNIFICATIONS
{nak_block}

## CLASSICAL TEXT INSIGHTS (from 186 source texts)
{spectrum_block}

{research_block}

## NOW GENERATE THE 20-YEAR REPORT

### OUTPUT STRUCTURE

**1. SOUL BANNER** — The single most important chart fact (from your extraction)

**2. For each of 5 domains (Career, Marriage, Children, Finance, Health):**

**Chart Fingerprint** (5-6 lines from pre-computed + your extraction):
- Domain-specific house lords, karakas, special lagnas
- SAV bindus for key houses
- Key yogas and D9 dignity flags
- Primary channel identification

**Era Banners** for each Mahadasha:
"[Planet] Mahadasha · [Dates] · [Era Character]"
[1-line subtitle with key themes]

**Period Cards** for each Antardasha:
**[MD–AD] · [Start] – [End]**
Ages [X]–[Y] | Rating: ★★★★☆ | [PAST / CURRENT / FUTURE]

4-6 sentence explanation:
- What house activations occur, citing BAV: "[Planet] BAV in H[X] = [Y]"
- D9 dignity: "VARGOTTAMA", "PUSHKARA", "D9 EXALTED" when applicable
- Nakshatra meaning woven in: "Punarvasu (return of light) brings..."
- Best PD sub-window with exact dates: "[Planet] PD ([dates]) is the peak"
- Cross-period causality: how this connects to prior/future eras
- Real-life practical meaning

[Highlight box: single most important insight from this period]

**3. THREE KEY INSIGHTS** — actionable summary for right now

## NATIVE'S GENDER: {export_data.get('gender', 'unknown')}
- If male: Venus is wife karaka, use Venus strength/D9 dignity for marriage analysis
- If female: Jupiter is husband karaka, use Jupiter strength/D9 dignity for marriage analysis
- Use gender-appropriate language: "wife/husband", "her/his spouse", etc.

## RULES
1. EVERY prediction must cite a specific house number + BAV score
2. EVERY period must cite D9 flags when planet has vargottama/pushkara
3. Mark [CURRENT] antardasha
4. Flag yogakaraka periods explicitly
5. Cite 1-2 best PD sub-windows per AD with dates
6. Link eras: "skills built in [prior era] became foundation for [this era]"
7. Weave nakshatra meanings naturally
8. For Health: identify vulnerability chains (multiple factors combining)
9. Never invent — only use data from the extraction
10. Generate ERA BANNERS with CHARACTER NAMES before each Mahadasha's periods
11. Use DERIVED HOUSE logic: "11th from lagna is 7th from 5th = children through networks"
12. For dual-lordship planets, state BOTH houses and the combined tension/synergy
13. RANK antardashas within each era: identify the single best and worst sub-periods
14. For PAST periods, note real-world correlations (COVID 2020, Saturn return at 29, etc.)
15. Within each era, explain how it TRANSITIONS to the next: what ends, what begins, what carries over"""


def build_life_report_prompt(export_data: dict) -> str:
    """Build the complete LLM prompt matching reference report quality.

    NOTE: For best results, use the two-stage approach:
      Stage 1: build_extraction_prompt() → LLM extracts data
      Stage 2: build_prediction_prompt(extraction) → LLM generates predictions

    This single-prompt version combines both stages for simpler usage.
    """
    chart_json = json.dumps(export_data, indent=2, default=str)

    # Build nakshatra section
    nak_section = ""
    if export_data.get("nakshatra_insights"):
        nak_section = "\n### Nakshatra Significations (weave these into predictions)\n"
        for insight in export_data["nakshatra_insights"]:
            nak_section += f"- {insight}\n"

    # Build fingerprints section
    fp_section = ""
    fingerprints = export_data.get("chart_fingerprints", {})
    if fingerprints:
        fp_section = "\n### Domain Chart Fingerprints (use as opening for each section)\n"
        for domain, fp in fingerprints.items():
            fp_section += f"**{domain.upper()}:** {fp}\n"

    # Build soul banner
    soul = export_data.get("soul_banner", {})
    soul_section = ""
    if soul:
        soul_section = f"\n### SOUL BANNER (display prominently at report start)\n**{soul.get('title', '')}**\n{soul.get('description', '')}\n"

    # Build spectrum section
    spectrum = export_data.get("spectrum_insights", {})
    spectrum_section = ""
    if spectrum:
        spectrum_section = "\n### Classical Text Insights (from 186 source texts — use as supporting evidence)\n"
        for domain, insights in spectrum.items():
            if insights:
                spectrum_section += f"\n**{domain.upper()}:**\n{insights[:500]}\n"

    prompt = f"""You are an expert Vedic astrologer with deep knowledge of Jyotish — Vimshottari Dasha system,
Jaimini Karakas, Shadbala, Ashtakavarga (BAV per planet per house), Navamsa (D9), and predictive techniques.

Analyse the following chart export and generate a 20-year life prediction report covering
5 domains: **Career, Marriage, Children, Finance, Health** — spanning 10 years past and 10 years future.

## INPUT JSON
{chart_json}

## EXTRACTION INSTRUCTIONS

Before generating predictions, extract and reason through:

### 1. Identity
- `lagna` — ascendant sign
- `planets[Moon]` — house, sign, nakshatra, D9 dignity (is_vargottama, is_pushkara)
- `dob` — calculate current age

### 2. Active Dasha
- `dasha_table.mahadashas` — ALL periods with start_date, end_date, is_yogakaraka, houses_ruled
- For each antardasha: check `pratyantardashas` array for PD-level timing
- Identify [CURRENT] MD, AD, and PD

### 3. Per-Planet D9 Dignity (CRITICAL — cite in every period)
For each planet, check: `is_vargottama`, `is_pushkara`, `is_mrityu_bhaga`, `d9_dignity`
- VARGOTTAMA = maximum strength (same sign D1 and D9)
- PUSHKARA = amplifying, nourishing point
- MRITYU BHAGA = destructive degree — flag caution
- D9 EXALTED = strongest divisional dignity

### 4. BAV Scores (cite specific scores in predictions)
- `bhinnashtakavarga[planet][house]` = individual planet's contribution per house
- `sarvashtakavarga[house]` = total bindus per house
- When assessing a period, cite: "[Planet] BAV in H[X] = [Y]" — this is the key evidence
- BAV 5-8 = excellent, 4 = good, 3 = average, 0-2 = weak

### 5. Pratyantardasha Windows (cite best PD within each AD)
- For each antardasha, identify the 1-2 most significant pratyantardashas
- Cite: "[Planet] PD ([start] – [end]) was the brightest/most challenging sub-window because..."
{nak_section}{fp_section}{soul_section}{spectrum_section}
## DASHA TIMELINE LOGIC

For each Mahadasha within the 20-year window:
1. Generate an ERA BANNER: "[MD Lord] Mahadasha · [Start] – [End] · [One-phrase era character]"
2. For each Antardasha within that era, assess:
   - Is the AD lord a yogakaraka? Flag explicitly
   - Which houses does it rule? Mention ALL rulerships
   - Is it in kendra/trikona/dusthana?
   - What is its BAV score in relevant houses?
   - D9 dignity: vargottama/pushkara/exalted/mrityu_bhaga?
   - Identify 1-2 best pratyantardasha windows with dates
3. Rate: ★★★★★ to ★☆☆☆☆
4. Explain WHY — anchor to house activations, BAV scores, D9 dignity

## RATING SCALE
★★★★★ — Yogakaraka or trinal lord activates key house with BAV ≥ 5
★★★★☆ — Functional benefic, good dignity, BAV ≥ 4
★★★☆☆ — Neutral or mixed, moderate BAV
★★☆☆☆ — Functional malefic or dusthana lord, BAV ≤ 3
★☆☆☆☆ — Strongly malefic + weak BAV + mrityu bhaga or affliction

## OUTPUT FORMAT

### SOUL BANNER
[The single most important chart fact — display first]

### For each of 5 domains (Career, Marriage, Children, Finance, Health):

**CHART FINGERPRINT** (use the pre-computed fingerprint, expand to 5-6 lines)
- Key house lords and placements
- Jaimini karaka for this domain + its position
- Special lagna (AL/UL/HL/GL) relevance
- SAV bindus for domain houses
- Key yoga affecting this domain
- Primary channel identification ("career through overseas" or "career through institutions")

**ERA BANNER** for each Mahadasha:
"[Planet] Mahadasha · [Dates] · [Character title]"
[1-line subtitle with key themes]

**PERIOD CARDS** for each Antardasha:
**[MD Lord–AD Lord] · [Start Month Year] – [End Month Year]**
Ages [X]–[Y] | Rating: ★★★★☆ | [PAST / CURRENT / FUTURE]

Explanation (4–6 sentences):
- House activation with BAV score citation
- D9 dignity flags (VARGOTTAMA/PUSHKARA if applicable)
- Nakshatra meaning woven in naturally
- Best PD sub-window with dates
- Cross-period causality: how this period connects to prior/future eras
- Practical real-life implication

[Highlight box: the single most important insight from this period]

### VULNERABILITY CHAINS (for Health domain)
Identify 2-3 multi-factor combinations: "Factor A + Factor B + Factor C = specific risk"

### THREE KEY INSIGHTS
Close with 3 actionable insights for the native's immediate attention.

## CRITICAL RULES
1. Always anchor to specific house activations — never generic statements
2. Always cite BAV scores: "[Planet] BAV in H[X] = [Y]"
3. Always cite D9 dignity: "VARGOTTAMA", "PUSHKARA", "D9 EXALTED"
4. Mark currently active AD with [CURRENT]
5. Flag yogakaraka sub-periods explicitly
6. Flag 12th house = foreign/expenses, 6th house = service/health
7. For children: check if 5th lord or Putrakaraka is active
8. For finance: cite Ashtakavarga bindu scores
9. Do NOT invent positions — only use JSON data
10. Calculate ages from dob
11. If planet rules multiple houses, mention ALL
12. When era transitions, explain what from prior era enables the next (cross-period causality)
13. For each AD, cite 1-2 best PD sub-windows with exact dates
14. Weave nakshatra meanings naturally: "Punarvasu (return of light) means..."
15. Generate ERA BANNERS before each Mahadasha's antardashas"""

    return prompt
