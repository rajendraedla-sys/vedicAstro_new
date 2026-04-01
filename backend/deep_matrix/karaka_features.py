"""
Karaka Feature Extraction
=========================

Extracts 50 karaka features:
- 8 Jaimini Chara karakas × 5 features = 40
- 10 Natural karakas × 1 feature = 10
"""

import numpy as np
from typing import Dict, List, Tuple

from .constants import (
    PLANETS, PLANET_INDEX, NATURAL_KARAKAS, BHAVA_KARAKAS
)
from .dignity_features import get_dignity_score


# Jaimini Chara Karaka names and significations
CHARA_KARAKAS = [
    ("AK", "Atmakaraka", "Soul, self, life purpose"),
    ("AmK", "Amatyakaraka", "Career, profession, minister"),
    ("BK", "Bhratrikaraka", "Siblings, courage, initiative"),
    ("MK", "Matrikaraka", "Mother, emotions, nurturing"),
    ("PiK", "Pitrikaraka", "Father, authority, guidance"),
    ("PuK", "Putrakaraka", "Children, creativity, intelligence"),
    ("GK", "Gnatikaraka", "Competitors, obstacles, enemies"),
    ("DK", "Darakaraka", "Spouse, partnerships, desires")
]


def compute_chara_karakas(chart_digest: Dict) -> Dict[str, str]:
    """
    Compute Jaimini Chara Karakas.

    Chara karakas are determined by the degree of planets within their signs.
    The planet with the highest degree becomes Atmakaraka (AK),
    the second highest becomes Amatyakaraka (AmK), and so on.

    Rahu uses 30 - degree (inverted) in some traditions.

    Args:
        chart_digest: Chart data

    Returns:
        Dict mapping karaka abbreviation to planet name
    """
    planets_data = chart_digest.get("planets", {})

    # Get degrees for ranking (8 planets, excluding Ketu in traditional system)
    # Some systems include all 9
    planet_degrees = []

    for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"]:
        p_data = planets_data.get(planet, {})
        degree = p_data.get("degree", 0.0)

        # Some traditions: Rahu uses 30 - degree
        if planet == "Rahu":
            degree = 30.0 - degree

        planet_degrees.append((planet, degree))

    # Sort by degree descending
    planet_degrees.sort(key=lambda x: -x[1])

    # Assign karakas
    karakas = {}
    karaka_names = [ck[0] for ck in CHARA_KARAKAS]

    for i, (planet, degree) in enumerate(planet_degrees):
        if i < len(karaka_names):
            karakas[karaka_names[i]] = planet

    return karakas


def is_vargottama(planet: str, chart_digest: Dict) -> bool:
    """
    Check if a planet is vargottama (same sign in D1 and D9).

    This is a simplified check - full implementation needs D9 computation.
    """
    # Would need D9 chart data - simplified placeholder
    planets_data = chart_digest.get("planets", {})
    p_data = planets_data.get(planet, {})

    # Check if vargottama flag is provided
    return p_data.get("vargottama", False)


def extract_karaka_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract karaka features.

    For each of 8 Jaimini karakas, extracts 5 features:
    1. planet_index: Index of karaka planet (0-8, normalized)
    2. house: House placement of karaka (1-12, normalized)
    3. dignity: Dignity of karaka planet (0-1)
    4. strength: Overall strength (0-1)
    5. vargottama: Binary (1 if vargottama)

    Plus 10 natural karaka strength features.

    Total: 8 × 5 + 10 = 50 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 50 float32 features
    """
    planets_data = chart_digest.get("planets", {})
    chara_karakas = compute_chara_karakas(chart_digest)

    features = []

    # Jaimini Chara Karaka features (40)
    for karaka_abbr, _, _ in CHARA_KARAKAS:
        planet = chara_karakas.get(karaka_abbr, "Sun")
        p_data = planets_data.get(planet, {})

        # Planet index
        planet_index = PLANET_INDEX.get(planet, 0) / 8.0

        # House placement
        house = p_data.get("house", 1)
        house_normalized = (house - 1) / 11.0

        # Dignity
        sign = p_data.get("sign", "Aries")
        degree = p_data.get("degree", 15.0)
        dignity = get_dignity_score(planet, sign, degree)

        # Overall strength (simplified)
        strength = dignity
        # Boost for favorable house positions
        if house in [1, 4, 5, 7, 9, 10]:
            strength = min(1.0, strength + 0.1)

        # Vargottama
        vargottama = 1.0 if is_vargottama(planet, chart_digest) else 0.0

        features.extend([
            planet_index,
            house_normalized,
            dignity,
            strength,
            vargottama
        ])

    # Natural Karaka features (10)
    natural_karakas = [
        "atma", "manas", "bhratru", "vidya", "putra",
        "kalatra", "ayu", "pitru", "matru", "dhana"
    ]

    karaka_planets = {
        "atma": "Sun",
        "manas": "Moon",
        "bhratru": "Mars",
        "vidya": "Mercury",
        "putra": "Jupiter",
        "kalatra": "Venus",
        "ayu": "Saturn",
        "pitru": "Sun",
        "matru": "Moon",
        "dhana": "Jupiter"
    }

    for karaka in natural_karakas:
        planet = karaka_planets.get(karaka, "Sun")
        p_data = planets_data.get(planet, {})

        sign = p_data.get("sign", "Aries")
        degree = p_data.get("degree", 15.0)
        strength = get_dignity_score(planet, sign, degree)

        features.append(strength)

    return np.array(features, dtype=np.float32)


def get_karaka_interpretation(karaka: str, planet: str, house: int) -> str:
    """
    Get interpretation of a karaka placement.
    """
    interpretations = {
        "AK": {
            "Sun": "Soul purpose through leadership, authority, father figures",
            "Moon": "Soul lessons through emotions, nurturing, mother",
            "Mars": "Soul growth through action, courage, competition",
            "Mercury": "Soul development through communication, learning",
            "Jupiter": "Soul expansion through wisdom, teaching, children",
            "Venus": "Soul lessons through relationships, beauty, pleasure",
            "Saturn": "Soul growth through discipline, service, patience",
            "Rahu": "Soul obsessions, unconventional path, foreign connections"
        },
        "DK": {
            "Sun": "Spouse is authoritative, proud, leader-type",
            "Moon": "Spouse is nurturing, emotional, changeable",
            "Mars": "Spouse is energetic, argumentative, athletic",
            "Mercury": "Spouse is communicative, intellectual, youthful",
            "Jupiter": "Spouse is wise, religious, expansive",
            "Venus": "Spouse is beautiful, artistic, pleasure-loving",
            "Saturn": "Spouse is serious, older, disciplined",
            "Rahu": "Spouse may be foreign, unconventional, or deceptive"
        }
    }

    if karaka in interpretations and planet in interpretations[karaka]:
        return interpretations[karaka][planet]

    return f"{karaka} as {planet} in house {house}"


def get_karaka_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable karaka summary.
    """
    planets_data = chart_digest.get("planets", {})
    chara_karakas = compute_chara_karakas(chart_digest)

    summary = {
        "chara_karakas": {},
        "atmakaraka_analysis": {},
        "darakaraka_analysis": {}
    }

    for karaka_abbr, karaka_name, signification in CHARA_KARAKAS:
        planet = chara_karakas.get(karaka_abbr, "Sun")
        p_data = planets_data.get(planet, {})

        house = p_data.get("house", 1)
        sign = p_data.get("sign", "Aries")
        degree = p_data.get("degree", 15.0)
        dignity = get_dignity_score(planet, sign, degree)

        summary["chara_karakas"][karaka_abbr] = {
            "full_name": karaka_name,
            "signification": signification,
            "planet": planet,
            "house": house,
            "sign": sign,
            "dignity": round(dignity, 2),
            "interpretation": get_karaka_interpretation(karaka_abbr, planet, house)
        }

    # Special analysis for Atmakaraka
    ak = chara_karakas.get("AK", "Sun")
    ak_data = planets_data.get(ak, {})
    summary["atmakaraka_analysis"] = {
        "planet": ak,
        "house": ak_data.get("house", 1),
        "sign": ak_data.get("sign", "Aries"),
        "life_theme": get_karaka_interpretation("AK", ak, ak_data.get("house", 1)),
        "ishta_devata": _get_ishta_devata(ak)
    }

    # Special analysis for Darakaraka
    dk = chara_karakas.get("DK", "Venus")
    dk_data = planets_data.get(dk, {})
    summary["darakaraka_analysis"] = {
        "planet": dk,
        "house": dk_data.get("house", 1),
        "sign": dk_data.get("sign", "Aries"),
        "spouse_qualities": get_karaka_interpretation("DK", dk, dk_data.get("house", 1))
    }

    return summary


def _get_ishta_devata(atmakaraka: str) -> str:
    """
    Get the Ishta Devata (personal deity) based on Atmakaraka.
    """
    devatas = {
        "Sun": "Shiva, Vishnu, or Rama",
        "Moon": "Durga, Parvati, or Krishna",
        "Mars": "Hanuman, Kartikeya, or Narasimha",
        "Mercury": "Vishnu, Ganesha, or Buddha",
        "Jupiter": "Vishnu, Shiva, or Dattatreya",
        "Venus": "Lakshmi, Mahalakshmi, or Parashakti",
        "Saturn": "Shiva, Kali, or Vishnu",
        "Rahu": "Durga, Saraswati, or clan deity"
    }
    return devatas.get(atmakaraka, "Personal choice based on tradition")
