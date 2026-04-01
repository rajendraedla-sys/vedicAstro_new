"""
Strength Composite Features
===========================

Extracts 70 composite strength features:
- Vimsopaka Bala (16-division strength) (27)
- Ishta/Kashta Phala (Desired/Undesired results) (18)
- Bhava Bala (House strength) (12)
- Varga Vishesha (Special dignity) (13)
"""

import numpy as np
from typing import Dict, List, Tuple

from .constants import (
    PLANETS, SIGN_INDEX, SIGNS, SIGN_LORDS,
    EXALTATION_SIGNS, OWN_SIGNS, MOOLATRIKONA_SIGNS,
    NATURAL_FRIENDS, NATURAL_ENEMIES
)
from .dignity_features import get_dignity_score
from .divisional_features import compute_navamsa_sign


# Varga weightings for Vimsopaka (simplified - using Shadvarga)
SHADVARGA_WEIGHTS = {
    "D1": 6,   # Rasi
    "D2": 2,   # Hora
    "D3": 4,   # Drekkana
    "D9": 5,   # Navamsa
    "D12": 2,  # Dwadashamsa
    "D30": 1   # Trimshamsa
}
# Total = 20 (Vimsopaka means "20-point")


def compute_hora_sign(longitude: float) -> str:
    """
    Compute Hora (D2) sign.

    First half of sign ruled by Sun (Leo), second half by Moon (Cancer).
    For odd signs: 0-15° = Sun, 15-30° = Moon
    For even signs: 0-15° = Moon, 15-30° = Sun
    """
    sign_num = int(longitude / 30)
    degree_in_sign = longitude % 30

    if sign_num % 2 == 0:  # Odd sign
        return "Leo" if degree_in_sign < 15 else "Cancer"
    else:  # Even sign
        return "Cancer" if degree_in_sign < 15 else "Leo"


def compute_drekkana_sign(longitude: float) -> str:
    """
    Compute Drekkana (D3) sign.

    Each sign divided into 3 parts of 10° each.
    1st decanate: same sign
    2nd decanate: 5th from sign
    3rd decanate: 9th from sign
    """
    sign_num = int(longitude / 30)
    degree_in_sign = longitude % 30

    if degree_in_sign < 10:
        d3_sign_num = sign_num
    elif degree_in_sign < 20:
        d3_sign_num = (sign_num + 4) % 12  # 5th from sign
    else:
        d3_sign_num = (sign_num + 8) % 12  # 9th from sign

    return SIGNS[d3_sign_num]


def get_varga_dignity(planet: str, sign: str) -> float:
    """
    Get dignity score in a varga chart (simplified).

    Returns score 0-4:
    0 = enemy, 1 = neutral, 2 = friend, 3 = own, 4 = exalted
    """
    exalt = EXALTATION_SIGNS.get(planet)
    own = OWN_SIGNS.get(planet, [])

    if sign == exalt:
        return 4.0
    elif sign in own:
        return 3.0
    else:
        sign_lord = SIGN_LORDS.get(sign, "Sun")
        if sign_lord in NATURAL_FRIENDS.get(planet, set()):
            return 2.0
        elif sign_lord in NATURAL_ENEMIES.get(planet, set()):
            return 0.0
        else:
            return 1.0


def compute_vimsopaka_bala(chart_digest: Dict, planet: str) -> float:
    """
    Compute Vimsopaka Bala (20-point strength) for a planet.

    Based on dignity in 6 key vargas (Shadvarga system):
    D1, D2, D3, D9, D12, D30
    """
    planets_data = chart_digest.get("planets", {})
    p_data = planets_data.get(planet, {})
    longitude = p_data.get("longitude", 0.0)
    d1_sign = p_data.get("sign", "Aries")

    # Compute positions in each varga
    d2_sign = compute_hora_sign(longitude)
    d3_sign = compute_drekkana_sign(longitude)
    d9_sign, _, _, _ = compute_navamsa_sign(longitude)

    # D12 and D30 from extended module (simplified here)
    from .extended_divisional_features import compute_dwadashamsa_sign, compute_trimshamsa_sign
    d12_sign = compute_dwadashamsa_sign(longitude)
    d30_sign = compute_trimshamsa_sign(longitude)

    # Calculate weighted dignity
    total_points = 0
    max_points = 0

    varga_signs = {
        "D1": d1_sign, "D2": d2_sign, "D3": d3_sign,
        "D9": d9_sign, "D12": d12_sign, "D30": d30_sign
    }

    for varga, weight in SHADVARGA_WEIGHTS.items():
        sign = varga_signs.get(varga, "Aries")
        dignity = get_varga_dignity(planet, sign)

        # Points: 0=0, 1=0.25w, 2=0.5w, 3=0.75w, 4=w
        points = (dignity / 4.0) * weight
        total_points += points
        max_points += weight

    # Normalize to 0-1
    return total_points / max_points if max_points > 0 else 0.5


def compute_ishta_kashta_phala(chart_digest: Dict, planet: str) -> Tuple[float, float]:
    """
    Compute Ishta Phala (desired results) and Kashta Phala (undesired results).

    Based on Uchcha Bala and Cheshta Bala from Shadbala.
    Ishta = strength for positive results
    Kashta = potential for negative results
    """
    planets_data = chart_digest.get("planets", {})
    p_data = planets_data.get(planet, {})

    sign = p_data.get("sign", "Aries")
    degree = p_data.get("degree", 15.0)

    # Uchcha Bala (exaltation strength)
    exalt_sign = EXALTATION_SIGNS.get(planet)
    if planet in ["Rahu", "Ketu"]:
        uchcha_bala = 0.5
    elif exalt_sign:
        exalt_sign_idx = SIGN_INDEX.get(exalt_sign, 0)
        current_sign_idx = SIGN_INDEX.get(sign, 0)

        # Distance from exaltation (in signs)
        distance = abs(current_sign_idx - exalt_sign_idx)
        if distance > 6:
            distance = 12 - distance

        uchcha_bala = 1.0 - (distance / 6.0)
    else:
        uchcha_bala = 0.5

    # Cheshta Bala (motional strength) - simplified
    is_retrograde = p_data.get("retrograde", False)
    if planet in ["Sun", "Moon"]:
        cheshta_bala = 0.6
    elif is_retrograde:
        cheshta_bala = 0.7  # Retrograde gives some strength
    else:
        cheshta_bala = 0.5

    # Ishta Phala = sqrt(Uchcha × Cheshta)
    ishta = np.sqrt(uchcha_bala * cheshta_bala)

    # Kashta Phala = sqrt((1-Uchcha) × (1-Cheshta))
    kashta = np.sqrt((1 - uchcha_bala) * (1 - cheshta_bala))

    return ishta, kashta


def extract_strength_composite_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract composite strength features.

    Vimsopaka Bala (27 = 9 planets × 3):
    - vimsopaka_score, shadvarga_dignity, varga_vargottama_count

    Ishta/Kashta (18 = 9 planets × 2):
    - ishta_phala, kashta_phala

    Bhava Bala (12):
    - Strength for each of 12 houses

    Varga Vishesha (13):
    - Special dignity indicators

    Total: 70 features
    """
    planets_data = chart_digest.get("planets", {})
    features = []

    # ========== VIMSOPAKA BALA (27) ==========
    for planet in PLANETS:
        vimsopaka = compute_vimsopaka_bala(chart_digest, planet)
        features.append(vimsopaka)

        # Shadvarga average dignity
        p_data = planets_data.get(planet, {})
        longitude = p_data.get("longitude", 0.0)
        d1_sign = p_data.get("sign", "Aries")

        d2_sign = compute_hora_sign(longitude)
        d3_sign = compute_drekkana_sign(longitude)
        d9_sign, _, _, _ = compute_navamsa_sign(longitude)

        avg_dignity = (
            get_varga_dignity(planet, d1_sign) +
            get_varga_dignity(planet, d2_sign) +
            get_varga_dignity(planet, d3_sign) +
            get_varga_dignity(planet, d9_sign)
        ) / 16.0  # Normalized by max (4 charts × 4 max dignity)
        features.append(avg_dignity)

        # Vargottama count (same sign in multiple vargas)
        signs = [d1_sign, d2_sign, d3_sign, d9_sign]
        vargottama_count = len([s for s in signs if s == d1_sign]) - 1
        features.append(vargottama_count / 3.0)

    # ========== ISHTA/KASHTA PHALA (18) ==========
    for planet in PLANETS:
        ishta, kashta = compute_ishta_kashta_phala(chart_digest, planet)
        features.append(ishta)
        features.append(kashta)

    # ========== BHAVA BALA (12) ==========
    from .house_composite_features import compute_bhava_strength
    for house in range(1, 13):
        bhava = compute_bhava_strength(chart_digest, house)
        features.append(bhava["overall_strength"])

    # ========== VARGA VISHESHA (13) ==========
    # Count of planets in own sign in D1
    own_sign_count = 0
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        sign = p_data.get("sign", "Aries")
        if sign in OWN_SIGNS.get(planet, []):
            own_sign_count += 1
    features.append(own_sign_count / 9.0)

    # Count of exalted planets
    exalted_count = 0
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        sign = p_data.get("sign", "Aries")
        if sign == EXALTATION_SIGNS.get(planet):
            exalted_count += 1
    features.append(exalted_count / 9.0)

    # Count of debilitated planets
    from .constants import DEBILITATION_SIGNS
    debilitated_count = 0
    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        sign = p_data.get("sign", "Aries")
        if sign == DEBILITATION_SIGNS.get(planet):
            debilitated_count += 1
    features.append(debilitated_count / 9.0)

    # Pad to 13
    for _ in range(10):
        features.append(0.5)

    return np.array(features, dtype=np.float32)


def get_strength_composite_summary(chart_digest: Dict) -> Dict:
    """Get summary of strength composites."""
    summary = {
        "vimsopaka_scores": {},
        "ishta_kashta": {},
        "overall_chart_strength": 0
    }

    total_vimsopaka = 0
    total_ishta = 0

    for planet in PLANETS:
        vimsopaka = compute_vimsopaka_bala(chart_digest, planet)
        ishta, kashta = compute_ishta_kashta_phala(chart_digest, planet)

        summary["vimsopaka_scores"][planet] = round(vimsopaka, 2)
        summary["ishta_kashta"][planet] = {
            "ishta": round(ishta, 2),
            "kashta": round(kashta, 2),
            "net": round(ishta - kashta, 2)
        }

        total_vimsopaka += vimsopaka
        total_ishta += ishta

    summary["overall_chart_strength"] = round(total_vimsopaka / 9, 2)
    summary["overall_ishta"] = round(total_ishta / 9, 2)

    return summary
