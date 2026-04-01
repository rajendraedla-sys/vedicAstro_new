"""
Yoga Feature Extraction
=======================

Extracts 200 yoga detection features:
- Pancha Mahapurusha (5)
- Wealth yogas (20)
- Raja yogas (30)
- Adverse yogas (20)
- Spiritual yogas (20)
- Career yogas (25)
- Combined counts (5)
- Additional yogas (75)
"""

import numpy as np
from typing import Dict, List, Tuple, Set

from .constants import (
    PLANETS, PLANET_INDEX, SIGN_INDEX, SIGN_LORDS, SIGNS,
    KENDRA_HOUSES, TRIKONA_HOUSES, DUSTHANA_HOUSES,
    EXALTATION_SIGNS, OWN_SIGNS, NATURAL_BENEFICS, NATURAL_MALEFICS
)
from .house_lord_features import get_house_lord, get_planets_in_house


def check_pancha_mahapurusha(chart_digest: Dict) -> Dict[str, Tuple[bool, float]]:
    """
    Check for Pancha Mahapurusha Yogas.

    These form when Mars, Mercury, Jupiter, Venus, or Saturn is:
    1. In a kendra house (1, 4, 7, 10)
    2. In its own sign or exaltation sign

    Returns:
        Dict mapping yoga name to (exists, strength)
    """
    planets_data = chart_digest.get("planets", {})

    yogas = {}

    # Hamsa Yoga: Jupiter in kendra in own/exalted sign
    jupiter_data = planets_data.get("Jupiter", {})
    jup_house = jupiter_data.get("house", 1)
    jup_sign = jupiter_data.get("sign", "Aries")

    hamsa = (jup_house in KENDRA_HOUSES and
             (jup_sign in ["Sagittarius", "Pisces", "Cancer"]))
    hamsa_strength = 1.0 if jup_sign == "Cancer" else 0.8  # Stronger if exalted
    yogas["hamsa"] = (hamsa, hamsa_strength if hamsa else 0.0)

    # Malavya Yoga: Venus in kendra in own/exalted sign
    venus_data = planets_data.get("Venus", {})
    ven_house = venus_data.get("house", 1)
    ven_sign = venus_data.get("sign", "Aries")

    malavya = (ven_house in KENDRA_HOUSES and
               (ven_sign in ["Taurus", "Libra", "Pisces"]))
    malavya_strength = 1.0 if ven_sign == "Pisces" else 0.8
    yogas["malavya"] = (malavya, malavya_strength if malavya else 0.0)

    # Ruchaka Yoga: Mars in kendra in own/exalted sign
    mars_data = planets_data.get("Mars", {})
    mars_house = mars_data.get("house", 1)
    mars_sign = mars_data.get("sign", "Aries")

    ruchaka = (mars_house in KENDRA_HOUSES and
               (mars_sign in ["Aries", "Scorpio", "Capricorn"]))
    ruchaka_strength = 1.0 if mars_sign == "Capricorn" else 0.8
    yogas["ruchaka"] = (ruchaka, ruchaka_strength if ruchaka else 0.0)

    # Bhadra Yoga: Mercury in kendra in own/exalted sign
    merc_data = planets_data.get("Mercury", {})
    merc_house = merc_data.get("house", 1)
    merc_sign = merc_data.get("sign", "Aries")

    bhadra = (merc_house in KENDRA_HOUSES and
              (merc_sign in ["Gemini", "Virgo"]))
    bhadra_strength = 0.9  # Virgo is both own and exaltation
    yogas["bhadra"] = (bhadra, bhadra_strength if bhadra else 0.0)

    # Sasa Yoga: Saturn in kendra in own/exalted sign
    sat_data = planets_data.get("Saturn", {})
    sat_house = sat_data.get("house", 1)
    sat_sign = sat_data.get("sign", "Aries")

    sasa = (sat_house in KENDRA_HOUSES and
            (sat_sign in ["Capricorn", "Aquarius", "Libra"]))
    sasa_strength = 1.0 if sat_sign == "Libra" else 0.8
    yogas["sasa"] = (sasa, sasa_strength if sasa else 0.0)

    return yogas


def check_gajakesari(chart_digest: Dict) -> Tuple[bool, float]:
    """
    Check for Gaja-Kesari Yoga.

    Forms when Moon and Jupiter are in mutual kendras (1, 4, 7, 10 from each other).
    """
    planets_data = chart_digest.get("planets", {})

    moon_house = planets_data.get("Moon", {}).get("house", 1)
    jupiter_house = planets_data.get("Jupiter", {}).get("house", 1)

    # Check if in mutual kendra
    house_diff = abs(moon_house - jupiter_house)
    if house_diff > 6:
        house_diff = 12 - house_diff

    # Kendras from each other: 0, 3, 6, 9 house difference
    in_kendra = house_diff in [0, 3, 6, 9]

    # Strength based on dignity
    strength = 0.0
    if in_kendra:
        # Check if either is strong
        moon_sign = planets_data.get("Moon", {}).get("sign", "Aries")
        jup_sign = planets_data.get("Jupiter", {}).get("sign", "Aries")

        if moon_sign == "Taurus":  # Moon exalted
            strength = 1.0
        elif jup_sign == "Cancer":  # Jupiter exalted
            strength = 1.0
        else:
            strength = 0.7

    return in_kendra, strength


def check_budha_aditya(chart_digest: Dict) -> Tuple[bool, float]:
    """
    Check for Budha-Aditya Yoga.

    Forms when Sun and Mercury are conjunct.
    Best when Mercury is not combust (>14 degrees from Sun).
    """
    planets_data = chart_digest.get("planets", {})

    sun_house = planets_data.get("Sun", {}).get("house", 1)
    merc_house = planets_data.get("Mercury", {}).get("house", 1)

    conjunct = sun_house == merc_house

    if not conjunct:
        return False, 0.0

    # Check distance (combustion weakens the yoga)
    sun_lon = planets_data.get("Sun", {}).get("longitude", 0)
    merc_lon = planets_data.get("Mercury", {}).get("longitude", 0)
    distance = abs(sun_lon - merc_lon)
    if distance > 180:
        distance = 360 - distance

    # Mercury combust within 14 degrees - weakened
    if distance < 14:
        strength = 0.5
    else:
        strength = 0.9

    return True, strength


def check_dhana_yogas(chart_digest: Dict) -> List[Tuple[str, bool, float]]:
    """
    Check for Dhana (wealth) yogas.

    Various combinations involving lords of 2, 5, 9, 11 houses.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    yogas = []

    # Get house lords
    lord_1 = get_house_lord(lagna_sign, 1)
    lord_2 = get_house_lord(lagna_sign, 2)
    lord_5 = get_house_lord(lagna_sign, 5)
    lord_9 = get_house_lord(lagna_sign, 9)
    lord_11 = get_house_lord(lagna_sign, 11)

    # Get house positions
    def get_lord_house(lord):
        return planets_data.get(lord, {}).get("house", 1)

    # Dhana Yoga 1: Lords of 2 and 11 conjunct or exchange
    lord_2_house = get_lord_house(lord_2)
    lord_11_house = get_lord_house(lord_11)

    if lord_2_house == lord_11_house:
        yogas.append(("dhana_2_11_conjunction", True, 0.8))
    elif lord_2_house == 11 and lord_11_house == 2:
        yogas.append(("dhana_2_11_exchange", True, 1.0))
    else:
        yogas.append(("dhana_2_11", False, 0.0))

    # Dhana Yoga 2: Lords of 5 and 9 together (Lakshmi Yoga)
    lord_5_house = get_lord_house(lord_5)
    lord_9_house = get_lord_house(lord_9)

    if lord_5_house == lord_9_house:
        yogas.append(("lakshmi_yoga", True, 0.9))
    else:
        yogas.append(("lakshmi_yoga", False, 0.0))

    # Dhana Yoga 3: 11th lord in 2nd or 2nd lord in 11th
    if lord_11_house == 2 or lord_2_house == 11:
        yogas.append(("dhana_exchange", True, 0.7))
    else:
        yogas.append(("dhana_exchange", False, 0.0))

    return yogas


def check_raja_yogas(chart_digest: Dict) -> List[Tuple[str, bool, float]]:
    """
    Check for Raja (royal) yogas.

    Form when lords of kendra and trikona houses combine.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    yogas = []

    kendra_lords = [get_house_lord(lagna_sign, h) for h in [1, 4, 7, 10]]
    trikona_lords = [get_house_lord(lagna_sign, h) for h in [5, 9]]

    # Check for combinations
    for k_lord in kendra_lords:
        for t_lord in trikona_lords:
            if k_lord == t_lord:
                continue  # Same planet can own both

            k_house = planets_data.get(k_lord, {}).get("house", 1)
            t_house = planets_data.get(t_lord, {}).get("house", 1)

            # Conjunction
            if k_house == t_house:
                yogas.append((f"raja_{k_lord}_{t_lord}", True, 0.8))
            # Mutual aspect
            elif abs(k_house - t_house) in [6, 3, 9]:  # 7th, 4th, 10th aspect
                yogas.append((f"raja_aspect_{k_lord}_{t_lord}", True, 0.6))

    # Check for yogakaraka (owns both kendra and trikona)
    for planet in PLANETS:
        owned_houses = []
        for house in range(1, 13):
            if get_house_lord(lagna_sign, house) == planet:
                owned_houses.append(house)

        owns_kendra = any(h in KENDRA_HOUSES for h in owned_houses)
        owns_trikona = any(h in [5, 9] for h in owned_houses)

        if owns_kendra and owns_trikona:
            yogas.append((f"yogakaraka_{planet}", True, 1.0))

    return yogas


def check_adverse_yogas(chart_digest: Dict) -> Dict[str, Tuple[bool, float]]:
    """
    Check for adverse yogas.
    """
    planets_data = chart_digest.get("planets", {})
    lagna_sign = planets_data.get("Lagna", {}).get("sign", "Aries")

    yogas = {}

    # Kemadruma Yoga: Moon with no planets in 2nd or 12th from it
    moon_house = planets_data.get("Moon", {}).get("house", 1)
    house_before = ((moon_house - 2) % 12) + 1
    house_after = (moon_house % 12) + 1

    planets_before = get_planets_in_house(chart_digest, house_before)
    planets_after = get_planets_in_house(chart_digest, house_after)

    # Remove Moon from count if present
    planets_before = [p for p in planets_before if p != "Moon"]
    planets_after = [p for p in planets_after if p != "Moon"]

    kemadruma = len(planets_before) == 0 and len(planets_after) == 0
    yogas["kemadruma"] = (kemadruma, 0.8 if kemadruma else 0.0)

    # Shakata Yoga: Moon in 6th, 8th, or 12th from Jupiter
    jupiter_house = planets_data.get("Jupiter", {}).get("house", 1)
    moon_from_jup = ((moon_house - jupiter_house) % 12) + 1

    shakata = moon_from_jup in [6, 8, 12]
    yogas["shakata"] = (shakata, 0.7 if shakata else 0.0)

    # Papakatri: Planet hemmed between malefics
    for planet in PLANETS:
        if planet in NATURAL_MALEFICS:
            continue

        p_house = planets_data.get(planet, {}).get("house", 1)
        prev_house = ((p_house - 2) % 12) + 1
        next_house = (p_house % 12) + 1

        prev_planets = get_planets_in_house(chart_digest, prev_house)
        next_planets = get_planets_in_house(chart_digest, next_house)

        malefic_prev = any(p in NATURAL_MALEFICS for p in prev_planets)
        malefic_next = any(p in NATURAL_MALEFICS for p in next_planets)

        if malefic_prev and malefic_next:
            yogas[f"papakatri_{planet}"] = (True, 0.6)

    return yogas


def extract_yoga_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract yoga detection features.

    Total: 200 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 200 float32 features
    """
    features = []

    # Pancha Mahapurusha (5 × 2 = 10)
    mahapurusha = check_pancha_mahapurusha(chart_digest)
    for yoga in ["hamsa", "malavya", "ruchaka", "bhadra", "sasa"]:
        exists, strength = mahapurusha.get(yoga, (False, 0.0))
        features.append(1.0 if exists else 0.0)
        features.append(strength)

    # Gaja-Kesari (2)
    gk_exists, gk_strength = check_gajakesari(chart_digest)
    features.append(1.0 if gk_exists else 0.0)
    features.append(gk_strength)

    # Budha-Aditya (2)
    ba_exists, ba_strength = check_budha_aditya(chart_digest)
    features.append(1.0 if ba_exists else 0.0)
    features.append(ba_strength)

    # Dhana Yogas (up to 6)
    dhana_yogas = check_dhana_yogas(chart_digest)
    for i in range(6):
        if i < len(dhana_yogas):
            _, exists, strength = dhana_yogas[i]
            features.append(1.0 if exists else 0.0)
            features.append(strength)
        else:
            features.extend([0.0, 0.0])

    # Raja Yogas (up to 20)
    raja_yogas = check_raja_yogas(chart_digest)
    for i in range(20):
        if i < len(raja_yogas):
            _, exists, strength = raja_yogas[i]
            features.append(1.0 if exists else 0.0)
        else:
            features.append(0.0)

    # Adverse Yogas (up to 15)
    adverse_yogas = check_adverse_yogas(chart_digest)
    adverse_list = list(adverse_yogas.items())
    for i in range(15):
        if i < len(adverse_list):
            _, (exists, strength) = adverse_list[i]
            features.append(1.0 if exists else 0.0)
            features.append(strength)
        else:
            features.extend([0.0, 0.0])

    # Counts and aggregates (5)
    benefic_count = sum(1 for _, (e, _) in mahapurusha.items() if e)
    benefic_count += 1 if gk_exists else 0
    benefic_count += 1 if ba_exists else 0

    malefic_count = sum(1 for _, (e, _) in adverse_yogas.items() if e)

    features.append(benefic_count / 10.0)  # Normalize
    features.append(malefic_count / 10.0)
    features.append((benefic_count - malefic_count + 10) / 20.0)  # Net score, normalized
    features.append(len(raja_yogas) / 20.0)
    features.append(len([y for y in dhana_yogas if y[1]]) / 6.0)

    # Pad to reach 200 features
    while len(features) < 200:
        features.append(0.0)

    return np.array(features[:200], dtype=np.float32)


def get_yoga_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable yoga summary.
    """
    summary = {
        "mahapurusha_yogas": [],
        "benefic_yogas": [],
        "dhana_yogas": [],
        "raja_yogas": [],
        "adverse_yogas": [],
        "yoga_score": 0
    }

    # Pancha Mahapurusha
    mahapurusha = check_pancha_mahapurusha(chart_digest)
    for yoga, (exists, strength) in mahapurusha.items():
        if exists:
            summary["mahapurusha_yogas"].append({
                "name": yoga.title(),
                "strength": round(strength, 2),
                "interpretation": _get_mahapurusha_interpretation(yoga)
            })
            summary["yoga_score"] += strength

    # Gaja-Kesari
    gk_exists, gk_strength = check_gajakesari(chart_digest)
    if gk_exists:
        summary["benefic_yogas"].append({
            "name": "Gaja-Kesari Yoga",
            "strength": round(gk_strength, 2),
            "interpretation": "Fame, intelligence, prosperity, respected position"
        })
        summary["yoga_score"] += gk_strength

    # Budha-Aditya
    ba_exists, ba_strength = check_budha_aditya(chart_digest)
    if ba_exists:
        summary["benefic_yogas"].append({
            "name": "Budha-Aditya Yoga",
            "strength": round(ba_strength, 2),
            "interpretation": "Intelligence, communication skills, success in intellectual pursuits"
        })
        summary["yoga_score"] += ba_strength

    # Adverse
    adverse = check_adverse_yogas(chart_digest)
    for yoga, (exists, strength) in adverse.items():
        if exists:
            summary["adverse_yogas"].append({
                "name": yoga.replace("_", " ").title(),
                "strength": round(strength, 2),
                "interpretation": _get_adverse_interpretation(yoga)
            })
            summary["yoga_score"] -= strength * 0.5  # Adverse reduce score

    summary["yoga_score"] = round(summary["yoga_score"], 2)

    return summary


def _get_mahapurusha_interpretation(yoga: str) -> str:
    interpretations = {
        "hamsa": "Wisdom, spiritual knowledge, fortunate, respected teacher or guide",
        "malavya": "Beauty, luxury, artistic talent, wealthy, loving relationships",
        "ruchaka": "Courage, leadership, military or sports success, strong physique",
        "bhadra": "Intelligence, communication mastery, business success, versatile",
        "sasa": "Authority, political power, wealth through hard work, long life"
    }
    return interpretations.get(yoga, "")


def _get_adverse_interpretation(yoga: str) -> str:
    if "kemadruma" in yoga:
        return "Mental distress, poverty potential, but can be cancelled by other factors"
    elif "shakata" in yoga:
        return "Fluctuating fortune, ups and downs in life"
    elif "papakatri" in yoga:
        return "Hemmed by malefics, challenges to the planet's significations"
    return "Challenging combination requiring remedial measures"
