"""
Divisional Charts (Varga) Computation Module

Implements D-9 (Navamsa) and other divisional charts as per Vedic astrology.
Based on Parashara's principles for varga calculation.
"""

from typing import Dict, List, Optional, Tuple

# Sign names for reference
SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

# Sign lords
SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
    "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
    "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
    "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}

# Sign types for navamsa calculation
MOVABLE_SIGNS = [0, 3, 6, 9]      # Aries, Cancer, Libra, Capricorn (0-indexed)
FIXED_SIGNS = [1, 4, 7, 10]       # Taurus, Leo, Scorpio, Aquarius
DUAL_SIGNS = [2, 5, 8, 11]        # Gemini, Virgo, Sagittarius, Pisces

# Pushkara Navamsa positions (navamsa number 1-9 for each sign)
# These are auspicious navamsa positions
PUSHKARA_NAVAMSAS = {
    "Aries": [7],
    "Taurus": [3, 4],
    "Gemini": [6],
    "Cancer": [1, 5],
    "Leo": [5],
    "Virgo": [6],
    "Libra": [7],
    "Scorpio": [4],
    "Sagittarius": [5, 9],
    "Capricorn": [2, 6],
    "Aquarius": [2, 9],
    "Pisces": [9]
}

# Mrityu Bhaga (death degrees) - critical degrees that negate positive effects
MRITYU_BHAGA = {
    "Sun": {"Aries": 20, "Taurus": 9, "Gemini": 12, "Cancer": 6, "Leo": 8,
            "Virgo": 24, "Libra": 16, "Scorpio": 17, "Sagittarius": 22,
            "Capricorn": 2, "Aquarius": 3, "Pisces": 23},
    "Moon": {"Aries": 26, "Taurus": 12, "Gemini": 13, "Cancer": 25, "Leo": 24,
             "Virgo": 11, "Libra": 26, "Scorpio": 14, "Sagittarius": 13,
             "Capricorn": 25, "Aquarius": 5, "Pisces": 12},
    "Mars": {"Aries": 19, "Taurus": 28, "Gemini": 25, "Cancer": 23, "Leo": 29,
             "Virgo": 28, "Libra": 14, "Scorpio": 21, "Sagittarius": 2,
             "Capricorn": 15, "Aquarius": 11, "Pisces": 6},
    "Mercury": {"Aries": 15, "Taurus": 14, "Gemini": 13, "Cancer": 12, "Leo": 8,
                "Virgo": 18, "Libra": 20, "Scorpio": 10, "Sagittarius": 21,
                "Capricorn": 22, "Aquarius": 7, "Pisces": 5},
    "Jupiter": {"Aries": 19, "Taurus": 29, "Gemini": 12, "Cancer": 27, "Leo": 6,
                "Virgo": 4, "Libra": 13, "Scorpio": 10, "Sagittarius": 11,
                "Capricorn": 15, "Aquarius": 28, "Pisces": 16},
    "Venus": {"Aries": 28, "Taurus": 15, "Gemini": 11, "Cancer": 17, "Leo": 10,
              "Virgo": 13, "Libra": 4, "Scorpio": 7, "Sagittarius": 6,
              "Capricorn": 12, "Aquarius": 25, "Pisces": 29},
    "Saturn": {"Aries": 10, "Taurus": 4, "Gemini": 7, "Cancer": 9, "Leo": 12,
               "Virgo": 23, "Libra": 21, "Scorpio": 3, "Sagittarius": 6,
               "Capricorn": 11, "Aquarius": 26, "Pisces": 15}
}

# Dignity mappings for D9
EXALTATION = {
    "Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn",
    "Mercury": "Virgo", "Jupiter": "Cancer", "Venus": "Pisces",
    "Saturn": "Libra", "Rahu": "Taurus", "Ketu": "Scorpio"
}

DEBILITATION = {
    "Sun": "Libra", "Moon": "Scorpio", "Mars": "Cancer",
    "Mercury": "Pisces", "Jupiter": "Capricorn", "Venus": "Virgo",
    "Saturn": "Aries", "Rahu": "Scorpio", "Ketu": "Taurus"
}

OWN_SIGNS = {
    "Sun": ["Leo"],
    "Moon": ["Cancer"],
    "Mars": ["Aries", "Scorpio"],
    "Mercury": ["Gemini", "Virgo"],
    "Jupiter": ["Sagittarius", "Pisces"],
    "Venus": ["Taurus", "Libra"],
    "Saturn": ["Capricorn", "Aquarius"],
    "Rahu": ["Aquarius"],
    "Ketu": ["Scorpio"]
}


def compute_navamsa(longitude: float) -> Dict:
    """
    Compute Navamsa (D-9) position from sidereal longitude.

    Navamsa divides each sign into 9 parts of 3°20' each.
    The navamsa sequence starts from:
    - Aries for movable signs (Aries, Cancer, Libra, Capricorn)
    - Leo for fixed signs (Taurus, Leo, Scorpio, Aquarius)
    - Sagittarius for dual signs (Gemini, Virgo, Sagittarius, Pisces)

    Args:
        longitude: Sidereal longitude (0-360)

    Returns:
        Dict with D-9 sign, navamsa number, Vargottama flag, Pushkara flag
    """
    longitude = longitude % 360
    sign_num = int(longitude // 30)  # 0-11
    degree_in_sign = longitude % 30

    # Each navamsa spans 3°20' (3.333... degrees)
    navamsa_span = 30 / 9  # 3.333...
    navamsa_num = int(degree_in_sign / navamsa_span)  # 0-8

    # Determine starting navamsa sign based on sign type
    if sign_num in MOVABLE_SIGNS:
        start_navamsa = 0   # Aries
    elif sign_num in FIXED_SIGNS:
        start_navamsa = 4   # Leo
    else:  # DUAL_SIGNS
        start_navamsa = 8   # Sagittarius

    # Calculate navamsa sign
    navamsa_sign_num = (start_navamsa + navamsa_num) % 12
    navamsa_sign = SIGNS[navamsa_sign_num]
    d1_sign = SIGNS[sign_num]

    # Check for Vargottama (same sign in D-1 and D-9)
    is_vargottama = (sign_num == navamsa_sign_num)

    # Check for Pushkara Navamsa
    is_pushkara = (navamsa_num + 1) in PUSHKARA_NAVAMSAS.get(d1_sign, [])

    return {
        "d9_sign": navamsa_sign,
        "d9_sign_num": navamsa_sign_num + 1,  # 1-12
        "navamsa_num": navamsa_num + 1,        # 1-9
        "d1_sign": d1_sign,
        "d1_sign_num": sign_num + 1,           # 1-12
        "is_vargottama": is_vargottama,
        "is_pushkara": is_pushkara,
        "d9_lord": SIGN_LORDS[navamsa_sign]
    }


def get_d9_dignity(planet: str, d9_sign: str) -> str:
    """
    Determine planet's dignity in navamsa.

    Args:
        planet: Planet name
        d9_sign: Navamsa sign name

    Returns:
        Dignity string: "exalted", "debilitated", "own", or ""
    """
    if planet in ["Rahu", "Ketu", "Lagna"]:
        return ""

    if d9_sign == EXALTATION.get(planet):
        return "exalted"
    elif d9_sign == DEBILITATION.get(planet):
        return "debilitated"
    elif d9_sign in OWN_SIGNS.get(planet, []):
        return "own"
    return ""


def check_mrityu_bhaga(planet: str, sign: str, degree: float) -> bool:
    """
    Check if planet is in Mrityu Bhaga (death degree).

    Args:
        planet: Planet name
        sign: Sign name
        degree: Degree within sign (0-30)

    Returns:
        True if planet is at or near Mrityu Bhaga (within 1 degree)
    """
    if planet not in MRITYU_BHAGA:
        return False

    mb_degree = MRITYU_BHAGA[planet].get(sign)
    if mb_degree is None:
        return False

    return abs(degree - mb_degree) <= 1.0


def compute_all_d9_positions(planets: Dict) -> Dict:
    """
    Compute D-9 positions for all planets.

    Args:
        planets: Dict of planet data with "longitude" key

    Returns:
        Dict mapping planet names to their D-9 data
    """
    d9_positions = {}

    for planet_name, planet_data in planets.items():
        if planet_name == "Lagna":
            # Handle Lagna separately
            if "longitude" in planet_data:
                d9 = compute_navamsa(planet_data["longitude"])
                d9_positions["Lagna"] = {
                    **d9,
                    "d9_dignity": ""
                }
            continue

        if "longitude" not in planet_data:
            continue

        longitude = planet_data["longitude"]
        d9 = compute_navamsa(longitude)

        # Get dignities
        d1_dignity = planet_data.get("dignity", "")
        d9_dignity = get_d9_dignity(planet_name, d9["d9_sign"])

        # Check for Mrityu Bhaga
        degree = planet_data.get("degree", longitude % 30)
        sign = planet_data.get("sign", d9["d1_sign"])
        is_mrityu_bhaga = check_mrityu_bhaga(planet_name, sign, degree)

        d9_positions[planet_name] = {
            **d9,
            "d1_dignity": d1_dignity,
            "d9_dignity": d9_dignity,
            "is_mrityu_bhaga": is_mrityu_bhaga
        }

    return d9_positions


def get_d9_strength_modifier(planet: str, d9_data: Dict) -> float:
    """
    Calculate D-9 based strength modifier for predictions.

    D-9 modifies the promise of D-1:
    - Vargottama: Maximum strength (1.2x)
    - Pushkara Navamsa: Auspicious (1.1x)
    - Strong D-9 compensates weak D-1: Late delivery (1.1x)
    - Weak D-9 undermines strong D-1: Reduces confidence (0.85x)
    - Mrityu Bhaga: Negates positive (0.7x)

    Args:
        planet: Planet name
        d9_data: D-9 data for the planet

    Returns:
        Strength modifier (0.7 - 1.2)
    """
    if not d9_data:
        return 1.0

    # Check for Mrityu Bhaga first (most severe)
    if d9_data.get("is_mrityu_bhaga"):
        return 0.7

    # Check for Vargottama (strongest positive)
    if d9_data.get("is_vargottama"):
        return 1.2

    # Check for Pushkara Navamsa
    if d9_data.get("is_pushkara"):
        return 1.1

    # Compare D-1 and D-9 dignities
    d1_dignity = d9_data.get("d1_dignity", "")
    d9_dignity = d9_data.get("d9_dignity", "")

    d1_strong = d1_dignity in ["exalted", "own", "moolatrikona"]
    d9_strong = d9_dignity in ["exalted", "own"]
    d9_weak = d9_dignity == "debilitated"

    if d1_strong and d9_weak:
        # Strong D-1 undermined by weak D-9
        return 0.85

    if not d1_strong and d9_strong:
        # Weak D-1 compensated by strong D-9 = late delivery
        return 1.1

    return 1.0


def get_d9_marriage_indicators(d9_positions: Dict, lagna_sign_num: int) -> Dict:
    """
    Extract marriage-related indicators from D-9 (Navamsa = marriage chart).

    Args:
        d9_positions: All planet D-9 positions
        lagna_sign_num: D-1 Lagna sign number (1-12)

    Returns:
        Dict with marriage quality indicators
    """
    indicators = {
        "d9_lagna": None,
        "d9_7th_lord": None,
        "venus_d9": None,
        "jupiter_d9": None,
        "marriage_strength": "moderate"
    }

    # D-9 Lagna
    if "Lagna" in d9_positions:
        indicators["d9_lagna"] = d9_positions["Lagna"]["d9_sign"]

    # Venus in D-9 (karaka for marriage)
    if "Venus" in d9_positions:
        venus_d9 = d9_positions["Venus"]
        indicators["venus_d9"] = {
            "sign": venus_d9["d9_sign"],
            "dignity": venus_d9.get("d9_dignity", ""),
            "is_vargottama": venus_d9.get("is_vargottama", False)
        }

    # Jupiter in D-9 (karaka for husband, general benefic)
    if "Jupiter" in d9_positions:
        jupiter_d9 = d9_positions["Jupiter"]
        indicators["jupiter_d9"] = {
            "sign": jupiter_d9["d9_sign"],
            "dignity": jupiter_d9.get("d9_dignity", ""),
            "is_vargottama": jupiter_d9.get("is_vargottama", False)
        }

    # Assess overall marriage strength
    strength_score = 0

    # Venus factors
    if indicators.get("venus_d9"):
        if indicators["venus_d9"].get("is_vargottama"):
            strength_score += 3
        if indicators["venus_d9"].get("dignity") == "exalted":
            strength_score += 2
        elif indicators["venus_d9"].get("dignity") == "own":
            strength_score += 1
        elif indicators["venus_d9"].get("dignity") == "debilitated":
            strength_score -= 2

    # Jupiter factors
    if indicators.get("jupiter_d9"):
        if indicators["jupiter_d9"].get("is_vargottama"):
            strength_score += 2
        if indicators["jupiter_d9"].get("dignity") in ["exalted", "own"]:
            strength_score += 1

    # Count Vargottama planets
    vargottama_count = sum(
        1 for p in d9_positions.values()
        if isinstance(p, dict) and p.get("is_vargottama")
    )
    strength_score += vargottama_count

    if strength_score >= 5:
        indicators["marriage_strength"] = "strong"
    elif strength_score >= 2:
        indicators["marriage_strength"] = "moderate"
    elif strength_score <= -1:
        indicators["marriage_strength"] = "challenging"

    return indicators


def compute_d10_dashamsa(longitude: float) -> Dict:
    """
    Compute Dashamsa (D-10) position for career analysis.

    D-10 divides each sign into 10 parts of 3 degrees each.
    For odd signs: starts from same sign
    For even signs: starts from 9th sign from it

    Args:
        longitude: Sidereal longitude (0-360)

    Returns:
        Dict with D-10 sign and related data
    """
    longitude = longitude % 360
    sign_num = int(longitude // 30)  # 0-11
    degree_in_sign = longitude % 30

    # Each dashamsa spans 3 degrees
    dashamsa_num = int(degree_in_sign / 3)  # 0-9

    # Determine starting sign
    if sign_num % 2 == 0:  # Odd signs (Aries=0, Gemini=2, etc.)
        start_sign = sign_num
    else:  # Even signs
        start_sign = (sign_num + 8) % 12  # 9th from current

    d10_sign_num = (start_sign + dashamsa_num) % 12
    d10_sign = SIGNS[d10_sign_num]

    return {
        "d10_sign": d10_sign,
        "d10_sign_num": d10_sign_num + 1,
        "dashamsa_num": dashamsa_num + 1,
        "d10_lord": SIGN_LORDS[d10_sign]
    }


def compute_d7_saptamsa(longitude: float) -> Dict:
    """
    Compute Saptamsa (D-7) position for children analysis.

    D-7 divides each sign into 7 parts of 4°17'8.57" each.
    For odd signs: starts from same sign
    For even signs: starts from 7th sign from it

    Args:
        longitude: Sidereal longitude (0-360)

    Returns:
        Dict with D-7 sign and related data
    """
    longitude = longitude % 360
    sign_num = int(longitude // 30)  # 0-11
    degree_in_sign = longitude % 30

    # Each saptamsa spans 30/7 = 4.2857... degrees
    saptamsa_span = 30 / 7
    saptamsa_num = int(degree_in_sign / saptamsa_span)  # 0-6

    # Determine starting sign
    if sign_num % 2 == 0:  # Odd signs
        start_sign = sign_num
    else:  # Even signs
        start_sign = (sign_num + 6) % 12  # 7th from current

    d7_sign_num = (start_sign + saptamsa_num) % 12
    d7_sign = SIGNS[d7_sign_num]

    return {
        "d7_sign": d7_sign,
        "d7_sign_num": d7_sign_num + 1,
        "saptamsa_num": saptamsa_num + 1,
        "d7_lord": SIGN_LORDS[d7_sign]
    }


def get_vargottama_planets(d9_positions: Dict) -> List[str]:
    """
    Get list of Vargottama planets (same sign in D-1 and D-9).

    Args:
        d9_positions: All planet D-9 positions

    Returns:
        List of Vargottama planet names
    """
    return [
        planet for planet, data in d9_positions.items()
        if isinstance(data, dict) and data.get("is_vargottama")
    ]


def get_pushkara_planets(d9_positions: Dict) -> List[str]:
    """
    Get list of planets in Pushkara Navamsa.

    Args:
        d9_positions: All planet D-9 positions

    Returns:
        List of planet names in Pushkara Navamsa
    """
    return [
        planet for planet, data in d9_positions.items()
        if isinstance(data, dict) and data.get("is_pushkara")
    ]
