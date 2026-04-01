"""
House Composite Features
========================

Extracts 100 composite house features:
- Argala (Intervention) features (36)
- Bhava Strength composites (24)
- Arudha Padas for all 12 houses (24)
- House activation scores (16)
"""

import numpy as np
from typing import Dict, List, Tuple

from .constants import (
    PLANETS, SIGN_INDEX, SIGNS, SIGN_LORDS,
    KENDRA_HOUSES, TRIKONA_HOUSES, DUSTHANA_HOUSES,
    NATURAL_BENEFICS, NATURAL_MALEFICS
)
from .house_lord_features import get_house_lord, get_planets_in_house, get_house_sign


def compute_argala(chart_digest: Dict, house: int) -> Dict[str, float]:
    """
    Compute Argala (intervention) for a house.

    Argala is caused by planets in 2nd, 4th, 11th from a house.
    Virodha Argala (obstruction) from 3rd, 10th, 12th.

    Returns:
        Dict with argala types and strengths
    """
    planets_data = chart_digest.get("planets", {})

    # Houses causing argala
    argala_houses = {
        "secondary": (house % 12) + 1,      # 2nd from house
        "primary": ((house + 2) % 12) + 1,  # 4th from house
        "gain": ((house + 9) % 12) + 1      # 11th from house
    }

    # Houses causing virodha argala (obstruction)
    virodha_houses = {
        "secondary": ((house + 1) % 12) + 1,  # 3rd from house
        "primary": ((house + 8) % 12) + 1,    # 10th from house
        "gain": ((house + 10) % 12) + 1       # 12th from house
    }

    result = {}

    for argala_type in ["secondary", "primary", "gain"]:
        argala_h = argala_houses[argala_type]
        virodha_h = virodha_houses[argala_type]

        argala_planets = get_planets_in_house(chart_digest, argala_h)
        virodha_planets = get_planets_in_house(chart_digest, virodha_h)

        # Count strength
        argala_strength = len(argala_planets)
        virodha_strength = len(virodha_planets)

        # Argala is effective if argala planets > virodha planets
        if argala_strength > virodha_strength:
            net_strength = (argala_strength - virodha_strength) / 4.0
        else:
            net_strength = 0

        # Check benefic/malefic nature
        benefic_argala = sum(1 for p in argala_planets if p in NATURAL_BENEFICS)
        malefic_argala = sum(1 for p in argala_planets if p in NATURAL_MALEFICS)

        result[f"{argala_type}_strength"] = min(net_strength, 1.0)
        result[f"{argala_type}_benefic"] = benefic_argala / max(len(argala_planets), 1)

    return result


def compute_bhava_strength(chart_digest: Dict, house: int) -> Dict[str, float]:
    """
    Compute comprehensive Bhava (house) strength.

    Factors:
    - Lord strength and placement
    - Planets in house
    - Aspects to house
    - Argala influence
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    # Get house lord
    lord = get_house_lord(lagna_sign, house)
    lord_data = planets_data.get(lord, {})
    lord_house = lord_data.get("house", 1)
    lord_sign = lord_data.get("sign", "Aries")

    # Lord strength factors
    from .dignity_features import get_dignity_score
    lord_dignity = get_dignity_score(lord, lord_sign, lord_data.get("degree", 15.0))

    # Lord placement quality
    if lord_house == house:
        lord_placement = 1.0  # In own house
    elif lord_house in KENDRA_HOUSES:
        lord_placement = 0.8
    elif lord_house in TRIKONA_HOUSES:
        lord_placement = 0.7
    elif lord_house in DUSTHANA_HOUSES:
        lord_placement = 0.3
    else:
        lord_placement = 0.5

    # Planets in house
    planets_in = get_planets_in_house(chart_digest, house)
    benefics_in = sum(1 for p in planets_in if p in NATURAL_BENEFICS)
    malefics_in = sum(1 for p in planets_in if p in NATURAL_MALEFICS)

    occupancy_score = (benefics_in * 0.2 - malefics_in * 0.1 + 0.5)
    occupancy_score = max(0, min(1, occupancy_score))

    # Combined strength
    overall_strength = (
        lord_dignity * 0.3 +
        lord_placement * 0.3 +
        occupancy_score * 0.4
    )

    return {
        "lord_dignity": lord_dignity,
        "lord_placement": lord_placement,
        "occupancy_score": occupancy_score,
        "overall_strength": overall_strength
    }


def compute_arudha_pada(chart_digest: Dict, house: int) -> Tuple[int, str]:
    """
    Compute Arudha Pada for a house.

    Arudha Pada (AL for 1st house, A2 for 2nd, etc.) is calculated:
    1. Find the lord of the house
    2. Count houses from the house to where lord is placed
    3. Count same number from the lord's position

    Special rules:
    - If Arudha falls in the original house or 7th, move to 10th from it
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    lord = get_house_lord(lagna_sign, house)
    lord_house = planets_data.get(lord, {}).get("house", 1)

    # Count from house to lord
    distance = ((lord_house - house) % 12)
    if distance == 0:
        distance = 12

    # Count same from lord
    arudha_house = ((lord_house + distance - 1) % 12) + 1

    # Special rules
    if arudha_house == house or arudha_house == ((house + 5) % 12) + 1:
        arudha_house = ((arudha_house + 9) % 12) + 1  # Move to 10th

    arudha_sign = get_house_sign(lagna_sign, arudha_house)

    return arudha_house, arudha_sign


def extract_house_composite_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract composite house features.

    Argala features (36 = 12 houses × 3):
    - primary_strength, secondary_strength, gain_strength

    Bhava strength (24 = 12 houses × 2):
    - overall_strength, lord_placement

    Arudha features (24 = 12 houses × 2):
    - arudha_house_normalized, arudha_strength

    House activation (16 = 4 × 4):
    - Kendra activation, trikona activation, dusthana activation, upachaya activation

    Total: 100 features
    """
    features = []

    # ========== ARGALA FEATURES (36) ==========
    for house in range(1, 13):
        argala = compute_argala(chart_digest, house)
        features.append(argala.get("primary_strength", 0))
        features.append(argala.get("secondary_strength", 0))
        features.append(argala.get("gain_strength", 0))

    # ========== BHAVA STRENGTH (24) ==========
    for house in range(1, 13):
        bhava = compute_bhava_strength(chart_digest, house)
        features.append(bhava["overall_strength"])
        features.append(bhava["lord_placement"])

    # ========== ARUDHA FEATURES (24) ==========
    planets_data = chart_digest.get("planets", {})

    for house in range(1, 13):
        arudha_house, arudha_sign = compute_arudha_pada(chart_digest, house)
        features.append((arudha_house - 1) / 11.0)

        # Arudha strength based on planets in arudha
        arudha_planets = get_planets_in_house(chart_digest, arudha_house)
        benefics = sum(1 for p in arudha_planets if p in NATURAL_BENEFICS)
        malefics = sum(1 for p in arudha_planets if p in NATURAL_MALEFICS)
        strength = (benefics - malefics * 0.5 + 2) / 4.0
        features.append(max(0, min(1, strength)))

    # ========== HOUSE ACTIVATION (16) ==========
    # Kendra activation (4)
    for house in [1, 4, 7, 10]:
        planets_in = get_planets_in_house(chart_digest, house)
        activation = min(len(planets_in) / 3.0, 1.0)
        features.append(activation)

    # Trikona activation (4)
    for house in [1, 5, 9]:
        planets_in = get_planets_in_house(chart_digest, house)
        activation = min(len(planets_in) / 3.0, 1.0)
        features.append(activation)
    features.append(0.5)  # Padding

    # Dusthana activation (4)
    for house in [6, 8, 12]:
        planets_in = get_planets_in_house(chart_digest, house)
        activation = min(len(planets_in) / 3.0, 1.0)
        features.append(activation)
    features.append(0.5)  # Padding

    # Upachaya activation (4)
    for house in [3, 6, 10, 11]:
        planets_in = get_planets_in_house(chart_digest, house)
        activation = min(len(planets_in) / 3.0, 1.0)
        features.append(activation)

    return np.array(features, dtype=np.float32)


def get_house_composite_summary(chart_digest: Dict) -> Dict:
    """Get summary of house composite analysis."""
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    summary = {
        "strongest_houses": [],
        "weakest_houses": [],
        "arudha_lagna": {},
        "key_arudhas": {}
    }

    # Calculate strengths
    house_strengths = []
    for house in range(1, 13):
        bhava = compute_bhava_strength(chart_digest, house)
        house_strengths.append((house, bhava["overall_strength"]))

    house_strengths.sort(key=lambda x: -x[1])
    summary["strongest_houses"] = [h for h, _ in house_strengths[:3]]
    summary["weakest_houses"] = [h for h, _ in house_strengths[-3:]]

    # Key Arudhas
    for house, name in [(1, "Arudha Lagna"), (7, "Upapada"), (10, "Rajya Pada")]:
        arudha_house, arudha_sign = compute_arudha_pada(chart_digest, house)
        summary["key_arudhas"][name] = {
            "house": arudha_house,
            "sign": arudha_sign
        }

    return summary
