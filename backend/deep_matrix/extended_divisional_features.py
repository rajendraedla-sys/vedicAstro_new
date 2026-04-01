"""
Extended Divisional Chart Features
==================================

Extracts 150 additional divisional chart features:
- D12 Dwadashamsa (Parents) - 50 features
- D30 Trimshamsa (Misfortune/Evil) - 50 features
- D60 Shashtiamsha (Past Karma) - 50 features
"""

import numpy as np
from typing import Dict, Tuple

from .constants import (
    PLANETS, SIGNS, SIGN_INDEX, SIGN_LORDS,
    EXALTATION_SIGNS, OWN_SIGNS
)
from .dignity_features import get_dignity_score


def compute_dwadashamsa_sign(longitude: float) -> str:
    """
    Compute Dwadashamsa (D12) sign for a longitude.

    Each sign divided into 12 parts of 2°30' each.
    Starts from the same sign for all signs.
    """
    sign_num = int(longitude / 30)
    degree_in_sign = longitude % 30

    d12_span = 2.5  # 30 / 12
    d12_num = int(degree_in_sign / d12_span)
    d12_num = min(d12_num, 11)

    # Starts from the same sign
    d12_sign_num = (sign_num + d12_num) % 12
    return SIGNS[d12_sign_num]


def compute_trimshamsa_sign(longitude: float) -> str:
    """
    Compute Trimshamsa (D30) sign for a longitude.

    Each sign divided into 5 unequal parts ruled by Mars, Saturn, Jupiter, Mercury, Venus.
    Different sequence for odd vs even signs.
    """
    sign_num = int(longitude / 30)
    degree_in_sign = longitude % 30

    # Odd signs: Mars (5°), Saturn (5°), Jupiter (8°), Mercury (7°), Venus (5°)
    # Even signs: Venus (5°), Mercury (7°), Jupiter (8°), Saturn (5°), Mars (5°)

    if sign_num % 2 == 0:  # Odd signs (0-indexed)
        if degree_in_sign < 5:
            ruler = "Mars"
        elif degree_in_sign < 10:
            ruler = "Saturn"
        elif degree_in_sign < 18:
            ruler = "Jupiter"
        elif degree_in_sign < 25:
            ruler = "Mercury"
        else:
            ruler = "Venus"
    else:  # Even signs
        if degree_in_sign < 5:
            ruler = "Venus"
        elif degree_in_sign < 12:
            ruler = "Mercury"
        elif degree_in_sign < 20:
            ruler = "Jupiter"
        elif degree_in_sign < 25:
            ruler = "Saturn"
        else:
            ruler = "Mars"

    # Map ruler to sign (using own signs)
    ruler_signs = {
        "Mars": "Aries",
        "Saturn": "Capricorn",
        "Jupiter": "Sagittarius",
        "Mercury": "Gemini",
        "Venus": "Taurus"
    }
    return ruler_signs.get(ruler, "Aries")


def compute_shashtiamsha_sign(longitude: float) -> str:
    """
    Compute Shashtiamsha (D60) sign for a longitude.

    Each sign divided into 60 parts of 0°30' each.
    Very fine division for past karma analysis.
    """
    sign_num = int(longitude / 30)
    degree_in_sign = longitude % 30

    d60_span = 0.5  # 30 / 60
    d60_num = int(degree_in_sign / d60_span)
    d60_num = min(d60_num, 59)

    # For odd signs: starts from same sign, progresses through zodiac
    # For even signs: starts from same sign, progresses backwards
    if sign_num % 2 == 0:  # Odd signs
        d60_sign_num = (sign_num + d60_num) % 12
    else:  # Even signs
        d60_sign_num = (sign_num - d60_num) % 12

    return SIGNS[d60_sign_num]


# D60 Shashtiamsha names and nature
SHASHTIAMSHA_NAMES = [
    ("Ghora", "malefic"), ("Rakshasa", "malefic"), ("Deva", "benefic"),
    ("Kubera", "benefic"), ("Yaksha", "mixed"), ("Kinnara", "benefic"),
    ("Bhrashta", "malefic"), ("Kulaghna", "malefic"), ("Garala", "malefic"),
    ("Vahni", "mixed"), ("Maya", "mixed"), ("Purishaka", "malefic"),
    ("Apampathi", "benefic"), ("Marut", "mixed"), ("Kaala", "malefic"),
    ("Sarpa", "malefic"), ("Amrita", "benefic"), ("Indu", "benefic"),
    ("Mridu", "benefic"), ("Komala", "benefic"), ("Heramba", "benefic"),
    ("Brahma", "benefic"), ("Vishnu", "benefic"), ("Maheswara", "benefic"),
    ("Deva", "benefic"), ("Ardra", "mixed"), ("Kalinasa", "benefic"),
    ("Kshiteesa", "benefic"), ("Kamalakara", "benefic"), ("Gulika", "malefic"),
    # Repeat pattern for remaining 30
    ("Mrityu", "malefic"), ("Kaala", "malefic"), ("Davagni", "malefic"),
    ("Ghora", "malefic"), ("Yama", "malefic"), ("Kantaka", "malefic"),
    ("Sudha", "benefic"), ("Amrita", "benefic"), ("Poornachandra", "benefic"),
    ("Vishadagdha", "malefic"), ("Kulanasa", "malefic"), ("Vamshakshaya", "malefic"),
    ("Utpata", "malefic"), ("Kaala", "malefic"), ("Saumya", "benefic"),
    ("Komala", "benefic"), ("Sheetala", "benefic"), ("Karaladamshtra", "malefic"),
    ("Chandramukhi", "benefic"), ("Praveena", "benefic"), ("Kalagni", "malefic"),
    ("Dandayudha", "malefic"), ("Nirmala", "benefic"), ("Saumya", "benefic"),
    ("Kroora", "malefic"), ("Atiseetala", "benefic"), ("Amrita", "benefic"),
    ("Payodhi", "benefic"), ("Brahma", "benefic"), ("Indurarekha", "benefic")
]


def get_shashtiamsha_nature(longitude: float) -> Tuple[str, str, float]:
    """
    Get Shashtiamsha name and nature.

    Returns:
        (name, nature, benefic_score)
        benefic_score: 1.0 = benefic, 0.5 = mixed, 0.0 = malefic
    """
    degree_in_sign = longitude % 30
    d60_num = int(degree_in_sign / 0.5)
    d60_num = min(d60_num, 59)

    if d60_num < len(SHASHTIAMSHA_NAMES):
        name, nature = SHASHTIAMSHA_NAMES[d60_num]
    else:
        name, nature = "Unknown", "mixed"

    nature_score = {"benefic": 1.0, "mixed": 0.5, "malefic": 0.0}
    return name, nature, nature_score.get(nature, 0.5)


def extract_extended_divisional_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract extended divisional chart features.

    D12 Features (50):
    - 9 planets × 5 features = 45
    - 5 chart-level features

    D30 Features (50):
    - 9 planets × 5 features = 45
    - 5 chart-level features

    D60 Features (50):
    - 9 planets × 5 features = 45
    - 5 chart-level features

    Total: 150 features
    """
    planets_data = chart_digest.get("planets", {})
    features = []

    # ========== D12 DWADASHAMSA (Parents) ==========
    d12_planets = {}
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        longitude = p_data.get("longitude", 0.0)
        d1_sign = p_data.get("sign", "Aries")

        d12_sign = compute_dwadashamsa_sign(longitude)
        d12_planets[planet] = {
            "sign": d12_sign,
            "sign_index": SIGN_INDEX.get(d12_sign, 0),
            "vargottama": d1_sign == d12_sign
        }

    for planet in PLANETS:
        p_info = d12_planets[planet]
        d12_sign = p_info["sign"]

        # 1. Sign index normalized
        features.append(p_info["sign_index"] / 11.0)

        # 2. Dignity in D12
        dignity = get_dignity_score(planet, d12_sign, 15.0)
        features.append(dignity)

        # 3. Vargottama
        features.append(1.0 if p_info["vargottama"] else 0.0)

        # 4. Lord of D12 sign
        d12_lord = SIGN_LORDS.get(d12_sign, "Sun")
        lord_strength = get_dignity_score(d12_lord, d12_planets.get(d12_lord, {}).get("sign", "Aries"), 15.0)
        features.append(lord_strength)

        # 5. Combined strength
        strength = dignity * 0.6 + (0.2 if p_info["vargottama"] else 0) + lord_strength * 0.2
        features.append(strength)

    # D12 chart-level (5)
    vargottama_count = sum(1 for p in PLANETS if d12_planets.get(p, {}).get("vargottama", False))
    features.append(vargottama_count / 9.0)
    features.append(0.5)  # Placeholder
    features.append(0.5)
    features.append(0.5)
    features.append(0.5)

    # ========== D30 TRIMSHAMSA (Misfortune) ==========
    d30_planets = {}
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        longitude = p_data.get("longitude", 0.0)
        d1_sign = p_data.get("sign", "Aries")

        d30_sign = compute_trimshamsa_sign(longitude)
        d30_planets[planet] = {
            "sign": d30_sign,
            "sign_index": SIGN_INDEX.get(d30_sign, 0),
            "vargottama": d1_sign == d30_sign
        }

    for planet in PLANETS:
        p_info = d30_planets[planet]
        d30_sign = p_info["sign"]

        features.append(p_info["sign_index"] / 11.0)
        dignity = get_dignity_score(planet, d30_sign, 15.0)
        features.append(dignity)
        features.append(1.0 if p_info["vargottama"] else 0.0)

        d30_lord = SIGN_LORDS.get(d30_sign, "Sun")
        lord_strength = get_dignity_score(d30_lord, d30_planets.get(d30_lord, {}).get("sign", "Aries"), 15.0)
        features.append(lord_strength)

        strength = dignity * 0.6 + (0.2 if p_info["vargottama"] else 0) + lord_strength * 0.2
        features.append(strength)

    # D30 chart-level (5)
    vargottama_count = sum(1 for p in PLANETS if d30_planets.get(p, {}).get("vargottama", False))
    features.append(vargottama_count / 9.0)
    features.append(0.5)
    features.append(0.5)
    features.append(0.5)
    features.append(0.5)

    # ========== D60 SHASHTIAMSHA (Past Karma) ==========
    d60_planets = {}
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        longitude = p_data.get("longitude", 0.0)
        d1_sign = p_data.get("sign", "Aries")

        d60_sign = compute_shashtiamsha_sign(longitude)
        _, nature, benefic_score = get_shashtiamsha_nature(longitude)

        d60_planets[planet] = {
            "sign": d60_sign,
            "sign_index": SIGN_INDEX.get(d60_sign, 0),
            "vargottama": d1_sign == d60_sign,
            "nature": nature,
            "benefic_score": benefic_score
        }

    for planet in PLANETS:
        p_info = d60_planets[planet]
        d60_sign = p_info["sign"]

        features.append(p_info["sign_index"] / 11.0)
        dignity = get_dignity_score(planet, d60_sign, 15.0)
        features.append(dignity)
        features.append(1.0 if p_info["vargottama"] else 0.0)

        # Benefic/malefic nature of D60 division
        features.append(p_info["benefic_score"])

        # Combined karmic strength
        strength = dignity * 0.4 + p_info["benefic_score"] * 0.4 + (0.2 if p_info["vargottama"] else 0)
        features.append(strength)

    # D60 chart-level (5)
    benefic_d60_count = sum(1 for p in PLANETS if d60_planets.get(p, {}).get("benefic_score", 0) > 0.5)
    features.append(benefic_d60_count / 9.0)
    features.append(0.5)
    features.append(0.5)
    features.append(0.5)
    features.append(0.5)

    return np.array(features, dtype=np.float32)


def get_extended_divisional_summary(chart_digest: Dict) -> Dict:
    """Get summary for extended divisional charts."""
    planets_data = chart_digest.get("planets", {})

    summary = {
        "D12_dwadashamsa": {"purpose": "Parents, upbringing", "planets": {}},
        "D30_trimshamsa": {"purpose": "Misfortune, evil, challenges", "planets": {}},
        "D60_shashtiamsha": {"purpose": "Past life karma", "planets": {}}
    }

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        longitude = p_data.get("longitude", 0.0)

        # D12
        d12_sign = compute_dwadashamsa_sign(longitude)
        summary["D12_dwadashamsa"]["planets"][planet] = {
            "sign": d12_sign,
            "dignity": round(get_dignity_score(planet, d12_sign, 15.0), 2)
        }

        # D30
        d30_sign = compute_trimshamsa_sign(longitude)
        summary["D30_trimshamsa"]["planets"][planet] = {
            "sign": d30_sign,
            "dignity": round(get_dignity_score(planet, d30_sign, 15.0), 2)
        }

        # D60
        d60_sign = compute_shashtiamsha_sign(longitude)
        name, nature, score = get_shashtiamsha_nature(longitude)
        summary["D60_shashtiamsha"]["planets"][planet] = {
            "sign": d60_sign,
            "shashtiamsha_name": name,
            "nature": nature,
            "benefic_score": round(score, 2)
        }

    return summary
