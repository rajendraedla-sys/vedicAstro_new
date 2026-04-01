"""
Retrograde Feature Extraction
=============================

Extracts 21 retrograde features:
- 7 planets (excluding Sun, Moon) × 3 retrograde metrics
- Retrograde status, speed ratio, motion state
"""

import numpy as np
from typing import Dict, Tuple

from .constants import PLANETS


# Planets that can be retrograde (not Sun, Moon)
RETROGRADABLE_PLANETS = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

# Average daily motion in degrees (approximate)
AVERAGE_DAILY_MOTION = {
    "Sun": 0.9856,
    "Moon": 13.176,
    "Mars": 0.524,
    "Mercury": 1.383,  # Highly variable
    "Jupiter": 0.083,
    "Venus": 1.2,
    "Saturn": 0.033,
    "Rahu": -0.053,   # Always retrograde (mean motion)
    "Ketu": -0.053    # Always retrograde (mean motion)
}


def get_motion_state(planet: str, speed: float) -> Tuple[str, float]:
    """
    Determine the motion state of a planet.

    Args:
        planet: Planet name
        speed: Current speed in degrees per day

    Returns:
        (motion_state_name, motion_state_value)
        - motion_state_value: 0=direct_fast, 0.33=direct_slow, 0.66=stationary, 1=retrograde
    """
    avg_speed = AVERAGE_DAILY_MOTION.get(planet, 1.0)

    # Nodes are always retrograde
    if planet in ["Rahu", "Ketu"]:
        return "always_retrograde", 1.0

    if speed < 0:
        # Retrograde
        if abs(speed) > abs(avg_speed) * 0.5:
            return "retrograde_fast", 1.0
        else:
            return "retrograde_slow", 0.9
    elif abs(speed) < abs(avg_speed) * 0.1:
        # Stationary (very slow)
        return "stationary", 0.66
    elif abs(speed) < abs(avg_speed) * 0.5:
        # Direct but slow
        return "direct_slow", 0.33
    else:
        # Direct and fast (normal)
        return "direct_fast", 0.0


def extract_retrograde_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract retrograde features for all applicable planets.

    For each of 7 planets (excluding Sun, Moon), extracts 3 features:
    1. is_retrograde: Binary (1 if retrograde)
    2. speed_ratio: Current speed / average speed (capped at 2.0)
    3. motion_state: 0=direct_fast, 0.33=direct_slow, 0.66=stationary, 1=retrograde

    Note: Rahu and Ketu are always retrograde (mean node motion).

    Total: 7 × 3 = 21 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 21 float32 features
    """
    planets = chart_digest.get("planets", {})
    features = []

    for planet in RETROGRADABLE_PLANETS:
        p_data = planets.get(planet, {})

        # Get retrograde status
        # Some chart services provide this directly
        is_retrograde = p_data.get("retrograde", False)

        # Get speed if available
        speed = p_data.get("speed", p_data.get("daily_motion", None))

        if speed is not None:
            avg_speed = AVERAGE_DAILY_MOTION.get(planet, 1.0)
            speed_ratio = abs(speed) / abs(avg_speed) if avg_speed != 0 else 1.0
            speed_ratio = min(speed_ratio, 2.0)  # Cap at 2x average

            _, motion_state_value = get_motion_state(planet, speed)

            # Override retrograde flag based on speed
            is_retrograde = speed < 0 if planet not in ["Rahu", "Ketu"] else True
        else:
            # If speed not available, use default values
            if planet in ["Rahu", "Ketu"]:
                # Nodes are always retrograde
                is_retrograde = True
                speed_ratio = 1.0
                motion_state_value = 1.0
            else:
                # Use the provided flag or default to direct
                speed_ratio = 1.0
                motion_state_value = 0.0 if not is_retrograde else 1.0

        features.extend([
            1.0 if is_retrograde else 0.0,
            speed_ratio,
            motion_state_value
        ])

    return np.array(features, dtype=np.float32)


def get_retrograde_effects(planet: str) -> Dict:
    """
    Get interpretation of retrograde effects for a planet.
    """
    effects = {
        "Mars": {
            "general": "Internalized aggression, delayed actions, revisiting conflicts",
            "positive": "Strategic patience, thorough planning, deep courage",
            "negative": "Suppressed anger, accidents, sibling issues resurface",
            "duration_days": 72  # Approximate
        },
        "Mercury": {
            "general": "Communication delays, travel issues, contract problems",
            "positive": "Review and revision, reconnecting with past, deep thinking",
            "negative": "Misunderstandings, tech failures, travel delays",
            "duration_days": 21
        },
        "Jupiter": {
            "general": "Internal wisdom seeking, spiritual introspection",
            "positive": "Deeper understanding, past blessings return, internal growth",
            "negative": "Reduced external luck, teacher/guru issues",
            "duration_days": 120
        },
        "Venus": {
            "general": "Relationship review, past loves return, value reassessment",
            "positive": "Rekindling romance, appreciating inner beauty, artistic review",
            "negative": "Relationship conflicts, financial issues, creative blocks",
            "duration_days": 40
        },
        "Saturn": {
            "general": "Karma review, restructuring, delays in results",
            "positive": "Resolving past karma, deep discipline, structural improvements",
            "negative": "Career setbacks, chronic issues flare up, authority conflicts",
            "duration_days": 140
        },
        "Rahu": {
            "general": "Obsessive review, past desires resurface",
            "positive": "Understanding past ambitions, detachment potential",
            "negative": "Confusion, illusion stronger, foreign troubles",
            "duration_days": 0  # Always retrograde in mean motion
        },
        "Ketu": {
            "general": "Spiritual intensification, past life connections",
            "positive": "Heightened intuition, spiritual breakthroughs",
            "negative": "Confusion, detachment issues, loss of direction",
            "duration_days": 0  # Always retrograde in mean motion
        }
    }
    return effects.get(planet, {"general": "", "positive": "", "negative": "", "duration_days": 0})


def get_retrograde_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable retrograde summary.
    """
    planets = chart_digest.get("planets", {})

    summary = {
        "retrograde_planets": [],
        "stationary_planets": [],
        "retrograde_count": 0
    }

    for planet in RETROGRADABLE_PLANETS:
        p_data = planets.get(planet, {})
        is_retrograde = p_data.get("retrograde", False)
        speed = p_data.get("speed", None)

        # Nodes are always retrograde
        if planet in ["Rahu", "Ketu"]:
            is_retrograde = True

        if speed is not None:
            motion_state, _ = get_motion_state(planet, speed)
        else:
            motion_state = "retrograde" if is_retrograde else "direct"

        if is_retrograde and planet not in ["Rahu", "Ketu"]:
            effects = get_retrograde_effects(planet)
            summary["retrograde_planets"].append({
                "planet": planet,
                "motion_state": motion_state,
                "house": p_data.get("house", 1),
                "interpretation": effects["general"]
            })
            summary["retrograde_count"] += 1

        if "stationary" in motion_state:
            summary["stationary_planets"].append({
                "planet": planet,
                "direction": "turning direct" if speed > 0 else "turning retrograde",
                "interpretation": f"{planet} is stationary - powerful and concentrated energy"
            })

    return summary
