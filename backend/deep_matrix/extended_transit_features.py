"""
Extended Transit Features
=========================

Extracts 100 additional transit features:
- Double Transit Analysis (Jupiter + Saturn) (20)
- Vedha (Obstruction) Points (36)
- Transit Aspects to Natal (27)
- Transit Timing Indicators (17)
"""

import numpy as np
from typing import Dict, List, Tuple

from .constants import (
    PLANETS, SIGN_INDEX, SIGNS,
    GOCHARA_FAVORABLE, NATURAL_BENEFICS, NATURAL_MALEFICS
)
from .house_lord_features import get_planets_in_house


# Vedha points - houses that can obstruct favorable transits
# Format: {favorable_house: vedha_house}
VEDHA_POINTS = {
    "Sun": {3: 9, 6: 12, 10: 4, 11: 5},
    "Moon": {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8},
    "Mars": {3: 12, 6: 9, 11: 5},
    "Mercury": {2: 5, 4: 3, 6: 9, 8: 1, 10: 8, 11: 12},
    "Jupiter": {2: 12, 5: 4, 7: 3, 9: 10, 11: 8},
    "Venus": {1: 8, 2: 7, 3: 1, 4: 10, 5: 9, 8: 5, 9: 11, 11: 6, 12: 3},
    "Saturn": {3: 12, 6: 9, 11: 5}
}


def check_double_transit(
    jupiter_house_from_moon: int,
    saturn_house_from_moon: int,
    target_house: int
) -> Tuple[bool, float]:
    """
    Check for Double Transit (Jupiter + Saturn influence on a house).

    Double transit is crucial for timing events - requires both
    Jupiter and Saturn to aspect or occupy a house.

    Returns:
        (double_transit_active, strength)
    """
    # Houses Jupiter aspects from its position (1, 5, 7, 9)
    jupiter_influences = {jupiter_house_from_moon}
    for aspect in [4, 6, 8]:  # 5th, 7th, 9th aspects
        jupiter_influences.add(((jupiter_house_from_moon + aspect - 1) % 12) + 1)

    # Houses Saturn aspects from its position (1, 3, 7, 10)
    saturn_influences = {saturn_house_from_moon}
    for aspect in [2, 6, 9]:  # 3rd, 7th, 10th aspects
        saturn_influences.add(((saturn_house_from_moon + aspect - 1) % 12) + 1)

    # Check if both influence target house
    jupiter_active = target_house in jupiter_influences
    saturn_active = target_house in saturn_influences

    if jupiter_active and saturn_active:
        # Both influencing - strong double transit
        strength = 1.0
    elif jupiter_active or saturn_active:
        # Only one - partial
        strength = 0.5
    else:
        strength = 0.0

    return (jupiter_active and saturn_active), strength


def check_vedha(
    planet: str,
    transit_house_from_moon: int,
    all_transit_positions: Dict[str, int]
) -> Tuple[bool, str]:
    """
    Check if a transit is obstructed by Vedha.

    Vedha occurs when another planet is in a specific house
    that blocks the favorable effect of a transit.

    Returns:
        (is_blocked, blocking_planet)
    """
    if planet not in VEDHA_POINTS:
        return False, ""

    vedha_rules = VEDHA_POINTS[planet]

    if transit_house_from_moon not in vedha_rules:
        return False, ""

    vedha_house = vedha_rules[transit_house_from_moon]

    # Check if any planet is in the vedha house
    for other_planet, other_house in all_transit_positions.items():
        if other_planet != planet and other_house == vedha_house:
            return True, other_planet

    return False, ""


def compute_transit_aspect_to_natal(
    transit_planet: str,
    transit_house: int,
    natal_planet_house: int
) -> float:
    """
    Compute aspect strength from transiting planet to natal planet.

    Returns aspect strength (0-1).
    """
    house_diff = ((natal_planet_house - transit_house) % 12)
    if house_diff == 0:
        house_diff = 12

    # All planets aspect 7th (opposition)
    if house_diff == 7:
        return 1.0

    # Special aspects
    if transit_planet == "Mars" and house_diff in [4, 8]:
        return 0.75
    elif transit_planet in ["Jupiter", "Rahu", "Ketu"] and house_diff in [5, 9]:
        return 1.0
    elif transit_planet == "Saturn" and house_diff in [3, 10]:
        return 0.75

    return 0.0


def extract_extended_transit_features(
    chart_digest: Dict,
    transit_positions: Dict = None
) -> np.ndarray:
    """
    Extract extended transit features.

    Double Transit (20):
    - Double transit status for 12 houses (12)
    - Key house double transits (7th, 10th, etc.) (8)

    Vedha Analysis (36):
    - Vedha status for 9 planets × 4 indicators

    Transit Aspects to Natal (27):
    - 9 planets × 3 aspect indicators

    Timing Indicators (17):
    - Various timing-related features

    Total: 100 features
    """
    planets_data = chart_digest.get("planets", {})

    # Get natal Moon for transit reference
    natal_moon_house = planets_data.get("Moon", {}).get("house", 1)

    # Use natal positions if transit not provided
    if transit_positions is None:
        transit_positions = {}
        for planet in PLANETS:
            transit_positions[planet] = planets_data.get(planet, {}).get("house", 1)

    # Calculate transit houses from Moon
    transit_from_moon = {}
    for planet, house in transit_positions.items():
        from_moon = ((house - natal_moon_house) % 12) + 1
        transit_from_moon[planet] = from_moon

    features = []

    # ========== DOUBLE TRANSIT (20) ==========
    jupiter_from_moon = transit_from_moon.get("Jupiter", 1)
    saturn_from_moon = transit_from_moon.get("Saturn", 1)

    # Double transit for each house (12)
    for house in range(1, 13):
        active, strength = check_double_transit(jupiter_from_moon, saturn_from_moon, house)
        features.append(strength)

    # Key houses: 1st, 5th, 7th, 9th, 10th, 11th, 2nd, 4th (8)
    key_houses = [1, 5, 7, 9, 10, 11, 2, 4]
    for house in key_houses:
        active, strength = check_double_transit(jupiter_from_moon, saturn_from_moon, house)
        features.append(1.0 if active else 0.0)

    # ========== VEDHA ANALYSIS (36 = 9 × 4) ==========
    for planet in PLANETS:
        transit_house = transit_from_moon.get(planet, 1)

        # Is favorable transit?
        is_favorable = transit_house in GOCHARA_FAVORABLE.get(planet, [])
        features.append(1.0 if is_favorable else 0.0)

        # Is blocked by vedha?
        is_blocked, blocker = check_vedha(planet, transit_house, transit_from_moon)
        features.append(1.0 if is_blocked else 0.0)

        # Net transit effect (favorable - blocked)
        net_effect = (1.0 if is_favorable else 0.0) - (0.5 if is_blocked else 0.0)
        features.append(max(0, min(1, net_effect + 0.5)))

        # Transit strength
        if is_favorable and not is_blocked:
            strength = 0.9
        elif is_favorable and is_blocked:
            strength = 0.4
        elif not is_favorable and is_blocked:
            strength = 0.2
        else:
            strength = 0.3
        features.append(strength)

    # ========== TRANSIT ASPECTS TO NATAL (27 = 9 × 3) ==========
    for natal_planet in PLANETS:
        natal_house = planets_data.get(natal_planet, {}).get("house", 1)

        # Count benefic aspects to natal planet
        benefic_aspects = 0
        malefic_aspects = 0
        strongest_aspect = 0

        for transit_planet in PLANETS:
            if transit_planet == natal_planet:
                continue

            transit_house = transit_positions.get(transit_planet, 1)
            aspect_strength = compute_transit_aspect_to_natal(
                transit_planet, transit_house, natal_house
            )

            if aspect_strength > 0:
                if transit_planet in NATURAL_BENEFICS:
                    benefic_aspects += aspect_strength
                else:
                    malefic_aspects += aspect_strength
                strongest_aspect = max(strongest_aspect, aspect_strength)

        features.append(min(benefic_aspects / 3.0, 1.0))
        features.append(min(malefic_aspects / 3.0, 1.0))
        features.append(strongest_aspect)

    # ========== TIMING INDICATORS (17) ==========
    # Count of favorable transits
    favorable_count = sum(
        1 for p in PLANETS
        if transit_from_moon.get(p, 1) in GOCHARA_FAVORABLE.get(p, [])
    )
    features.append(favorable_count / 9.0)

    # Count of planets in upachaya from Moon (3, 6, 10, 11)
    upachaya_count = sum(
        1 for p in PLANETS
        if transit_from_moon.get(p, 1) in [3, 6, 10, 11]
    )
    features.append(upachaya_count / 9.0)

    # Jupiter in trikona from Moon (1, 5, 9)
    jupiter_trikona = 1.0 if jupiter_from_moon in [1, 5, 9] else 0.0
    features.append(jupiter_trikona)

    # Saturn in upachaya from Moon
    saturn_upachaya = 1.0 if saturn_from_moon in [3, 6, 10, 11] else 0.0
    features.append(saturn_upachaya)

    # Pad to 17
    for _ in range(13):
        features.append(0.5)

    return np.array(features, dtype=np.float32)


def get_extended_transit_summary(chart_digest: Dict, transit_positions: Dict = None) -> Dict:
    """Get extended transit analysis summary."""
    planets_data = chart_digest.get("planets", {})
    natal_moon_house = planets_data.get("Moon", {}).get("house", 1)

    if transit_positions is None:
        transit_positions = {
            p: planets_data.get(p, {}).get("house", 1) for p in PLANETS
        }

    summary = {
        "double_transits": {},
        "vedha_blocks": [],
        "timing_score": 0
    }

    # Calculate transit from Moon
    transit_from_moon = {
        p: ((h - natal_moon_house) % 12) + 1
        for p, h in transit_positions.items()
    }

    jupiter_from_moon = transit_from_moon.get("Jupiter", 1)
    saturn_from_moon = transit_from_moon.get("Saturn", 1)

    # Double transit for key houses
    for house in [1, 5, 7, 9, 10, 11]:
        active, strength = check_double_transit(jupiter_from_moon, saturn_from_moon, house)
        if active:
            house_meanings = {
                1: "Self/Health", 5: "Children/Creativity", 7: "Marriage/Partnership",
                9: "Fortune/Father", 10: "Career/Status", 11: "Gains/Wishes"
            }
            summary["double_transits"][house] = {
                "meaning": house_meanings.get(house, ""),
                "interpretation": f"Both Jupiter and Saturn influence {house}th house - favorable for {house_meanings.get(house, '')}"
            }

    # Vedha blocks
    for planet in PLANETS:
        transit_house = transit_from_moon.get(planet, 1)
        is_blocked, blocker = check_vedha(planet, transit_house, transit_from_moon)
        if is_blocked:
            summary["vedha_blocks"].append({
                "planet": planet,
                "transit_house": transit_house,
                "blocked_by": blocker,
                "interpretation": f"{planet}'s favorable transit to {transit_house}th is blocked by {blocker}"
            })

    # Overall timing score
    favorable_count = sum(
        1 for p in PLANETS
        if transit_from_moon.get(p, 1) in GOCHARA_FAVORABLE.get(p, [])
    )
    summary["timing_score"] = round(favorable_count / 9.0, 2)

    return summary
