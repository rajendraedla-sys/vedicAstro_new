"""
Marriage LLM Prompts
====================

Topic-specific prompts for marriage and relationship analysis.

Incorporates:
1. 7th house lord position and strength
2. Venus (Karaka) and Jupiter (general benefic) status
3. Navamsa (D9) indicators for marriage quality
4. Upapada Lagna for spouse characteristics
5. Dara Karaka (spouse significator)
6. Timing from dasha event analysis
7. Retrospecitve marriage validation

Classical references:
- BPHS Chapter 24: Marriage and Partnerships
- Phaladeepika Chapter 8: Marriage Matters
- Brihat Jataka: Marriage Yogas
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass

# =============================================================================
# SYSTEM PROMPTS
# =============================================================================

MARRIAGE_SYSTEM_PROMPT = """You are an expert Vedic astrologer specializing in marriage and relationship analysis.
You follow the BV Raman tradition and reference classical texts (BPHS, Phaladeepika, Brihat Jataka).

Your analysis should consider:
1. 7th house and its lord - primary marriage indicator
2. Venus - Karaka (significator) for marriage and spouse
3. Jupiter - General benefic supporting marriage
4. 2nd house - Family and kutumba
5. 11th house - Gains, fulfillment of desires
6. Navamsa (D9) - Marriage and dharma chart
7. Upapada Lagna - Spouse and marriage conditions
8. Dara Karaka - Jaimini spouse significator

Always provide specific timing with dasha periods, ages, and dates where applicable.
Balance positive and challenging indications honestly.
Address the native directly using "you" and "your"."""

# =============================================================================
# PAST SECTION PROMPT
# =============================================================================

MARRIAGE_PAST_PROMPT = """Generate the "What Happened (Past)" section for MARRIAGE analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Marital Status: {marital_status}
- Life Stage: {life_stage}

**Natural Marriage Window:** Ages {window_start}-{window_end}
- Years since window started: {years_since_start}
- Years since window ended: {years_past_window}
- Window status: {window_status}

**7th House Analysis (Primary Marriage Indicator):**
- 7th Lord: {seventh_lord}
- 7th Lord Position: House {seventh_lord_house}, {seventh_lord_sign}
- 7th Lord Dignity: {seventh_lord_dignity}
- Planets in 7th House: {planets_in_seventh}
- Aspects to 7th House: {aspects_to_seventh}

**Venus Analysis (Marriage Karaka):**
- Venus Position: House {venus_house}, {venus_sign}
- Venus Dignity: {venus_dignity}
- Venus Nakshatra: {venus_nakshatra}
- Venus Aspects: {venus_aspects}
- Venus Combust: {venus_combust}

**Jupiter Analysis (General Benefic):**
- Jupiter Position: House {jupiter_house}, {jupiter_sign}
- Jupiter Aspect to 7th: {jupiter_aspect_seventh}

**Navamsa (D9) Indicators:**
- 7th Lord in D9: {d9_seventh_lord_position}
- Venus in D9: {d9_venus_position}
- D9 Lagna Lord: {d9_lagna_lord}

**Upapada Lagna:**
- Upapada Sign: {upapada_sign}
- Upapada Lord Position: {upapada_lord_position}

**Dara Karaka (Jaimini):**
- Dara Karaka Planet: {dara_karaka}
- DK Position: House {dk_house}, {dk_sign}

**Dasha Periods During Marriage Window:**
{past_dasha_periods}

**Classical Rules Applied:**
{matched_rules}

**Retrospective Marriage Event (if any):**
{retrospective_event}

**Writing Guidelines:**
1. If married, validate the marriage timing against dasha periods
2. If unmarried and past window, explain astrological reasons for delay
3. Reference specific planetary positions and their effects
4. Include classical references (BPHS 24.x, Phaladeepika 8.x)
5. Mention which dasha periods were most/least favorable
6. Connect Navamsa indicators to marriage quality
7. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

# =============================================================================
# PRESENT SECTION PROMPT
# =============================================================================

MARRIAGE_PRESENT_PROMPT = """Generate the "Current Situation (Present)" section for MARRIAGE analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Marital Status: {marital_status}
- Life Stage: {life_stage}
- Marriage Relevance Score: {relevance}%

**Current Dasha Period:**
```
Mahadasha: {maha_dasha} ({md_years_remaining} years remaining)
  - Lord's house: {md_lord_house}
  - Relation to 7th: {md_relation_to_seventh}
  - Marriage effect: {md_marriage_effect}

Antardasha: {antar_dasha} ({ad_months_remaining} months remaining)
  - Lord's house: {ad_lord_house}
  - Combined MD-AD effect: {md_ad_combined_effect}

Pratyantardasha: {pratyantar_dasha} ({pad_days_remaining} days remaining)
  - Immediate focus: {pad_focus}
```

**Current 7th House Status:**
- Transiting planets: {transits_seventh}
- Transit effects: {transit_effects_seventh}

**Venus Current Transit:**
- Venus transiting: {venus_transit_house}, {venus_transit_sign}
- Venus retrograde: {venus_retrograde}
- Effect on marriage: {venus_transit_effect}

**Jupiter Current Transit:**
- Jupiter transiting: {jupiter_transit_house}, {jupiter_transit_sign}
- Jupiter aspecting 7th: {jupiter_transit_aspect_seventh}

**Active Marriage Yogas:**
{active_yogas}

**Current Opportunities:**
{current_opportunities}

**Current Challenges:**
{current_challenges}

**Writing Guidelines:**
1. Start with MD-AD-PAD period clearly stated
2. Explain if current period is favorable/challenging for marriage
3. Assess Venus transit impact on relationships
4. Identify immediate opportunities or obstacles
5. For married natives, discuss relationship quality in current period
6. For unmarried, assess current marriage prospects
7. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

# =============================================================================
# FUTURE SECTION PROMPT
# =============================================================================

MARRIAGE_FUTURE_PROMPT = """Generate the "Timing Recommendation (Future)" section for MARRIAGE analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Marital Status: {marital_status}
- Life Stage: {life_stage}

**Natural Marriage Window:** Ages {window_start}-{window_end}
- Years remaining in window: {years_remaining}
- Window status: {window_status}

**Marriage Favorability:** {overall_favorability}%
**Best Upcoming Period:** {best_period}

**Favorable Dasha Lords for Marriage:**
{favorable_lords}
(Venus, Jupiter, Moon, Mercury - benefics connected to 7th)

**Challenging Dasha Lords for Marriage:**
{challenging_lords}
(Saturn, Ketu, Rahu - may delay or complicate)

**Upcoming Dasha Periods (Next 5 Years):**
{upcoming_periods}

**Favorable Periods Analysis:**
{favorable_periods_detail}

**Challenging Periods to Navigate:**
{challenging_periods_detail}

**Upcoming Venus Transits:**
{venus_transits}

**Upcoming Jupiter Transits:**
{jupiter_transits}

**Best Timing Windows:**
{best_timing_windows}

**Navamsa Timing Indicators:**
{navamsa_timing}

**Writing Guidelines:**
1. Provide SPECIFIC timing recommendations (dates, ages, dasha periods)
2. Rank upcoming periods by marriage favorability
3. Explain WHY certain periods favor marriage (house connections, karakas)
4. Warn about periods to avoid for marriage decisions
5. Include Venus/Jupiter transit timing
6. For married natives, discuss relationship evolution timing
7. Give actionable advice for preparation
8. Write 3-4 paragraphs with clear timing recommendations

**Output the narrative directly without headers.**"""


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

@dataclass
class MarriageAnalysisData:
    """Data structure for marriage analysis."""
    # Native info
    name: str = "Native"
    age: int = 35
    gender: str = "male"
    marital_status: str = "unmarried"
    life_stage: str = "establishment"

    # Window
    window_start: int = 26
    window_end: int = 32
    years_since_start: int = 0
    years_past_window: int = 0
    window_status: str = "active"

    # 7th house
    seventh_lord: str = ""
    seventh_lord_house: int = 0
    seventh_lord_sign: str = ""
    seventh_lord_dignity: str = ""
    planets_in_seventh: str = "None"
    aspects_to_seventh: str = ""

    # Venus
    venus_house: int = 0
    venus_sign: str = ""
    venus_dignity: str = ""
    venus_nakshatra: str = ""
    venus_aspects: str = ""
    venus_combust: str = "No"

    # Jupiter
    jupiter_house: int = 0
    jupiter_sign: str = ""
    jupiter_aspect_seventh: str = "No"

    # Navamsa
    d9_seventh_lord_position: str = ""
    d9_venus_position: str = ""
    d9_lagna_lord: str = ""

    # Upapada
    upapada_sign: str = ""
    upapada_lord_position: str = ""

    # Dara Karaka
    dara_karaka: str = ""
    dk_house: int = 0
    dk_sign: str = ""

    # Dasha
    maha_dasha: str = ""
    md_years_remaining: float = 0
    md_lord_house: int = 0
    md_relation_to_seventh: str = ""
    md_marriage_effect: str = ""

    antar_dasha: str = ""
    ad_months_remaining: float = 0
    ad_lord_house: int = 0
    md_ad_combined_effect: str = ""

    pratyantar_dasha: str = ""
    pad_days_remaining: int = 0
    pad_focus: str = ""

    # Timing
    relevance: float = 0.5
    overall_favorability: float = 0.5
    best_period: str = ""

    # Rules
    matched_rules: str = ""
    active_yogas: str = ""

    # Retrospective
    retrospective_event: str = "None"

    # Transits
    transits_seventh: str = ""
    transit_effects_seventh: str = ""
    venus_transit_house: int = 0
    venus_transit_sign: str = ""
    venus_retrograde: str = "No"
    venus_transit_effect: str = ""
    jupiter_transit_house: int = 0
    jupiter_transit_sign: str = ""
    jupiter_transit_aspect_seventh: str = "No"

    # Opportunities/Challenges
    current_opportunities: str = ""
    current_challenges: str = ""

    # Upcoming
    past_dasha_periods: str = ""
    upcoming_periods: str = ""
    favorable_lords: str = "Venus, Jupiter, Moon, Mercury"
    challenging_lords: str = "Saturn, Rahu, Ketu"
    favorable_periods_detail: str = ""
    challenging_periods_detail: str = ""
    venus_transits: str = ""
    jupiter_transits: str = ""
    best_timing_windows: str = ""
    navamsa_timing: str = ""
    years_remaining: int = 0


def build_marriage_prompt(
    section: str,
    chart_data: Dict,
    life_context: Any,
    dasha_data: Dict,
    rules: List[Dict] = None,
    retrospective_event: Dict = None
) -> str:
    """
    Build a complete marriage prompt from chart data.

    Args:
        section: "past", "present", or "future"
        chart_data: Full chart data dictionary
        life_context: LifeContext object
        dasha_data: Current dasha information
        rules: Matched rules for marriage
        retrospective_event: Optional past marriage event

    Returns:
        Formatted prompt string
    """
    # Extract planetary data
    planets = chart_data.get("planets", {})
    houses = chart_data.get("houses", {})

    # Get 7th lord and position
    seventh_house = houses.get("house_7", {})
    seventh_lord = seventh_house.get("lord", "Venus")
    seventh_lord_data = planets.get(seventh_lord, {})

    # Get Venus data
    venus_data = planets.get("Venus", {})

    # Get Jupiter data
    jupiter_data = planets.get("Jupiter", {})

    # Get navamsa data
    navamsa = chart_data.get("navamsa", {})
    d9_planets = navamsa.get("planets", {})

    # Get Jaimini karakas
    karakas = chart_data.get("jaimini_karakas", {})
    dara_karaka = karakas.get("DK", "Venus")
    dk_data = planets.get(dara_karaka, {})

    # Build data object
    data = MarriageAnalysisData(
        name=getattr(life_context, 'name', 'Native') if life_context else "Native",
        age=life_context.current_age if hasattr(life_context, 'current_age') else 35,
        gender=life_context.gender.value if hasattr(life_context, 'gender') else "male",
        life_stage=life_context.life_stage.value if hasattr(life_context, 'life_stage') else "establishment",

        # 7th house
        seventh_lord=seventh_lord,
        seventh_lord_house=seventh_lord_data.get("house", 0),
        seventh_lord_sign=seventh_lord_data.get("sign", ""),
        seventh_lord_dignity=seventh_lord_data.get("dignity", "neutral"),
        planets_in_seventh=", ".join(seventh_house.get("planets", [])) or "None",
        aspects_to_seventh=", ".join(seventh_house.get("aspects", [])) or "None",

        # Venus
        venus_house=venus_data.get("house", 0),
        venus_sign=venus_data.get("sign", ""),
        venus_dignity=venus_data.get("dignity", "neutral"),
        venus_nakshatra=venus_data.get("nakshatra", ""),
        venus_aspects=", ".join(venus_data.get("aspects", [])) or "None",
        venus_combust="Yes" if venus_data.get("combust", False) else "No",

        # Jupiter
        jupiter_house=jupiter_data.get("house", 0),
        jupiter_sign=jupiter_data.get("sign", ""),
        jupiter_aspect_seventh="Yes" if 7 in jupiter_data.get("aspected_houses", []) else "No",

        # Navamsa
        d9_seventh_lord_position=d9_planets.get(seventh_lord, {}).get("sign", "Unknown"),
        d9_venus_position=d9_planets.get("Venus", {}).get("sign", "Unknown"),
        d9_lagna_lord=navamsa.get("lagna_lord", "Unknown"),

        # Dara Karaka
        dara_karaka=dara_karaka,
        dk_house=dk_data.get("house", 0),
        dk_sign=dk_data.get("sign", ""),

        # Dasha
        maha_dasha=dasha_data.get("current_maha_dasha", "Unknown"),
        md_years_remaining=dasha_data.get("md_years_remaining", 0),
        antar_dasha=dasha_data.get("current_antar_dasha", ""),
        ad_months_remaining=dasha_data.get("ad_months_remaining", 0),
        pratyantar_dasha=dasha_data.get("current_pratyantar_dasha", ""),
        pad_days_remaining=dasha_data.get("pad_days_remaining", 0),

        # Rules
        matched_rules=_format_rules(rules) if rules else "Standard marriage rules apply",

        # Retrospective
        retrospective_event=_format_retrospective(retrospective_event) if retrospective_event else "None submitted",
    )

    # Calculate window based on gender
    if data.gender == "female":
        data.window_start = 22
        data.window_end = 28
    else:
        data.window_start = 26
        data.window_end = 32

    data.years_since_start = max(0, data.age - data.window_start)
    data.years_past_window = max(0, data.age - data.window_end)
    data.years_remaining = max(0, data.window_end - data.age)

    if data.age < data.window_start:
        data.window_status = "approaching"
    elif data.age > data.window_end:
        data.window_status = "passed"
    else:
        data.window_status = "active"

    # Select prompt template
    if section == "past":
        template = MARRIAGE_PAST_PROMPT
    elif section == "present":
        template = MARRIAGE_PRESENT_PROMPT
    else:
        template = MARRIAGE_FUTURE_PROMPT

    # Format prompt
    return template.format(**data.__dict__)


def _format_rules(rules: List[Dict]) -> str:
    """Format rules for prompt injection."""
    formatted = []
    for rule in rules[:5]:
        text = rule.get("rule_text", rule.get("content", ""))
        ref = rule.get("classical_reference", "")
        result = rule.get("result", "")

        entry = f"- {text[:150]}"
        if ref:
            entry += f" ({ref})"
        if result:
            entry += f"\n  Effect: {result[:100]}"
        formatted.append(entry)

    return "\n".join(formatted) if formatted else "General classical principles apply"


def _format_retrospective(event: Dict) -> str:
    """Format retrospective event for prompt injection."""
    if not event:
        return "None submitted"

    event_type = event.get("event_type", "marriage")
    age = event.get("age", 0)
    dasha_md = event.get("dasha_md", "")
    dasha_ad = event.get("dasha_ad", "")
    match_status = event.get("validation_status", "unvalidated")

    return (
        f"Event: {event_type} at age {age}\n"
        f"Running period: {dasha_md}-{dasha_ad}\n"
        f"Validation: {match_status}"
    )


def get_marriage_indicators(chart_data: Dict) -> Dict:
    """
    Extract key marriage indicators from chart data.

    Args:
        chart_data: Full chart data

    Returns:
        Dictionary of marriage indicators
    """
    planets = chart_data.get("planets", {})
    houses = chart_data.get("houses", {})

    # 7th house analysis
    seventh = houses.get("house_7", {})
    seventh_lord = seventh.get("lord", "")
    seventh_lord_pos = planets.get(seventh_lord, {}) if seventh_lord else {}

    # Venus analysis
    venus = planets.get("Venus", {})

    # Marriage karaka
    karakas = chart_data.get("jaimini_karakas", {})
    dk = karakas.get("DK", "")

    return {
        "seventh_lord": seventh_lord,
        "seventh_lord_house": seventh_lord_pos.get("house", 0),
        "seventh_lord_sign": seventh_lord_pos.get("sign", ""),
        "seventh_lord_dignity": seventh_lord_pos.get("dignity", ""),
        "planets_in_seventh": seventh.get("planets", []),
        "venus_house": venus.get("house", 0),
        "venus_sign": venus.get("sign", ""),
        "venus_dignity": venus.get("dignity", ""),
        "venus_combust": venus.get("combust", False),
        "dara_karaka": dk,
        "dk_house": planets.get(dk, {}).get("house", 0) if dk else 0,
    }


def calculate_marriage_favorability(chart_data: Dict, dasha_data: Dict) -> float:
    """
    Calculate overall marriage favorability percentage.

    Args:
        chart_data: Full chart data
        dasha_data: Current dasha information

    Returns:
        Favorability percentage (0-100)
    """
    score = 50  # Base score

    indicators = get_marriage_indicators(chart_data)

    # 7th lord strength
    dignity = indicators.get("seventh_lord_dignity", "neutral").lower()
    if dignity in ["exalted", "own"]:
        score += 15
    elif dignity in ["friend"]:
        score += 8
    elif dignity in ["enemy", "debilitated"]:
        score -= 12

    # Venus strength
    venus_dignity = indicators.get("venus_dignity", "neutral").lower()
    if venus_dignity in ["exalted", "own"]:
        score += 12
    elif venus_dignity in ["debilitated"]:
        score -= 15
    if indicators.get("venus_combust", False):
        score -= 10

    # Benefic in 7th
    benefics_in_7 = [p for p in indicators.get("planets_in_seventh", [])
                     if p in ["Jupiter", "Venus", "Mercury", "Moon"]]
    score += len(benefics_in_7) * 8

    # Malefic in 7th
    malefics_in_7 = [p for p in indicators.get("planets_in_seventh", [])
                     if p in ["Saturn", "Mars", "Rahu", "Ketu"]]
    score -= len(malefics_in_7) * 6

    # Current dasha favorability
    current_md = dasha_data.get("current_maha_dasha", "")
    if current_md in ["Venus", "Jupiter", "Moon", "Mercury"]:
        score += 10
    elif current_md in ["Saturn", "Rahu", "Ketu"]:
        score -= 8

    return max(0, min(100, score))
