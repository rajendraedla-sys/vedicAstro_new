"""
Dispositor Feature Extraction
=============================

Extracts 45 dispositor features:
- 9 planets × 5 dispositor metrics
- Dispositor identity, strength, friendship, final dispositor status, chain length
"""

import numpy as np
from typing import Dict, List, Tuple, Set

from .constants import (
    PLANETS, PLANET_INDEX, SIGN_LORDS, SIGN_INDEX,
    NATURAL_FRIENDS, NATURAL_ENEMIES
)
from .dignity_features import get_dignity_score


def get_dispositor(planet: str, sign: str) -> str:
    """
    Get the dispositor (sign lord) for a planet.

    The dispositor is the planet that rules the sign where a planet is placed.

    Args:
        planet: Planet name
        sign: Sign where planet is placed

    Returns:
        Name of the dispositor planet
    """
    return SIGN_LORDS.get(sign, "Sun")


def is_friendly_dispositor(planet: str, dispositor: str) -> bool:
    """
    Check if the dispositor is a natural friend of the planet.
    """
    return dispositor in NATURAL_FRIENDS.get(planet, set())


def is_enemy_dispositor(planet: str, dispositor: str) -> bool:
    """
    Check if the dispositor is a natural enemy of the planet.
    """
    return dispositor in NATURAL_ENEMIES.get(planet, set())


def find_final_dispositor(chart_digest: Dict) -> Tuple[str, List[str]]:
    """
    Find the final dispositor in the chart.

    The final dispositor is a planet that:
    1. Is in its own sign (self-disposited), OR
    2. Forms a mutual reception with another planet

    A chart may have:
    - One final dispositor (planet in own sign)
    - Two final dispositors (mutual reception)
    - Multiple dispositor chains (no single final dispositor)

    Args:
        chart_digest: Chart data

    Returns:
        (final_dispositor, dispositor_chain)
    """
    planets_data = chart_digest.get("planets", {})

    # Build dispositor map
    dispositor_map = {}
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        sign = p_data.get("sign", "Aries")
        dispositor = get_dispositor(planet, sign)
        dispositor_map[planet] = dispositor

    # Find self-disposited planets (in own sign)
    self_disposited = []
    for planet, dispositor in dispositor_map.items():
        if planet == dispositor:
            self_disposited.append(planet)

    if self_disposited:
        return (self_disposited[0], self_disposited)

    # Find mutual receptions
    mutual_receptions = []
    for p1 in PLANETS:
        for p2 in PLANETS:
            if p1 != p2:
                if dispositor_map.get(p1) == p2 and dispositor_map.get(p2) == p1:
                    mutual_receptions.append((p1, p2))

    if mutual_receptions:
        return (mutual_receptions[0][0], list(mutual_receptions[0]))

    # No clear final dispositor - return the one with longest chain leading to it
    # Follow chains to find which planet most others point to
    chain_lengths = {}
    for start_planet in PLANETS:
        visited = set()
        current = start_planet
        length = 0

        while current not in visited and length < len(PLANETS):
            visited.add(current)
            current = dispositor_map.get(current, current)
            length += 1

        chain_lengths[start_planet] = length

    # Find most common endpoint
    endpoints = {}
    for start_planet in PLANETS:
        visited = set()
        current = start_planet

        while current not in visited:
            visited.add(current)
            next_planet = dispositor_map.get(current, current)
            if next_planet in visited:
                # This is the endpoint (cycle or self)
                endpoints[current] = endpoints.get(current, 0) + 1
                break
            current = next_planet

    if endpoints:
        final = max(endpoints, key=endpoints.get)
        return (final, [final])

    return ("Sun", [])  # Default fallback


def get_dispositor_chain(planet: str, chart_digest: Dict, max_length: int = 9) -> List[str]:
    """
    Get the dispositor chain for a planet.

    Args:
        planet: Starting planet
        chart_digest: Chart data
        max_length: Maximum chain length to prevent infinite loops

    Returns:
        List of planets in the dispositor chain
    """
    planets_data = chart_digest.get("planets", {})
    chain = [planet]
    visited = {planet}
    current = planet

    for _ in range(max_length):
        p_data = planets_data.get(current, {})
        sign = p_data.get("sign", "Aries")
        dispositor = get_dispositor(current, sign)

        if dispositor in visited:
            # Reached end of chain or cycle
            break

        chain.append(dispositor)
        visited.add(dispositor)
        current = dispositor

    return chain


def extract_dispositor_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract dispositor features for all planets.

    For each of 9 planets, extracts 5 features:
    1. dispositor_index: Index of dispositor planet (0-8, normalized)
    2. dispositor_strength: Strength of dispositor (0-1)
    3. dispositor_friendly: Binary (1 if dispositor is natural friend)
    4. is_final_dispositor: Binary (1 if planet is the final dispositor)
    5. dispositor_chain_length: Length of chain to final dispositor (normalized)

    Total: 9 × 5 = 45 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 45 float32 features
    """
    planets_data = chart_digest.get("planets", {})

    # Find final dispositor once for the chart
    final_dispositor, _ = find_final_dispositor(chart_digest)

    features = []

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        sign = p_data.get("sign", "Aries")
        degree = p_data.get("degree", 15.0)

        # Get dispositor
        dispositor = get_dispositor(planet, sign)
        dispositor_index = PLANET_INDEX.get(dispositor, 0) / 8.0  # Normalize

        # Dispositor strength
        disp_data = planets_data.get(dispositor, {})
        disp_sign = disp_data.get("sign", "Aries")
        disp_degree = disp_data.get("degree", 15.0)
        dispositor_strength = get_dignity_score(dispositor, disp_sign, disp_degree)

        # Friendship check
        friendly = 1.0 if is_friendly_dispositor(planet, dispositor) else 0.0
        if is_enemy_dispositor(planet, dispositor):
            friendly = -1.0  # Could use negative for enemy

        # Normalize friendly to 0-1
        friendly_normalized = (friendly + 1) / 2.0

        # Final dispositor check
        is_final = 1.0 if planet == final_dispositor else 0.0

        # Chain length
        chain = get_dispositor_chain(planet, chart_digest)
        chain_length = len(chain) / 9.0  # Normalize by max possible length

        features.extend([
            dispositor_index,
            dispositor_strength,
            friendly_normalized,
            is_final,
            chain_length
        ])

    return np.array(features, dtype=np.float32)


def get_dispositor_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable dispositor summary.
    """
    planets_data = chart_digest.get("planets", {})
    final_dispositor, final_chain = find_final_dispositor(chart_digest)

    summary = {
        "final_dispositor": final_dispositor,
        "final_chain": final_chain,
        "planet_dispositors": {},
        "mutual_receptions": []
    }

    # Build dispositor map
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        sign = p_data.get("sign", "Aries")
        dispositor = get_dispositor(planet, sign)
        chain = get_dispositor_chain(planet, chart_digest)

        relationship = "neutral"
        if is_friendly_dispositor(planet, dispositor):
            relationship = "friend"
        elif is_enemy_dispositor(planet, dispositor):
            relationship = "enemy"

        summary["planet_dispositors"][planet] = {
            "dispositor": dispositor,
            "relationship": relationship,
            "chain": chain,
            "is_self_disposited": planet == dispositor
        }

    # Find mutual receptions
    for p1 in PLANETS:
        p1_data = planets_data.get(p1, {})
        p1_sign = p1_data.get("sign", "Aries")
        p1_disp = get_dispositor(p1, p1_sign)

        for p2 in PLANETS:
            if p1 != p2 and p2 == p1_disp:
                p2_data = planets_data.get(p2, {})
                p2_sign = p2_data.get("sign", "Aries")
                p2_disp = get_dispositor(p2, p2_sign)

                if p2_disp == p1:
                    # Mutual reception
                    if {p1, p2} not in [set(mr["planets"]) for mr in summary["mutual_receptions"]]:
                        summary["mutual_receptions"].append({
                            "planets": [p1, p2],
                            "signs": [p1_sign, p2_sign],
                            "interpretation": f"{p1} and {p2} exchange signs - mutual support and energy exchange"
                        })

    return summary
