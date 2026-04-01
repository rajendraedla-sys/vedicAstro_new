"""
Divisional Chart Feature Extraction
====================================

Extracts 150 divisional chart features:
- D9 (Navamsa), D10 (Dashamsa), D7 (Saptamsa)
- 9 planets × 5 features × 3 charts = 135
- Plus 5 chart-level features × 3 = 15
"""

import numpy as np
from typing import Dict, List, Tuple

from .constants import (
    PLANETS, PLANET_INDEX, SIGNS, SIGN_INDEX, SIGN_LORDS,
    KENDRA_HOUSES, EXALTATION_SIGNS, OWN_SIGNS,
    NATURAL_BENEFICS, NATURAL_MALEFICS
)
from .dignity_features import get_dignity_score


def compute_navamsa_sign(longitude: float) -> Tuple[str, int, bool, bool]:
    """
    Compute Navamsa (D9) sign for a longitude.

    Each sign (30°) is divided into 9 navamsas of 3°20' each.
    Starting sign depends on element:
    - Fire signs (Aries, Leo, Sag): Start from Aries
    - Earth signs (Taurus, Virgo, Cap): Start from Capricorn
    - Air signs (Gemini, Libra, Aqua): Start from Libra
    - Water signs (Cancer, Scorpio, Pisces): Start from Cancer

    Returns:
        (navamsa_sign, navamsa_number, is_vargottama, is_pushkara)
    """
    sign_num = int(longitude / 30)  # 0-11
    degree_in_sign = longitude % 30

    # Determine starting sign based on element
    if sign_num in [0, 4, 8]:  # Fire signs
        start_sign = 0  # Aries
    elif sign_num in [1, 5, 9]:  # Earth signs
        start_sign = 9  # Capricorn
    elif sign_num in [2, 6, 10]:  # Air signs
        start_sign = 6  # Libra
    else:  # Water signs
        start_sign = 3  # Cancer

    # Calculate navamsa number (1-9)
    navamsa_span = 30 / 9  # 3.333...
    navamsa_num = int(degree_in_sign / navamsa_span)
    navamsa_num = min(navamsa_num, 8)  # 0-8

    # Calculate navamsa sign
    navamsa_sign_num = (start_sign + navamsa_num) % 12
    navamsa_sign = SIGNS[navamsa_sign_num]

    # Check vargottama (same sign in D1 and D9)
    d1_sign = SIGNS[sign_num]
    is_vargottama = d1_sign == navamsa_sign

    # Check pushkara navamsa (specific fortunate positions)
    pushkara_positions = [
        (0, [3, 6]),   # Aries: 4th and 7th navamsa
        (1, [2, 5]),   # Taurus: 3rd and 6th navamsa
        (2, [1, 8]),   # Gemini: 2nd and 9th navamsa
        (3, [3, 6]),   # Cancer
        (4, [2, 5]),   # Leo
        (5, [1, 8]),   # Virgo
        (6, [3, 6]),   # Libra
        (7, [2, 5]),   # Scorpio
        (8, [1, 8]),   # Sagittarius
        (9, [3, 6]),   # Capricorn
        (10, [2, 5]),  # Aquarius
        (11, [1, 8])   # Pisces
    ]

    is_pushkara = False
    for s, positions in pushkara_positions:
        if sign_num == s and navamsa_num in positions:
            is_pushkara = True
            break

    return navamsa_sign, navamsa_num + 1, is_vargottama, is_pushkara


def compute_dashamsa_sign(longitude: float) -> str:
    """
    Compute Dashamsa (D10) sign for a longitude.

    Each sign divided into 10 parts of 3° each.
    For odd signs: starts from same sign
    For even signs: starts from 9th from that sign
    """
    sign_num = int(longitude / 30)
    degree_in_sign = longitude % 30

    dashamsa_span = 3.0
    dashamsa_num = int(degree_in_sign / dashamsa_span)
    dashamsa_num = min(dashamsa_num, 9)  # 0-9

    if sign_num % 2 == 0:  # Odd signs (Aries=0=odd in astro)
        start_sign = sign_num
    else:  # Even signs
        start_sign = (sign_num + 8) % 12  # 9th from sign

    d10_sign_num = (start_sign + dashamsa_num) % 12
    return SIGNS[d10_sign_num]


def compute_saptamsa_sign(longitude: float) -> str:
    """
    Compute Saptamsa (D7) sign for a longitude.

    Each sign divided into 7 parts of ~4°17' each.
    For odd signs: starts from same sign
    For even signs: starts from 7th from that sign
    """
    sign_num = int(longitude / 30)
    degree_in_sign = longitude % 30

    saptamsa_span = 30 / 7  # ~4.286
    saptamsa_num = int(degree_in_sign / saptamsa_span)
    saptamsa_num = min(saptamsa_num, 6)  # 0-6

    if sign_num % 2 == 0:  # Odd signs
        start_sign = sign_num
    else:  # Even signs
        start_sign = (sign_num + 6) % 12  # 7th from sign

    d7_sign_num = (start_sign + saptamsa_num) % 12
    return SIGNS[d7_sign_num]


def get_divisional_dignity(planet: str, div_sign: str) -> float:
    """
    Get dignity score for a planet in a divisional chart sign.
    """
    return get_dignity_score(planet, div_sign, 15.0)  # Use mid-degree


def extract_divisional_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract divisional chart features for D9, D10, D7.

    For each chart (3 total), for each planet (9):
    1. sign_index: Sign in divisional chart (0-11, normalized)
    2. dignity: Dignity in that chart (0-1)
    3. vargottama: Binary (1 if same sign as D1) - only for D9
    4. pushkara: Binary (1 if in pushkara position)
    5. strength_modifier: Combined strength effect

    Plus chart-level features:
    1. lagna_lord_dignity
    2. benefic_count_kendras
    3. malefic_count_dusthanas
    4. yoga_count (simplified)
    5. overall_strength

    Total: (9 × 5 × 3) + (5 × 3) = 135 + 15 = 150 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 150 float32 features
    """
    planets_data = chart_digest.get("planets", {})
    features = []

    charts = ["D9", "D10", "D7"]

    for chart in charts:
        chart_planets = {}

        # Compute divisional positions for all planets
        for planet in PLANETS:
            p_data = planets_data.get(planet, {})
            longitude = p_data.get("longitude", 0.0)
            d1_sign = p_data.get("sign", "Aries")

            if chart == "D9":
                div_sign, nav_num, is_vargo, is_pushkara = compute_navamsa_sign(longitude)
            elif chart == "D10":
                div_sign = compute_dashamsa_sign(longitude)
                is_vargo = (div_sign == d1_sign)
                is_pushkara = False
            else:  # D7
                div_sign = compute_saptamsa_sign(longitude)
                is_vargo = (div_sign == d1_sign)
                is_pushkara = False

            chart_planets[planet] = {
                "sign": div_sign,
                "sign_index": SIGN_INDEX.get(div_sign, 0),
                "vargottama": is_vargo,
                "pushkara": is_pushkara if chart == "D9" else False
            }

        # Per-planet features (45 per chart)
        for planet in PLANETS:
            p_info = chart_planets[planet]

            # 1. Sign index normalized
            sign_idx_norm = p_info["sign_index"] / 11.0

            # 2. Dignity
            dignity = get_divisional_dignity(planet, p_info["sign"])

            # 3. Vargottama
            vargottama = 1.0 if p_info["vargottama"] else 0.0

            # 4. Pushkara
            pushkara = 1.0 if p_info["pushkara"] else 0.0

            # 5. Strength modifier
            strength_mod = dignity
            if p_info["vargottama"]:
                strength_mod = min(1.0, strength_mod + 0.2)
            if p_info["pushkara"]:
                strength_mod = min(1.0, strength_mod + 0.1)

            features.extend([
                sign_idx_norm,
                dignity,
                vargottama,
                pushkara,
                strength_mod
            ])

        # Chart-level features (5 per chart)
        lagna_data = planets_data.get("Lagna", {})
        lagna_lon = lagna_data.get("longitude", 0.0)

        if chart == "D9":
            lagna_div_sign, _, _, _ = compute_navamsa_sign(lagna_lon)
        elif chart == "D10":
            lagna_div_sign = compute_dashamsa_sign(lagna_lon)
        else:
            lagna_div_sign = compute_saptamsa_sign(lagna_lon)

        lagna_lord = SIGN_LORDS.get(lagna_div_sign, "Sun")
        lagna_lord_dignity = get_divisional_dignity(lagna_lord, chart_planets.get(lagna_lord, {}).get("sign", "Aries"))

        # Count benefics in kendras (simplified - just count vargottama benefics)
        benefic_kendra = sum(1 for p in NATURAL_BENEFICS if chart_planets.get(p, {}).get("vargottama", False))

        # Count malefics with weak dignity
        malefic_weak = sum(1 for p in NATURAL_MALEFICS if get_divisional_dignity(p, chart_planets.get(p, {}).get("sign", "Aries")) < 0.3)

        # Simplified yoga count
        yoga_count = benefic_kendra  # Placeholder

        # Overall strength
        overall = sum(get_divisional_dignity(p, chart_planets.get(p, {}).get("sign", "Aries")) for p in PLANETS) / 9.0

        features.extend([
            lagna_lord_dignity,
            benefic_kendra / 4.0,  # Normalize
            malefic_weak / 5.0,
            yoga_count / 4.0,
            overall
        ])

    return np.array(features, dtype=np.float32)


def get_divisional_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable divisional chart summary.
    """
    planets_data = chart_digest.get("planets", {})

    summary = {
        "D9_navamsa": {"purpose": "Marriage, dharma, fortune", "planets": {}},
        "D10_dashamsa": {"purpose": "Career, profession, status", "planets": {}},
        "D7_saptamsa": {"purpose": "Children, progeny", "planets": {}}
    }

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        longitude = p_data.get("longitude", 0.0)
        d1_sign = p_data.get("sign", "Aries")

        # D9
        d9_sign, nav_num, is_vargo, is_push = compute_navamsa_sign(longitude)
        summary["D9_navamsa"]["planets"][planet] = {
            "sign": d9_sign,
            "vargottama": is_vargo,
            "pushkara": is_push,
            "dignity": round(get_divisional_dignity(planet, d9_sign), 2)
        }

        # D10
        d10_sign = compute_dashamsa_sign(longitude)
        summary["D10_dashamsa"]["planets"][planet] = {
            "sign": d10_sign,
            "vargottama": d10_sign == d1_sign,
            "dignity": round(get_divisional_dignity(planet, d10_sign), 2)
        }

        # D7
        d7_sign = compute_saptamsa_sign(longitude)
        summary["D7_saptamsa"]["planets"][planet] = {
            "sign": d7_sign,
            "vargottama": d7_sign == d1_sign,
            "dignity": round(get_divisional_dignity(planet, d7_sign), 2)
        }

    # Add interpretations
    vargottama_planets = [p for p in PLANETS if summary["D9_navamsa"]["planets"][p]["vargottama"]]
    if vargottama_planets:
        summary["D9_navamsa"]["interpretation"] = f"Vargottama planets ({', '.join(vargottama_planets)}) are strengthened in matters of D9"

    return summary
