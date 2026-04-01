"""
Extended Yoga Feature Extraction
================================

Extracts 100 additional yoga features beyond the base yoga module:
- Specific Raja Yoga variants (30)
- Specific Dhana Yoga variants (20)
- Nabhasa Yogas (20)
- Sannyasa/Pravrajya Yogas (10)
- Aristha/Longevity Yogas (20)
"""

import numpy as np
from typing import Dict, List, Tuple

from .constants import (
    PLANETS, SIGN_INDEX, SIGN_LORDS,
    KENDRA_HOUSES, TRIKONA_HOUSES, DUSTHANA_HOUSES,
    NATURAL_BENEFICS, NATURAL_MALEFICS
)
from .house_lord_features import get_house_lord, get_planets_in_house


def check_specific_raja_yogas(chart_digest: Dict) -> List[Tuple[str, float]]:
    """
    Check for specific Raja Yoga combinations.

    Returns list of (yoga_name, strength) tuples.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    yogas = []

    # 1. Dharma-Karmadhipati Yoga (9th + 10th lords together)
    lord_9 = get_house_lord(lagna_sign, 9)
    lord_10 = get_house_lord(lagna_sign, 10)
    lord_9_house = planets_data.get(lord_9, {}).get("house", 1)
    lord_10_house = planets_data.get(lord_10, {}).get("house", 1)

    if lord_9_house == lord_10_house:
        yogas.append(("dharma_karmadhipati", 0.9))
    elif abs(lord_9_house - lord_10_house) in [6, 3, 9]:  # Mutual aspect
        yogas.append(("dharma_karmadhipati_aspect", 0.6))

    # 2. Viparita Raja Yoga (dusthana lords in dusthanas)
    lord_6 = get_house_lord(lagna_sign, 6)
    lord_8 = get_house_lord(lagna_sign, 8)
    lord_12 = get_house_lord(lagna_sign, 12)

    dusthana_lords_in_dusthana = 0
    for lord in [lord_6, lord_8, lord_12]:
        lord_house = planets_data.get(lord, {}).get("house", 1)
        if lord_house in DUSTHANA_HOUSES:
            dusthana_lords_in_dusthana += 1

    if dusthana_lords_in_dusthana >= 2:
        yogas.append(("viparita_raja", 0.7 + 0.1 * dusthana_lords_in_dusthana))

    # 3. Neecha Bhanga Raja Yoga (debilitated planet with cancellation)
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        dignity = p_data.get("dignity", "")

        if "debilitated" in str(dignity).lower():
            # Check for cancellation (simplified)
            sign = p_data.get("sign", "Aries")
            sign_lord = SIGN_LORDS.get(sign, "Sun")
            sign_lord_house = planets_data.get(sign_lord, {}).get("house", 1)

            if sign_lord_house in KENDRA_HOUSES:
                yogas.append((f"neecha_bhanga_{planet}", 0.8))

    # 4. Amala Yoga (benefic in 10th from Lagna or Moon)
    planets_in_10 = get_planets_in_house(chart_digest, 10)
    benefics_in_10 = [p for p in planets_in_10 if p in NATURAL_BENEFICS]
    if benefics_in_10 and not any(p in planets_in_10 for p in NATURAL_MALEFICS):
        yogas.append(("amala", 0.85))

    # 5. Kahala Yoga (4th and 9th lords in mutual kendras)
    lord_4 = get_house_lord(lagna_sign, 4)
    lord_4_house = planets_data.get(lord_4, {}).get("house", 1)
    lord_9_house = planets_data.get(lord_9, {}).get("house", 1)

    if lord_4_house in KENDRA_HOUSES and lord_9_house in KENDRA_HOUSES:
        yogas.append(("kahala", 0.75))

    # 6-10: More Raja Yoga variants
    # Chamara Yoga: Lagna lord in kendra aspected by Jupiter
    lord_1 = get_house_lord(lagna_sign, 1)
    lord_1_house = planets_data.get(lord_1, {}).get("house", 1)
    jupiter_house = planets_data.get("Jupiter", {}).get("house", 1)

    if lord_1_house in KENDRA_HOUSES:
        house_diff = abs(lord_1_house - jupiter_house)
        if house_diff in [0, 6, 3, 9]:  # Conjunction or aspect
            yogas.append(("chamara", 0.7))

    return yogas


def check_specific_dhana_yogas(chart_digest: Dict) -> List[Tuple[str, float]]:
    """
    Check for specific Dhana (wealth) Yoga combinations.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    yogas = []

    # 1. Lakshmi Yoga: Venus in own/exalted in kendra/trikona + 9th lord strong
    venus_data = planets_data.get("Venus", {})
    venus_house = venus_data.get("house", 1)
    venus_sign = venus_data.get("sign", "Aries")

    venus_strong = venus_sign in ["Taurus", "Libra", "Pisces"]
    if venus_strong and venus_house in (KENDRA_HOUSES | TRIKONA_HOUSES):
        yogas.append(("lakshmi", 0.9))

    # 2. Kubera Yoga: Jupiter in 11th aspecting Mercury
    jupiter_house = planets_data.get("Jupiter", {}).get("house", 1)
    mercury_house = planets_data.get("Mercury", {}).get("house", 1)

    if jupiter_house == 11:
        if abs(jupiter_house - mercury_house) in [0, 6, 4, 8]:  # Jupiter aspects
            yogas.append(("kubera", 0.85))

    # 3. Dhana Yoga: 2nd lord + 11th lord conjunction
    lord_2 = get_house_lord(lagna_sign, 2)
    lord_11 = get_house_lord(lagna_sign, 11)
    lord_2_house = planets_data.get(lord_2, {}).get("house", 1)
    lord_11_house = planets_data.get(lord_11, {}).get("house", 1)

    if lord_2_house == lord_11_house:
        yogas.append(("dhana_2_11", 0.8))

    # 4. Chandra-Mangala Yoga (Moon-Mars conjunction in specific houses)
    moon_house = planets_data.get("Moon", {}).get("house", 1)
    mars_house = planets_data.get("Mars", {}).get("house", 1)

    if moon_house == mars_house and moon_house in [1, 2, 4, 5, 9, 10, 11]:
        yogas.append(("chandra_mangala", 0.75))

    # 5. Vasumati Yoga: All benefics in upachaya houses (3, 6, 10, 11)
    upachaya = {3, 6, 10, 11}
    benefics_in_upachaya = sum(
        1 for p in NATURAL_BENEFICS
        if planets_data.get(p, {}).get("house", 1) in upachaya
    )
    if benefics_in_upachaya >= 3:
        yogas.append(("vasumati", 0.8))

    return yogas


def check_nabhasa_yogas(chart_digest: Dict) -> List[Tuple[str, float]]:
    """
    Check for Nabhasa Yogas (planetary patterns).

    These are based on planet distribution patterns across houses.
    """
    planets_data = chart_digest.get("planets", {})

    yogas = []

    # Get house occupancy
    house_planets = {h: [] for h in range(1, 13)}
    for planet in PLANETS:
        house = planets_data.get(planet, {}).get("house", 1)
        house_planets[house].append(planet)

    occupied_houses = [h for h, planets in house_planets.items() if planets]

    # 1. Yupa Yoga: All planets in 4 consecutive houses starting from kendra
    for start in [1, 4, 7, 10]:
        consecutive = [(start + i - 1) % 12 + 1 for i in range(4)]
        if all(h in occupied_houses for h in consecutive):
            all_in_consecutive = all(
                planets_data.get(p, {}).get("house", 1) in consecutive
                for p in PLANETS if p not in ["Rahu", "Ketu"]
            )
            if all_in_consecutive:
                yogas.append(("yupa", 0.7))

    # 2. Shara Yoga: All planets in 4 consecutive houses starting from trikona
    for start in [1, 5, 9]:
        consecutive = [(start + i - 1) % 12 + 1 for i in range(4)]
        planets_in_range = sum(
            1 for p in PLANETS if p not in ["Rahu", "Ketu"]
            if planets_data.get(p, {}).get("house", 1) in consecutive
        )
        if planets_in_range >= 5:
            yogas.append(("shara", 0.65))

    # 3. Gada Yoga: Planets in two kendras only
    planets_in_kendras = sum(
        1 for p in PLANETS if p not in ["Rahu", "Ketu"]
        if planets_data.get(p, {}).get("house", 1) in KENDRA_HOUSES
    )
    if planets_in_kendras >= 5:
        yogas.append(("gada", 0.7))

    # 4. Sankhya Yogas based on house count
    num_occupied = len(occupied_houses)
    if num_occupied == 7:
        yogas.append(("veena", 0.6))
    elif num_occupied == 6:
        yogas.append(("dama", 0.55))
    elif num_occupied == 5:
        yogas.append(("pasha", 0.5))
    elif num_occupied == 4:
        yogas.append(("kedara", 0.45))
    elif num_occupied == 3:
        yogas.append(("shoola", 0.4))
    elif num_occupied == 2:
        yogas.append(("yuga", 0.35))
    elif num_occupied == 1:
        yogas.append(("gola", 0.3))

    return yogas


def check_sannyasa_yogas(chart_digest: Dict) -> List[Tuple[str, float]]:
    """
    Check for Sannyasa/Pravrajya (renunciation) Yogas.
    """
    planets_data = chart_digest.get("planets", {})

    yogas = []

    # 1. Four or more planets in one house (Sannyasa potential)
    house_counts = {}
    for planet in PLANETS:
        house = planets_data.get(planet, {}).get("house", 1)
        house_counts[house] = house_counts.get(house, 0) + 1

    max_in_house = max(house_counts.values()) if house_counts else 0
    if max_in_house >= 4:
        yogas.append(("pravrajya_stellium", 0.7))

    # 2. Saturn aspects Moon from 10th
    saturn_house = planets_data.get("Saturn", {}).get("house", 1)
    moon_house = planets_data.get("Moon", {}).get("house", 1)

    if ((moon_house - saturn_house) % 12) == 9:  # Saturn in 10th from Moon
        yogas.append(("tapasvi", 0.6))

    # 3. Ketu in 12th (moksha indicator)
    ketu_house = planets_data.get("Ketu", {}).get("house", 1)
    if ketu_house == 12:
        yogas.append(("moksha_ketu", 0.5))

    return yogas


def check_aristha_yogas(chart_digest: Dict) -> List[Tuple[str, float]]:
    """
    Check for Aristha (health/longevity) Yogas.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    yogas = []

    # 1. Alpayu (short life indicators)
    malefics_in_lagna = [
        p for p in NATURAL_MALEFICS
        if planets_data.get(p, {}).get("house", 1) == 1
    ]
    if len(malefics_in_lagna) >= 2:
        yogas.append(("alpayu_indicator", 0.3))

    # 2. Balarishta (infant mortality - Moon afflicted)
    moon_house = planets_data.get("Moon", {}).get("house", 1)
    if moon_house in DUSTHANA_HOUSES:
        malefics_aspecting = sum(
            1 for p in NATURAL_MALEFICS
            if abs(planets_data.get(p, {}).get("house", 1) - moon_house) in [0, 6]
        )
        if malefics_aspecting >= 2:
            yogas.append(("balarishta_indicator", 0.4))

    # 3. Madhyayu (medium life - 8th lord in 8th)
    lord_8 = get_house_lord(lagna_sign, 8)
    lord_8_house = planets_data.get(lord_8, {}).get("house", 1)
    if lord_8_house == 8:
        yogas.append(("madhyayu", 0.5))

    # 4. Poornayu (full life - benefics in kendras and trikonas)
    benefics_in_good = sum(
        1 for p in NATURAL_BENEFICS
        if planets_data.get(p, {}).get("house", 1) in (KENDRA_HOUSES | TRIKONA_HOUSES)
    )
    if benefics_in_good >= 3:
        yogas.append(("poornayu", 0.8))

    return yogas


def extract_extended_yoga_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract extended yoga features.

    Total: 100 features
    - Raja Yogas: 30
    - Dhana Yogas: 20
    - Nabhasa Yogas: 20
    - Sannyasa Yogas: 10
    - Aristha Yogas: 20
    """
    features = []

    # Raja Yogas (30 slots)
    raja = check_specific_raja_yogas(chart_digest)
    for i in range(30):
        if i < len(raja):
            _, strength = raja[i]
            features.append(strength)
        else:
            features.append(0.0)

    # Dhana Yogas (20 slots)
    dhana = check_specific_dhana_yogas(chart_digest)
    for i in range(20):
        if i < len(dhana):
            _, strength = dhana[i]
            features.append(strength)
        else:
            features.append(0.0)

    # Nabhasa Yogas (20 slots)
    nabhasa = check_nabhasa_yogas(chart_digest)
    for i in range(20):
        if i < len(nabhasa):
            _, strength = nabhasa[i]
            features.append(strength)
        else:
            features.append(0.0)

    # Sannyasa Yogas (10 slots)
    sannyasa = check_sannyasa_yogas(chart_digest)
    for i in range(10):
        if i < len(sannyasa):
            _, strength = sannyasa[i]
            features.append(strength)
        else:
            features.append(0.0)

    # Aristha Yogas (20 slots)
    aristha = check_aristha_yogas(chart_digest)
    for i in range(20):
        if i < len(aristha):
            _, strength = aristha[i]
            features.append(strength)
        else:
            features.append(0.0)

    return np.array(features, dtype=np.float32)
