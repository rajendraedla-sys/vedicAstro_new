"""
Degree-Level Precision Module

Implements degree-level analysis for precise timing:
- Vargottama detection (+10 confidence)
- Pushkara degree detection (+10 confidence)
- Gandanta zones (-5 confidence)
- Combustion calculation (-8 confidence)
- Exact aspects (±1°) (+8 confidence)

These modifiers are applied to timing windows and predictions.
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import math


# Sign to number mapping
SIGN_TO_NUM = {
    "Aries": 1, "Taurus": 2, "Gemini": 3, "Cancer": 4,
    "Leo": 5, "Virgo": 6, "Libra": 7, "Scorpio": 8,
    "Sagittarius": 9, "Capricorn": 10, "Aquarius": 11, "Pisces": 12
}

NUM_TO_SIGN = {v: k for k, v in SIGN_TO_NUM.items()}

# Sign classifications
MOVABLE_SIGNS = [1, 4, 7, 10]   # Aries, Cancer, Libra, Capricorn
FIXED_SIGNS = [2, 5, 8, 11]     # Taurus, Leo, Scorpio, Aquarius
DUAL_SIGNS = [3, 6, 9, 12]      # Gemini, Virgo, Sagittarius, Pisces

FIRE_SIGNS = [1, 5, 9]      # Aries, Leo, Sagittarius
EARTH_SIGNS = [2, 6, 10]    # Taurus, Virgo, Capricorn
AIR_SIGNS = [3, 7, 11]      # Gemini, Libra, Aquarius
WATER_SIGNS = [4, 8, 12]    # Cancer, Scorpio, Pisces


# ============================================================================
# 1. VARGOTTAMA (Same sign in D-1 and D-9) - +10 Confidence
# ============================================================================

def compute_navamsa_sign(longitude: float) -> int:
    """
    Compute Navamsa (D-9) sign number from longitude.

    Each sign has 9 navamsas of 3°20' each.
    Navamsa sequence is based on element triads:
    - Fire signs (Aries, Leo, Sagittarius): Start from Aries
    - Earth signs (Taurus, Virgo, Capricorn): Start from Capricorn
    - Air signs (Gemini, Libra, Aquarius): Start from Libra
    - Water signs (Cancer, Scorpio, Pisces): Start from Cancer
    """
    sign_num = int(longitude // 30) + 1
    degree_in_sign = longitude % 30
    navamsa_num = int(degree_in_sign / 3.333333)  # 0-8

    # Starting navamsa based on element triad
    if sign_num in FIRE_SIGNS:
        start = 1   # Aries
    elif sign_num in EARTH_SIGNS:
        start = 10  # Capricorn
    elif sign_num in AIR_SIGNS:
        start = 7   # Libra
    else:  # WATER_SIGNS
        start = 4   # Cancer

    navamsa_sign = ((start - 1 + navamsa_num) % 12) + 1
    return navamsa_sign


def is_vargottama(longitude: float) -> bool:
    """
    Check if planet is Vargottama (same sign in D-1 and D-9).

    Vargottama planets have enhanced strength and reliability.
    """
    sign_num = int(longitude // 30) + 1
    navamsa_sign = compute_navamsa_sign(longitude)
    return sign_num == navamsa_sign


def get_vargottama_ranges(sign_num: int) -> List[Tuple[float, float]]:
    """
    Get degree ranges within a sign that give Vargottama status.

    Returns list of (start_degree, end_degree) tuples.
    """
    # For movable signs: 0-3°20' (navamsa 1 = same sign)
    # For fixed signs: 13°20'-16°40' (navamsa 5 = same sign)
    # For dual signs: 26°40'-30° (navamsa 9 = same sign)

    if sign_num in MOVABLE_SIGNS:
        return [(0, 3.333)]
    elif sign_num in FIXED_SIGNS:
        return [(13.333, 16.667)]
    else:
        return [(26.667, 30)]


# ============================================================================
# 2. PUSHKARA NAVAMSA & DEGREES - +10 Confidence
# ============================================================================

# Pushkara Navamsas by Rashi
# These are specifically auspicious navamsas
PUSHKARA_NAVAMSAS = {
    1: [7],          # Aries: 7th navamsa (20°-23°20')
    2: [3, 4],       # Taurus: 3rd and 4th navamsas
    3: [6],          # Gemini: 6th navamsa
    4: [1, 5],       # Cancer: 1st and 5th navamsas
    5: [5],          # Leo: 5th navamsa
    6: [6],          # Virgo: 6th navamsa
    7: [7],          # Libra: 7th navamsa
    8: [4],          # Scorpio: 4th navamsa
    9: [5, 9],       # Sagittarius: 5th and 9th navamsas
    10: [2, 6],      # Capricorn: 2nd and 6th navamsas
    11: [2, 9],      # Aquarius: 2nd and 9th navamsas
    12: [9]          # Pisces: 9th navamsa
}

# Pushkara degrees (specific degrees considered auspicious)
# Format: {sign: [degrees]}
PUSHKARA_DEGREES = {
    1: [21],          # Aries: 21°
    2: [14],          # Taurus: 14°
    3: [18],          # Gemini: 18°
    4: [8, 21],       # Cancer: 8°, 21°
    5: [19],          # Leo: 19°
    6: [24],          # Virgo: 24°
    7: [24],          # Libra: 24°
    8: [11],          # Scorpio: 11°
    9: [23],          # Sagittarius: 23°
    10: [14],         # Capricorn: 14°
    11: [14, 19],     # Aquarius: 14°, 19°
    12: [9, 29]       # Pisces: 9°, 29°
}


def is_pushkara_navamsa(longitude: float) -> bool:
    """Check if planet is in Pushkara Navamsa."""
    sign_num = int(longitude // 30) + 1
    degree_in_sign = longitude % 30
    navamsa_num = int(degree_in_sign / 3.333333) + 1  # 1-9

    return navamsa_num in PUSHKARA_NAVAMSAS.get(sign_num, [])


def is_pushkara_degree(longitude: float, tolerance: float = 1.0) -> bool:
    """
    Check if planet is at a Pushkara degree.

    Args:
        longitude: Planet's longitude
        tolerance: Degree orb for consideration (default 1°)
    """
    sign_num = int(longitude // 30) + 1
    degree_in_sign = longitude % 30

    pushkara_degrees = PUSHKARA_DEGREES.get(sign_num, [])

    for pd in pushkara_degrees:
        if abs(degree_in_sign - pd) <= tolerance:
            return True

    return False


# ============================================================================
# 3. GANDANTA ZONES (Junction of Water-Fire signs) - -5 Confidence
# ============================================================================

# Gandanta occurs at the junction of water and fire signs
# Cancer-Leo, Scorpio-Sagittarius, Pisces-Aries
# These are the last 3°20' of water signs and first 3°20' of fire signs

GANDANTA_ZONES = [
    (4, 26.667, 30),      # End of Cancer
    (5, 0, 3.333),        # Start of Leo
    (8, 26.667, 30),      # End of Scorpio
    (9, 0, 3.333),        # Start of Sagittarius
    (12, 26.667, 30),     # End of Pisces
    (1, 0, 3.333)         # Start of Aries
]


def is_gandanta(longitude: float) -> Tuple[bool, Optional[str]]:
    """
    Check if planet is in Gandanta zone.

    Gandanta is considered inauspicious, especially for Moon and Lagna.

    Returns:
        (is_gandanta, gandanta_type)
        gandanta_type is "ending" (water sign) or "beginning" (fire sign)
    """
    sign_num = int(longitude // 30) + 1
    degree_in_sign = longitude % 30

    for zone_sign, start, end in GANDANTA_ZONES:
        if sign_num == zone_sign and start <= degree_in_sign <= end:
            if sign_num in WATER_SIGNS:
                return True, "ending"
            else:
                return True, "beginning"

    return False, None


def get_gandanta_severity(longitude: float) -> float:
    """
    Calculate severity of Gandanta (0-1).

    Most severe at exact junction (0° or 30°).
    """
    sign_num = int(longitude // 30) + 1
    degree = longitude % 30

    is_gand, gand_type = is_gandanta(longitude)
    if not is_gand:
        return 0

    if gand_type == "ending":
        # Severity increases towards 30°
        return (degree - 26.667) / 3.333
    else:  # beginning
        # Severity decreases from 0°
        return (3.333 - degree) / 3.333


# ============================================================================
# 4. COMBUSTION (Planet too close to Sun) - -8 Confidence
# ============================================================================

# Combustion orbs (degrees from Sun)
COMBUSTION_ORBS = {
    "Moon": 12,        # Within 12° of Sun
    "Mars": 17,
    "Mercury": 14,     # 12° when direct, 14° when retrograde
    "Jupiter": 11,
    "Venus": 10,       # 8° when direct, 10° when retrograde
    "Saturn": 15
}

# Close combustion (Asta) - even more severe
CLOSE_COMBUSTION_ORBS = {
    "Moon": 6,
    "Mars": 8,
    "Mercury": 7,
    "Jupiter": 5,
    "Venus": 5,
    "Saturn": 7
}


def compute_combustion(
    planet: str,
    planet_longitude: float,
    sun_longitude: float,
    is_retrograde: bool = False
) -> Dict:
    """
    Calculate combustion status for a planet.

    Returns:
        Dict with combustion status and severity
    """
    if planet == "Sun" or planet not in COMBUSTION_ORBS:
        return {"is_combust": False, "status": "not_applicable"}

    # Calculate angular distance from Sun
    diff = abs(planet_longitude - sun_longitude)
    if diff > 180:
        diff = 360 - diff

    orb = COMBUSTION_ORBS[planet]
    close_orb = CLOSE_COMBUSTION_ORBS[planet]

    # Adjust for retrograde (wider orb)
    if is_retrograde:
        orb += 2
        close_orb += 1

    if diff <= close_orb:
        return {
            "is_combust": True,
            "status": "deeply_combust",
            "distance_from_sun": round(diff, 2),
            "severity": 1.0,
            "confidence_modifier": -8
        }
    elif diff <= orb:
        severity = 1 - (diff - close_orb) / (orb - close_orb)
        return {
            "is_combust": True,
            "status": "combust",
            "distance_from_sun": round(diff, 2),
            "severity": round(severity, 2),
            "confidence_modifier": round(-8 * severity, 1)
        }
    else:
        return {
            "is_combust": False,
            "status": "free",
            "distance_from_sun": round(diff, 2),
            "severity": 0,
            "confidence_modifier": 0
        }


# ============================================================================
# 5. EXACT ASPECTS (±1°) - +8 Confidence
# ============================================================================

# Standard aspects
ASPECT_DEGREES = {
    "conjunction": 0,
    "opposition": 180,
    "trine": 120,
    "square": 90,
    "sextile": 60
}

# Special aspects by Mars, Jupiter, Saturn
SPECIAL_ASPECTS = {
    "Mars": [90, 210],      # 4th and 8th aspects (full)
    "Jupiter": [120, 270],  # 5th and 9th aspects (full)
    "Saturn": [60, 300]     # 3rd and 10th aspects (full)
}


def compute_aspect_strength(
    aspector_longitude: float,
    aspected_longitude: float,
    aspector_planet: str = "generic"
) -> Dict:
    """
    Calculate aspect between two points.

    Returns:
        Dict with aspect type and exactness
    """
    diff = abs(aspector_longitude - aspected_longitude)
    if diff > 180:
        diff = 360 - diff

    # Check for standard aspects
    for aspect_name, aspect_degree in ASPECT_DEGREES.items():
        orb = abs(diff - aspect_degree)
        if orb <= 10:  # Wide orb
            is_exact = orb <= 1
            return {
                "aspect": aspect_name,
                "orb": round(orb, 2),
                "is_exact": is_exact,
                "is_applying": True,  # Would need motion data
                "confidence_modifier": 8 if is_exact else round(8 * (1 - orb/10), 1),
                "strength": "exact" if is_exact else "strong" if orb <= 3 else "moderate"
            }

    # Check special aspects
    if aspector_planet in SPECIAL_ASPECTS:
        for special_degree in SPECIAL_ASPECTS[aspector_planet]:
            orb = abs(diff - special_degree)
            if orb <= 10:
                is_exact = orb <= 1
                return {
                    "aspect": f"special_{special_degree}",
                    "orb": round(orb, 2),
                    "is_exact": is_exact,
                    "confidence_modifier": 8 if is_exact else round(8 * (1 - orb/10), 1),
                    "strength": "exact" if is_exact else "strong" if orb <= 3 else "moderate"
                }

    return {"aspect": None, "orb": None, "is_exact": False, "confidence_modifier": 0}


def find_all_aspects(planets: Dict) -> List[Dict]:
    """
    Find all aspects between planets.

    Args:
        planets: Dict of planet positions with longitude

    Returns:
        List of aspect dicts
    """
    aspects = []
    planet_names = [p for p in planets.keys() if p not in ["Lagna", "Rahu", "Ketu"]]

    for i, p1 in enumerate(planet_names):
        for p2 in planet_names[i+1:]:
            lon1 = planets[p1].get("longitude", 0)
            lon2 = planets[p2].get("longitude", 0)

            aspect_data = compute_aspect_strength(lon1, lon2, p1)

            if aspect_data["aspect"]:
                aspects.append({
                    "aspector": p1,
                    "aspected": p2,
                    **aspect_data
                })

    return aspects


# ============================================================================
# COMPLETE DEGREE ANALYSIS
# ============================================================================

@dataclass
class DegreeAnalysis:
    """Complete degree-level analysis for a planet."""
    planet: str
    longitude: float
    sign: str
    degree_in_sign: float
    is_vargottama: bool
    is_pushkara_navamsa: bool
    is_pushkara_degree: bool
    is_gandanta: bool
    gandanta_severity: float
    combustion_status: Dict
    total_confidence_modifier: float


def analyze_planet_degree(
    planet: str,
    longitude: float,
    sun_longitude: float,
    is_retrograde: bool = False
) -> DegreeAnalysis:
    """
    Complete degree-level analysis for a planet.

    Returns DegreeAnalysis with all factors.
    """
    sign_num = int(longitude // 30) + 1
    sign = NUM_TO_SIGN.get(sign_num, "Unknown")
    degree_in_sign = longitude % 30

    # Check all factors
    vargottama = is_vargottama(longitude)
    pushkara_nav = is_pushkara_navamsa(longitude)
    pushkara_deg = is_pushkara_degree(longitude)
    gandanta, _ = is_gandanta(longitude)
    gand_severity = get_gandanta_severity(longitude) if gandanta else 0
    combustion = compute_combustion(planet, longitude, sun_longitude, is_retrograde)

    # Calculate total modifier
    modifier = 0
    if vargottama:
        modifier += 10
    if pushkara_nav or pushkara_deg:
        modifier += 10
    if gandanta:
        modifier -= 5 * gand_severity
    modifier += combustion.get("confidence_modifier", 0)

    return DegreeAnalysis(
        planet=planet,
        longitude=longitude,
        sign=sign,
        degree_in_sign=round(degree_in_sign, 2),
        is_vargottama=vargottama,
        is_pushkara_navamsa=pushkara_nav,
        is_pushkara_degree=pushkara_deg,
        is_gandanta=gandanta,
        gandanta_severity=round(gand_severity, 2),
        combustion_status=combustion,
        total_confidence_modifier=round(modifier, 1)
    )


def compute_full_degree_analysis(planets: Dict) -> Dict:
    """
    Complete degree analysis for all planets.

    Args:
        planets: Dict of planet positions

    Returns:
        Complete degree analysis with all factors
    """
    sun_longitude = planets.get("Sun", {}).get("longitude", 0)

    analysis = {"planets": {}, "aspects": []}

    # Analyze each planet
    for planet, data in planets.items():
        if planet == "Lagna":
            continue

        longitude = data.get("longitude", 0)
        is_retro = data.get("is_retrograde", False)

        planet_analysis = analyze_planet_degree(planet, longitude, sun_longitude, is_retro)

        analysis["planets"][planet] = {
            "longitude": planet_analysis.longitude,
            "sign": planet_analysis.sign,
            "degree_in_sign": planet_analysis.degree_in_sign,
            "vargottama": planet_analysis.is_vargottama,
            "pushkara_navamsa": planet_analysis.is_pushkara_navamsa,
            "pushkara_degree": planet_analysis.is_pushkara_degree,
            "gandanta": planet_analysis.is_gandanta,
            "gandanta_severity": planet_analysis.gandanta_severity,
            "combustion": planet_analysis.combustion_status,
            "confidence_modifier": planet_analysis.total_confidence_modifier
        }

    # Find all aspects
    analysis["aspects"] = find_all_aspects(planets)

    # Summary
    vargottama_planets = [p for p, d in analysis["planets"].items() if d["vargottama"]]
    combust_planets = [p for p, d in analysis["planets"].items()
                       if d["combustion"].get("is_combust", False)]
    gandanta_planets = [p for p, d in analysis["planets"].items() if d["gandanta"]]
    exact_aspects = [a for a in analysis["aspects"] if a.get("is_exact", False)]

    total_modifier = sum(d["confidence_modifier"] for d in analysis["planets"].values())

    analysis["summary"] = {
        "vargottama_planets": vargottama_planets,
        "combust_planets": combust_planets,
        "gandanta_planets": gandanta_planets,
        "exact_aspects_count": len(exact_aspects),
        "total_confidence_modifier": round(total_modifier, 1),
        "assessment": _get_degree_assessment(total_modifier)
    }

    return analysis


def _get_degree_assessment(modifier: float) -> str:
    """Generate assessment based on total modifier."""
    if modifier >= 20:
        return "excellent"
    elif modifier >= 10:
        return "strong"
    elif modifier >= 0:
        return "neutral"
    elif modifier >= -10:
        return "challenged"
    else:
        return "afflicted"


def get_degree_modifier_for_timing(
    degree_analysis: Dict,
    topic_planets: List[str]
) -> float:
    """
    Get degree-based confidence modifier for timing.

    Args:
        degree_analysis: From compute_full_degree_analysis()
        topic_planets: Planets relevant to the topic

    Returns:
        Confidence modifier to apply
    """
    modifier = 0

    for planet in topic_planets:
        if planet in degree_analysis.get("planets", {}):
            planet_mod = degree_analysis["planets"][planet].get("confidence_modifier", 0)
            modifier += planet_mod

    # Check relevant aspects
    for aspect in degree_analysis.get("aspects", []):
        if aspect.get("aspector") in topic_planets or aspect.get("aspected") in topic_planets:
            if aspect.get("is_exact", False):
                modifier += 4  # Bonus for exact aspects involving topic planets

    return round(modifier, 1)
