"""
Topic-Specific LLM Prompts
==========================

Prompts for Children, Health, and Wealth analysis.

Children Analysis:
- 5th house lord position (Putra Bhava)
- Jupiter (Putra Karaka - significator of children)
- Saptamsa (D7) chart for children timing
- Beeja/Kshetra Sphuta for fertility

Health Analysis:
- 6th house (disease), 8th house (chronic), 1st house (body)
- Tattva (5 elements) balance
- Tridosha (Vata/Pitta/Kapha) analysis
- Trimsamsa (D30) for health

Wealth Analysis:
- 2nd house (Dhana Bhava - accumulated wealth)
- 11th house (Labha Bhava - gains)
- Nadi wealth formula (Saturn-Venus-Mercury-Sun chain)
- Hora (D2) chart for wealth
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass


# =============================================================================
# CHILDREN PROMPTS
# =============================================================================

CHILDREN_SYSTEM_PROMPT = """You are an expert Vedic astrologer specializing in children and progeny analysis.
You follow the BV Raman tradition and reference classical texts (BPHS, Phaladeepika).

Your analysis should consider:
1. 5th house and its lord - primary children indicator (Putra Bhava)
2. Jupiter - Putra Karaka (significator of children)
3. 9th house - Second child indicator (5th from 5th)
4. Saptamsa (D7) - Children and procreation chart
5. Beeja Sphuta (male) / Kshetra Sphuta (female) - Fertility points

Always provide specific timing with dasha periods, ages, and dates where applicable."""

CHILDREN_PAST_PROMPT = """Generate the "What Happened (Past)" section for CHILDREN analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Marital Status: {marital_status}
- Number of Children: {children_count}
- Life Stage: {life_stage}

**Natural Children Window:** Ages {window_start}-{window_end}
- Years since window started: {years_since_start}
- Years since window ended: {years_past_window}
- Window status: {window_status}

**5th House Analysis (Primary Children Indicator):**
- 5th Lord: {fifth_lord}
- 5th Lord Position: House {fifth_lord_house}, {fifth_lord_sign}
- 5th Lord Dignity: {fifth_lord_dignity}
- Planets in 5th House: {planets_in_fifth}
- Aspects to 5th House: {aspects_to_fifth}

**Jupiter Analysis (Putra Karaka):**
- Jupiter Position: House {jupiter_house}, {jupiter_sign}
- Jupiter Dignity: {jupiter_dignity}
- Jupiter Aspect to 5th: {jupiter_aspect_fifth}

**Saptamsa (D7) Analysis:**
- D7 Lagna: {d7_lagna}
- D7 5th Lord: {d7_fifth_lord}
- D7 Jupiter Position: {d7_jupiter_position}

**Fertility Indicators:**
- {fertility_indicator}: {fertility_value}
- Fertility Strength: {fertility_strength}

**Dasha Periods During Children Window:**
{past_dasha_periods}

**Classical Rules Applied:**
{matched_rules}

**Retrospective Children Events (if any):**
{retrospective_events}

**Writing Guidelines:**
1. If has children, validate birth timing against dasha periods
2. If no children and past window, explain astrological reasons
3. Reference specific planetary positions and their effects
4. Include classical references (BPHS, Phaladeepika)
5. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

CHILDREN_PRESENT_PROMPT = """Generate the "Current Situation (Present)" section for CHILDREN analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Number of Children: {children_count}
- Life Stage: {life_stage}
- Children Relevance Score: {relevance}%

**Current Dasha Period:**
```
Mahadasha: {maha_dasha} ({md_years_remaining} years remaining)
  - Relation to 5th: {md_relation_to_fifth}
  - Children effect: {md_children_effect}

Antardasha: {antar_dasha} ({ad_months_remaining} months remaining)
  - Combined effect: {md_ad_combined_effect}

Pratyantardasha: {pratyantar_dasha} ({pad_days_remaining} days remaining)
```

**Current 5th House Transits:**
- Transiting planets: {transits_fifth}
- Transit effects: {transit_effects_fifth}

**Jupiter Current Transit:**
- Jupiter transiting: {jupiter_transit_house}, {jupiter_transit_sign}
- Jupiter aspecting 5th: {jupiter_transit_aspect_fifth}

**Current Opportunities:**
{current_opportunities}

**Current Challenges:**
{current_challenges}

**Writing Guidelines:**
1. Assess current period for children-related matters
2. For those trying to conceive, discuss current prospects
3. For parents, discuss children's wellbeing indicators
4. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

CHILDREN_FUTURE_PROMPT = """Generate the "Timing Recommendation (Future)" section for CHILDREN analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Number of Children: {children_count}
- Life Stage: {life_stage}

**Children Window:** Ages {window_start}-{window_end}
- Years remaining: {years_remaining}
- Window status: {window_status}

**Children Favorability:** {overall_favorability}%
**Best Upcoming Period:** {best_period}

**Favorable Lords for Children:**
{favorable_lords}

**Upcoming Dasha Periods (Next 5 Years):**
{upcoming_periods}

**Best Timing Windows:**
{best_timing_windows}

**Jupiter Transits:**
{jupiter_transits}

**Writing Guidelines:**
1. Provide specific timing for conception/children
2. Rank upcoming periods by favorability
3. Include Jupiter transit timing
4. Write 3-4 paragraphs with clear recommendations

**Output the narrative directly without headers.**"""


# =============================================================================
# HEALTH PROMPTS
# =============================================================================

HEALTH_SYSTEM_PROMPT = """You are an expert Vedic astrologer specializing in health and medical astrology.
You follow the BV Raman tradition combined with Ayurvedic principles.

Your analysis should consider:
1. 6th house - Disease and acute illness
2. 8th house - Chronic conditions and longevity
3. 1st house (Lagna) - Body constitution
4. Tattva (5 elements) balance - Prithvi, Jal, Agni, Vayu, Akasha
5. Tridosha balance - Vata, Pitta, Kapha
6. Trimsamsa (D30) - Disease chart
7. Sarvatobhadra Chakra for health timing"""

HEALTH_PAST_PROMPT = """Generate the "What Happened (Past)" section for HEALTH analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}
- Known Health Conditions: {known_conditions}

**1st House Analysis (Body/Constitution):**
- Lagna: {lagna_sign}
- Lagna Lord: {lagna_lord}
- Lagna Lord Position: {lagna_lord_position}
- Planets in Lagna: {planets_in_lagna}

**6th House Analysis (Disease/Illness):**
- 6th Lord: {sixth_lord}
- 6th Lord Position: House {sixth_lord_house}, {sixth_lord_sign}
- Planets in 6th: {planets_in_sixth}
- Aspects to 6th: {aspects_to_sixth}

**8th House Analysis (Chronic/Longevity):**
- 8th Lord: {eighth_lord}
- 8th Lord Position: House {eighth_lord_house}
- Planets in 8th: {planets_in_eighth}

**Tattva (Element) Balance:**
- Fire (Agni): {fire_percentage}% - {fire_status}
- Earth (Prithvi): {earth_percentage}% - {earth_status}
- Air (Vayu): {air_percentage}% - {air_status}
- Water (Jal): {water_percentage}% - {water_status}
- Ether (Akasha): {ether_percentage}% - {ether_status}
- Dominant Element: {dominant_element}
- Deficient Element: {deficient_element}

**Tridosha Balance:**
- Vata: {vata_percentage}% - {vata_status}
- Pitta: {pitta_percentage}% - {pitta_status}
- Kapha: {kapha_percentage}% - {kapha_status}
- Dominant Dosha: {dominant_dosha}
- Dosha Imbalance: {dosha_imbalance}

**Vulnerable Body Parts (Based on 6th/8th):**
{vulnerable_body_parts}

**Past Health Dasha Periods:**
{past_dasha_periods}

**Retrospective Health Events:**
{retrospective_events}

**Writing Guidelines:**
1. Analyze constitution based on Lagna and elements
2. Identify vulnerable areas from 6th/8th houses
3. Connect past health issues to dasha periods if known
4. Include Ayurvedic perspective on constitution
5. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

HEALTH_PRESENT_PROMPT = """Generate the "Current Situation (Present)" section for HEALTH analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}
- Health Relevance Score: {relevance}%

**Current Dasha Period:**
```
Mahadasha: {maha_dasha} ({md_years_remaining} years remaining)
  - Health effect: {md_health_effect}

Antardasha: {antar_dasha} ({ad_months_remaining} months remaining)
  - Combined effect: {md_ad_combined_effect}
```

**Current Transits to Health Houses:**
- 6th house transits: {transits_sixth}
- 8th house transits: {transits_eighth}
- Lagna transits: {transits_lagna}

**Current Element Balance:**
- Status: {current_element_status}
- Recommendations: {element_recommendations}

**Current Dosha Status:**
- Active imbalance: {current_dosha_imbalance}
- Symptoms to watch: {dosha_symptoms}

**Current Health Risks:**
{current_risks}

**Protective Factors:**
{protective_factors}

**Writing Guidelines:**
1. Assess current health based on running dasha
2. Include Tattva/Dosha current state
3. Identify current vulnerabilities and protections
4. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

HEALTH_FUTURE_PROMPT = """Generate the "Timing Recommendation (Future)" section for HEALTH analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}

**Health Outlook:** {overall_outlook}%
**Caution Periods:** {caution_periods}

**Favorable Health Periods:**
{favorable_periods}

**Challenging Health Periods:**
{challenging_periods}

**Recommended Preventive Measures:**
{preventive_measures}

**Ayurvedic Recommendations:**
- Diet: {diet_recommendations}
- Lifestyle: {lifestyle_recommendations}
- Remedies: {remedy_recommendations}

**Transit Alerts:**
{transit_alerts}

**Writing Guidelines:**
1. Identify periods requiring health vigilance
2. Include Ayurvedic lifestyle recommendations
3. Suggest preventive measures based on constitution
4. Write 3-4 paragraphs with health guidance

**Output the narrative directly without headers.**"""


# =============================================================================
# WEALTH PROMPTS
# =============================================================================

WEALTH_SYSTEM_PROMPT = """You are an expert Vedic astrologer specializing in wealth and financial analysis.
You follow the BV Raman tradition and Nadi principles.

Your analysis should consider:
1. 2nd house - Dhana Bhava (accumulated wealth)
2. 11th house - Labha Bhava (gains, income)
3. Nadi Wealth Formula - Saturn-Venus-Mercury-Sun chain
4. Dhana Yogas (wealth combinations)
5. Hora (D2) chart for wealth timing
6. Lakshmi Yoga, Kubera Yoga, etc."""

WEALTH_PAST_PROMPT = """Generate the "What Happened (Past)" section for WEALTH analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}
- Financial Status: {financial_status}

**2nd House Analysis (Accumulated Wealth):**
- 2nd Lord: {second_lord}
- 2nd Lord Position: House {second_lord_house}, {second_lord_sign}
- Planets in 2nd: {planets_in_second}
- Aspects to 2nd: {aspects_to_second}

**11th House Analysis (Gains/Income):**
- 11th Lord: {eleventh_lord}
- 11th Lord Position: House {eleventh_lord_house}
- Planets in 11th: {planets_in_eleventh}

**Nadi Wealth Formula Analysis:**
- Saturn (labor/karma): {saturn_position} - {saturn_effect}
- Venus (luxury/comforts): {venus_position} - {venus_effect}
- Mercury (trade/commerce): {mercury_position} - {mercury_effect}
- Sun (authority/govt): {sun_position} - {sun_effect}
- Chain Connection: {nadi_chain_status}

**Dhana Yogas Present:**
{dhana_yogas}

**Hora (D2) Analysis:**
- D2 Lagna: {d2_lagna}
- D2 Wealth Indicators: {d2_wealth_indicators}

**Past Wealth Dasha Periods:**
{past_dasha_periods}

**Retrospective Financial Events:**
{retrospective_events}

**Writing Guidelines:**
1. Trace wealth development through life stages
2. Connect financial events to dasha periods
3. Analyze Dhana Yogas manifestation
4. Include Nadi formula analysis
5. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

WEALTH_PRESENT_PROMPT = """Generate the "Current Situation (Present)" section for WEALTH analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}
- Wealth Relevance Score: {relevance}%

**Current Dasha Period:**
```
Mahadasha: {maha_dasha} ({md_years_remaining} years remaining)
  - Wealth effect: {md_wealth_effect}

Antardasha: {antar_dasha} ({ad_months_remaining} months remaining)
  - Combined effect: {md_ad_combined_effect}
```

**Current Transits to Wealth Houses:**
- 2nd house transits: {transits_second}
- 11th house transits: {transits_eleventh}

**Jupiter Transit (General Fortune):**
- Jupiter position: {jupiter_transit}
- Aspect to wealth houses: {jupiter_aspects_wealth}

**Saturn Transit (Karma/Effort):**
- Saturn position: {saturn_transit}
- Effect on wealth: {saturn_wealth_effect}

**Current Financial Opportunities:**
{current_opportunities}

**Current Financial Challenges:**
{current_challenges}

**Writing Guidelines:**
1. Assess current financial period
2. Identify immediate opportunities
3. Highlight challenges to navigate
4. Write 3-4 paragraphs of flowing narrative

**Output the narrative directly without headers.**"""

WEALTH_FUTURE_PROMPT = """Generate the "Timing Recommendation (Future)" section for WEALTH analysis.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}

**Wealth Favorability:** {overall_favorability}%
**Best Wealth Period:** {best_period}

**Favorable Lords for Wealth:**
{favorable_lords}

**Upcoming Dasha Periods:**
{upcoming_periods}

**Best Investment/Wealth Windows:**
{best_timing_windows}

**Jupiter Transits (Fortune):**
{jupiter_transits}

**Saturn Transits (Karma/Effort):**
{saturn_transits}

**Financial Strategy Recommendations:**
{financial_strategy}

**Writing Guidelines:**
1. Identify best periods for wealth accumulation
2. Rank upcoming periods by financial favorability
3. Include investment timing recommendations
4. Write 3-4 paragraphs with clear guidance

**Output the narrative directly without headers.**"""


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_topic_prompts(topic: str) -> Dict[str, str]:
    """
    Get all prompts for a topic.

    Args:
        topic: Topic name (children, health, wealth)

    Returns:
        Dictionary with past, present, future prompts
    """
    topic_prompts = {
        "children": {
            "system": CHILDREN_SYSTEM_PROMPT,
            "past": CHILDREN_PAST_PROMPT,
            "present": CHILDREN_PRESENT_PROMPT,
            "future": CHILDREN_FUTURE_PROMPT,
        },
        "health": {
            "system": HEALTH_SYSTEM_PROMPT,
            "past": HEALTH_PAST_PROMPT,
            "present": HEALTH_PRESENT_PROMPT,
            "future": HEALTH_FUTURE_PROMPT,
        },
        "wealth": {
            "system": WEALTH_SYSTEM_PROMPT,
            "past": WEALTH_PAST_PROMPT,
            "present": WEALTH_PRESENT_PROMPT,
            "future": WEALTH_FUTURE_PROMPT,
        },
    }

    return topic_prompts.get(topic.lower(), topic_prompts["health"])


def build_children_data(chart_data: Dict, life_context: Any) -> Dict:
    """Build data dictionary for children analysis."""
    planets = chart_data.get("planets", {})
    houses = chart_data.get("houses", {})

    fifth = houses.get("house_5", {})
    fifth_lord = fifth.get("lord", "Jupiter")
    jupiter = planets.get("Jupiter", {})

    return {
        "fifth_lord": fifth_lord,
        "fifth_lord_house": planets.get(fifth_lord, {}).get("house", 0),
        "fifth_lord_sign": planets.get(fifth_lord, {}).get("sign", ""),
        "fifth_lord_dignity": planets.get(fifth_lord, {}).get("dignity", ""),
        "planets_in_fifth": ", ".join(fifth.get("planets", [])) or "None",
        "aspects_to_fifth": ", ".join(fifth.get("aspects", [])) or "None",
        "jupiter_house": jupiter.get("house", 0),
        "jupiter_sign": jupiter.get("sign", ""),
        "jupiter_dignity": jupiter.get("dignity", ""),
        "jupiter_aspect_fifth": "Yes" if 5 in jupiter.get("aspected_houses", []) else "No",
    }


def build_health_data(chart_data: Dict, life_context: Any, tattva_analysis: Dict = None) -> Dict:
    """Build data dictionary for health analysis."""
    planets = chart_data.get("planets", {})
    houses = chart_data.get("houses", {})

    lagna = chart_data.get("lagna", {})
    sixth = houses.get("house_6", {})
    eighth = houses.get("house_8", {})

    # Default Tattva values if not provided
    tattva = tattva_analysis or {}
    elements = tattva.get("elements", {})
    doshas = tattva.get("doshas", {})

    return {
        "lagna_sign": lagna.get("sign", ""),
        "lagna_lord": lagna.get("lord", ""),
        "lagna_lord_position": f"House {planets.get(lagna.get('lord', ''), {}).get('house', 0)}",
        "planets_in_lagna": ", ".join(houses.get("house_1", {}).get("planets", [])) or "None",
        "sixth_lord": sixth.get("lord", ""),
        "sixth_lord_house": planets.get(sixth.get("lord", ""), {}).get("house", 0),
        "sixth_lord_sign": planets.get(sixth.get("lord", ""), {}).get("sign", ""),
        "planets_in_sixth": ", ".join(sixth.get("planets", [])) or "None",
        "aspects_to_sixth": ", ".join(sixth.get("aspects", [])) or "None",
        "eighth_lord": eighth.get("lord", ""),
        "eighth_lord_house": planets.get(eighth.get("lord", ""), {}).get("house", 0),
        "planets_in_eighth": ", ".join(eighth.get("planets", [])) or "None",
        # Tattva
        "fire_percentage": elements.get("Fire", {}).get("percentage", 20),
        "fire_status": elements.get("Fire", {}).get("status", "balanced"),
        "earth_percentage": elements.get("Earth", {}).get("percentage", 20),
        "earth_status": elements.get("Earth", {}).get("status", "balanced"),
        "air_percentage": elements.get("Air", {}).get("percentage", 20),
        "air_status": elements.get("Air", {}).get("status", "balanced"),
        "water_percentage": elements.get("Water", {}).get("percentage", 20),
        "water_status": elements.get("Water", {}).get("status", "balanced"),
        "ether_percentage": elements.get("Ether", {}).get("percentage", 20),
        "ether_status": elements.get("Ether", {}).get("status", "balanced"),
        "dominant_element": tattva.get("dominant_element", "balanced"),
        "deficient_element": tattva.get("deficient_element", "none"),
        # Dosha
        "vata_percentage": doshas.get("Vata", {}).get("percentage", 33),
        "vata_status": doshas.get("Vata", {}).get("status", "balanced"),
        "pitta_percentage": doshas.get("Pitta", {}).get("percentage", 33),
        "pitta_status": doshas.get("Pitta", {}).get("status", "balanced"),
        "kapha_percentage": doshas.get("Kapha", {}).get("percentage", 33),
        "kapha_status": doshas.get("Kapha", {}).get("status", "balanced"),
        "dominant_dosha": tattva.get("dominant_dosha", "balanced"),
        "dosha_imbalance": tattva.get("dosha_imbalance", "none"),
    }


def build_wealth_data(chart_data: Dict, life_context: Any) -> Dict:
    """Build data dictionary for wealth analysis."""
    planets = chart_data.get("planets", {})
    houses = chart_data.get("houses", {})

    second = houses.get("house_2", {})
    eleventh = houses.get("house_11", {})

    # Nadi formula planets
    saturn = planets.get("Saturn", {})
    venus = planets.get("Venus", {})
    mercury = planets.get("Mercury", {})
    sun = planets.get("Sun", {})

    return {
        "second_lord": second.get("lord", ""),
        "second_lord_house": planets.get(second.get("lord", ""), {}).get("house", 0),
        "second_lord_sign": planets.get(second.get("lord", ""), {}).get("sign", ""),
        "planets_in_second": ", ".join(second.get("planets", [])) or "None",
        "aspects_to_second": ", ".join(second.get("aspects", [])) or "None",
        "eleventh_lord": eleventh.get("lord", ""),
        "eleventh_lord_house": planets.get(eleventh.get("lord", ""), {}).get("house", 0),
        "planets_in_eleventh": ", ".join(eleventh.get("planets", [])) or "None",
        # Nadi formula
        "saturn_position": f"House {saturn.get('house', 0)}, {saturn.get('sign', '')}",
        "saturn_effect": _get_nadi_effect(saturn, "labor"),
        "venus_position": f"House {venus.get('house', 0)}, {venus.get('sign', '')}",
        "venus_effect": _get_nadi_effect(venus, "luxury"),
        "mercury_position": f"House {mercury.get('house', 0)}, {mercury.get('sign', '')}",
        "mercury_effect": _get_nadi_effect(mercury, "trade"),
        "sun_position": f"House {sun.get('house', 0)}, {sun.get('sign', '')}",
        "sun_effect": _get_nadi_effect(sun, "authority"),
    }


def _get_nadi_effect(planet_data: Dict, domain: str) -> str:
    """Get Nadi effect description for a planet."""
    dignity = planet_data.get("dignity", "neutral").lower()
    house = planet_data.get("house", 0)

    wealth_houses = [1, 2, 5, 9, 10, 11]
    in_wealth_house = house in wealth_houses

    if dignity in ["exalted", "own"] and in_wealth_house:
        return f"Strong {domain} gains, excellent placement"
    elif dignity in ["exalted", "own"]:
        return f"Good {domain} potential"
    elif dignity in ["debilitated"]:
        return f"Challenges in {domain} area"
    elif in_wealth_house:
        return f"Moderate {domain} support"
    else:
        return f"Neutral {domain} influence"
