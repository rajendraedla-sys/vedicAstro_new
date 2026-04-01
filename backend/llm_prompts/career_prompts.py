"""
Career LLM Prompts
==================

Topic-specific prompts for career and profession analysis.

Incorporates:
1. 10th house lord position and strength (Karma Bhava)
2. Sun (natural karaka for authority/government) status
3. Saturn (karaka for work/labor) status
4. Amatya Karaka (Jaimini profession significator)
5. 6th house (daily work, service) analysis
6. Dasamsa (D10) chart indicators
7. Professional timing from dasha analysis

Classical references:
- BPHS Chapter 25: Karma Bhava (10th House)
- Phaladeepika Chapter 9: Livelihood
- Jaimini Sutras: Amatya Karaka
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass

# =============================================================================
# SYSTEM PROMPTS
# =============================================================================

CAREER_SYSTEM_PROMPT = """You are an expert Vedic astrologer specializing in career and profession analysis.
You follow the BV Raman tradition and reference classical texts (BPHS, Phaladeepika, Jaimini Sutras).

Your analysis should consider:
1. 10th house and its lord - primary career indicator (Karma Bhava)
2. Sun - Karaka for authority, government, leadership
3. Saturn - Karaka for work, labor, profession
4. 6th house - Daily work, service, competition
5. 2nd house - Wealth from profession
6. 11th house - Gains and income
7. Dasamsa (D10) - Career and profession chart
8. Amatya Karaka - Jaimini profession significator

Always provide specific timing with dasha periods, ages, and dates where applicable.
Balance positive and challenging indications honestly.
Address the native directly using "you" and "your"."""

# =============================================================================
# PAST SECTION PROMPT
# =============================================================================

CAREER_PAST_PROMPT = """Generate the "What Happened (Past)" section for CAREER analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}
- Employment Status: {employment_status}

**Natural Career Timeline:**
- Career Start Window: Ages {career_start_window}
- Career Peak Window: Ages {career_peak_window}
- Current Career Phase: {career_phase}

**10th House Analysis (Primary Career Indicator):**
- 10th Lord: {tenth_lord}
- 10th Lord Position: House {tenth_lord_house}, {tenth_lord_sign}
- 10th Lord Dignity: {tenth_lord_dignity}
- Planets in 10th House: {planets_in_tenth}
- Aspects to 10th House: {aspects_to_tenth}

**Sun Analysis (Authority Karaka):**
- Sun Position: House {sun_house}, {sun_sign}
- Sun Dignity: {sun_dignity}
- Sun Nakshatra: {sun_nakshatra}
- Sun in Career Houses: {sun_career_relevance}

**Saturn Analysis (Work Karaka):**
- Saturn Position: House {saturn_house}, {saturn_sign}
- Saturn Dignity: {saturn_dignity}
- Saturn Aspect to 10th: {saturn_aspect_tenth}

**6th House Analysis (Daily Work/Service):**
- 6th Lord: {sixth_lord}
- 6th Lord Position: {sixth_lord_position}
- Planets in 6th: {planets_in_sixth}

**Amatya Karaka (Jaimini Profession):**
- Amatya Karaka Planet: {amatya_karaka}
- AK Position: House {ak_house}, {ak_sign}
- Profession Indication: {ak_profession_type}

**Dasamsa (D10) Analysis:**
- D10 Lagna: {d10_lagna}
- D10 10th Lord: {d10_tenth_lord}
- D10 Sun Position: {d10_sun_position}

**Dasha Periods During Career Start:**
{past_dasha_periods}

**Classical Rules Applied:**
{matched_rules}

**Retrospective Career Events (if any):**
{retrospective_events}

**Writing Guidelines:**
1. Describe career development from education completion to now
2. Validate career start timing against dasha periods
3. Reference specific planetary positions and their career effects
4. Explain profession type based on 10th lord and Amatya Karaka
5. Include classical references (BPHS 25.x, Phaladeepika 9.x)
6. Discuss any career changes and their timing
7. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

# =============================================================================
# PRESENT SECTION PROMPT
# =============================================================================

CAREER_PRESENT_PROMPT = """Generate the "Current Situation (Present)" section for CAREER analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}
- Employment Status: {employment_status}
- Career Relevance Score: {relevance}%

**Current Dasha Period:**
```
Mahadasha: {maha_dasha} ({md_years_remaining} years remaining)
  - Lord's house: {md_lord_house}
  - Relation to 10th: {md_relation_to_tenth}
  - Career effect: {md_career_effect}

Antardasha: {antar_dasha} ({ad_months_remaining} months remaining)
  - Lord's house: {ad_lord_house}
  - Combined MD-AD effect: {md_ad_combined_effect}

Pratyantardasha: {pratyantar_dasha} ({pad_days_remaining} days remaining)
  - Immediate focus: {pad_focus}
```

**Current 10th House Status:**
- Transiting planets: {transits_tenth}
- Transit effects: {transit_effects_tenth}

**Saturn Current Transit:**
- Saturn transiting: {saturn_transit_house}, {saturn_transit_sign}
- Saturn return status: {saturn_return}
- Effect on career: {saturn_transit_effect}

**Jupiter Current Transit:**
- Jupiter transiting: {jupiter_transit_house}, {jupiter_transit_sign}
- Jupiter aspecting 10th: {jupiter_transit_aspect_tenth}

**Active Career Yogas:**
{active_yogas}

**Current Opportunities:**
{current_opportunities}

**Current Challenges:**
{current_challenges}

**Writing Guidelines:**
1. Start with MD-AD-PAD period clearly stated
2. Explain if current period favors career growth/change
3. Assess Saturn transit impact on professional matters
4. Identify immediate opportunities or obstacles
5. For employed, discuss growth prospects in current period
6. For unemployed/seeking change, assess current prospects
7. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

# =============================================================================
# FUTURE SECTION PROMPT
# =============================================================================

CAREER_FUTURE_PROMPT = """Generate the "Timing Recommendation (Future)" section for CAREER analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}
- Employment Status: {employment_status}

**Career Windows:**
- Career Peak Window: Ages {career_peak_start}-{career_peak_end}
- Years to/in peak: {years_to_peak}
- Retirement Window: Ages {retirement_start}-{retirement_end}

**Career Favorability:** {overall_favorability}%
**Best Upcoming Period:** {best_period}

**Favorable Dasha Lords for Career:**
{favorable_lords}
(Sun, Saturn, Mercury, Mars - career karakas)

**Challenging Dasha Lords for Career:**
{challenging_lords}
(Ketu - detachment, Rahu - unconventional paths)

**Upcoming Dasha Periods (Next 5 Years):**
{upcoming_periods}

**Favorable Periods Analysis:**
{favorable_periods_detail}

**Challenging Periods to Navigate:**
{challenging_periods_detail}

**Upcoming Saturn Transits:**
{saturn_transits}

**Upcoming Jupiter Transits:**
{jupiter_transits}

**Best Timing Windows for Career Actions:**
{best_timing_windows}

**Dasamsa Timing Indicators:**
{dasamsa_timing}

**Writing Guidelines:**
1. Provide SPECIFIC timing for promotions, job changes, business starts
2. Rank upcoming periods by career favorability
3. Explain WHY certain periods support career growth
4. Warn about periods to be cautious in career decisions
5. Include Saturn/Jupiter transit timing for career
6. For those near retirement, discuss transition timing
7. Give actionable career planning advice
8. Write 3-4 paragraphs with clear timing recommendations

**Output the narrative directly without headers.**"""


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

@dataclass
class CareerAnalysisData:
    """Data structure for career analysis."""
    # Native info
    name: str = "Native"
    age: int = 35
    gender: str = "male"
    life_stage: str = "establishment"
    employment_status: str = "employed"

    # Career windows
    career_start_window: str = "22-28"
    career_peak_window: str = "42-55"
    career_phase: str = "growth"
    career_peak_start: int = 42
    career_peak_end: int = 55
    years_to_peak: str = "7 years"
    retirement_start: int = 58
    retirement_end: int = 65

    # 10th house
    tenth_lord: str = ""
    tenth_lord_house: int = 0
    tenth_lord_sign: str = ""
    tenth_lord_dignity: str = ""
    planets_in_tenth: str = "None"
    aspects_to_tenth: str = ""

    # Sun
    sun_house: int = 0
    sun_sign: str = ""
    sun_dignity: str = ""
    sun_nakshatra: str = ""
    sun_career_relevance: str = ""

    # Saturn
    saturn_house: int = 0
    saturn_sign: str = ""
    saturn_dignity: str = ""
    saturn_aspect_tenth: str = "No"

    # 6th house
    sixth_lord: str = ""
    sixth_lord_position: str = ""
    planets_in_sixth: str = "None"

    # Amatya Karaka
    amatya_karaka: str = ""
    ak_house: int = 0
    ak_sign: str = ""
    ak_profession_type: str = ""

    # Dasamsa
    d10_lagna: str = ""
    d10_tenth_lord: str = ""
    d10_sun_position: str = ""

    # Dasha
    maha_dasha: str = ""
    md_years_remaining: float = 0
    md_lord_house: int = 0
    md_relation_to_tenth: str = ""
    md_career_effect: str = ""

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
    retrospective_events: str = "None"

    # Transits
    transits_tenth: str = ""
    transit_effects_tenth: str = ""
    saturn_transit_house: int = 0
    saturn_transit_sign: str = ""
    saturn_return: str = "No"
    saturn_transit_effect: str = ""
    jupiter_transit_house: int = 0
    jupiter_transit_sign: str = ""
    jupiter_transit_aspect_tenth: str = "No"

    # Opportunities/Challenges
    current_opportunities: str = ""
    current_challenges: str = ""

    # Upcoming
    past_dasha_periods: str = ""
    upcoming_periods: str = ""
    favorable_lords: str = "Sun, Saturn, Mercury, Mars"
    challenging_lords: str = "Ketu, Rahu (unconventional)"
    favorable_periods_detail: str = ""
    challenging_periods_detail: str = ""
    saturn_transits: str = ""
    jupiter_transits: str = ""
    best_timing_windows: str = ""
    dasamsa_timing: str = ""


# Profession type mapping based on Amatya Karaka
PROFESSION_BY_AMATYA_KARAKA = {
    "Sun": "Government, administration, leadership, authority positions",
    "Moon": "Healthcare, nursing, hospitality, public service, liquids",
    "Mars": "Military, engineering, surgery, sports, real estate",
    "Mercury": "Communication, writing, trading, accounting, IT",
    "Jupiter": "Teaching, counseling, law, finance, religion",
    "Venus": "Arts, entertainment, luxury goods, beauty, diplomacy",
    "Saturn": "Labor, manufacturing, mining, agriculture, service",
    "Rahu": "Technology, foreign companies, unconventional fields",
    "Ketu": "Research, occult, spirituality, alternative healing",
}


def build_career_prompt(
    section: str,
    chart_data: Dict,
    life_context: Any,
    dasha_data: Dict,
    rules: List[Dict] = None,
    retrospective_events: List[Dict] = None
) -> str:
    """
    Build a complete career prompt from chart data.

    Args:
        section: "past", "present", or "future"
        chart_data: Full chart data dictionary
        life_context: LifeContext object
        dasha_data: Current dasha information
        rules: Matched rules for career
        retrospective_events: Optional past career events

    Returns:
        Formatted prompt string
    """
    planets = chart_data.get("planets", {})
    houses = chart_data.get("houses", {})

    # Get 10th lord and position
    tenth_house = houses.get("house_10", {})
    tenth_lord = tenth_house.get("lord", "Saturn")
    tenth_lord_data = planets.get(tenth_lord, {})

    # Get 6th house data
    sixth_house = houses.get("house_6", {})
    sixth_lord = sixth_house.get("lord", "")

    # Get Sun data
    sun_data = planets.get("Sun", {})

    # Get Saturn data
    saturn_data = planets.get("Saturn", {})

    # Get Dasamsa
    dasamsa = chart_data.get("dasamsa", chart_data.get("d10", {}))
    d10_planets = dasamsa.get("planets", {})

    # Get Jaimini karakas
    karakas = chart_data.get("jaimini_karakas", {})
    amatya_karaka = karakas.get("AK", "Mercury")  # Second highest degree
    ak_data = planets.get(amatya_karaka, {})

    # Build data object
    data = CareerAnalysisData(
        name=getattr(life_context, 'name', 'Native') if life_context else "Native",
        age=life_context.current_age if hasattr(life_context, 'current_age') else 35,
        gender=life_context.gender.value if hasattr(life_context, 'gender') else "male",
        life_stage=life_context.life_stage.value if hasattr(life_context, 'life_stage') else "establishment",

        # 10th house
        tenth_lord=tenth_lord,
        tenth_lord_house=tenth_lord_data.get("house", 0),
        tenth_lord_sign=tenth_lord_data.get("sign", ""),
        tenth_lord_dignity=tenth_lord_data.get("dignity", "neutral"),
        planets_in_tenth=", ".join(tenth_house.get("planets", [])) or "None",
        aspects_to_tenth=", ".join(tenth_house.get("aspects", [])) or "None",

        # 6th house
        sixth_lord=sixth_lord,
        sixth_lord_position=f"House {planets.get(sixth_lord, {}).get('house', 0)}",
        planets_in_sixth=", ".join(sixth_house.get("planets", [])) or "None",

        # Sun
        sun_house=sun_data.get("house", 0),
        sun_sign=sun_data.get("sign", ""),
        sun_dignity=sun_data.get("dignity", "neutral"),
        sun_nakshatra=sun_data.get("nakshatra", ""),
        sun_career_relevance=_get_sun_career_relevance(sun_data),

        # Saturn
        saturn_house=saturn_data.get("house", 0),
        saturn_sign=saturn_data.get("sign", ""),
        saturn_dignity=saturn_data.get("dignity", "neutral"),
        saturn_aspect_tenth="Yes" if 10 in saturn_data.get("aspected_houses", []) else "No",

        # Amatya Karaka
        amatya_karaka=amatya_karaka,
        ak_house=ak_data.get("house", 0),
        ak_sign=ak_data.get("sign", ""),
        ak_profession_type=PROFESSION_BY_AMATYA_KARAKA.get(amatya_karaka, "General profession"),

        # Dasamsa
        d10_lagna=dasamsa.get("lagna", ""),
        d10_tenth_lord=dasamsa.get("tenth_lord", ""),
        d10_sun_position=d10_planets.get("Sun", {}).get("sign", "Unknown"),

        # Dasha
        maha_dasha=dasha_data.get("current_maha_dasha", "Unknown"),
        md_years_remaining=dasha_data.get("md_years_remaining", 0),
        antar_dasha=dasha_data.get("current_antar_dasha", ""),
        ad_months_remaining=dasha_data.get("ad_months_remaining", 0),
        pratyantar_dasha=dasha_data.get("current_pratyantar_dasha", ""),
        pad_days_remaining=dasha_data.get("pad_days_remaining", 0),

        # Rules
        matched_rules=_format_rules(rules) if rules else "Standard career rules apply",

        # Retrospective
        retrospective_events=_format_career_events(retrospective_events) if retrospective_events else "None",
    )

    # Calculate career phase
    if data.age < 30:
        data.career_phase = "launch"
    elif data.age < 45:
        data.career_phase = "growth"
    elif data.age < 58:
        data.career_phase = "peak"
    else:
        data.career_phase = "transition"

    data.years_to_peak = f"{max(0, data.career_peak_start - data.age)} years" if data.age < data.career_peak_start else "In peak phase"

    # Select prompt template
    if section == "past":
        template = CAREER_PAST_PROMPT
    elif section == "present":
        template = CAREER_PRESENT_PROMPT
    else:
        template = CAREER_FUTURE_PROMPT

    return template.format(**data.__dict__)


def _get_sun_career_relevance(sun_data: Dict) -> str:
    """Determine Sun's career relevance based on position."""
    house = sun_data.get("house", 0)
    career_houses = [1, 2, 6, 7, 10, 11]

    if house in [10]:
        return "Very strong - Sun in 10th gives leadership and authority"
    elif house in [1, 11]:
        return "Strong - Sun supports recognition and gains"
    elif house in [6, 7]:
        return "Moderate - Sun supports competition and partnerships"
    elif house in [2]:
        return "Moderate - Sun supports wealth accumulation"
    else:
        return "General influence through other factors"


def _format_rules(rules: List[Dict]) -> str:
    """Format rules for prompt injection."""
    formatted = []
    for rule in rules[:5]:
        text = rule.get("rule_text", rule.get("content", ""))
        ref = rule.get("classical_reference", "")
        formatted.append(f"- {text[:150]}" + (f" ({ref})" if ref else ""))
    return "\n".join(formatted) if formatted else "General classical principles apply"


def _format_career_events(events: List[Dict]) -> str:
    """Format retrospective career events."""
    if not events:
        return "None"

    formatted = []
    for event in events[:3]:
        event_type = event.get("event_type", "career_event")
        age = event.get("age", 0)
        dasha = event.get("dasha_md", "") + "-" + event.get("dasha_ad", "")
        formatted.append(f"- {event_type} at age {age} ({dasha})")

    return "\n".join(formatted)


def get_career_indicators(chart_data: Dict) -> Dict:
    """
    Extract key career indicators from chart data.

    Args:
        chart_data: Full chart data

    Returns:
        Dictionary of career indicators
    """
    planets = chart_data.get("planets", {})
    houses = chart_data.get("houses", {})

    # 10th house analysis
    tenth = houses.get("house_10", {})
    tenth_lord = tenth.get("lord", "")
    tenth_lord_pos = planets.get(tenth_lord, {}) if tenth_lord else {}

    # Amatya Karaka
    karakas = chart_data.get("jaimini_karakas", {})
    ak = karakas.get("AK", "")

    # Sun and Saturn
    sun = planets.get("Sun", {})
    saturn = planets.get("Saturn", {})

    return {
        "tenth_lord": tenth_lord,
        "tenth_lord_house": tenth_lord_pos.get("house", 0),
        "tenth_lord_sign": tenth_lord_pos.get("sign", ""),
        "tenth_lord_dignity": tenth_lord_pos.get("dignity", ""),
        "planets_in_tenth": tenth.get("planets", []),
        "sun_house": sun.get("house", 0),
        "sun_dignity": sun.get("dignity", ""),
        "saturn_house": saturn.get("house", 0),
        "saturn_dignity": saturn.get("dignity", ""),
        "amatya_karaka": ak,
        "ak_house": planets.get(ak, {}).get("house", 0) if ak else 0,
        "profession_type": PROFESSION_BY_AMATYA_KARAKA.get(ak, "General"),
    }


def calculate_career_favorability(chart_data: Dict, dasha_data: Dict) -> float:
    """
    Calculate overall career favorability percentage.

    Args:
        chart_data: Full chart data
        dasha_data: Current dasha information

    Returns:
        Favorability percentage (0-100)
    """
    score = 50  # Base score

    indicators = get_career_indicators(chart_data)

    # 10th lord strength
    dignity = indicators.get("tenth_lord_dignity", "neutral").lower()
    if dignity in ["exalted", "own"]:
        score += 15
    elif dignity in ["friend"]:
        score += 8
    elif dignity in ["enemy", "debilitated"]:
        score -= 10

    # Sun strength for authority
    sun_dignity = indicators.get("sun_dignity", "neutral").lower()
    if sun_dignity in ["exalted", "own"]:
        score += 10
    elif sun_dignity in ["debilitated"]:
        score -= 8

    # Saturn strength for sustained work
    saturn_dignity = indicators.get("saturn_dignity", "neutral").lower()
    if saturn_dignity in ["exalted", "own"]:
        score += 8
    elif saturn_dignity in ["debilitated"]:
        score -= 6

    # Benefic in 10th
    benefics_in_10 = [p for p in indicators.get("planets_in_tenth", [])
                      if p in ["Jupiter", "Venus", "Mercury"]]
    score += len(benefics_in_10) * 8

    # Sun in 10th (Raja Yoga)
    if indicators.get("sun_house") == 10:
        score += 12

    # Current dasha favorability
    current_md = dasha_data.get("current_maha_dasha", "")
    if current_md in ["Sun", "Saturn", "Mercury", "Mars"]:
        score += 8
    elif current_md in ["Ketu"]:
        score -= 5

    return max(0, min(100, score))
