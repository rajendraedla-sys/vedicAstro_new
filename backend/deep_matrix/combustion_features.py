"""
Combustion Feature Extraction
=============================

Extracts 32 combustion features:
- 8 planets (excluding Sun) × 4 combustion metrics
- Combustion status, distance, strength, cazimi status
"""

import numpy as np
from typing import Dict, Tuple

from .constants import COMBUSTION_ORBS, CAZIMI_ORB


# Planets that can be combust (not Sun)
COMBUSTIBLE_PLANETS = ["Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]


def calculate_angular_distance(lon1: float, lon2: float) -> float:
    """
    Calculate the shortest angular distance between two longitudes.

    Args:
        lon1, lon2: Longitudes in degrees (0-360)

    Returns:
        Distance in degrees (0-180)
    """
    diff = abs(lon1 - lon2)
    if diff > 180:
        diff = 360 - diff
    return diff


def get_combustion_status(planet: str, planet_lon: float, sun_lon: float) -> Tuple[bool, float, float, bool]:
    """
    Determine combustion status of a planet.

    Args:
        planet: Planet name
        planet_lon: Planet's longitude (0-360)
        sun_lon: Sun's longitude (0-360)

    Returns:
        (is_combust, distance_from_sun, combustion_strength, is_cazimi)
        - is_combust: True if within combustion orb
        - distance_from_sun: Degrees from Sun (0-180)
        - combustion_strength: 0-1 (1 = fully combust)
        - is_cazimi: True if within 17 arcminutes (very powerful)
    """
    distance = calculate_angular_distance(planet_lon, sun_lon)

    # Get combustion orb for this planet
    orb = COMBUSTION_ORBS.get(planet, 0)

    # Nodes don't combust in traditional sense
    if planet in ["Rahu", "Ketu"]:
        return False, distance, 0.0, False

    # Check cazimi (within 17 arcminutes = 0.28 degrees)
    is_cazimi = distance < CAZIMI_ORB

    # Check combustion
    if orb > 0 and distance < orb:
        is_combust = True
        # Combustion strength: 1 at Sun, 0 at orb boundary
        combustion_strength = 1.0 - (distance / orb)
    else:
        is_combust = False
        combustion_strength = 0.0

    # Cazimi overrides combustion (planet is actually very strong)
    if is_cazimi:
        is_combust = False  # Technically not "combust" but cazimi
        combustion_strength = 0.0

    return is_combust, distance, combustion_strength, is_cazimi


def extract_combustion_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract combustion features for all planets.

    For each of 8 planets (excluding Sun), extracts 4 features:
    1. is_combust: Binary (1 if combust)
    2. sun_distance_normalized: Distance from Sun (0-1, normalized by max orb)
    3. combustion_strength: Intensity (0-1, 1 = fully combust)
    4. is_cazimi: Binary (1 if cazimi, extremely powerful)

    Total: 8 × 4 = 32 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 32 float32 features
    """
    planets = chart_digest.get("planets", {})
    sun_lon = planets.get("Sun", {}).get("longitude", 0.0)

    features = []

    for planet in COMBUSTIBLE_PLANETS:
        p_data = planets.get(planet, {})
        p_lon = p_data.get("longitude", 0.0)

        is_combust, distance, strength, is_cazimi = get_combustion_status(
            planet, p_lon, sun_lon
        )

        # Normalize distance by maximum possible (17 degrees for Mars)
        max_orb = 17.0
        distance_normalized = min(distance / max_orb, 1.0)

        features.extend([
            1.0 if is_combust else 0.0,
            distance_normalized,
            strength,
            1.0 if is_cazimi else 0.0
        ])

    return np.array(features, dtype=np.float32)


def get_combustion_effects(planet: str) -> Dict:
    """
    Get interpretation of combustion effects for a planet.
    """
    effects = {
        "Moon": {
            "affected_areas": ["mind", "emotions", "mother", "public image"],
            "severity": "high",
            "description": "Emotional instability, mental stress, mother's health issues"
        },
        "Mars": {
            "affected_areas": ["courage", "siblings", "energy", "property"],
            "severity": "medium",
            "description": "Reduced initiative, sibling conflicts, property issues"
        },
        "Mercury": {
            "affected_areas": ["communication", "intellect", "business"],
            "severity": "low",  # Mercury is often combust, less harmful
            "description": "Speech issues, analytical weakness, but often beneficial for spirituality"
        },
        "Jupiter": {
            "affected_areas": ["wisdom", "children", "fortune", "dharma"],
            "severity": "high",
            "description": "Reduced wisdom, children delays, spiritual challenges"
        },
        "Venus": {
            "affected_areas": ["marriage", "relationships", "wealth", "comforts"],
            "severity": "high",
            "description": "Relationship troubles, marital delays, reduced luxuries"
        },
        "Saturn": {
            "affected_areas": ["longevity", "career", "discipline", "servants"],
            "severity": "medium",
            "description": "Career obstacles, reduced discipline, health of subordinates"
        }
    }
    return effects.get(planet, {"affected_areas": [], "severity": "unknown", "description": ""})


def get_combustion_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable combustion summary.
    """
    planets = chart_digest.get("planets", {})
    sun_lon = planets.get("Sun", {}).get("longitude", 0.0)

    summary = {
        "combust_planets": [],
        "cazimi_planets": [],
        "affected_areas": set()
    }

    for planet in COMBUSTIBLE_PLANETS:
        p_data = planets.get(planet, {})
        p_lon = p_data.get("longitude", 0.0)

        is_combust, distance, strength, is_cazimi = get_combustion_status(
            planet, p_lon, sun_lon
        )

        if is_cazimi:
            summary["cazimi_planets"].append({
                "planet": planet,
                "distance": round(distance, 4),
                "interpretation": f"{planet} is cazimi (in heart of Sun) - extremely powerful"
            })
        elif is_combust:
            effects = get_combustion_effects(planet)
            summary["combust_planets"].append({
                "planet": planet,
                "distance": round(distance, 2),
                "strength": round(strength, 2),
                "severity": effects["severity"],
                "interpretation": effects["description"]
            })
            summary["affected_areas"].update(effects["affected_areas"])

    summary["affected_areas"] = list(summary["affected_areas"])
    return summary
