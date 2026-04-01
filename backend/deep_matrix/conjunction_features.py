"""
Conjunction Feature Extraction
==============================

Extracts 180 conjunction features:
- 36 unique planet pairs × 5 conjunction metrics
- Same sign, same house, degree difference, tight conjunction, planetary war
"""

import numpy as np
from typing import Dict, List, Tuple

from .constants import PLANETS, PLANET_INDEX, NATURAL_BENEFICS, NATURAL_MALEFICS


# Conjunction orbs
CONJUNCTION_ORB_SAME_SIGN = 30.0  # Same sign = conjunction
CONJUNCTION_ORB_TIGHT = 5.0      # Tight conjunction
PLANETARY_WAR_ORB = 1.0          # Graha Yuddha (planetary war)


def calculate_degree_difference(lon1: float, lon2: float) -> float:
    """
    Calculate the angular difference between two longitudes.

    Args:
        lon1, lon2: Longitudes in degrees (0-360)

    Returns:
        Angular difference in degrees (0-180)
    """
    diff = abs(lon1 - lon2)
    if diff > 180:
        diff = 360 - diff
    return diff


def are_in_same_sign(lon1: float, lon2: float) -> bool:
    """
    Check if two longitudes are in the same sign.
    """
    sign1 = int(lon1 / 30)
    sign2 = int(lon2 / 30)
    return sign1 == sign2


def get_planetary_war_winner(
    planet1: str, lon1: float,
    planet2: str, lon2: float
) -> Tuple[str, str]:
    """
    Determine the winner of planetary war (Graha Yuddha).

    Rules:
    1. Sun and Moon don't participate in planetary war
    2. Nodes don't participate in planetary war
    3. The planet with higher longitude (further in the sign) wins
    4. Some traditions: the planet with higher latitude wins

    Args:
        planet1, planet2: Planet names
        lon1, lon2: Longitudes

    Returns:
        (winner, loser) planet names, or (None, None) if no war
    """
    # Sun, Moon, and nodes don't participate
    non_participants = {"Sun", "Moon", "Rahu", "Ketu"}
    if planet1 in non_participants or planet2 in non_participants:
        return (None, None)

    # Check if within war orb
    if calculate_degree_difference(lon1, lon2) > PLANETARY_WAR_ORB:
        return (None, None)

    # Higher longitude wins (simplified rule)
    if lon1 > lon2:
        return (planet1, planet2)
    else:
        return (planet2, planet1)


def extract_conjunction_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract conjunction features for all unique planet pairs.

    For each unique planet pair (36 pairs), computes:
    1. conjunction_exists: Binary (1 if same sign)
    2. same_house: Binary (1 if same house)
    3. degree_diff_normalized: Degree difference normalized (0-1)
    4. tight_conjunction: Binary (1 if within 5 degrees)
    5. planetary_war: Binary (1 if within 1 degree - Graha Yuddha)

    Total: 36 × 5 = 180 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 180 float32 features
    """
    planets_data = chart_digest.get("planets", {})
    features = []

    for i, p1 in enumerate(PLANETS):
        for p2 in PLANETS[i+1:]:
            p1_data = planets_data.get(p1, {})
            p2_data = planets_data.get(p2, {})

            p1_lon = p1_data.get("longitude", 0.0)
            p2_lon = p2_data.get("longitude", 0.0)
            p1_house = p1_data.get("house", 1)
            p2_house = p2_data.get("house", 1)

            # Check conjunction (same sign)
            same_sign = are_in_same_sign(p1_lon, p2_lon)
            conjunction_exists = 1.0 if same_sign else 0.0

            # Same house
            same_house = 1.0 if p1_house == p2_house else 0.0

            # Degree difference
            degree_diff = calculate_degree_difference(p1_lon, p2_lon)
            degree_diff_normalized = min(degree_diff / 30.0, 1.0)

            # Tight conjunction
            tight = 1.0 if degree_diff <= CONJUNCTION_ORB_TIGHT else 0.0

            # Planetary war
            winner, loser = get_planetary_war_winner(p1, p1_lon, p2, p2_lon)
            planetary_war = 1.0 if winner is not None else 0.0

            features.extend([
                conjunction_exists,
                same_house,
                degree_diff_normalized,
                tight,
                planetary_war
            ])

    return np.array(features, dtype=np.float32)


def get_conjunctions_in_house(chart_digest: Dict, house: int) -> List[List[str]]:
    """
    Get all conjunctions occurring in a specific house.

    Args:
        chart_digest: Chart data
        house: Target house (1-12)

    Returns:
        List of planet groups that are conjunct in the house
    """
    planets_data = chart_digest.get("planets", {})
    planets_in_house = []

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        if p_data.get("house", 1) == house:
            planets_in_house.append(planet)

    if len(planets_in_house) >= 2:
        return [planets_in_house]
    return []


def get_all_conjunctions(chart_digest: Dict) -> List[Dict]:
    """
    Get all conjunctions in the chart.

    Returns:
        List of conjunction dictionaries with planets, house, and tightness
    """
    planets_data = chart_digest.get("planets", {})
    conjunctions = []

    # Group planets by house
    house_planets = {}
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        house = p_data.get("house", 1)
        if house not in house_planets:
            house_planets[house] = []
        house_planets[house].append({
            "name": planet,
            "longitude": p_data.get("longitude", 0.0)
        })

    # Find conjunctions
    for house, planets_list in house_planets.items():
        if len(planets_list) >= 2:
            # Calculate tightness as average degree difference
            lons = [p["longitude"] for p in planets_list]
            avg_diff = sum(
                calculate_degree_difference(lons[i], lons[j])
                for i in range(len(lons))
                for j in range(i+1, len(lons))
            ) / max(1, len(lons) * (len(lons) - 1) / 2)

            planet_names = [p["name"] for p in planets_list]

            # Classify conjunction
            benefics = [p for p in planet_names if p in NATURAL_BENEFICS]
            malefics = [p for p in planet_names if p in NATURAL_MALEFICS]

            if len(benefics) > len(malefics):
                nature = "benefic"
            elif len(malefics) > len(benefics):
                nature = "malefic"
            else:
                nature = "mixed"

            conjunctions.append({
                "house": house,
                "planets": planet_names,
                "count": len(planet_names),
                "avg_orb": round(avg_diff, 2),
                "tight": avg_diff <= CONJUNCTION_ORB_TIGHT,
                "nature": nature
            })

    return conjunctions


def get_conjunction_effects(planets: List[str]) -> Dict:
    """
    Get interpretation of a conjunction.
    """
    effects = {
        ("Sun", "Moon"): {
            "name": "Amavasya Yoga",
            "nature": "challenging",
            "description": "New Moon birth - spiritual potential but worldly challenges"
        },
        ("Sun", "Mercury"): {
            "name": "Budha-Aditya Yoga",
            "nature": "benefic",
            "description": "Intelligence, communication skills, analytical ability"
        },
        ("Jupiter", "Venus"): {
            "name": "Guru-Shukra Yoga",
            "nature": "benefic",
            "description": "Wealth, luxury, artistic talent, teaching ability"
        },
        ("Mars", "Saturn"): {
            "name": "Shakata Yoga variant",
            "nature": "malefic",
            "description": "Conflicts, accidents potential, discipline through hardship"
        },
        ("Moon", "Mars"): {
            "name": "Chandra-Mangala Yoga",
            "nature": "benefic",
            "description": "Wealth through business, courage, emotional strength"
        },
        ("Jupiter", "Moon"): {
            "name": "Gaja-Kesari Yoga",
            "nature": "highly_benefic",
            "description": "Fame, intelligence, prosperity, respected position"
        },
        ("Saturn", "Rahu"): {
            "name": "Shrapit Dosha",
            "nature": "malefic",
            "description": "Past-life karmic debts, obstacles requiring patience"
        }
    }

    # Check for known combinations
    planets_set = set(planets)
    for combo, effect in effects.items():
        if set(combo) <= planets_set:
            return effect

    # Generic description
    benefic_count = sum(1 for p in planets if p in NATURAL_BENEFICS)
    malefic_count = sum(1 for p in planets if p in NATURAL_MALEFICS)

    if benefic_count > malefic_count:
        return {
            "name": "Benefic Conjunction",
            "nature": "benefic",
            "description": f"Positive combination of {', '.join(planets)}"
        }
    elif malefic_count > benefic_count:
        return {
            "name": "Malefic Conjunction",
            "nature": "malefic",
            "description": f"Challenging combination of {', '.join(planets)}"
        }
    else:
        return {
            "name": "Mixed Conjunction",
            "nature": "mixed",
            "description": f"Complex combination of {', '.join(planets)}"
        }


def get_conjunction_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable conjunction summary.
    """
    all_conjunctions = get_all_conjunctions(chart_digest)

    summary = {
        "total_conjunctions": len(all_conjunctions),
        "conjunctions": [],
        "planetary_wars": []
    }

    planets_data = chart_digest.get("planets", {})

    for conj in all_conjunctions:
        effects = get_conjunction_effects(conj["planets"])
        summary["conjunctions"].append({
            **conj,
            "yoga_name": effects["name"],
            "interpretation": effects["description"]
        })

        # Check for planetary wars within conjunction
        for i, p1 in enumerate(conj["planets"]):
            for p2 in conj["planets"][i+1:]:
                p1_lon = planets_data.get(p1, {}).get("longitude", 0)
                p2_lon = planets_data.get(p2, {}).get("longitude", 0)

                winner, loser = get_planetary_war_winner(p1, p1_lon, p2, p2_lon)
                if winner:
                    summary["planetary_wars"].append({
                        "winner": winner,
                        "loser": loser,
                        "orb": round(calculate_degree_difference(p1_lon, p2_lon), 2),
                        "interpretation": f"{loser} is weakened by war with {winner}"
                    })

    return summary
