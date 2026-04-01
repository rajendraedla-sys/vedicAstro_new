"""
Planet Feature Extraction
=========================

Extracts 63 basic planet position features:
- 9 planets × 7 features each
- Longitude, sign, house, degree, nakshatra, pada, nakshatra lord
"""

import numpy as np
from typing import Dict

from .constants import (
    PLANETS, PLANET_INDEX, SIGN_INDEX, NAKSHATRA_INDEX,
    NAKSHATRAS, NAKSHATRA_LORDS, NAKSHATRA_SPAN
)


def get_nakshatra_info(longitude: float) -> tuple:
    """
    Get nakshatra information from longitude.

    Args:
        longitude: Ecliptic longitude (0-360)

    Returns:
        (nakshatra_index, pada, nakshatra_lord_index, position_in_nakshatra)
    """
    # Each nakshatra spans 13.333... degrees
    nakshatra_index = int(longitude / NAKSHATRA_SPAN)
    nakshatra_index = min(nakshatra_index, 26)  # Ensure valid index

    # Position within nakshatra (0-1)
    position_in_nakshatra = (longitude % NAKSHATRA_SPAN) / NAKSHATRA_SPAN

    # Pada (1-4), each nakshatra has 4 padas of 3.333... degrees
    pada_span = NAKSHATRA_SPAN / 4
    pada = int((longitude % NAKSHATRA_SPAN) / pada_span) + 1
    pada = min(pada, 4)  # Ensure valid pada

    # Nakshatra lord
    nakshatra_name = NAKSHATRAS[nakshatra_index]
    nakshatra_lord = NAKSHATRA_LORDS.get(nakshatra_name, "Ketu")
    nakshatra_lord_index = PLANET_INDEX.get(nakshatra_lord, 8)

    return nakshatra_index, pada, nakshatra_lord_index, position_in_nakshatra


def extract_planet_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract planet position features.

    For each of 9 planets, extracts:
    1. longitude_normalized: Full longitude normalized to 0-1
    2. sign_index: Sign number (0-11)
    3. house: House number (0-11)
    4. degree_in_sign: Degree within sign (0-30)
    5. nakshatra_index: Nakshatra index (0-26)
    6. pada: Pada within nakshatra (1-4)
    7. nakshatra_lord_index: Index of nakshatra lord planet

    Total: 9 × 7 = 63 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 63 float32 features
    """
    planets = chart_digest.get("planets", {})
    features = []

    for planet in PLANETS:
        p_data = planets.get(planet, {})

        # Get raw values
        longitude = p_data.get("longitude", 0.0)
        sign_name = p_data.get("sign", "Aries")
        house = p_data.get("house", 1)
        degree = p_data.get("degree", 0.0)

        # Normalize longitude to 0-1
        longitude_normalized = longitude / 360.0

        # Sign index (0-11)
        sign_index = SIGN_INDEX.get(sign_name, 0) / 11.0  # Normalize

        # House (normalize to 0-1)
        house_normalized = (house - 1) / 11.0

        # Degree in sign (normalize to 0-1)
        degree_normalized = min(degree, 30.0) / 30.0

        # Nakshatra info
        nak_idx, pada, nak_lord_idx, _ = get_nakshatra_info(longitude)
        nakshatra_normalized = nak_idx / 26.0
        pada_normalized = (pada - 1) / 3.0  # 0-1
        nak_lord_normalized = nak_lord_idx / 8.0  # 0-1

        features.extend([
            longitude_normalized,
            sign_index,
            house_normalized,
            degree_normalized,
            nakshatra_normalized,
            pada_normalized,
            nak_lord_normalized
        ])

    return np.array(features, dtype=np.float32)


def get_planet_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable planet summary for debugging.
    """
    planets = chart_digest.get("planets", {})
    summary = {}

    for planet in PLANETS:
        p_data = planets.get(planet, {})
        longitude = p_data.get("longitude", 0.0)
        nak_idx, pada, nak_lord_idx, _ = get_nakshatra_info(longitude)

        summary[planet] = {
            "sign": p_data.get("sign", "Unknown"),
            "house": p_data.get("house", 1),
            "degree": round(p_data.get("degree", 0.0), 2),
            "nakshatra": NAKSHATRAS[nak_idx],
            "pada": pada,
            "nakshatra_lord": PLANETS[nak_lord_idx]
        }

    return summary
