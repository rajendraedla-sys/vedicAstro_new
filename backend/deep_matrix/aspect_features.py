"""
Aspect Feature Extraction
=========================

Extracts 405 aspect features:
- 9 × 9 planet pairs × 5 aspect metrics
- Aspect existence, strength, applying/separating, orb, mutual aspect
"""

import numpy as np
from typing import Dict, List, Tuple

from .constants import (
    PLANETS, PLANET_INDEX, PLANET_ASPECTS,
    MARS_ASPECTS, JUPITER_ASPECTS, SATURN_ASPECTS,
    RAHU_ASPECTS, KETU_ASPECTS, DEFAULT_ASPECTS
)


def get_aspect_houses(planet: str) -> Dict[int, float]:
    """
    Get aspect houses and strengths for a planet.

    Args:
        planet: Planet name

    Returns:
        Dict mapping house distance to aspect strength (0-1)
    """
    return PLANET_ASPECTS.get(planet, DEFAULT_ASPECTS)


def calculate_house_distance(from_house: int, to_house: int) -> int:
    """
    Calculate the house distance (1-12) from one house to another.

    Args:
        from_house: Source house (1-12)
        to_house: Target house (1-12)

    Returns:
        House distance (1-12, where 1 means same house)
    """
    diff = (to_house - from_house) % 12
    if diff == 0:
        diff = 12
    return diff


def calculate_aspect_strength(
    aspecting_planet: str,
    aspecting_house: int,
    aspected_house: int
) -> float:
    """
    Calculate aspect strength from one planet to another.

    Vedic aspects are based on house positions:
    - All planets have full (1.0) 7th aspect
    - Mars: 4th (0.75), 7th (1.0), 8th (1.0)
    - Jupiter: 5th (1.0), 7th (1.0), 9th (1.0)
    - Saturn: 3rd (0.75), 7th (1.0), 10th (1.0)
    - Rahu/Ketu: Like Jupiter (5th, 7th, 9th)

    Args:
        aspecting_planet: Name of the planet casting the aspect
        aspecting_house: House where aspecting planet is placed (1-12)
        aspected_house: House being aspected (1-12)

    Returns:
        Aspect strength (0.0, 0.25, 0.5, 0.75, or 1.0)
    """
    house_diff = calculate_house_distance(aspecting_house, aspected_house)

    aspect_houses = get_aspect_houses(aspecting_planet)
    return aspect_houses.get(house_diff, 0.0)


def calculate_orb(
    aspecting_lon: float,
    aspected_lon: float,
    expected_angle: float
) -> float:
    """
    Calculate the orb (tightness) of an aspect.

    Args:
        aspecting_lon: Longitude of aspecting planet (0-360)
        aspected_lon: Longitude of aspected planet (0-360)
        expected_angle: Expected angle for perfect aspect (e.g., 180 for opposition)

    Returns:
        Orb in degrees (0 = exact aspect)
    """
    actual_angle = abs(aspected_lon - aspecting_lon)
    if actual_angle > 180:
        actual_angle = 360 - actual_angle

    orb = abs(actual_angle - expected_angle)
    return orb


def is_applying_aspect(
    aspecting_lon: float,
    aspected_lon: float,
    aspecting_speed: float = 1.0,
    aspected_speed: float = 1.0
) -> bool:
    """
    Determine if an aspect is applying (getting closer) or separating.

    An aspect is applying if the faster planet is moving toward the aspect.

    Args:
        aspecting_lon: Longitude of aspecting planet
        aspected_lon: Longitude of aspected planet
        aspecting_speed: Daily motion of aspecting planet
        aspected_speed: Daily motion of aspected planet

    Returns:
        True if aspect is applying, False if separating
    """
    # Simplified: check if aspecting planet is behind aspected planet
    # and moving toward it (faster relative motion)
    diff = (aspected_lon - aspecting_lon) % 360
    relative_speed = aspecting_speed - aspected_speed

    # If diff < 180 and relative speed positive, applying
    # If diff > 180 and relative speed negative, applying
    if diff < 180:
        return relative_speed > 0
    else:
        return relative_speed < 0


def extract_aspect_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract full aspect matrix features.

    For each planet pair (A, B), computes:
    1. aspect_exists: Binary (1 if A aspects B)
    2. aspect_strength: 0.0, 0.25, 0.5, 0.75, or 1.0
    3. aspect_applying: Binary (1 if applying aspect)
    4. orb_normalized: Orb tightness (0-1, where 0 is exact)
    5. mutual_aspect: Binary (1 if both aspect each other)

    For self-pairs (A to A), all values are 0.

    Total: 9 × 9 × 5 = 405 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 405 float32 features
    """
    planets_data = chart_digest.get("planets", {})
    features = []

    for p1 in PLANETS:
        for p2 in PLANETS:
            if p1 == p2:
                # Self - no aspect
                features.extend([0.0, 0.0, 0.0, 1.0, 0.0])
                continue

            p1_data = planets_data.get(p1, {})
            p2_data = planets_data.get(p2, {})

            p1_house = p1_data.get("house", 1)
            p2_house = p2_data.get("house", 1)
            p1_lon = p1_data.get("longitude", 0.0)
            p2_lon = p2_data.get("longitude", 0.0)

            # Get speeds if available
            p1_speed = p1_data.get("speed", p1_data.get("daily_motion", 1.0))
            p2_speed = p2_data.get("speed", p2_data.get("daily_motion", 1.0))

            # Calculate aspect from p1 to p2
            strength = calculate_aspect_strength(p1, p1_house, p2_house)
            exists = 1.0 if strength > 0 else 0.0

            # Orb calculation
            if exists > 0:
                house_diff = calculate_house_distance(p1_house, p2_house)
                expected_angle = (house_diff - 1) * 30  # Approximate
                orb = calculate_orb(p1_lon, p2_lon, expected_angle)
                orb_normalized = min(orb / 15.0, 1.0)  # Normalize by 15 degrees
            else:
                orb_normalized = 1.0

            # Applying aspect check
            if exists > 0 and p1_speed is not None and p2_speed is not None:
                applying = 1.0 if is_applying_aspect(p1_lon, p2_lon, p1_speed, p2_speed) else 0.0
            else:
                applying = 0.5  # Unknown

            # Mutual aspect check
            reverse_strength = calculate_aspect_strength(p2, p2_house, p1_house)
            mutual = 1.0 if reverse_strength > 0 else 0.0

            features.extend([
                exists,
                strength,
                applying,
                orb_normalized,
                mutual
            ])

    return np.array(features, dtype=np.float32)


def get_aspects_to_house(chart_digest: Dict, house: int) -> List[Tuple[str, float]]:
    """
    Get all planets aspecting a specific house.

    Useful for event prediction (e.g., aspects to 7th for marriage).

    Args:
        chart_digest: Chart data
        house: Target house (1-12)

    Returns:
        List of (planet_name, aspect_strength) tuples
    """
    planets_data = chart_digest.get("planets", {})
    aspects = []

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        p_house = p_data.get("house", 1)

        strength = calculate_aspect_strength(planet, p_house, house)
        if strength > 0:
            aspects.append((planet, strength))

    return sorted(aspects, key=lambda x: -x[1])


def get_aspects_to_planet(chart_digest: Dict, target_planet: str) -> List[Tuple[str, float]]:
    """
    Get all planets aspecting a specific planet.

    Args:
        chart_digest: Chart data
        target_planet: Target planet name

    Returns:
        List of (planet_name, aspect_strength) tuples
    """
    planets_data = chart_digest.get("planets", {})
    target_data = planets_data.get(target_planet, {})
    target_house = target_data.get("house", 1)

    aspects = []

    for planet in PLANETS:
        if planet == target_planet:
            continue

        p_data = planets_data.get(planet, {})
        p_house = p_data.get("house", 1)

        strength = calculate_aspect_strength(planet, p_house, target_house)
        if strength > 0:
            aspects.append((planet, strength))

    return sorted(aspects, key=lambda x: -x[1])


def get_planet_aspect_summary(chart_digest: Dict, planet: str) -> Dict:
    """
    Get summary of all aspects involving a specific planet.
    """
    planets_data = chart_digest.get("planets", {})
    p_data = planets_data.get(planet, {})
    p_house = p_data.get("house", 1)

    aspects_from = []  # Planets this planet aspects
    aspects_to = []    # Planets aspecting this planet

    for other in PLANETS:
        if other == planet:
            continue

        other_data = planets_data.get(other, {})
        other_house = other_data.get("house", 1)

        # This planet aspecting other
        strength_from = calculate_aspect_strength(planet, p_house, other_house)
        if strength_from > 0:
            aspects_from.append({"planet": other, "strength": strength_from, "house": other_house})

        # Other aspecting this planet
        strength_to = calculate_aspect_strength(other, other_house, p_house)
        if strength_to > 0:
            aspects_to.append({"planet": other, "strength": strength_to, "house": other_house})

    return {
        "planet": planet,
        "house": p_house,
        "aspects_from_planet": aspects_from,
        "aspects_to_planet": aspects_to,
        "total_aspecting": len(aspects_from),
        "total_aspected_by": len(aspects_to)
    }


def get_aspect_summary(chart_digest: Dict) -> Dict:
    """
    Get complete aspect summary for the chart.
    """
    summary = {
        "mutual_aspects": [],
        "strong_aspects": [],
        "benefic_aspects": [],
        "malefic_aspects": []
    }

    planets_data = chart_digest.get("planets", {})
    benefics = {"Jupiter", "Venus", "Moon", "Mercury"}
    malefics = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

    # Find mutual aspects
    for i, p1 in enumerate(PLANETS):
        for p2 in PLANETS[i+1:]:
            p1_data = planets_data.get(p1, {})
            p2_data = planets_data.get(p2, {})

            p1_house = p1_data.get("house", 1)
            p2_house = p2_data.get("house", 1)

            strength_1_to_2 = calculate_aspect_strength(p1, p1_house, p2_house)
            strength_2_to_1 = calculate_aspect_strength(p2, p2_house, p1_house)

            if strength_1_to_2 > 0 and strength_2_to_1 > 0:
                summary["mutual_aspects"].append({
                    "planets": [p1, p2],
                    "strengths": [strength_1_to_2, strength_2_to_1],
                    "interpretation": f"Mutual aspect between {p1} and {p2} - strong exchange of energies"
                })

            # Strong aspects (full strength)
            if strength_1_to_2 == 1.0:
                aspect_type = "benefic" if p1 in benefics else "malefic"
                summary["strong_aspects"].append({
                    "from": p1,
                    "to": p2,
                    "strength": strength_1_to_2,
                    "type": aspect_type
                })

            if strength_2_to_1 == 1.0:
                aspect_type = "benefic" if p2 in benefics else "malefic"
                summary["strong_aspects"].append({
                    "from": p2,
                    "to": p1,
                    "strength": strength_2_to_1,
                    "type": aspect_type
                })

    return summary
