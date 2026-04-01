"""
Special Lagnas Computation Module

Implements Arudha Lagna (AL), Upapada Lagna (UL), Hora Lagna (HL),
and Ghati Lagna (GL) as per Jaimini and Parashara principles.
"""

from typing import Dict, Optional, Tuple

# Sign names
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

# Sign to number mapping (1-12)
SIGN_TO_NUM = {sign: i + 1 for i, sign in enumerate(SIGNS)}


def _get_planet_house(planet_data: Dict, lagna_sign_num: int) -> int:
    """
    Get the house number of a planet from Lagna.

    Args:
        planet_data: Planet data with "sign_num" key
        lagna_sign_num: Lagna sign number (1-12)

    Returns:
        House number (1-12)
    """
    planet_sign_num = planet_data.get("sign_num", 1)
    house = ((planet_sign_num - lagna_sign_num) % 12) + 1
    return house


def _get_house_sign_num(house_num: int, lagna_sign_num: int) -> int:
    """
    Get the sign number for a given house.

    Args:
        house_num: House number (1-12)
        lagna_sign_num: Lagna sign number (1-12)

    Returns:
        Sign number (1-12)
    """
    return ((lagna_sign_num - 1 + house_num - 1) % 12) + 1


def compute_arudha_lagna(
    lagna_sign_num: int,
    house_lords: Dict[str, str],
    planets: Dict
) -> Dict:
    """
    Compute Arudha Lagna (AL) - how the world perceives you.

    Formula:
    1. Find the lord of Lagna (1st house)
    2. Count houses from Lagna to lord's position
    3. Count same distance from lord's position

    Exception: If AL falls in 1st or 7th from Lagna, move to 10th or 4th.

    Args:
        lagna_sign_num: Lagna sign number (1-12)
        house_lords: Dict mapping house numbers to planet names
        planets: Dict of planet positions

    Returns:
        Dict with Arudha Lagna details
    """
    # Get Lagna lord
    lagna_sign = SIGNS[lagna_sign_num - 1]
    lagna_lord = SIGN_LORDS[lagna_sign]

    # Get Lagna lord's house position
    if lagna_lord not in planets:
        # Fallback
        return {
            "house": 1,
            "sign": lagna_sign,
            "sign_num": lagna_sign_num,
            "lord": lagna_lord,
            "interpretation": "Arudha Lagna computation requires planet positions"
        }

    lord_house = _get_planet_house(planets[lagna_lord], lagna_sign_num)

    # Distance from Lagna to lord
    distance = lord_house  # 1-12

    # Count same distance from lord's house
    al_house = ((lord_house - 1 + distance - 1) % 12) + 1

    # Exception: If AL falls in 1st or 7th from Lagna, move to 10th or 4th
    if al_house == 1:
        al_house = 10
    elif al_house == 7:
        al_house = 4

    # Calculate AL sign
    al_sign_num = _get_house_sign_num(al_house, lagna_sign_num)
    al_sign = SIGNS[al_sign_num - 1]

    return {
        "house": al_house,
        "sign": al_sign,
        "sign_num": al_sign_num,
        "lord": SIGN_LORDS[al_sign],
        "lagna_lord": lagna_lord,
        "lagna_lord_house": lord_house,
        "interpretation": _get_al_interpretation(al_house, al_sign)
    }


def _get_al_interpretation(house: int, sign: str) -> str:
    """Generate interpretation for Arudha Lagna position."""
    interpretations = {
        1: "Self-perception aligns with public image",
        2: "World sees you through wealth and speech",
        3: "Known for courage, communication, skills",
        4: "Public image through home, property, education",
        5: "Perceived as creative, intelligent, advisor",
        6: "Known through service, competition, health work",
        7: "Image defined by partnerships and public dealings",
        8: "Perceived as mysterious, researcher, transformer",
        9: "Known for wisdom, teaching, philosophy",
        10: "Career and status define public perception",
        11: "Known through networks, gains, elder connections",
        12: "Spiritual, foreign, or reclusive public image"
    }
    base = interpretations.get(house, "")
    return f"{base} (through {sign} qualities)"


def compute_upapada_lagna(
    lagna_sign_num: int,
    house_lords: Dict[str, str],
    planets: Dict
) -> Dict:
    """
    Compute Upapada Lagna (UL) - Arudha of 12th house.
    Shows spouse nature and marriage circumstances.

    Formula:
    1. Find the lord of 12th house
    2. Count houses from 12th to lord's position
    3. Count same distance from lord's position

    Exception: If UL falls in 12th or 6th from 12th house, move to 9th or 3rd.

    Args:
        lagna_sign_num: Lagna sign number (1-12)
        house_lords: Dict mapping house numbers to planet names
        planets: Dict of planet positions

    Returns:
        Dict with Upapada Lagna details
    """
    # 12th house sign
    twelfth_sign_num = _get_house_sign_num(12, lagna_sign_num)
    twelfth_sign = SIGNS[twelfth_sign_num - 1]
    twelfth_lord = SIGN_LORDS[twelfth_sign]

    if twelfth_lord not in planets:
        return {
            "house": 12,
            "sign": twelfth_sign,
            "sign_num": twelfth_sign_num,
            "lord": twelfth_lord,
            "interpretation": "Upapada requires planet positions"
        }

    # Get 12th lord's house position
    lord_house = _get_planet_house(planets[twelfth_lord], lagna_sign_num)

    # Distance from 12th house to lord
    distance = ((lord_house - 12) % 12) + 1
    if distance == 0:
        distance = 12

    # Count same distance from lord's position
    ul_house = ((lord_house - 1 + distance - 1) % 12) + 1

    # Exception handling
    # If UL is 12th from 12th (i.e., 11th house overall) or 6th from 12th (5th house)
    if ul_house == 12:
        ul_house = 9
    elif ul_house == 6:
        ul_house = 3

    # Calculate UL sign
    ul_sign_num = _get_house_sign_num(ul_house, lagna_sign_num)
    ul_sign = SIGNS[ul_sign_num - 1]

    return {
        "house": ul_house,
        "sign": ul_sign,
        "sign_num": ul_sign_num,
        "lord": SIGN_LORDS[ul_sign],
        "twelfth_lord": twelfth_lord,
        "twelfth_lord_house": lord_house,
        "interpretation": _get_ul_interpretation(ul_sign),
        "spouse_qualities": _get_spouse_qualities(ul_sign)
    }


def _get_ul_interpretation(sign: str) -> str:
    """Generate interpretation for Upapada Lagna."""
    return f"Marriage/spouse qualities shown by {sign}. Spouse brings {sign} energy into the partnership."


def _get_spouse_qualities(sign: str) -> Dict:
    """Get spouse qualities based on Upapada sign."""
    qualities = {
        "Aries": {
            "nature": "Independent, assertive, pioneering",
            "appearance": "Athletic build, sharp features",
            "profession_hint": "Leadership, sports, military, entrepreneurship"
        },
        "Taurus": {
            "nature": "Stable, sensual, practical, loyal",
            "appearance": "Well-built, pleasant features, good complexion",
            "profession_hint": "Finance, arts, agriculture, luxury goods"
        },
        "Gemini": {
            "nature": "Communicative, intellectual, versatile",
            "appearance": "Youthful, expressive, medium build",
            "profession_hint": "Writing, media, trade, teaching"
        },
        "Cancer": {
            "nature": "Nurturing, emotional, protective",
            "appearance": "Round face, caring expression",
            "profession_hint": "Healthcare, hospitality, real estate"
        },
        "Leo": {
            "nature": "Confident, generous, dramatic",
            "appearance": "Commanding presence, good hair",
            "profession_hint": "Entertainment, government, management"
        },
        "Virgo": {
            "nature": "Analytical, service-oriented, detail-focused",
            "appearance": "Neat, methodical appearance",
            "profession_hint": "Healthcare, accounting, crafts"
        },
        "Libra": {
            "nature": "Balanced, diplomatic, aesthetic",
            "appearance": "Attractive, well-proportioned",
            "profession_hint": "Law, arts, fashion, partnerships"
        },
        "Scorpio": {
            "nature": "Intense, transformative, secretive",
            "appearance": "Magnetic, penetrating eyes",
            "profession_hint": "Research, psychology, investigation"
        },
        "Sagittarius": {
            "nature": "Philosophical, adventurous, optimistic",
            "appearance": "Tall, athletic, open expression",
            "profession_hint": "Education, travel, publishing, law"
        },
        "Capricorn": {
            "nature": "Disciplined, ambitious, responsible",
            "appearance": "Mature look, structured features",
            "profession_hint": "Business, administration, construction"
        },
        "Aquarius": {
            "nature": "Innovative, humanitarian, unconventional",
            "appearance": "Unique style, intellectual look",
            "profession_hint": "Technology, social work, science"
        },
        "Pisces": {
            "nature": "Intuitive, compassionate, creative",
            "appearance": "Dreamy eyes, soft features",
            "profession_hint": "Arts, healing, spirituality, hospitality"
        }
    }
    return qualities.get(sign, {"nature": "", "appearance": "", "profession_hint": ""})


def compute_hora_lagna(
    jd: float,
    birth_hour_ut: float,
    lagna_longitude: float
) -> Dict:
    """
    Compute Hora Lagna (HL) - wealth and prosperity indicator.

    HL moves one sign per hora (hour from sunrise).
    Starts from Sun's position at birth.

    Args:
        jd: Julian Day number
        birth_hour_ut: Birth hour in UT
        lagna_longitude: Lagna longitude for reference

    Returns:
        Dict with Hora Lagna details
    """
    # Approximate sunrise at 6am local (this should be calculated properly)
    # For now, use a simplified calculation
    hours_from_sunrise = birth_hour_ut - 6.0
    if hours_from_sunrise < 0:
        hours_from_sunrise += 24

    # HL starts from Sun's approximate position
    # Simplified: assume Sun is roughly at lagna degree at sunrise
    sun_sign_num = int(lagna_longitude // 30)

    # One sign per hour
    hl_sign_num = (sun_sign_num + int(hours_from_sunrise)) % 12
    hl_sign = SIGNS[hl_sign_num]

    return {
        "sign": hl_sign,
        "sign_num": hl_sign_num + 1,
        "lord": SIGN_LORDS[hl_sign],
        "hours_from_sunrise": round(hours_from_sunrise, 2),
        "interpretation": _get_hl_interpretation(hl_sign)
    }


def _get_hl_interpretation(sign: str) -> str:
    """Generate interpretation for Hora Lagna."""
    wealth_themes = {
        "Aries": "Wealth through initiative, pioneering ventures, competition",
        "Taurus": "Steady wealth accumulation, luxury goods, agriculture",
        "Gemini": "Income through communication, trade, multiple sources",
        "Cancer": "Wealth through property, hospitality, public dealings",
        "Leo": "Income through leadership, government, speculation",
        "Virgo": "Earnings through service, analysis, healthcare",
        "Libra": "Wealth through partnerships, arts, legal matters",
        "Scorpio": "Income through research, inheritance, transformation",
        "Sagittarius": "Wealth through teaching, publishing, foreign sources",
        "Capricorn": "Steady income through career, administration, structure",
        "Aquarius": "Earnings through innovation, networks, technology",
        "Pisces": "Income through spirituality, creativity, foreign lands"
    }
    return wealth_themes.get(sign, "")


def compute_ghati_lagna(
    jd: float,
    birth_hour_ut: float,
    lagna_longitude: float
) -> Dict:
    """
    Compute Ghati Lagna (GL) - power, authority, and fame indicator.

    GL moves one sign per ghati (24 minutes = 1 ghati).
    1 hour = 2.5 ghatis.

    Args:
        jd: Julian Day number
        birth_hour_ut: Birth hour in UT
        lagna_longitude: Lagna longitude for reference

    Returns:
        Dict with Ghati Lagna details
    """
    # Hours from approximate sunrise
    hours_from_sunrise = birth_hour_ut - 6.0
    if hours_from_sunrise < 0:
        hours_from_sunrise += 24

    # Convert to ghatis (2.5 ghatis per hour)
    ghatis_from_sunrise = hours_from_sunrise * 2.5

    # GL starts from Sun's position
    sun_sign_num = int(lagna_longitude // 30)

    # One sign per ghati
    gl_sign_num = (sun_sign_num + int(ghatis_from_sunrise)) % 12
    gl_sign = SIGNS[gl_sign_num]

    return {
        "sign": gl_sign,
        "sign_num": gl_sign_num + 1,
        "lord": SIGN_LORDS[gl_sign],
        "ghatis_from_sunrise": round(ghatis_from_sunrise, 2),
        "interpretation": _get_gl_interpretation(gl_sign)
    }


def _get_gl_interpretation(sign: str) -> str:
    """Generate interpretation for Ghati Lagna."""
    power_themes = {
        "Aries": "Authority through leadership, initiative, courage",
        "Taurus": "Power through resources, stability, endurance",
        "Gemini": "Influence through communication, intellect, networks",
        "Cancer": "Authority through nurturing, public connection, property",
        "Leo": "Power through leadership, creativity, royal bearing",
        "Virgo": "Influence through service, analysis, problem-solving",
        "Libra": "Authority through diplomacy, justice, partnerships",
        "Scorpio": "Power through transformation, research, hidden knowledge",
        "Sagittarius": "Influence through wisdom, teaching, philosophy",
        "Capricorn": "Authority through discipline, structure, achievement",
        "Aquarius": "Power through innovation, humanitarian work, networks",
        "Pisces": "Influence through spirituality, compassion, intuition"
    }
    return power_themes.get(sign, "")


def compute_bhava_lagna(
    jd: float,
    birth_hour_ut: float,
    lagna_longitude: float
) -> Dict:
    """
    Compute Bhava Lagna - another reference point for house analysis.

    Similar to HL but used for specific predictive techniques.

    Args:
        jd: Julian Day number
        birth_hour_ut: Birth hour in UT
        lagna_longitude: Lagna longitude

    Returns:
        Dict with Bhava Lagna details
    """
    # Simplified calculation similar to HL
    hours_from_sunrise = birth_hour_ut - 6.0
    if hours_from_sunrise < 0:
        hours_from_sunrise += 24

    # Different starting point than HL
    lagna_sign_num = int(lagna_longitude // 30)
    bl_sign_num = (lagna_sign_num + int(hours_from_sunrise * 2)) % 12
    bl_sign = SIGNS[bl_sign_num]

    return {
        "sign": bl_sign,
        "sign_num": bl_sign_num + 1,
        "lord": SIGN_LORDS[bl_sign]
    }


def compute_all_special_lagnas(
    jd: float,
    birth_hour_ut: float,
    lagna_sign_num: int,
    lagna_longitude: float,
    house_lords: Dict[str, str],
    planets: Dict
) -> Dict:
    """
    Compute all special lagnas for complete chart analysis.

    Args:
        jd: Julian Day number
        birth_hour_ut: Birth hour in UT
        lagna_sign_num: Main Lagna sign number (1-12)
        lagna_longitude: Lagna longitude
        house_lords: Dict mapping house numbers to planet names
        planets: Dict of planet positions

    Returns:
        Dict containing all special lagnas
    """
    return {
        "arudha_lagna": compute_arudha_lagna(lagna_sign_num, house_lords, planets),
        "upapada_lagna": compute_upapada_lagna(lagna_sign_num, house_lords, planets),
        "hora_lagna": compute_hora_lagna(jd, birth_hour_ut, lagna_longitude),
        "ghati_lagna": compute_ghati_lagna(jd, birth_hour_ut, lagna_longitude),
    }


def get_special_lagna_summary(special_lagnas: Dict) -> str:
    """
    Generate a summary of special lagnas for agent context.

    Args:
        special_lagnas: Dict of all special lagnas

    Returns:
        Summary string for agent prompts
    """
    parts = []

    al = special_lagnas.get("arudha_lagna", {})
    if al:
        parts.append(f"Arudha Lagna in {al.get('sign', 'unknown')} ({al.get('house', '?')}th house)")

    ul = special_lagnas.get("upapada_lagna", {})
    if ul:
        parts.append(f"Upapada (spouse) in {ul.get('sign', 'unknown')}")

    hl = special_lagnas.get("hora_lagna", {})
    if hl:
        parts.append(f"Hora Lagna (wealth) in {hl.get('sign', 'unknown')}")

    gl = special_lagnas.get("ghati_lagna", {})
    if gl:
        parts.append(f"Ghati Lagna (power) in {gl.get('sign', 'unknown')}")

    return "; ".join(parts)
