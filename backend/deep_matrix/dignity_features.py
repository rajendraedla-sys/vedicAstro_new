"""
Dignity Feature Extraction
==========================

Extracts 54 planet dignity features:
- 9 planets × 6 dignity states
- Exalted, own, moolatrikona, friend, neutral, enemy
"""

import numpy as np
from typing import Dict, Tuple

from .constants import (
    PLANETS, PLANET_INDEX, SIGN_INDEX, SIGN_LORDS,
    EXALTATION_SIGNS, EXALTATION_DEGREES,
    DEBILITATION_SIGNS, DEBILITATION_DEGREES,
    OWN_SIGNS, MOOLATRIKONA_SIGNS,
    NATURAL_FRIENDS, NATURAL_ENEMIES, NATURAL_NEUTRALS
)


def get_dignity_state(planet: str, sign: str, degree: float) -> Tuple[str, float]:
    """
    Determine the dignity state of a planet.

    Args:
        planet: Planet name
        sign: Sign name where planet is placed
        degree: Degree within sign (0-30)

    Returns:
        (dignity_name, dignity_score)
        dignity_score: 0=debilitated, 1=enemy, 2=neutral, 3=friend, 4=own, 5=moolatrikona, 6=exalted
    """
    # Check exaltation
    if EXALTATION_SIGNS.get(planet) == sign:
        exalt_deg = EXALTATION_DEGREES.get(planet, 15)
        # Full exaltation at exact degree, diminishes as distance increases
        distance = abs(degree - exalt_deg)
        if distance < 15:
            return "exalted", 6.0
        return "exalted_weak", 5.5

    # Check debilitation
    if DEBILITATION_SIGNS.get(planet) == sign:
        debil_deg = DEBILITATION_DEGREES.get(planet, 15)
        distance = abs(degree - debil_deg)
        if distance < 15:
            return "debilitated", 0.0
        return "debilitated_weak", 0.5

    # Check moolatrikona (higher than own sign)
    if planet in MOOLATRIKONA_SIGNS:
        mt_sign, mt_start, mt_end = MOOLATRIKONA_SIGNS[planet]
        if sign == mt_sign and mt_start <= degree <= mt_end:
            return "moolatrikona", 5.0

    # Check own sign
    own_signs = OWN_SIGNS.get(planet, [])
    if sign in own_signs:
        return "own", 4.0

    # Check friendship with sign lord
    sign_lord = SIGN_LORDS.get(sign, "Sun")

    if sign_lord in NATURAL_FRIENDS.get(planet, set()):
        return "friend", 3.0
    elif sign_lord in NATURAL_ENEMIES.get(planet, set()):
        return "enemy", 1.0
    else:
        return "neutral", 2.0


def extract_dignity_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract dignity features for all planets.

    For each of 9 planets, extracts 6 binary features:
    1. is_exalted
    2. is_own
    3. is_moolatrikona
    4. is_friend
    5. is_neutral
    6. is_enemy

    Also considers debilitation as negative exaltation.

    Total: 9 × 6 = 54 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 54 float32 features
    """
    planets = chart_digest.get("planets", {})
    features = []

    for planet in PLANETS:
        p_data = planets.get(planet, {})
        sign = p_data.get("sign", "Aries")
        degree = p_data.get("degree", 15.0)

        dignity_name, dignity_score = get_dignity_state(planet, sign, degree)

        # Create one-hot-ish encoding with some flexibility
        is_exalted = 1.0 if "exalted" in dignity_name else 0.0
        is_own = 1.0 if dignity_name == "own" else 0.0
        is_moolatrikona = 1.0 if dignity_name == "moolatrikona" else 0.0
        is_friend = 1.0 if dignity_name == "friend" else 0.0
        is_neutral = 1.0 if dignity_name == "neutral" else 0.0
        is_enemy = 1.0 if dignity_name == "enemy" or "debilitated" in dignity_name else 0.0

        features.extend([
            is_exalted,
            is_own,
            is_moolatrikona,
            is_friend,
            is_neutral,
            is_enemy
        ])

    return np.array(features, dtype=np.float32)


def get_dignity_score(planet: str, sign: str, degree: float) -> float:
    """
    Get a single dignity score (0-1) for a planet.

    Returns:
        0.0 = debilitated
        0.17 = enemy
        0.33 = neutral
        0.50 = friend
        0.67 = own
        0.83 = moolatrikona
        1.0 = exalted
    """
    _, score = get_dignity_state(planet, sign, degree)
    return score / 6.0


def get_temporary_relationship(planet1: str, planet2: str, house1: int, house2: int) -> str:
    """
    Calculate temporary (positional) relationship between two planets.

    Planets in houses 2, 3, 4, 10, 11, 12 from each other are temporary friends.
    Planets in houses 1, 5, 6, 7, 8, 9 from each other are temporary enemies.

    Returns:
        "friend" or "enemy"
    """
    house_diff = ((house2 - house1) % 12) + 1

    if house_diff in [2, 3, 4, 10, 11, 12]:
        return "friend"
    else:
        return "enemy"


def get_compound_relationship(planet1: str, planet2: str, house1: int, house2: int) -> Tuple[str, float]:
    """
    Calculate compound (Panchada) relationship.

    Combines natural and temporary relationships:
    - Natural friend + Temp friend = Intimate friend (Adhi Mitra)
    - Natural friend + Temp enemy = Neutral (Sama)
    - Natural neutral + Temp friend = Friend (Mitra)
    - Natural neutral + Temp enemy = Enemy (Satru)
    - Natural enemy + Temp friend = Neutral (Sama)
    - Natural enemy + Temp enemy = Bitter enemy (Adhi Satru)

    Returns:
        (relationship_name, score)
        score: 0=bitter_enemy, 1=enemy, 2=neutral, 3=friend, 4=intimate_friend
    """
    # Natural relationship
    if planet2 in NATURAL_FRIENDS.get(planet1, set()):
        natural = "friend"
    elif planet2 in NATURAL_ENEMIES.get(planet1, set()):
        natural = "enemy"
    else:
        natural = "neutral"

    # Temporary relationship
    temp = get_temporary_relationship(planet1, planet2, house1, house2)

    # Combine
    if natural == "friend" and temp == "friend":
        return "intimate_friend", 4.0
    elif natural == "friend" and temp == "enemy":
        return "neutral", 2.0
    elif natural == "neutral" and temp == "friend":
        return "friend", 3.0
    elif natural == "neutral" and temp == "enemy":
        return "enemy", 1.0
    elif natural == "enemy" and temp == "friend":
        return "neutral", 2.0
    elif natural == "enemy" and temp == "enemy":
        return "bitter_enemy", 0.0
    else:
        return "neutral", 2.0


def get_dignity_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable dignity summary for debugging.
    """
    planets = chart_digest.get("planets", {})
    summary = {}

    for planet in PLANETS:
        p_data = planets.get(planet, {})
        sign = p_data.get("sign", "Aries")
        degree = p_data.get("degree", 15.0)

        dignity_name, dignity_score = get_dignity_state(planet, sign, degree)

        summary[planet] = {
            "sign": sign,
            "dignity": dignity_name,
            "score": round(dignity_score, 2),
            "sign_lord": SIGN_LORDS.get(sign, "Unknown")
        }

    return summary
