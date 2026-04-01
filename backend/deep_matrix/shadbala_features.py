"""
Shadbala Feature Extraction
===========================

Extracts 63 shadbala (6-fold strength) features:
- 9 planets × 7 strength components
- Sthana, Dig, Kala, Cheshta, Naisargika, Drig, Total
"""

import numpy as np
from typing import Dict, Tuple
from datetime import datetime

from .constants import (
    PLANETS, PLANET_INDEX, SIGN_INDEX, SIGNS, SIGN_LORDS,
    KENDRA_HOUSES, EXALTATION_SIGNS, EXALTATION_DEGREES,
    DEBILITATION_SIGNS, OWN_SIGNS, MOOLATRIKONA_SIGNS,
    DIG_BALA_HOUSES, SHADBALA_MINIMUM_RUPAS,
    NATURAL_BENEFICS, NATURAL_MALEFICS
)


def calculate_uchcha_bala(planet: str, sign: str, degree: float) -> float:
    """
    Calculate Uchcha Bala (exaltation strength).

    Maximum at exact exaltation degree, zero at debilitation.
    Range: 0-60 virupas
    """
    if planet in ["Rahu", "Ketu"]:
        return 30.0  # Neutral for nodes

    exalt_sign = EXALTATION_SIGNS.get(planet)
    exalt_deg = EXALTATION_DEGREES.get(planet, 15)
    debil_sign = DEBILITATION_SIGNS.get(planet)

    # Calculate position relative to exaltation
    sign_index = SIGN_INDEX.get(sign, 0)
    exalt_sign_index = SIGN_INDEX.get(exalt_sign, 0) if exalt_sign else 0

    # Convert to full longitude
    longitude = sign_index * 30 + degree
    exalt_longitude = exalt_sign_index * 30 + exalt_deg

    # Distance from exaltation (0-180)
    distance = abs(longitude - exalt_longitude)
    if distance > 180:
        distance = 360 - distance

    # Maximum strength at exaltation, zero at debilitation (180° away)
    uchcha_bala = (180 - distance) / 180 * 60

    return max(0, uchcha_bala)


def calculate_sthana_bala(planet: str, sign: str, degree: float, house: int) -> float:
    """
    Calculate Sthana Bala (positional strength).

    Components:
    - Uchcha Bala (exaltation)
    - Saptavargaja Bala (dignity in 7 vargas)
    - Ojhayugma Bala (odd/even)
    - Kendradi Bala (house position)
    - Drekkana Bala (decanate)

    Returns normalized 0-1 score.
    """
    # Uchcha Bala
    uchcha = calculate_uchcha_bala(planet, sign, degree)

    # Kendradi Bala
    if house in KENDRA_HOUSES:
        kendradi = 60
    elif house in [2, 5, 8, 11]:  # Panapara
        kendradi = 30
    else:  # Apoklima
        kendradi = 15

    # Ojhayugma Bala (simplified)
    sign_index = SIGN_INDEX.get(sign, 0)
    if planet in ["Moon", "Venus"]:
        ojha = 15 if sign_index % 2 == 1 else 0  # Even signs
    else:
        ojha = 15 if sign_index % 2 == 0 else 0  # Odd signs

    # Own/Moolatrikona bonus
    dignity_bonus = 0
    if sign in OWN_SIGNS.get(planet, []):
        dignity_bonus = 30
    elif planet in MOOLATRIKONA_SIGNS:
        mt_sign, mt_start, mt_end = MOOLATRIKONA_SIGNS[planet]
        if sign == mt_sign and mt_start <= degree <= mt_end:
            dignity_bonus = 45

    total = uchcha + kendradi + ojha + dignity_bonus
    return min(total / 180, 1.0)  # Normalize


def calculate_dig_bala(planet: str, house: int) -> float:
    """
    Calculate Dig Bala (directional strength).

    Each planet is strongest in a specific direction/house:
    - Sun, Mars: 10th (south)
    - Moon, Venus: 4th (north)
    - Mercury, Jupiter: 1st (east)
    - Saturn: 7th (west)

    Range: 0-60 virupas, normalized to 0-1.
    """
    if planet in ["Rahu", "Ketu"]:
        return 0.5  # Neutral for nodes

    strongest_house = DIG_BALA_HOUSES.get(planet, 1)

    # Distance from strongest house
    distance = abs(house - strongest_house)
    if distance > 6:
        distance = 12 - distance

    # Maximum at strongest, zero at opposite (6 houses away)
    dig_bala = (6 - distance) / 6

    return max(0, dig_bala)


def calculate_kala_bala(planet: str, birth_hour: int = 12) -> float:
    """
    Calculate Kala Bala (temporal strength).

    Simplified version considering:
    - Day/night birth
    - Planet's natural temporal strength

    Range: 0-1
    """
    is_day = 6 <= birth_hour < 18

    # Diurnal planets (Sun, Jupiter, Saturn) stronger in day
    # Nocturnal planets (Moon, Venus, Mars) stronger at night
    if planet in ["Sun", "Jupiter", "Saturn"]:
        kala = 0.7 if is_day else 0.3
    elif planet in ["Moon", "Venus", "Mars"]:
        kala = 0.3 if is_day else 0.7
    elif planet == "Mercury":
        kala = 0.5  # Mercury is neutral
    else:
        kala = 0.5  # Nodes neutral

    return kala


def calculate_cheshta_bala(planet: str, is_retrograde: bool, speed_ratio: float = 1.0) -> float:
    """
    Calculate Cheshta Bala (motional strength).

    Based on planet's motion:
    - Direct and fast: high strength
    - Retrograde: mixed (traditionally strong in some ways)
    - Stationary: very strong (concentrated energy)

    Range: 0-1
    """
    if planet in ["Sun", "Moon"]:
        # Luminaries always direct
        return 0.6

    if planet in ["Rahu", "Ketu"]:
        # Nodes always retrograde
        return 0.5

    if is_retrograde:
        # Retrograde gives strength in some contexts
        return 0.7 if speed_ratio > 0.5 else 0.5

    # Direct motion
    if speed_ratio > 1.2:
        return 0.8  # Fast
    elif speed_ratio < 0.3:
        return 0.9  # Stationary (very strong)
    else:
        return 0.6  # Normal


def calculate_naisargika_bala(planet: str) -> float:
    """
    Calculate Naisargika Bala (natural strength).

    Fixed strength based on planet's inherent nature.
    Sun is strongest, Saturn weakest.

    Normalized to 0-1.
    """
    natural_strengths = {
        "Sun": 60,
        "Moon": 51.43,
        "Venus": 42.86,
        "Jupiter": 34.29,
        "Mercury": 25.71,
        "Mars": 17.14,
        "Saturn": 8.57,
        "Rahu": 30,
        "Ketu": 30
    }

    return natural_strengths.get(planet, 30) / 60


def calculate_drig_bala(planet: str, chart_digest: Dict) -> float:
    """
    Calculate Drig Bala (aspectual strength).

    Positive from benefic aspects, negative from malefic.
    Simplified implementation.

    Range: -0.5 to 0.5, shifted to 0-1.
    """
    planets_data = chart_digest.get("planets", {})
    planet_house = planets_data.get(planet, {}).get("house", 1)

    drig_value = 0

    for other in PLANETS:
        if other == planet:
            continue

        other_house = planets_data.get(other, {}).get("house", 1)
        house_diff = ((planet_house - other_house) % 12) + 1

        # Check if other planet aspects this planet
        if house_diff == 7:  # All planets have 7th aspect
            if other in NATURAL_BENEFICS:
                drig_value += 0.1
            elif other in NATURAL_MALEFICS:
                drig_value -= 0.1

    # Normalize to 0-1
    return (drig_value + 0.5)


def extract_shadbala_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract shadbala features for all planets.

    For each of 9 planets, extracts 7 features (all normalized 0-1):
    1. sthana_bala: Positional strength
    2. dig_bala: Directional strength
    3. kala_bala: Temporal strength
    4. cheshta_bala: Motional strength
    5. naisargika_bala: Natural strength
    6. drig_bala: Aspectual strength
    7. total_bala: Combined strength

    Total: 9 × 7 = 63 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 63 float32 features
    """
    planets_data = chart_digest.get("planets", {})
    features = []

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        sign = p_data.get("sign", "Aries")
        degree = p_data.get("degree", 15.0)
        house = p_data.get("house", 1)
        is_retro = p_data.get("retrograde", False)
        speed = p_data.get("speed", 1.0)

        # Calculate each bala
        sthana = calculate_sthana_bala(planet, sign, degree, house)
        dig = calculate_dig_bala(planet, house)
        kala = calculate_kala_bala(planet)
        cheshta = calculate_cheshta_bala(planet, is_retro, speed if speed else 1.0)
        naisargika = calculate_naisargika_bala(planet)
        drig = calculate_drig_bala(planet, chart_digest)

        # Total (weighted average)
        total = (sthana * 0.25 + dig * 0.15 + kala * 0.15 +
                cheshta * 0.15 + naisargika * 0.15 + drig * 0.15)

        features.extend([
            sthana,
            dig,
            kala,
            cheshta,
            naisargika,
            drig,
            total
        ])

    return np.array(features, dtype=np.float32)


def get_shadbala_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable shadbala summary.
    """
    planets_data = chart_digest.get("planets", {})

    summary = {
        "planet_strengths": {},
        "strongest_planet": None,
        "weakest_planet": None,
        "strength_ranking": []
    }

    strengths = []

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        sign = p_data.get("sign", "Aries")
        degree = p_data.get("degree", 15.0)
        house = p_data.get("house", 1)
        is_retro = p_data.get("retrograde", False)

        sthana = calculate_sthana_bala(planet, sign, degree, house)
        dig = calculate_dig_bala(planet, house)
        kala = calculate_kala_bala(planet)
        cheshta = calculate_cheshta_bala(planet, is_retro)
        naisargika = calculate_naisargika_bala(planet)
        drig = calculate_drig_bala(planet, chart_digest)

        total = (sthana + dig + kala + cheshta + naisargika + drig) / 6

        # Check against minimum required
        min_required = SHADBALA_MINIMUM_RUPAS.get(planet, 5.0) / 10  # Normalize
        is_strong = total > min_required

        summary["planet_strengths"][planet] = {
            "sthana_bala": round(sthana, 2),
            "dig_bala": round(dig, 2),
            "kala_bala": round(kala, 2),
            "cheshta_bala": round(cheshta, 2),
            "naisargika_bala": round(naisargika, 2),
            "drig_bala": round(drig, 2),
            "total": round(total, 2),
            "is_strong": is_strong
        }

        strengths.append((planet, total))

    # Sort by strength
    strengths.sort(key=lambda x: -x[1])
    summary["strength_ranking"] = [p for p, _ in strengths]
    summary["strongest_planet"] = strengths[0][0]
    summary["weakest_planet"] = strengths[-1][0]

    return summary
