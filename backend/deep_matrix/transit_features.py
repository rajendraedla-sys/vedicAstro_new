"""
Transit Feature Extraction
==========================

Extracts 200 transit-related features:
- Transit positions (45)
- House-based transit features (60)
- Special transit patterns (50)
- Dasha-transit interactions (45)
"""

import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime

from .constants import (
    PLANETS, PLANET_INDEX, SIGN_INDEX, SIGNS,
    GOCHARA_FAVORABLE, TRANSIT_DURATIONS,
    NATURAL_BENEFICS, NATURAL_MALEFICS
)


def calculate_house_from_moon(natal_moon_house: int, transit_house: int) -> int:
    """
    Calculate transit house from natal Moon's perspective.

    In Vedic astrology, transits are primarily judged from Moon sign.

    Args:
        natal_moon_house: House where natal Moon is placed (1-12)
        transit_house: House where transiting planet is (1-12)

    Returns:
        House from Moon (1-12)
    """
    diff = ((transit_house - natal_moon_house) % 12)
    return diff + 1 if diff >= 0 else diff + 13


def is_transit_favorable(planet: str, house_from_moon: int) -> bool:
    """
    Check if a transit is favorable based on house from Moon.
    """
    favorable_houses = GOCHARA_FAVORABLE.get(planet, [])
    return house_from_moon in favorable_houses


def check_sade_sati(natal_moon_sign_index: int, transit_saturn_sign_index: int) -> Tuple[bool, int]:
    """
    Check if Sade-Sati (7.5 year Saturn transit) is active.

    Sade-Sati occurs when Saturn transits:
    - 12th from Moon (rising phase)
    - 1st (same as Moon - peak phase)
    - 2nd from Moon (setting phase)

    Returns:
        (is_active, phase)
        phase: 0=not active, 1=rising, 2=peak, 3=setting
    """
    diff = ((transit_saturn_sign_index - natal_moon_sign_index) % 12)

    if diff == 11:  # 12th from Moon
        return True, 1
    elif diff == 0:  # Same as Moon
        return True, 2
    elif diff == 1:  # 2nd from Moon
        return True, 3
    else:
        return False, 0


def check_kantaka_shani(natal_moon_sign_index: int, transit_saturn_sign_index: int) -> bool:
    """
    Check if Kantaka Shani (Saturn in 4th from Moon) is active.

    Also called Small Panoti - 2.5 years of challenges.
    """
    diff = ((transit_saturn_sign_index - natal_moon_sign_index) % 12)
    return diff == 3  # 4th from Moon


def extract_transit_features(
    chart_digest: Dict,
    target_date: datetime = None,
    transit_positions: Dict = None
) -> np.ndarray:
    """
    Extract transit features.

    Transit positions (45):
    - For each planet: house from Moon, favorable, over natal, aspect natal, strength

    House-based features (60):
    - For each house: benefic count, malefic count, net strength, activation, sarvashtaka

    Special patterns (50):
    - Sade-sati, kantaka shani, returns, etc.

    Dasha-transit interactions (45):
    - Support for MD, AD, trigger potential

    Total: 200 features

    Args:
        chart_digest: Natal chart data
        target_date: Date for transit computation
        transit_positions: Optional pre-computed transit positions

    Returns:
        numpy array of 200 float32 features
    """
    if target_date is None:
        target_date = datetime.now()

    planets_data = chart_digest.get("planets", {})

    # Get natal Moon position
    natal_moon_house = planets_data.get("Moon", {}).get("house", 1)
    natal_moon_sign = planets_data.get("Moon", {}).get("sign", "Aries")
    natal_moon_sign_idx = SIGN_INDEX.get(natal_moon_sign, 0)

    # If transit positions not provided, use natal as approximation
    # In production, this would come from ephemeris for target_date
    if transit_positions is None:
        transit_positions = {}
        for planet in PLANETS:
            p_data = planets_data.get(planet, {})
            transit_positions[planet] = {
                "sign": p_data.get("sign", "Aries"),
                "sign_index": SIGN_INDEX.get(p_data.get("sign", "Aries"), 0),
                "house": p_data.get("house", 1),
                "longitude": p_data.get("longitude", 0.0)
            }

    features = []

    # === TRANSIT POSITIONS (45 = 9 × 5) ===
    for planet in PLANETS:
        t_pos = transit_positions.get(planet, {})
        t_house = t_pos.get("house", 1)
        t_sign_idx = t_pos.get("sign_index", 0)

        # 1. House from Moon
        house_from_moon = calculate_house_from_moon(natal_moon_house, t_house)
        features.append((house_from_moon - 1) / 11.0)

        # 2. Favorable transit
        favorable = 1.0 if is_transit_favorable(planet, house_from_moon) else 0.0
        features.append(favorable)

        # 3. Over natal position (conjunction with natal)
        natal_house = planets_data.get(planet, {}).get("house", 1)
        over_natal = 1.0 if t_house == natal_house else 0.0
        features.append(over_natal)

        # 4. Aspecting natal position
        house_diff = abs(t_house - natal_house)
        if house_diff > 6:
            house_diff = 12 - house_diff
        aspect_natal = 1.0 if house_diff == 6 else 0.0  # Opposition
        features.append(aspect_natal)

        # 5. Transit strength (based on favorability and dignity)
        strength = favorable * 0.7 + 0.3  # Base strength with favorability boost
        features.append(strength)

    # === HOUSE-BASED TRANSIT FEATURES (60 = 12 × 5) ===
    for house in range(1, 13):
        # Count benefics and malefics transiting this house
        benefic_count = 0
        malefic_count = 0

        for planet in PLANETS:
            t_pos = transit_positions.get(planet, {})
            t_house = t_pos.get("house", 1)

            if t_house == house:
                if planet in NATURAL_BENEFICS:
                    benefic_count += 1
                elif planet in NATURAL_MALEFICS:
                    malefic_count += 1

        # 1. Benefic count
        features.append(min(benefic_count / 4.0, 1.0))

        # 2. Malefic count
        features.append(min(malefic_count / 4.0, 1.0))

        # 3. Net strength
        net = (benefic_count - malefic_count + 4) / 8.0  # Normalize
        features.append(net)

        # 4. Activation level
        activation = min((benefic_count + malefic_count) / 3.0, 1.0)
        features.append(activation)

        # 5. Sarvashtaka placeholder
        features.append(0.5)  # Would need actual computation

    # === SPECIAL TRANSIT PATTERNS (50) ===

    # Sade-Sati check
    saturn_transit = transit_positions.get("Saturn", {})
    saturn_sign_idx = saturn_transit.get("sign_index", 0)
    sade_sati_active, sade_sati_phase = check_sade_sati(natal_moon_sign_idx, saturn_sign_idx)

    features.append(1.0 if sade_sati_active else 0.0)
    features.append(sade_sati_phase / 3.0)

    # Kantaka Shani
    kantaka = check_kantaka_shani(natal_moon_sign_idx, saturn_sign_idx)
    features.append(1.0 if kantaka else 0.0)

    # Jupiter return (Jupiter in same sign as natal)
    jupiter_transit = transit_positions.get("Jupiter", {})
    natal_jupiter_sign = planets_data.get("Jupiter", {}).get("sign", "Aries")
    jupiter_return = jupiter_transit.get("sign", "") == natal_jupiter_sign
    features.append(1.0 if jupiter_return else 0.0)

    # Saturn return
    saturn_natal_sign = planets_data.get("Saturn", {}).get("sign", "Aries")
    saturn_return = saturn_transit.get("sign", "") == saturn_natal_sign
    features.append(1.0 if saturn_return else 0.0)

    # Pad to 50
    for _ in range(45):
        features.append(0.0)

    # === DASHA-TRANSIT INTERACTIONS (45 = 9 × 5 - some extras) ===
    for planet in PLANETS:
        t_pos = transit_positions.get(planet, {})
        t_house = t_pos.get("house", 1)

        # Simplified: check if transit supports dasha (placeholder logic)
        # Would need actual dasha lord comparison

        # 1. Supports MD (placeholder)
        features.append(0.5)

        # 2. Supports AD (placeholder)
        features.append(0.5)

        # 3. Dasha trigger (placeholder)
        features.append(0.0)

    # Pad to 45
    for _ in range(18):
        features.append(0.0)

    return np.array(features, dtype=np.float32)


def get_transit_summary(
    chart_digest: Dict,
    target_date: datetime = None,
    transit_positions: Dict = None
) -> Dict:
    """
    Get human-readable transit summary.
    """
    if target_date is None:
        target_date = datetime.now()

    planets_data = chart_digest.get("planets", {})
    natal_moon_house = planets_data.get("Moon", {}).get("house", 1)
    natal_moon_sign = planets_data.get("Moon", {}).get("sign", "Aries")
    natal_moon_sign_idx = SIGN_INDEX.get(natal_moon_sign, 0)

    if transit_positions is None:
        transit_positions = {}
        for planet in PLANETS:
            p_data = planets_data.get(planet, {})
            transit_positions[planet] = {
                "sign": p_data.get("sign", "Aries"),
                "sign_index": SIGN_INDEX.get(p_data.get("sign", "Aries"), 0),
                "house": p_data.get("house", 1)
            }

    summary = {
        "date": target_date.strftime("%Y-%m-%d"),
        "natal_moon_sign": natal_moon_sign,
        "transits": {},
        "special_transits": [],
        "favorable_transits": [],
        "challenging_transits": []
    }

    for planet in PLANETS:
        t_pos = transit_positions.get(planet, {})
        t_house = t_pos.get("house", 1)
        t_sign = t_pos.get("sign", "Aries")

        house_from_moon = calculate_house_from_moon(natal_moon_house, t_house)
        favorable = is_transit_favorable(planet, house_from_moon)

        summary["transits"][planet] = {
            "sign": t_sign,
            "house": t_house,
            "house_from_moon": house_from_moon,
            "favorable": favorable
        }

        if favorable:
            summary["favorable_transits"].append({
                "planet": planet,
                "house_from_moon": house_from_moon,
                "interpretation": f"{planet} transiting {house_from_moon}th from Moon - favorable for {planet}'s significations"
            })
        else:
            summary["challenging_transits"].append({
                "planet": planet,
                "house_from_moon": house_from_moon,
                "interpretation": f"{planet} transiting {house_from_moon}th from Moon - challenges related to {planet}"
            })

    # Special transits
    saturn_transit = transit_positions.get("Saturn", {})
    saturn_sign_idx = saturn_transit.get("sign_index", 0)

    sade_sati_active, sade_sati_phase = check_sade_sati(natal_moon_sign_idx, saturn_sign_idx)
    if sade_sati_active:
        phase_names = {1: "Rising (12th)", 2: "Peak (1st)", 3: "Setting (2nd)"}
        summary["special_transits"].append({
            "name": "Sade-Sati",
            "phase": phase_names.get(sade_sati_phase, "Unknown"),
            "interpretation": f"Saturn's 7.5 year transit is active in {phase_names.get(sade_sati_phase)} phase"
        })

    if check_kantaka_shani(natal_moon_sign_idx, saturn_sign_idx):
        summary["special_transits"].append({
            "name": "Kantaka Shani",
            "interpretation": "Saturn in 4th from Moon - period of obstacles and delays (2.5 years)"
        })

    return summary
