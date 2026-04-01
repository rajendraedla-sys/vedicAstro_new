"""
Relationship Features
=====================

Extracts 80 relationship-specific features for marriage prediction:
- 7th House Analysis (20)
- Venus Analysis (15)
- Upapada Lagna (10)
- Darakaraka Analysis (10)
- Compatibility Indicators (15)
- Marriage Timing Indicators (10)

These features are specifically designed to predict:
- Marriage timing
- Marriage type (love/arranged)
- Marriage success/dissolution
- Spouse characteristics
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime

from .constants import (
    PLANETS, SIGNS, SIGN_INDEX, SIGN_LORDS,
    NATURAL_BENEFICS, NATURAL_MALEFICS,
    KENDRA_HOUSES, TRIKONA_HOUSES, DUSTHANA_HOUSES,
    EXALTATION_SIGNS, DEBILITATION_SIGNS
)
from .house_lord_features import get_house_lord, get_planets_in_house, get_house_sign
from .karaka_features import compute_chara_karakas


def analyze_7th_house(chart_digest: Dict) -> Dict[str, float]:
    """
    Deep analysis of 7th house for marriage prediction.

    The 7th house rules:
    - Marriage and partnerships
    - Spouse characteristics
    - Marriage timing and quality
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    # Get 7th house details
    lord_7 = get_house_lord(lagna_sign, 7)
    lord_7_data = planets_data.get(lord_7, {})
    lord_7_house = lord_7_data.get("house", 1)
    lord_7_sign = lord_7_data.get("sign", "Aries")

    # Planets in 7th house
    planets_in_7 = get_planets_in_house(chart_digest, 7)

    # Benefics and malefics in 7th
    benefics_7 = [p for p in planets_in_7 if p in NATURAL_BENEFICS]
    malefics_7 = [p for p in planets_in_7 if p in NATURAL_MALEFICS]

    # 7th lord strength
    lord_7_exalted = lord_7_sign == EXALTATION_SIGNS.get(lord_7, "")
    lord_7_debilitated = lord_7_sign == DEBILITATION_SIGNS.get(lord_7, "")
    lord_7_own_sign = lord_7_sign in [s for p, signs in {
        "Sun": ["Leo"], "Moon": ["Cancer"], "Mars": ["Aries", "Scorpio"],
        "Mercury": ["Gemini", "Virgo"], "Jupiter": ["Sagittarius", "Pisces"],
        "Venus": ["Taurus", "Libra"], "Saturn": ["Capricorn", "Aquarius"]
    }.items() if p == lord_7 for s in signs]

    # 7th lord placement quality
    lord_7_in_kendra = lord_7_house in KENDRA_HOUSES
    lord_7_in_trikona = lord_7_house in TRIKONA_HOUSES
    lord_7_in_dusthana = lord_7_house in DUSTHANA_HOUSES

    # Venus aspects 7th house
    venus_data = planets_data.get("Venus", {})
    venus_house = venus_data.get("house", 1)
    venus_aspects_7 = (venus_house == 7) or (venus_house == 1)  # Venus in 7th or aspecting from 1st

    # Jupiter aspects 7th
    jupiter_data = planets_data.get("Jupiter", {})
    jupiter_house = jupiter_data.get("house", 1)
    jupiter_aspects_7 = (jupiter_house == 7) or \
                        (jupiter_house in [1, 3, 11])  # Jupiter special aspects

    # Mars dosha (Manglik)
    mars_house = planets_data.get("Mars", {}).get("house", 1)
    manglik = mars_house in [1, 4, 7, 8, 12]

    # Rahu/Ketu in 7th
    rahu_in_7 = planets_data.get("Rahu", {}).get("house", 1) == 7
    ketu_in_7 = planets_data.get("Ketu", {}).get("house", 1) == 7

    # Saturn in/aspecting 7th
    saturn_house = planets_data.get("Saturn", {}).get("house", 1)
    saturn_influence_7 = saturn_house == 7 or \
                         ((saturn_house + 2) % 12 + 1 == 7) or \
                         ((saturn_house + 6) % 12 + 1 == 7) or \
                         ((saturn_house + 9) % 12 + 1 == 7)

    return {
        "lord_7_strength": 1.0 if lord_7_exalted else (0.0 if lord_7_debilitated else 0.5),
        "lord_7_own_sign": 1.0 if lord_7_own_sign else 0.0,
        "lord_7_in_kendra": 1.0 if lord_7_in_kendra else 0.0,
        "lord_7_in_trikona": 1.0 if lord_7_in_trikona else 0.0,
        "lord_7_in_dusthana": 1.0 if lord_7_in_dusthana else 0.0,
        "benefics_in_7_count": min(len(benefics_7) / 2.0, 1.0),
        "malefics_in_7_count": min(len(malefics_7) / 2.0, 1.0),
        "planets_in_7_count": min(len(planets_in_7) / 3.0, 1.0),
        "venus_aspects_7": 1.0 if venus_aspects_7 else 0.0,
        "jupiter_aspects_7": 1.0 if jupiter_aspects_7 else 0.0,
        "manglik": 1.0 if manglik else 0.0,
        "rahu_in_7": 1.0 if rahu_in_7 else 0.0,
        "ketu_in_7": 1.0 if ketu_in_7 else 0.0,
        "saturn_influence_7": 1.0 if saturn_influence_7 else 0.0,
        "7th_house_strength": min(1.0, (
            (0.3 if lord_7_in_kendra or lord_7_in_trikona else 0) +
            (0.3 if len(benefics_7) > 0 else 0) +
            (0.2 if venus_aspects_7 or jupiter_aspects_7 else 0) +
            (0.2 if not saturn_influence_7 and not rahu_in_7 else 0)
        ))
    }


def analyze_venus(chart_digest: Dict) -> Dict[str, float]:
    """
    Analyze Venus for relationship indicators.

    Venus is the natural significator of marriage and love.
    """
    planets_data = chart_digest.get("planets", {})
    venus_data = planets_data.get("Venus", {})

    venus_sign = venus_data.get("sign", "Taurus")
    venus_house = venus_data.get("house", 1)
    venus_degree = venus_data.get("degree", 15.0)
    venus_retrograde = venus_data.get("retrograde", False)
    venus_nakshatra = venus_data.get("nakshatra", "")

    # Venus dignity
    venus_exalted = venus_sign == "Pisces"
    venus_debilitated = venus_sign == "Virgo"
    venus_own_sign = venus_sign in ["Taurus", "Libra"]
    venus_moolatrikona = venus_sign == "Libra" and venus_degree < 15

    # Venus combustion (within 8° of Sun)
    sun_lon = planets_data.get("Sun", {}).get("longitude", 0)
    venus_lon = venus_data.get("longitude", 0)
    sun_venus_dist = abs(sun_lon - venus_lon)
    if sun_venus_dist > 180:
        sun_venus_dist = 360 - sun_venus_dist
    venus_combust = sun_venus_dist < 8

    # Venus house placement
    venus_in_kendra = venus_house in KENDRA_HOUSES
    venus_in_trikona = venus_house in TRIKONA_HOUSES
    venus_in_dusthana = venus_house in DUSTHANA_HOUSES

    # Venus conjunctions
    venus_with_benefics = any(
        planets_data.get(p, {}).get("house", 0) == venus_house
        for p in NATURAL_BENEFICS if p != "Venus"
    )
    venus_with_malefics = any(
        planets_data.get(p, {}).get("house", 0) == venus_house
        for p in NATURAL_MALEFICS
    )

    # Calculate overall Venus strength
    venus_strength = 0.5
    if venus_exalted:
        venus_strength = 1.0
    elif venus_own_sign:
        venus_strength = 0.85
    elif venus_moolatrikona:
        venus_strength = 0.9
    elif venus_debilitated:
        venus_strength = 0.2

    if venus_combust:
        venus_strength *= 0.6
    if venus_retrograde:
        venus_strength *= 0.8

    return {
        "venus_dignity": 1.0 if venus_exalted else (0.8 if venus_own_sign else (0.2 if venus_debilitated else 0.5)),
        "venus_combust": 1.0 if venus_combust else 0.0,
        "venus_retrograde": 1.0 if venus_retrograde else 0.0,
        "venus_in_kendra": 1.0 if venus_in_kendra else 0.0,
        "venus_in_trikona": 1.0 if venus_in_trikona else 0.0,
        "venus_in_dusthana": 1.0 if venus_in_dusthana else 0.0,
        "venus_with_benefics": 1.0 if venus_with_benefics else 0.0,
        "venus_with_malefics": 1.0 if venus_with_malefics else 0.0,
        "venus_strength": venus_strength,
        "venus_house_normalized": (venus_house - 1) / 11.0
    }


def analyze_darakaraka(chart_digest: Dict) -> Dict[str, float]:
    """
    Analyze Darakaraka (spouse significator in Jaimini).

    Darakaraka is the planet with lowest degree (excluding Rahu/Ketu).
    """
    planets_data = chart_digest.get("planets", {})

    # Calculate Chara Karakas
    karakas = compute_chara_karakas(chart_digest)

    # Find Darakaraka (7th karaka - lowest degree)
    planet_degrees = []
    for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
        p_data = planets_data.get(planet, {})
        degree = p_data.get("degree", 15.0)
        planet_degrees.append((planet, degree))

    planet_degrees.sort(key=lambda x: x[1])
    darakaraka = planet_degrees[0][0] if planet_degrees else "Venus"

    dk_data = planets_data.get(darakaraka, {})
    dk_house = dk_data.get("house", 1)
    dk_sign = dk_data.get("sign", "Aries")

    # Darakaraka quality
    dk_benefic = darakaraka in NATURAL_BENEFICS
    dk_in_kendra = dk_house in KENDRA_HOUSES
    dk_in_7 = dk_house == 7
    dk_exalted = dk_sign == EXALTATION_SIGNS.get(darakaraka, "")

    # Darakaraka index (0=Sun, 1=Moon, etc.)
    dk_index = PLANETS.index(darakaraka) if darakaraka in PLANETS else 0

    return {
        "darakaraka_index": dk_index / 8.0,
        "darakaraka_benefic": 1.0 if dk_benefic else 0.0,
        "darakaraka_in_kendra": 1.0 if dk_in_kendra else 0.0,
        "darakaraka_in_7": 1.0 if dk_in_7 else 0.0,
        "darakaraka_exalted": 1.0 if dk_exalted else 0.0,
        "darakaraka_house": (dk_house - 1) / 11.0
    }


def calculate_upapada(chart_digest: Dict) -> Dict[str, float]:
    """
    Calculate Upapada Lagna (UL) for marriage analysis.

    Upapada is the Arudha Pada of the 12th house.
    It shows the nature and quality of marriage.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    # Get 12th house lord
    lord_12 = get_house_lord(lagna_sign, 12)
    lord_12_house = planets_data.get(lord_12, {}).get("house", 1)

    # Calculate Upapada
    # Count from 12th house to its lord, then same count from lord
    distance = ((lord_12_house - 12) % 12)
    if distance == 0:
        distance = 12
    upapada_house = ((lord_12_house + distance - 1) % 12) + 1

    # Special rules: if UL falls in 12th or 6th from 12th, move to 10th
    if upapada_house == 12 or upapada_house == 5:
        upapada_house = ((upapada_house + 9) % 12) + 1

    # Analyze Upapada
    planets_in_ul = get_planets_in_house(chart_digest, upapada_house)
    benefics_in_ul = [p for p in planets_in_ul if p in NATURAL_BENEFICS]
    malefics_in_ul = [p for p in planets_in_ul if p in NATURAL_MALEFICS]

    # UL lord
    ul_sign = get_house_sign(lagna_sign, upapada_house)
    ul_lord = SIGN_LORDS.get(ul_sign, "Sun")
    ul_lord_house = planets_data.get(ul_lord, {}).get("house", 1)

    # UL lord in kendra from UL
    ul_lord_from_ul = ((ul_lord_house - upapada_house) % 12) + 1
    ul_lord_strong = ul_lord_from_ul in [1, 4, 7, 10]

    return {
        "upapada_house": (upapada_house - 1) / 11.0,
        "benefics_in_upapada": min(len(benefics_in_ul) / 2.0, 1.0),
        "malefics_in_upapada": min(len(malefics_in_ul) / 2.0, 1.0),
        "upapada_lord_strong": 1.0 if ul_lord_strong else 0.0,
        "upapada_quality": min(1.0, (
            0.3 if len(benefics_in_ul) > 0 else 0 +
            0.3 if ul_lord_strong else 0 +
            0.4 if len(malefics_in_ul) == 0 else 0.2
        ))
    }


def calculate_marriage_timing_indicators(
    chart_digest: Dict,
    target_date: datetime = None,
    dob: str = None
) -> Dict[str, float]:
    """
    Calculate marriage timing indicators.

    Based on:
    - Dasha of 7th lord / Venus
    - Jupiter/Saturn double transit
    - Age-based windows
    """
    if target_date is None:
        target_date = datetime.now()

    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    # Get 7th lord
    lord_7 = get_house_lord(lagna_sign, 7)

    # Check current dasha (simplified)
    from .dasha_features import compute_dasha_for_date
    moon_lon = planets_data.get("Moon", {}).get("longitude", 0.0)

    if dob is None:
        dob = chart_digest.get("dob", "1990-01-01")

    dasha = compute_dasha_for_date(moon_lon, dob, target_date)
    md_lord = dasha["mahadasha"]["lord"]
    ad_lord = dasha["antardasha"]["lord"]

    # Marriage-related dasha
    venus_dasha = md_lord == "Venus" or ad_lord == "Venus"
    lord_7_dasha = md_lord == lord_7 or ad_lord == lord_7
    jupiter_dasha = md_lord == "Jupiter" or ad_lord == "Jupiter"

    # Rahu/Ketu dasha (often delays or unconventional marriage)
    rahu_ketu_dasha = md_lord in ["Rahu", "Ketu"] or ad_lord in ["Rahu", "Ketu"]

    # Saturn dasha (delays but stable)
    saturn_dasha = md_lord == "Saturn" or ad_lord == "Saturn"

    # Calculate age
    try:
        birth_date = datetime.strptime(dob, "%Y-%m-%d")
        age = (target_date - birth_date).days / 365.25
    except:
        age = 30

    # Age-based marriage windows
    prime_marriage_age = 22 <= age <= 32
    late_marriage_age = age > 35

    return {
        "venus_dasha_active": 1.0 if venus_dasha else 0.0,
        "lord_7_dasha_active": 1.0 if lord_7_dasha else 0.0,
        "jupiter_dasha_active": 1.0 if jupiter_dasha else 0.0,
        "rahu_ketu_dasha": 1.0 if rahu_ketu_dasha else 0.0,
        "saturn_dasha": 1.0 if saturn_dasha else 0.0,
        "prime_marriage_age": 1.0 if prime_marriage_age else 0.0,
        "late_marriage_age": 1.0 if late_marriage_age else 0.0,
        "marriage_timing_score": min(1.0, (
            (0.3 if venus_dasha or lord_7_dasha else 0) +
            (0.2 if jupiter_dasha else 0) +
            (0.3 if prime_marriage_age else 0) +
            (0.2 if not rahu_ketu_dasha else 0.1)
        ))
    }


def predict_marriage_type(chart_digest: Dict) -> Dict[str, float]:
    """
    Predict likelihood of love vs arranged marriage.

    Based on:
    - 5th house (romance) influence on 7th
    - Venus strength and placement
    - Rahu influence (unconventional)
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    # 5th house (romance) connection to 7th (marriage)
    lord_5 = get_house_lord(lagna_sign, 5)
    lord_7 = get_house_lord(lagna_sign, 7)

    lord_5_house = planets_data.get(lord_5, {}).get("house", 1)
    lord_7_house = planets_data.get(lord_7, {}).get("house", 1)

    # 5-7 connection indicates love marriage
    lords_connected = lord_5_house == 7 or lord_7_house == 5 or lord_5 == lord_7

    # Venus in 5th or 7th
    venus_house = planets_data.get("Venus", {}).get("house", 1)
    venus_in_romance_houses = venus_house in [5, 7, 11]

    # Moon (emotions) connection to 7th
    moon_house = planets_data.get("Moon", {}).get("house", 1)
    moon_aspects_7 = moon_house == 7 or moon_house == 1

    # Rahu influence (unconventional, sometimes inter-caste/inter-religion)
    rahu_house = planets_data.get("Rahu", {}).get("house", 1)
    rahu_in_7 = rahu_house == 7
    rahu_with_venus = rahu_house == venus_house

    # Mars (passion) in 5th or 7th
    mars_house = planets_data.get("Mars", {}).get("house", 1)
    mars_passion = mars_house in [5, 7]

    # Love marriage indicators
    love_score = 0
    if lords_connected:
        love_score += 0.3
    if venus_in_romance_houses:
        love_score += 0.25
    if moon_aspects_7:
        love_score += 0.15
    if rahu_in_7 or rahu_with_venus:
        love_score += 0.2
    if mars_passion:
        love_score += 0.1

    # Arranged marriage indicators
    # Saturn influence, traditional signs, no 5-7 connection
    saturn_house = planets_data.get("Saturn", {}).get("house", 1)
    saturn_in_7 = saturn_house == 7
    traditional_lagna = lagna_sign in ["Taurus", "Cancer", "Capricorn"]

    arranged_score = 0
    if saturn_in_7:
        arranged_score += 0.3
    if not lords_connected:
        arranged_score += 0.25
    if traditional_lagna:
        arranged_score += 0.15
    if not rahu_in_7 and not rahu_with_venus:
        arranged_score += 0.2

    # Normalize
    total = love_score + arranged_score
    if total > 0:
        love_probability = love_score / total
    else:
        love_probability = 0.5

    return {
        "love_marriage_probability": min(love_probability, 1.0),
        "arranged_marriage_probability": min(1 - love_probability, 1.0),
        "5_7_lord_connection": 1.0 if lords_connected else 0.0,
        "venus_in_romance_houses": 1.0 if venus_in_romance_houses else 0.0,
        "rahu_influence": 1.0 if rahu_in_7 or rahu_with_venus else 0.0,
        "saturn_in_7": 1.0 if saturn_in_7 else 0.0
    }


def extract_relationship_features(
    chart_digest: Dict,
    target_date: datetime = None,
    dob: str = None
) -> np.ndarray:
    """
    Extract all relationship features.

    Total: 80 features
    - 7th House Analysis: 20
    - Venus Analysis: 15
    - Darakaraka: 10
    - Upapada: 10
    - Marriage Timing: 15
    - Marriage Type: 10
    """
    features = []

    # 7th House Analysis (20)
    house_7 = analyze_7th_house(chart_digest)
    for key in sorted(house_7.keys()):
        features.append(house_7[key])
    # Pad to 20
    while len(features) < 20:
        features.append(0.5)

    # Venus Analysis (15)
    venus = analyze_venus(chart_digest)
    for key in sorted(venus.keys()):
        features.append(venus[key])
    # Pad to 35
    while len(features) < 35:
        features.append(0.5)

    # Darakaraka (10)
    darakaraka = analyze_darakaraka(chart_digest)
    for key in sorted(darakaraka.keys()):
        features.append(darakaraka[key])
    # Pad to 45
    while len(features) < 45:
        features.append(0.5)

    # Upapada (10)
    upapada = calculate_upapada(chart_digest)
    for key in sorted(upapada.keys()):
        features.append(upapada[key])
    # Pad to 55
    while len(features) < 55:
        features.append(0.5)

    # Marriage Timing (15)
    timing = calculate_marriage_timing_indicators(chart_digest, target_date, dob)
    for key in sorted(timing.keys()):
        features.append(timing[key])
    # Pad to 70
    while len(features) < 70:
        features.append(0.5)

    # Marriage Type (10)
    marriage_type = predict_marriage_type(chart_digest)
    for key in sorted(marriage_type.keys()):
        features.append(marriage_type[key])
    # Pad to 80
    while len(features) < 80:
        features.append(0.5)

    return np.array(features[:80], dtype=np.float32)


def get_relationship_summary(chart_digest: Dict) -> Dict:
    """Get a summary of relationship indicators."""
    house_7 = analyze_7th_house(chart_digest)
    venus = analyze_venus(chart_digest)
    upapada = calculate_upapada(chart_digest)
    marriage_type = predict_marriage_type(chart_digest)

    return {
        "7th_house_strength": round(house_7["7th_house_strength"], 2),
        "venus_strength": round(venus["venus_strength"], 2),
        "manglik": house_7["manglik"] > 0.5,
        "upapada_quality": round(upapada["upapada_quality"], 2),
        "love_marriage_probability": round(marriage_type["love_marriage_probability"], 2),
        "marriage_indicators": {
            "jupiter_aspects_7": house_7["jupiter_aspects_7"] > 0.5,
            "venus_combust": venus["venus_combust"] > 0.5,
            "saturn_influence": house_7["saturn_influence_7"] > 0.5,
            "rahu_in_7": house_7["rahu_in_7"] > 0.5
        }
    }
