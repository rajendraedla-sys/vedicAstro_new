"""
Nakshatra Feature Extraction
============================

Extracts 90 deep nakshatra features:
- 9 planets × 10 nakshatra attributes
- Position, lords, element, guna, special degrees
"""

import numpy as np
from typing import Dict, Tuple, List

from .constants import (
    PLANETS, PLANET_INDEX, NAKSHATRAS, NAKSHATRA_INDEX,
    NAKSHATRA_LORDS, NAKSHATRA_SPAN, NATURAL_FRIENDS
)


# Nakshatra gunas (qualities)
NAKSHATRA_GUNA = {
    # Sattva (pure) = 0
    "Ashwini": "rajas", "Bharani": "rajas", "Krittika": "rajas",
    "Rohini": "rajas", "Mrigashira": "sattva", "Ardra": "tamas",
    "Punarvasu": "sattva", "Pushya": "sattva", "Ashlesha": "tamas",
    "Magha": "tamas", "Purva Phalguni": "tamas", "Uttara Phalguni": "rajas",
    "Hasta": "rajas", "Chitra": "tamas", "Swati": "sattva",
    "Vishakha": "sattva", "Anuradha": "sattva", "Jyeshtha": "sattva",
    "Mula": "tamas", "Purva Ashadha": "rajas", "Uttara Ashadha": "rajas",
    "Shravana": "sattva", "Dhanishta": "tamas", "Shatabhisha": "tamas",
    "Purva Bhadrapada": "sattva", "Uttara Bhadrapada": "sattva", "Revati": "sattva"
}

# Nakshatra elements
NAKSHATRA_ELEMENT = {
    "Ashwini": "fire", "Bharani": "earth", "Krittika": "water",
    "Rohini": "earth", "Mrigashira": "air", "Ardra": "water",
    "Punarvasu": "air", "Pushya": "water", "Ashlesha": "water",
    "Magha": "fire", "Purva Phalguni": "water", "Uttara Phalguni": "fire",
    "Hasta": "fire", "Chitra": "fire", "Swati": "air",
    "Vishakha": "fire", "Anuradha": "water", "Jyeshtha": "air",
    "Mula": "fire", "Purva Ashadha": "earth", "Uttara Ashadha": "earth",
    "Shravana": "air", "Dhanishta": "fire", "Shatabhisha": "air",
    "Purva Bhadrapada": "fire", "Uttara Bhadrapada": "earth", "Revati": "earth"
}

# Pushkara Navamsa degrees (auspicious positions within each sign)
# These are specific degree ranges considered very beneficial
PUSHKARA_DEGREES = [
    (3.33, 6.67), (10, 13.33), (16.67, 20), (23.33, 26.67)
]

# Mrityu Bhaga degrees (inauspicious death degrees per sign)
MRITYU_BHAGA = {
    "Aries": 26, "Taurus": 12, "Gemini": 13, "Cancer": 25,
    "Leo": 24, "Virgo": 22, "Libra": 4, "Scorpio": 9,
    "Sagittarius": 23, "Capricorn": 18, "Aquarius": 10, "Pisces": 15
}

# Gandanta degrees (junction points between water and fire signs)
# These are the last 3°20' of Cancer, Scorpio, Pisces
# and first 3°20' of Leo, Sagittarius, Aries
GANDANTA_ZONES = [
    (116.67, 120),    # End of Cancer
    (120, 123.33),    # Start of Leo
    (236.67, 240),    # End of Scorpio
    (240, 243.33),    # Start of Sagittarius
    (356.67, 360),    # End of Pisces
    (0, 3.33)         # Start of Aries
]


def get_nakshatra_from_longitude(longitude: float) -> Tuple[int, str, int, float]:
    """
    Get nakshatra information from longitude.

    Args:
        longitude: Ecliptic longitude (0-360)

    Returns:
        (nakshatra_index, nakshatra_name, pada, position_in_nakshatra)
    """
    nak_index = int(longitude / NAKSHATRA_SPAN)
    nak_index = min(nak_index, 26)

    nak_name = NAKSHATRAS[nak_index]

    # Position within nakshatra (0-1)
    position = (longitude % NAKSHATRA_SPAN) / NAKSHATRA_SPAN

    # Pada (1-4)
    pada_span = NAKSHATRA_SPAN / 4
    pada = int((longitude % NAKSHATRA_SPAN) / pada_span) + 1
    pada = min(pada, 4)

    return nak_index, nak_name, pada, position


def is_pushkara_navamsa(longitude: float) -> bool:
    """
    Check if a degree is in Pushkara Navamsa.
    """
    degree_in_sign = longitude % 30

    for start, end in PUSHKARA_DEGREES:
        if start <= degree_in_sign <= end:
            return True
    return False


def is_pushkara_bhaga(longitude: float) -> bool:
    """
    Check if a degree is Pushkara Bhaga (specific lucky degrees).
    Pushkara Bhaga degrees: 21° of movable, 14° of fixed, 7° of dual signs.
    """
    sign_num = int(longitude / 30)
    degree_in_sign = longitude % 30

    # Movable signs: 0, 3, 6, 9 (Aries, Cancer, Libra, Capricorn)
    # Fixed signs: 1, 4, 7, 10 (Taurus, Leo, Scorpio, Aquarius)
    # Dual signs: 2, 5, 8, 11 (Gemini, Virgo, Sagittarius, Pisces)

    if sign_num in [0, 3, 6, 9]:  # Movable
        return 20 <= degree_in_sign <= 22
    elif sign_num in [1, 4, 7, 10]:  # Fixed
        return 13 <= degree_in_sign <= 15
    else:  # Dual
        return 6 <= degree_in_sign <= 8


def is_mrityu_bhaga(longitude: float, sign: str) -> bool:
    """
    Check if a degree is Mrityu Bhaga (death degree).
    """
    degree_in_sign = longitude % 30
    mrityu_deg = MRITYU_BHAGA.get(sign, 15)

    # Typically within 1 degree orb
    return abs(degree_in_sign - mrityu_deg) <= 1


def is_gandanta(longitude: float) -> bool:
    """
    Check if a position is in Gandanta zone.
    """
    for start, end in GANDANTA_ZONES:
        if start <= longitude % 360 <= end:
            return True
    return False


def is_nakshatra_lord_friendly(planet: str, nakshatra_lord: str) -> bool:
    """
    Check if nakshatra lord is friendly to the planet.
    """
    return nakshatra_lord in NATURAL_FRIENDS.get(planet, set())


def extract_nakshatra_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract deep nakshatra features for all planets.

    For each of 9 planets, extracts 10 features:
    1. nakshatra_pada_position: Position within nakshatra (0-1)
    2. nakshatra_lord_friendly: Binary (1 if lord is friendly)
    3. nakshatra_element: Element encoding (fire=0, earth=0.33, air=0.66, water=1)
    4. nakshatra_guna: Guna encoding (sattva=0, rajas=0.5, tamas=1)
    5. nakshatra_dasha_lord_strength: Strength of dasha lord
    6. pushkara_navamsa: Binary (1 if in pushkara navamsa)
    7. pushkara_bhaga: Binary (1 if in pushkara bhaga degree)
    8. mrityu_bhaga: Binary (1 if in mrityu bhaga)
    9. gandanta: Binary (1 if in gandanta zone)
    10. vargottama_nakshatra: Binary (1 if same nak lord in D1 and D9)

    Total: 9 × 10 = 90 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()

    Returns:
        numpy array of 90 float32 features
    """
    planets_data = chart_digest.get("planets", {})
    features = []

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        longitude = p_data.get("longitude", 0.0)
        sign = p_data.get("sign", "Aries")

        # Get nakshatra info
        nak_index, nak_name, pada, position = get_nakshatra_from_longitude(longitude)
        nak_lord = NAKSHATRA_LORDS.get(nak_name, "Ketu")

        # 1. Position within nakshatra
        nakshatra_position = position

        # 2. Nakshatra lord friendship
        lord_friendly = 1.0 if is_nakshatra_lord_friendly(planet, nak_lord) else 0.0

        # 3. Element encoding
        element = NAKSHATRA_ELEMENT.get(nak_name, "fire")
        element_map = {"fire": 0.0, "earth": 0.33, "air": 0.66, "water": 1.0}
        element_val = element_map.get(element, 0.5)

        # 4. Guna encoding
        guna = NAKSHATRA_GUNA.get(nak_name, "sattva")
        guna_map = {"sattva": 0.0, "rajas": 0.5, "tamas": 1.0}
        guna_val = guna_map.get(guna, 0.5)

        # 5. Dasha lord strength (simplified)
        dasha_lord_data = planets_data.get(nak_lord, {})
        dasha_lord_sign = dasha_lord_data.get("sign", "Aries")
        # Simplified strength check
        from .dignity_features import get_dignity_score
        dasha_lord_strength = get_dignity_score(nak_lord, dasha_lord_sign, 15.0)

        # 6. Pushkara Navamsa
        pushkara_nav = 1.0 if is_pushkara_navamsa(longitude) else 0.0

        # 7. Pushkara Bhaga
        pushkara_bhag = 1.0 if is_pushkara_bhaga(longitude) else 0.0

        # 8. Mrityu Bhaga
        mrityu = 1.0 if is_mrityu_bhaga(longitude, sign) else 0.0

        # 9. Gandanta
        gandanta = 1.0 if is_gandanta(longitude) else 0.0

        # 10. Vargottama nakshatra (simplified - would need D9)
        vargottama_nak = 0.0  # Placeholder

        features.extend([
            nakshatra_position,
            lord_friendly,
            element_val,
            guna_val,
            dasha_lord_strength,
            pushkara_nav,
            pushkara_bhag,
            mrityu,
            gandanta,
            vargottama_nak
        ])

    return np.array(features, dtype=np.float32)


def get_nakshatra_summary(chart_digest: Dict) -> Dict:
    """
    Get human-readable nakshatra summary.
    """
    planets_data = chart_digest.get("planets", {})

    summary = {
        "moon_nakshatra": {},
        "planet_nakshatras": {},
        "special_positions": {
            "pushkara": [],
            "mrityu_bhaga": [],
            "gandanta": []
        }
    }

    for planet in PLANETS:
        p_data = planets_data.get(planet, {})
        longitude = p_data.get("longitude", 0.0)
        sign = p_data.get("sign", "Aries")

        nak_index, nak_name, pada, position = get_nakshatra_from_longitude(longitude)
        nak_lord = NAKSHATRA_LORDS.get(nak_name, "Ketu")

        nak_info = {
            "nakshatra": nak_name,
            "pada": pada,
            "lord": nak_lord,
            "guna": NAKSHATRA_GUNA.get(nak_name, "unknown"),
            "element": NAKSHATRA_ELEMENT.get(nak_name, "unknown")
        }

        summary["planet_nakshatras"][planet] = nak_info

        if planet == "Moon":
            summary["moon_nakshatra"] = {
                **nak_info,
                "interpretation": _get_moon_nakshatra_interpretation(nak_name)
            }

        # Check special positions
        if is_pushkara_navamsa(longitude) or is_pushkara_bhaga(longitude):
            summary["special_positions"]["pushkara"].append({
                "planet": planet,
                "type": "navamsa" if is_pushkara_navamsa(longitude) else "bhaga",
                "interpretation": f"{planet} in auspicious degree - protected and fortunate"
            })

        if is_mrityu_bhaga(longitude, sign):
            summary["special_positions"]["mrityu_bhaga"].append({
                "planet": planet,
                "interpretation": f"{planet} in mrityu bhaga - requires attention for health/longevity"
            })

        if is_gandanta(longitude):
            summary["special_positions"]["gandanta"].append({
                "planet": planet,
                "interpretation": f"{planet} in gandanta - karmic knot, transformation potential"
            })

    return summary


def _get_moon_nakshatra_interpretation(nakshatra: str) -> str:
    """
    Get interpretation for Moon's nakshatra.
    """
    interpretations = {
        "Ashwini": "Quick healing, pioneering spirit, impatient nature",
        "Bharani": "Creative power, transformation, bearing burdens",
        "Krittika": "Sharp mind, purifying nature, cutting through illusion",
        "Rohini": "Creativity, growth, material abundance, beauty",
        "Mrigashira": "Seeking nature, curiosity, gentle but restless",
        "Ardra": "Emotional storms, transformation through crisis",
        "Punarvasu": "Renewal, return to source, optimistic recovery",
        "Pushya": "Nourishing, prosperous, spiritual development",
        "Ashlesha": "Intuitive depth, serpent wisdom, emotional intensity",
        "Magha": "Ancestral connection, leadership, pride",
        "Purva Phalguni": "Enjoyment, creativity, romantic nature",
        "Uttara Phalguni": "Helpful nature, prosperity through service",
        "Hasta": "Skillful hands, craftiness, healing ability",
        "Chitra": "Artistic vision, beauty creation, illusion",
        "Swati": "Independence, balance, scattered energy",
        "Vishakha": "Goal-oriented, transformation, dual nature",
        "Anuradha": "Devotion, friendship, success in foreign lands",
        "Jyeshtha": "Elder wisdom, protection, authority issues",
        "Mula": "Root transformation, research, destructive-creative",
        "Purva Ashadha": "Invincibility, purification, declaration",
        "Uttara Ashadha": "Final victory, lasting achievements",
        "Shravana": "Listening, learning, connection to tradition",
        "Dhanishta": "Wealth, music, group harmony",
        "Shatabhisha": "Healing, secrecy, unconventional methods",
        "Purva Bhadrapada": "Transformation, burning away, intensity",
        "Uttara Bhadrapada": "Depth, wisdom, spiritual warrior",
        "Revati": "Completion, nourishment, safe travel"
    }
    return interpretations.get(nakshatra, "Deep spiritual significance")
