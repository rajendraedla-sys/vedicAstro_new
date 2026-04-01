"""
Ashtakavarga Feature Extraction
===============================

Extracts 84 ashtakavarga features:
- 7 planets × 12 houses = 84 bindu values
- Based on the classical Bhinnashtakavarga system
"""

import numpy as np
from typing import Dict, List

from .constants import PLANETS, SIGN_INDEX, SIGNS, SIGN_LORDS


# Ashtakavarga contribution rules
# For each planet, bindus are given based on positions from various planets
# This is a simplified version - full implementation requires extensive tables

# Planets that contribute to ashtakavarga (7, not including Rahu/Ketu)
ASHTA_PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]

# Benefic positions for each planet (houses from that planet where bindu is given)
# This is a simplified representation of the classical rules
BINDU_POSITIONS = {
    "Sun": {
        "Sun": [1, 2, 4, 7, 8, 9, 10, 11],
        "Moon": [3, 6, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [5, 6, 9, 11],
        "Venus": [6, 7, 12],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11],
        "Lagna": [3, 4, 6, 10, 11, 12]
    },
    "Moon": {
        "Sun": [3, 6, 7, 8, 10, 11],
        "Moon": [1, 3, 6, 7, 10, 11],
        "Mars": [2, 3, 5, 6, 9, 10, 11],
        "Mercury": [1, 3, 4, 5, 7, 8, 10, 11],
        "Jupiter": [1, 4, 7, 8, 10, 11, 12],
        "Venus": [3, 4, 5, 7, 9, 10, 11],
        "Saturn": [3, 5, 6, 11],
        "Lagna": [3, 6, 10, 11]
    },
    "Mars": {
        "Sun": [3, 5, 6, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [3, 5, 6, 11],
        "Jupiter": [6, 10, 11, 12],
        "Venus": [6, 8, 11, 12],
        "Saturn": [1, 4, 7, 8, 9, 10, 11],
        "Lagna": [1, 3, 6, 10, 11]
    },
    "Mercury": {
        "Sun": [5, 6, 9, 11, 12],
        "Moon": [2, 4, 6, 8, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [1, 3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [6, 8, 11, 12],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 11],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11],
        "Lagna": [1, 2, 4, 6, 8, 10, 11]
    },
    "Jupiter": {
        "Sun": [1, 2, 3, 4, 7, 8, 9, 10, 11],
        "Moon": [2, 5, 7, 9, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [1, 2, 4, 5, 6, 9, 10, 11],
        "Jupiter": [1, 2, 3, 4, 7, 8, 10, 11],
        "Venus": [2, 5, 6, 9, 10, 11],
        "Saturn": [3, 5, 6, 12],
        "Lagna": [1, 2, 4, 5, 6, 7, 9, 10, 11]
    },
    "Venus": {
        "Sun": [8, 11, 12],
        "Moon": [1, 2, 3, 4, 5, 8, 9, 11, 12],
        "Mars": [3, 5, 6, 9, 11, 12],
        "Mercury": [3, 5, 6, 9, 11],
        "Jupiter": [5, 8, 9, 10, 11],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 10, 11],
        "Saturn": [3, 4, 5, 8, 9, 10, 11],
        "Lagna": [1, 2, 3, 4, 5, 8, 9, 11]
    },
    "Saturn": {
        "Sun": [1, 2, 4, 7, 8, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [3, 5, 6, 10, 11, 12],
        "Mercury": [6, 8, 9, 10, 11, 12],
        "Jupiter": [5, 6, 11, 12],
        "Venus": [6, 11, 12],
        "Saturn": [3, 5, 6, 11],
        "Lagna": [1, 3, 4, 6, 10, 11]
    }
}


def calculate_house_from_planet(planet_house: int, target_house: int) -> int:
    """
    Calculate which house a target is from a planet's perspective.

    Args:
        planet_house: House where the planet is (1-12)
        target_house: House to evaluate (1-12)

    Returns:
        House number from planet's perspective (1-12)
    """
    diff = ((target_house - planet_house) % 12)
    return diff + 1 if diff > 0 else 12


def compute_bhinnashtakavarga(chart_digest: Dict, planet: str) -> List[int]:
    """
    Compute Bhinnashtakavarga for a planet.

    Returns bindus (0-8) for each of 12 houses.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_house = 1  # Lagna is always house 1

    # Get all planet houses
    planet_houses = {}
    for p in ASHTA_PLANETS:
        planet_houses[p] = planets_data.get(p, {}).get("house", 1)
    planet_houses["Lagna"] = lagna_house

    # Calculate bindus for each house
    bindus = [0] * 12

    rules = BINDU_POSITIONS.get(planet, {})

    for contributing_planet, favorable_houses in rules.items():
        contrib_house = planet_houses.get(contributing_planet, 1)

        for house in range(1, 13):
            # Check if this house is favorable from contributing planet
            house_from_contrib = calculate_house_from_planet(contrib_house, house)

            if house_from_contrib in favorable_houses:
                bindus[house - 1] += 1

    return bindus


def compute_sarvashtakavarga(chart_digest: Dict) -> List[int]:
    """
    Compute Sarvashtakavarga (total bindus per house).

    Sum of all 7 planet's bhinnashtakavarga values.
    """
    total = [0] * 12

    for planet in ASHTA_PLANETS:
        planet_bindus = compute_bhinnashtakavarga(chart_digest, planet)
        for i in range(12):
            total[i] += planet_bindus[i]

    return total


def extract_ashtakavarga_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract ashtakavarga features.

    For each of 7 planets, for each of 12 houses:
    - Bindu count (0-8)

    Total: 7 × 12 = 84 features (normalized to 0-1)

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 84 float32 features
    """
    features = []

    for planet in ASHTA_PLANETS:
        bindus = compute_bhinnashtakavarga(chart_digest, planet)

        for bindu in bindus:
            # Normalize by max possible (8 contributors)
            features.append(bindu / 8.0)

    return np.array(features, dtype=np.float32)


def get_transit_strength(chart_digest: Dict, planet: str, transit_house: int) -> str:
    """
    Get transit strength based on ashtakavarga bindus.

    Args:
        chart_digest: Natal chart
        planet: Transiting planet
        transit_house: House where planet is transiting

    Returns:
        Strength classification
    """
    if planet not in ASHTA_PLANETS:
        return "neutral"

    bindus = compute_bhinnashtakavarga(chart_digest, planet)
    house_bindus = bindus[transit_house - 1]

    if house_bindus >= 5:
        return "excellent"
    elif house_bindus >= 4:
        return "good"
    elif house_bindus >= 3:
        return "average"
    elif house_bindus >= 2:
        return "weak"
    else:
        return "blocked"


def get_house_strength_sarva(chart_digest: Dict, house: int) -> str:
    """
    Get house strength from Sarvashtakavarga.

    Args:
        chart_digest: Chart data
        house: House number (1-12)

    Returns:
        Strength classification
    """
    sarva = compute_sarvashtakavarga(chart_digest)
    bindus = sarva[house - 1]

    if bindus >= 30:
        return "excellent"
    elif bindus >= 25:
        return "strong"
    elif bindus >= 20:
        return "average"
    elif bindus >= 15:
        return "weak"
    else:
        return "afflicted"


def get_ashtakavarga_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable ashtakavarga summary.
    """
    sarva = compute_sarvashtakavarga(chart_digest)

    summary = {
        "sarvashtakavarga": {},
        "bhinnashtakavarga": {},
        "strongest_houses": [],
        "weakest_houses": [],
        "total_bindus": sum(sarva)
    }

    # Sarvashtakavarga per house
    for i, bindus in enumerate(sarva):
        house = i + 1
        summary["sarvashtakavarga"][house] = {
            "bindus": bindus,
            "strength": get_house_strength_sarva(chart_digest, house)
        }

    # Find strongest and weakest
    house_bindus = [(i + 1, sarva[i]) for i in range(12)]
    house_bindus.sort(key=lambda x: -x[1])

    summary["strongest_houses"] = [h for h, _ in house_bindus[:3]]
    summary["weakest_houses"] = [h for h, _ in house_bindus[-3:]]

    # Bhinnashtakavarga per planet
    for planet in ASHTA_PLANETS:
        bindus = compute_bhinnashtakavarga(chart_digest, planet)
        summary["bhinnashtakavarga"][planet] = {
            "house_bindus": bindus,
            "total": sum(bindus),
            "strongest_house": bindus.index(max(bindus)) + 1,
            "weakest_house": bindus.index(min(bindus)) + 1
        }

    return summary
