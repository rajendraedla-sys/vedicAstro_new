"""
House Lord Feature Extraction
=============================

Extracts 96 house lord features:
- 12 houses × 8 lord metrics
- Lord identity, placement, dignity, strength, house categories
"""

import numpy as np
from typing import Dict, List

from .constants import (
    PLANETS, PLANET_INDEX, SIGN_LORDS, SIGNS, SIGN_INDEX,
    KENDRA_HOUSES, TRIKONA_HOUSES, DUSTHANA_HOUSES,
    UPACHAYA_HOUSES, MARAKA_HOUSES
)
from .dignity_features import get_dignity_score


def get_house_sign(lagna_sign: str, house: int) -> str:
    """
    Get the sign ruling a house given the lagna sign.

    Args:
        lagna_sign: Ascendant sign name
        house: House number (1-12)

    Returns:
        Sign name for that house
    """
    lagna_index = SIGN_INDEX.get(lagna_sign, 0)
    house_sign_index = (lagna_index + house - 1) % 12
    return SIGNS[house_sign_index]


def get_house_lord(lagna_sign: str, house: int) -> str:
    """
    Get the lord of a house given the lagna sign.

    Args:
        lagna_sign: Ascendant sign name
        house: House number (1-12)

    Returns:
        Planet name that lords the house
    """
    house_sign = get_house_sign(lagna_sign, house)
    return SIGN_LORDS.get(house_sign, "Sun")


def get_planets_in_house(chart_digest: Dict, house: int) -> List[str]:
    """
    Get list of planets in a specific house.

    Args:
        chart_digest: Chart data
        house: House number (1-12)

    Returns:
        List of planet names in the house
    """
    planets_data = chart_digest.get("planets", {})
    planets_in_house = []

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        if p_data.get("house", 1) == house:
            planets_in_house.append(planet)

    return planets_in_house


def count_planets_in_house(chart_digest: Dict, house: int) -> int:
    """
    Count planets in a specific house.
    """
    return len(get_planets_in_house(chart_digest, house))


def extract_house_lord_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract house lord features for all 12 houses.

    For each of 12 houses, extracts 8 features:
    1. lord_index: Planet index of house lord (0-8, normalized)
    2. lord_house: House placement of lord (1-12, normalized)
    3. lord_dignity: Dignity of lord (0-1)
    4. lord_strength: Overall strength of lord (0-1)
    5. lord_in_kendra: Binary (1 if lord in kendra house)
    6. lord_in_trikona: Binary (1 if lord in trikona house)
    7. lord_in_dusthana: Binary (1 if lord in dusthana house)
    8. planets_count: Number of planets in house (normalized)

    Total: 12 × 8 = 96 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 96 float32 features
    """
    planets_data = chart_digest.get("planets", {})

    # Get lagna sign
    lagna_data = planets_data.get("Lagna", {})
    lagna_sign = lagna_data.get("sign", "Aries")

    features = []

    for house in range(1, 13):
        # Get house lord
        lord = get_house_lord(lagna_sign, house)
        lord_index = PLANET_INDEX.get(lord, 0) / 8.0  # Normalize

        # Get lord's data
        lord_data = planets_data.get(lord, {})
        lord_house = lord_data.get("house", 1)
        lord_house_normalized = (lord_house - 1) / 11.0

        # Lord's dignity
        lord_sign = lord_data.get("sign", "Aries")
        lord_degree = lord_data.get("degree", 15.0)
        lord_dignity = get_dignity_score(lord, lord_sign, lord_degree)

        # Lord's overall strength (simplified - could integrate shadbala)
        # For now, combine dignity with house position
        lord_strength = lord_dignity
        if lord_house in KENDRA_HOUSES:
            lord_strength = min(1.0, lord_strength + 0.2)
        if lord_house in TRIKONA_HOUSES:
            lord_strength = min(1.0, lord_strength + 0.15)
        if lord_house in DUSTHANA_HOUSES:
            lord_strength = max(0.0, lord_strength - 0.2)

        # House category checks
        lord_in_kendra = 1.0 if lord_house in KENDRA_HOUSES else 0.0
        lord_in_trikona = 1.0 if lord_house in TRIKONA_HOUSES else 0.0
        lord_in_dusthana = 1.0 if lord_house in DUSTHANA_HOUSES else 0.0

        # Planet count in house
        planet_count = count_planets_in_house(chart_digest, house)
        planet_count_normalized = min(planet_count / 4.0, 1.0)  # Normalize (max expected ~4)

        features.extend([
            lord_index,
            lord_house_normalized,
            lord_dignity,
            lord_strength,
            lord_in_kendra,
            lord_in_trikona,
            lord_in_dusthana,
            planet_count_normalized
        ])

    return np.array(features, dtype=np.float32)


def get_house_strength(chart_digest: Dict, house: int) -> float:
    """
    Calculate overall strength of a house (0-1).

    Factors:
    - Lord's dignity and placement
    - Benefics/malefics in house
    - Aspects to house
    """
    planets_data = chart_digest.get("planets", {})
    lagna_data = planets_data.get("Lagna", {})
    lagna_sign = lagna_data.get("sign", "Aries")

    # Get house lord
    lord = get_house_lord(lagna_sign, house)
    lord_data = planets_data.get(lord, {})
    lord_sign = lord_data.get("sign", "Aries")
    lord_degree = lord_data.get("degree", 15.0)
    lord_house = lord_data.get("house", 1)

    # Start with lord's dignity
    strength = get_dignity_score(lord, lord_sign, lord_degree)

    # Adjust based on lord's house placement
    if lord_house in KENDRA_HOUSES:
        strength += 0.15
    if lord_house in TRIKONA_HOUSES:
        strength += 0.1
    if lord_house in DUSTHANA_HOUSES:
        strength -= 0.15

    # Check planets in house
    planets_in_house = get_planets_in_house(chart_digest, house)
    benefics = {"Jupiter", "Venus", "Moon", "Mercury"}
    malefics = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

    for planet in planets_in_house:
        if planet in benefics:
            strength += 0.1
        elif planet in malefics:
            strength -= 0.05

    return max(0.0, min(1.0, strength))


def get_yogakaraka_planets(lagna_sign: str) -> List[str]:
    """
    Get yogakaraka planets for a lagna.

    A yogakaraka owns both a kendra (1,4,7,10) and a trikona (5,9).

    Args:
        lagna_sign: Ascendant sign name

    Returns:
        List of yogakaraka planet names
    """
    yogakarakas = []

    for planet in PLANETS:
        owned_houses = []
        for house in range(1, 13):
            if get_house_lord(lagna_sign, house) == planet:
                owned_houses.append(house)

        # Check if planet owns both kendra and trikona
        owns_kendra = any(h in KENDRA_HOUSES for h in owned_houses)
        owns_trikona = any(h in TRIKONA_HOUSES and h != 1 for h in owned_houses)  # Exclude 1st as it's both

        if owns_kendra and owns_trikona:
            yogakarakas.append(planet)

    return yogakarakas


def get_maraka_planets(lagna_sign: str) -> List[str]:
    """
    Get maraka (death-inflicting) planets for a lagna.

    Marakas are lords of 2nd and 7th houses.
    """
    lord_2 = get_house_lord(lagna_sign, 2)
    lord_7 = get_house_lord(lagna_sign, 7)
    return list(set([lord_2, lord_7]))


def get_house_lord_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable house lord summary.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_data = planets_data.get("Lagna", {})
    lagna_sign = lagna_data.get("sign", "Aries")

    summary = {
        "lagna_sign": lagna_sign,
        "yogakaraka_planets": get_yogakaraka_planets(lagna_sign),
        "maraka_planets": get_maraka_planets(lagna_sign),
        "house_details": {}
    }

    for house in range(1, 13):
        lord = get_house_lord(lagna_sign, house)
        lord_data = planets_data.get(lord, {})
        lord_house = lord_data.get("house", 1)
        lord_sign = lord_data.get("sign", "Aries")

        planets_in = get_planets_in_house(chart_digest, house)
        strength = get_house_strength(chart_digest, house)

        # Determine house category
        categories = []
        if house in KENDRA_HOUSES:
            categories.append("kendra")
        if house in TRIKONA_HOUSES:
            categories.append("trikona")
        if house in DUSTHANA_HOUSES:
            categories.append("dusthana")
        if house in UPACHAYA_HOUSES:
            categories.append("upachaya")
        if house in MARAKA_HOUSES:
            categories.append("maraka")

        summary["house_details"][house] = {
            "sign": get_house_sign(lagna_sign, house),
            "lord": lord,
            "lord_in_house": lord_house,
            "lord_sign": lord_sign,
            "planets_in_house": planets_in,
            "strength": round(strength, 2),
            "categories": categories
        }

    return summary
