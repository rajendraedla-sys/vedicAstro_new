"""
Timing Features
===============

Extracts 50 timing-related features:
- Age-based progression indicators (15)
- Dasha-transit correlation (20)
- Event timing windows (15)
"""

import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime
from dateutil.relativedelta import relativedelta

from .constants import (
    PLANETS, PLANET_INDEX, DASHA_YEARS, DASHA_SEQUENCE,
    KENDRA_HOUSES, TRIKONA_HOUSES
)
from .dasha_features import compute_dasha_for_date, get_dasha_lord_relationship


def compute_age_progression(dob: str, target_date: datetime) -> Dict[str, float]:
    """
    Compute age-based progression indicators.

    Various astrological systems use age for timing:
    - Vimshottari: 120-year cycle
    - Yogini: 36-year cycle
    - Planetary maturation ages
    """
    try:
        birth_date = datetime.strptime(dob, "%Y-%m-%d")
    except:
        birth_date = datetime.now() - relativedelta(years=30)

    age_days = (target_date - birth_date).days
    age_years = age_days / 365.25

    # Vimshottari cycle position (120 years)
    vimshottari_position = (age_years % 120) / 120

    # Yogini cycle position (36 years)
    yogini_position = (age_years % 36) / 36

    # Planetary maturation ages
    # Sun: 22, Moon: 24, Mars: 28, Mercury: 32, Jupiter: 16,
    # Venus: 25, Saturn: 36, Rahu: 42, Ketu: 48
    maturation_ages = {
        "Sun": 22, "Moon": 24, "Mars": 28, "Mercury": 32,
        "Jupiter": 16, "Venus": 25, "Saturn": 36, "Rahu": 42, "Ketu": 48
    }

    # Check which planets have matured
    matured_planets = {
        p: 1.0 if age_years >= age else age_years / age
        for p, age in maturation_ages.items()
    }

    # Key age windows
    saturn_return_1 = 1.0 if 27 <= age_years <= 30 else 0.0
    saturn_return_2 = 1.0 if 56 <= age_years <= 59 else 0.0
    jupiter_return_1 = 1.0 if 11 <= age_years <= 13 else 0.0
    jupiter_return_2 = 1.0 if 23 <= age_years <= 25 else 0.0

    return {
        "age_years": age_years,
        "vimshottari_position": vimshottari_position,
        "yogini_position": yogini_position,
        "matured_planets": matured_planets,
        "saturn_return_1": saturn_return_1,
        "saturn_return_2": saturn_return_2,
        "jupiter_return_1": jupiter_return_1,
        "jupiter_return_2": jupiter_return_2
    }


def compute_dasha_transit_correlation(
    chart_digest: Dict,
    target_date: datetime,
    dob: str,
    transit_positions: Dict = None
) -> Dict[str, float]:
    """
    Compute correlation between dasha lords and transits.

    Strong correlation indicates higher event probability.
    """
    planets_data = chart_digest.get("planets", {})

    # Get current dasha
    moon_lon = planets_data.get("Moon", {}).get("longitude", 0.0)
    dasha = compute_dasha_for_date(moon_lon, dob, target_date)

    md_lord = dasha["mahadasha"]["lord"]
    ad_lord = dasha["antardasha"]["lord"]

    if transit_positions is None:
        transit_positions = {
            p: planets_data.get(p, {}).get("house", 1) for p in PLANETS
        }

    # MD lord transit position
    md_transit_house = transit_positions.get(md_lord, 1)
    md_natal_house = planets_data.get(md_lord, {}).get("house", 1)

    # AD lord transit position
    ad_transit_house = transit_positions.get(ad_lord, 1)
    ad_natal_house = planets_data.get(ad_lord, {}).get("house", 1)

    # Correlation indicators
    md_returning = 1.0 if md_transit_house == md_natal_house else 0.0
    ad_returning = 1.0 if ad_transit_house == ad_natal_house else 0.0

    # Dasha lords in kendra/trikona from each other
    house_diff = abs(md_transit_house - ad_transit_house)
    if house_diff > 6:
        house_diff = 12 - house_diff

    lords_harmonious = 1.0 if house_diff in [0, 3, 6, 4, 8] else 0.0

    # Transit benefics aspecting dasha lords
    benefic_support = 0
    for planet in ["Jupiter", "Venus"]:
        p_transit = transit_positions.get(planet, 1)
        if abs(p_transit - md_transit_house) in [0, 6]:
            benefic_support += 1
        if abs(p_transit - ad_transit_house) in [0, 6]:
            benefic_support += 1

    return {
        "md_returning": md_returning,
        "ad_returning": ad_returning,
        "lords_harmonious": lords_harmonious,
        "benefic_support": benefic_support / 4.0,
        "md_in_kendra": 1.0 if md_transit_house in KENDRA_HOUSES else 0.0,
        "ad_in_trikona": 1.0 if ad_transit_house in TRIKONA_HOUSES else 0.0
    }


def compute_event_windows(
    chart_digest: Dict,
    target_date: datetime,
    dob: str
) -> Dict[str, float]:
    """
    Compute event timing window indicators.

    Returns probabilities for different types of events
    based on current astrological configuration.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    # Get dasha info
    moon_lon = planets_data.get("Moon", {}).get("longitude", 0.0)
    dasha = compute_dasha_for_date(moon_lon, dob, target_date)

    md_lord = dasha["mahadasha"]["lord"]
    ad_lord = dasha["antardasha"]["lord"]

    # Marriage window (7th house activation)
    from .house_lord_features import get_house_lord
    lord_7 = get_house_lord(lagna_sign, 7)
    marriage_indicator = 0
    if md_lord == lord_7 or ad_lord == lord_7:
        marriage_indicator += 0.4
    if md_lord == "Venus" or ad_lord == "Venus":
        marriage_indicator += 0.3
    # Jupiter transiting 7th would add more (need transit data)

    # Career window (10th house activation)
    lord_10 = get_house_lord(lagna_sign, 10)
    career_indicator = 0
    if md_lord == lord_10 or ad_lord == lord_10:
        career_indicator += 0.4
    if md_lord == "Saturn" or ad_lord == "Sun":
        career_indicator += 0.2

    # Children window (5th house activation)
    lord_5 = get_house_lord(lagna_sign, 5)
    children_indicator = 0
    if md_lord == lord_5 or ad_lord == lord_5:
        children_indicator += 0.4
    if md_lord == "Jupiter" or ad_lord == "Jupiter":
        children_indicator += 0.3

    # Health concern window (6th, 8th house lords in dasha)
    lord_6 = get_house_lord(lagna_sign, 6)
    lord_8 = get_house_lord(lagna_sign, 8)
    health_concern = 0
    if md_lord == lord_6 or md_lord == lord_8:
        health_concern += 0.3
    if ad_lord == lord_6 or ad_lord == lord_8:
        health_concern += 0.2

    return {
        "marriage_window": min(marriage_indicator, 1.0),
        "career_window": min(career_indicator, 1.0),
        "children_window": min(children_indicator, 1.0),
        "health_concern": min(health_concern, 1.0),
        "overall_auspicious": max(marriage_indicator, career_indicator, children_indicator)
    }


def extract_timing_features(
    chart_digest: Dict,
    target_date: datetime = None,
    dob: str = None
) -> np.ndarray:
    """
    Extract timing-related features.

    Age progression (15):
    - Vimshottari position, Yogini position
    - Planet maturation status (9)
    - Saturn/Jupiter return indicators (4)

    Dasha-transit correlation (20):
    - Various correlation indicators

    Event windows (15):
    - Marriage, career, children, health indicators

    Total: 50 features
    """
    if target_date is None:
        target_date = datetime.now()

    if dob is None:
        dob = chart_digest.get("dob", "1990-01-01")

    features = []

    # ========== AGE PROGRESSION (15) ==========
    age_info = compute_age_progression(dob, target_date)

    features.append(min(age_info["age_years"] / 100, 1.0))  # Normalized age
    features.append(age_info["vimshottari_position"])
    features.append(age_info["yogini_position"])

    # Planet maturation (9)
    for planet in PLANETS:
        features.append(age_info["matured_planets"].get(planet, 0.5))

    # Return indicators (4)
    features.append(age_info["saturn_return_1"])
    features.append(age_info["saturn_return_2"])
    features.append(age_info["jupiter_return_1"])
    features.append(age_info["jupiter_return_2"])

    # ========== DASHA-TRANSIT CORRELATION (20) ==========
    correlation = compute_dasha_transit_correlation(chart_digest, target_date, dob)

    features.append(correlation["md_returning"])
    features.append(correlation["ad_returning"])
    features.append(correlation["lords_harmonious"])
    features.append(correlation["benefic_support"])
    features.append(correlation["md_in_kendra"])
    features.append(correlation["ad_in_trikona"])

    # Pad to 20
    for _ in range(14):
        features.append(0.5)

    # ========== EVENT WINDOWS (15) ==========
    windows = compute_event_windows(chart_digest, target_date, dob)

    features.append(windows["marriage_window"])
    features.append(windows["career_window"])
    features.append(windows["children_window"])
    features.append(windows["health_concern"])
    features.append(windows["overall_auspicious"])

    # Pad to 15
    for _ in range(10):
        features.append(0.5)

    return np.array(features, dtype=np.float32)


def get_timing_summary(
    chart_digest: Dict,
    target_date: datetime = None,
    dob: str = None
) -> Dict:
    """Get timing analysis summary."""
    if target_date is None:
        target_date = datetime.now()

    if dob is None:
        dob = chart_digest.get("dob", "1990-01-01")

    age_info = compute_age_progression(dob, target_date)
    windows = compute_event_windows(chart_digest, target_date, dob)

    summary = {
        "age": round(age_info["age_years"], 1),
        "vimshottari_cycle_position": f"{age_info['vimshottari_position']*100:.1f}%",
        "matured_planets": [
            p for p, v in age_info["matured_planets"].items() if v >= 1.0
        ],
        "active_windows": [],
        "caution_periods": []
    }

    if windows["marriage_window"] > 0.5:
        summary["active_windows"].append({
            "type": "Marriage/Partnership",
            "strength": round(windows["marriage_window"], 2)
        })

    if windows["career_window"] > 0.5:
        summary["active_windows"].append({
            "type": "Career Advancement",
            "strength": round(windows["career_window"], 2)
        })

    if windows["children_window"] > 0.5:
        summary["active_windows"].append({
            "type": "Children/Creativity",
            "strength": round(windows["children_window"], 2)
        })

    if windows["health_concern"] > 0.4:
        summary["caution_periods"].append({
            "type": "Health Attention",
            "level": round(windows["health_concern"], 2)
        })

    if age_info["saturn_return_1"] > 0 or age_info["saturn_return_2"] > 0:
        summary["caution_periods"].append({
            "type": "Saturn Return Period",
            "interpretation": "Major life restructuring phase"
        })

    return summary
