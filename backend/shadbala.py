"""
Complete Shadbala (Six-fold Strength) Computation Module

Implements the classical Shadbala system from Brihat Parashara Hora Shastra:
1. Sthana Bala (Positional Strength) - 4 sub-components
2. Dig Bala (Directional Strength)
3. Kala Bala (Temporal Strength) - 7 sub-components
4. Cheshta Bala (Motional Strength)
5. Naisargika Bala (Natural Strength)
6. Drig Bala (Aspectual Strength)

All strengths are computed in Virupas (1 Rupa = 60 Virupas).
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime
import math


# Sign to number mapping
SIGN_TO_NUM = {
    "Aries": 1, "Taurus": 2, "Gemini": 3, "Cancer": 4,
    "Leo": 5, "Virgo": 6, "Libra": 7, "Scorpio": 8,
    "Sagittarius": 9, "Capricorn": 10, "Aquarius": 11, "Pisces": 12
}

NUM_TO_SIGN = {v: k for k, v in SIGN_TO_NUM.items()}

# Planet data
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]

# ============================================================================
# 1. STHANA BALA (Positional Strength) - Max 480 Virupas
# ============================================================================

# 1.1 Uchcha Bala (Exaltation Strength) - Max 60 Virupas
EXALTATION_DEGREES = {
    "Sun": (1, 10),      # Aries 10°
    "Moon": (2, 3),      # Taurus 3°
    "Mars": (10, 28),    # Capricorn 28°
    "Mercury": (6, 15),  # Virgo 15°
    "Jupiter": (4, 5),   # Cancer 5°
    "Venus": (12, 27),   # Pisces 27°
    "Saturn": (7, 20)    # Libra 20°
}

DEBILITATION_DEGREES = {
    "Sun": (7, 10),      # Libra 10°
    "Moon": (8, 3),      # Scorpio 3°
    "Mars": (4, 28),     # Cancer 28°
    "Mercury": (12, 15), # Pisces 15°
    "Jupiter": (10, 5),  # Capricorn 5°
    "Venus": (6, 27),    # Virgo 27°
    "Saturn": (1, 20)    # Aries 20°
}


def compute_uchcha_bala(planet: str, longitude: float) -> float:
    """
    Calculate Exaltation Strength (0-60 Virupas).

    Formula: abs(exaltation_point - planet_position) / 3
    """
    if planet not in EXALTATION_DEGREES:
        return 30  # Default for Rahu/Ketu

    exalt_sign, exalt_deg = EXALTATION_DEGREES[planet]
    exaltation_point = (exalt_sign - 1) * 30 + exalt_deg

    # Calculate distance from exaltation
    diff = abs(longitude - exaltation_point)
    if diff > 180:
        diff = 360 - diff

    # Maximum at exaltation (0° diff = 60 virupas)
    # Minimum at debilitation (180° diff = 0 virupas)
    strength = 60 - (diff / 3)

    return max(0, min(60, strength))


# 1.2 Saptavargaja Bala - Max 45 Virupas
# Based on dignity in 7 vargas (D-1, D-2, D-3, D-7, D-9, D-12, D-30)
DIGNITY_POINTS = {
    "moolatrikona": 45,
    "own": 30,
    "great_friend": 22.5,
    "friend": 15,
    "neutral": 7.5,
    "enemy": 3.75,
    "great_enemy": 1.875,
    "exalted": 20  # Bonus in exaltation
}


def compute_saptavargaja_bala(
    planet: str,
    dignity_d1: str,
    dignity_d9: str = "neutral"
) -> float:
    """
    Calculate Saptavargaja Bala (simplified - using D-1 and D-9).

    Full calculation requires all 7 divisional charts.
    """
    d1_points = DIGNITY_POINTS.get(dignity_d1, 7.5)
    d9_points = DIGNITY_POINTS.get(dignity_d9, 7.5)

    # Simplified: average of D-1 and D-9, scaled to 45 max
    return min(45, (d1_points + d9_points) / 2 * 1.5)


# 1.3 Ojhayugma Bala - Max 15 Virupas
# Based on odd/even sign and navamsa
def compute_ojhayugma_bala(
    planet: str,
    sign_num: int,
    navamsa_sign_num: int
) -> float:
    """
    Calculate Odd-Even Sign Strength.

    Moon/Venus: Strong in even signs/navamsas
    Others: Strong in odd signs/navamsas
    """
    is_rasi_odd = sign_num % 2 == 1
    is_navamsa_odd = navamsa_sign_num % 2 == 1

    # Moon and Venus prefer even, others prefer odd
    if planet in ["Moon", "Venus"]:
        rasi_points = 7.5 if not is_rasi_odd else 0
        navamsa_points = 7.5 if not is_navamsa_odd else 0
    else:
        rasi_points = 7.5 if is_rasi_odd else 0
        navamsa_points = 7.5 if is_navamsa_odd else 0

    return rasi_points + navamsa_points


# 1.4 Kendradi Bala - Max 60 Virupas
# Based on house position (Kendra, Panapara, Apoklima)
def compute_kendradi_bala(house: int) -> float:
    """
    Calculate Kendra-Panapara-Apoklima Strength.

    Kendra (1,4,7,10): 60 Virupas
    Panapara (2,5,8,11): 30 Virupas
    Apoklima (3,6,9,12): 15 Virupas
    """
    KENDRA = [1, 4, 7, 10]
    PANAPARA = [2, 5, 8, 11]

    if house in KENDRA:
        return 60
    elif house in PANAPARA:
        return 30
    else:
        return 15


# 1.5 Drekkana Bala - Max 15 Virupas
def compute_drekkana_bala(planet: str, degree_in_sign: float) -> float:
    """
    Calculate Drekkana (decanate) Strength.

    Male planets (Sun, Mars, Jupiter) strong in 1st drekkana
    Neutral (Mercury, Saturn) strong in 2nd drekkana
    Female planets (Moon, Venus) strong in 3rd drekkana
    """
    drekkana = 1 if degree_in_sign < 10 else 2 if degree_in_sign < 20 else 3

    MALE_PLANETS = ["Sun", "Mars", "Jupiter"]
    NEUTRAL_PLANETS = ["Mercury", "Saturn"]
    FEMALE_PLANETS = ["Moon", "Venus"]

    if planet in MALE_PLANETS:
        return 15 if drekkana == 1 else 7.5 if drekkana == 2 else 0
    elif planet in FEMALE_PLANETS:
        return 0 if drekkana == 1 else 7.5 if drekkana == 2 else 15
    else:  # Neutral
        return 7.5 if drekkana == 2 else 0


def compute_sthana_bala(
    planet: str,
    longitude: float,
    house: int,
    dignity: str,
    navamsa_sign_num: int = 1
) -> Dict:
    """
    Calculate total Sthana Bala (Positional Strength).

    Returns breakdown of all sub-components.
    """
    sign_num = int(longitude // 30) + 1
    degree_in_sign = longitude % 30

    uchcha = compute_uchcha_bala(planet, longitude)
    saptavargaja = compute_saptavargaja_bala(planet, dignity)
    ojhayugma = compute_ojhayugma_bala(planet, sign_num, navamsa_sign_num)
    kendradi = compute_kendradi_bala(house)
    drekkana = compute_drekkana_bala(planet, degree_in_sign)

    total = uchcha + saptavargaja + ojhayugma + kendradi + drekkana

    return {
        "uchcha_bala": round(uchcha, 2),
        "saptavargaja_bala": round(saptavargaja, 2),
        "ojhayugma_bala": round(ojhayugma, 2),
        "kendradi_bala": round(kendradi, 2),
        "drekkana_bala": round(drekkana, 2),
        "total": round(total, 2)
    }


# ============================================================================
# 2. DIG BALA (Directional Strength) - Max 60 Virupas
# ============================================================================

DIG_BALA_STRONG_HOUSE = {
    "Sun": 10,      # Strong in 10th house (Zenith)
    "Moon": 4,      # Strong in 4th house (Nadir)
    "Mars": 10,     # Strong in 10th house
    "Mercury": 1,   # Strong in 1st house (East)
    "Jupiter": 1,   # Strong in 1st house
    "Venus": 4,     # Strong in 4th house
    "Saturn": 7     # Strong in 7th house (West)
}


def compute_dig_bala(planet: str, house: int) -> float:
    """
    Calculate Directional Strength (0-60 Virupas).

    Maximum when in directional strength house,
    Minimum (0) when opposite to it.
    """
    if planet not in DIG_BALA_STRONG_HOUSE:
        return 30

    strong_house = DIG_BALA_STRONG_HOUSE[planet]

    # Calculate distance from strong house
    diff = abs(house - strong_house)
    if diff > 6:
        diff = 12 - diff

    # Maximum at strong house (0 diff = 60 virupas)
    # Minimum at opposite (6 diff = 0 virupas)
    strength = 60 - (diff * 10)

    return max(0, strength)


# ============================================================================
# 3. KALA BALA (Temporal Strength) - Max 240 Virupas
# ============================================================================

# Weekday rulers
WEEKDAY_RULERS = {
    0: "Sun",      # Sunday
    1: "Moon",     # Monday
    2: "Mars",     # Tuesday
    3: "Mercury",  # Wednesday
    4: "Jupiter",  # Thursday
    5: "Venus",    # Friday
    6: "Saturn"    # Saturday
}


def compute_nathonnatha_bala(planet: str, is_day_birth: bool) -> float:
    """
    3.1 Day/Night Strength (0-60 Virupas).

    Sun, Jupiter, Venus: Strong by day
    Moon, Mars, Saturn: Strong by night
    Mercury: Always 60 (benefic always)
    """
    DAY_PLANETS = ["Sun", "Jupiter", "Venus"]
    NIGHT_PLANETS = ["Moon", "Mars", "Saturn"]

    if planet == "Mercury":
        return 60
    elif planet in DAY_PLANETS:
        return 60 if is_day_birth else 0
    elif planet in NIGHT_PLANETS:
        return 0 if is_day_birth else 60
    return 30


def compute_paksha_bala(planet: str, moon_phase_day: int) -> float:
    """
    3.2 Lunar Fortnight Strength (0-60 Virupas).

    Benefics (Jupiter, Venus, Moon) strong in Shukla Paksha (waxing)
    Malefics (Sun, Mars, Saturn) strong in Krishna Paksha (waning)
    """
    is_waxing = moon_phase_day <= 15

    BENEFICS = ["Jupiter", "Venus", "Moon", "Mercury"]
    MALEFICS = ["Sun", "Mars", "Saturn"]

    if planet in BENEFICS:
        # Waxing: strength proportional to tithi
        if is_waxing:
            return (moon_phase_day / 15) * 60
        else:
            return ((30 - moon_phase_day) / 15) * 60
    elif planet in MALEFICS:
        # Waning: strength proportional to tithi
        if not is_waxing:
            return ((moon_phase_day - 15) / 15) * 60
        else:
            return ((15 - moon_phase_day) / 15) * 60
    return 30


def compute_tribhaga_bala(planet: str, hour_of_day: float) -> float:
    """
    3.3 One-third of Day/Night Strength (0-60 Virupas).

    Day divided into 3 parts, each ruled by different planets.
    """
    # Simplified: assign based on hour
    if 6 <= hour_of_day < 10:  # First third of day
        strong_planet = "Mercury"
    elif 10 <= hour_of_day < 14:  # Middle of day
        strong_planet = "Sun"
    elif 14 <= hour_of_day < 18:  # Last third of day
        strong_planet = "Saturn"
    elif 18 <= hour_of_day < 22:  # First third of night
        strong_planet = "Moon"
    elif 22 <= hour_of_day or hour_of_day < 2:  # Middle of night
        strong_planet = "Venus"
    else:  # Last third of night
        strong_planet = "Mars"

    return 60 if planet == strong_planet else 0


def compute_abda_bala(planet: str, year_lord: str) -> float:
    """3.4 Year Lord Strength (0-15 Virupas)."""
    return 15 if planet == year_lord else 0


def compute_masa_bala(planet: str, month_lord: str) -> float:
    """3.5 Month Lord Strength (0-30 Virupas)."""
    return 30 if planet == month_lord else 0


def compute_vara_bala(planet: str, weekday: int) -> float:
    """3.6 Weekday Lord Strength (0-45 Virupas)."""
    day_lord = WEEKDAY_RULERS.get(weekday, "")
    return 45 if planet == day_lord else 0


def compute_hora_bala(planet: str, hora_lord: str) -> float:
    """3.7 Hour Lord Strength (0-60 Virupas)."""
    return 60 if planet == hora_lord else 0


def compute_kala_bala(
    planet: str,
    is_day_birth: bool,
    moon_phase_day: int = 8,
    hour_of_day: float = 12,
    weekday: int = 0,
    year_lord: str = "",
    month_lord: str = "",
    hora_lord: str = ""
) -> Dict:
    """
    Calculate total Kala Bala (Temporal Strength).
    """
    nathonnatha = compute_nathonnatha_bala(planet, is_day_birth)
    paksha = compute_paksha_bala(planet, moon_phase_day)
    tribhaga = compute_tribhaga_bala(planet, hour_of_day)
    abda = compute_abda_bala(planet, year_lord)
    masa = compute_masa_bala(planet, month_lord)
    vara = compute_vara_bala(planet, weekday)
    hora = compute_hora_bala(planet, hora_lord)

    total = nathonnatha + paksha + tribhaga + abda + masa + vara + hora

    return {
        "nathonnatha_bala": round(nathonnatha, 2),
        "paksha_bala": round(paksha, 2),
        "tribhaga_bala": round(tribhaga, 2),
        "abda_bala": round(abda, 2),
        "masa_bala": round(masa, 2),
        "vara_bala": round(vara, 2),
        "hora_bala": round(hora, 2),
        "total": round(total, 2)
    }


# ============================================================================
# 4. CHESHTA BALA (Motional Strength) - Max 60 Virupas
# ============================================================================

MOTION_STATES = {
    "direct_fast": 60,
    "direct": 45,
    "direct_slow": 30,
    "stationary": 15,
    "retrograde_slow": 30,
    "retrograde": 45,
    "retrograde_fast": 60  # Retrograde can also be strong
}


def compute_cheshta_bala(
    planet: str,
    is_retrograde: bool,
    speed_ratio: float = 1.0  # Planet's speed / average speed
) -> float:
    """
    Calculate Motional Strength (0-60 Virupas).

    Based on planet's motion state and speed.
    Sun and Moon don't have retrograde motion.
    """
    if planet in ["Sun", "Moon"]:
        # Sun/Moon: based on speed only
        if speed_ratio >= 1.0:
            return 60
        elif speed_ratio >= 0.8:
            return 45
        elif speed_ratio >= 0.5:
            return 30
        else:
            return 15

    # Other planets: consider retrograde
    if speed_ratio < 0.1:  # Nearly stationary
        return 15
    elif is_retrograde:
        if speed_ratio >= 0.8:
            return 60
        elif speed_ratio >= 0.5:
            return 45
        else:
            return 30
    else:  # Direct motion
        if speed_ratio >= 1.0:
            return 60
        elif speed_ratio >= 0.8:
            return 45
        else:
            return 30


# ============================================================================
# 5. NAISARGIKA BALA (Natural Strength) - Fixed values
# ============================================================================

# Fixed natural strengths (in Virupas)
NAISARGIKA_BALA = {
    "Sun": 60,
    "Moon": 51.43,
    "Venus": 42.86,
    "Jupiter": 34.29,
    "Mercury": 25.71,
    "Mars": 17.14,
    "Saturn": 8.57
}


def compute_naisargika_bala(planet: str) -> float:
    """Return fixed Natural Strength."""
    return NAISARGIKA_BALA.get(planet, 30)


# ============================================================================
# 6. DRIG BALA (Aspectual Strength) - Variable
# ============================================================================

# Aspect factors
FULL_ASPECT = 60
THREE_QUARTER_ASPECT = 45
HALF_ASPECT = 30
QUARTER_ASPECT = 15


def compute_drig_bala(
    planet: str,
    benefic_aspects: List[Tuple[str, float]],  # [(planet, aspect_strength), ...]
    malefic_aspects: List[Tuple[str, float]]
) -> float:
    """
    Calculate Aspectual Strength.

    Benefic aspects add strength, malefic aspects reduce it.
    """
    BENEFICS = ["Jupiter", "Venus", "Mercury", "Moon"]
    MALEFICS = ["Sun", "Saturn", "Mars"]

    total = 0

    # Benefic aspects add strength
    for aspector, strength in benefic_aspects:
        if aspector in BENEFICS:
            total += strength / 4  # Scale down

    # Malefic aspects reduce strength
    for aspector, strength in malefic_aspects:
        if aspector in MALEFICS:
            total -= strength / 4

    # Normalize to reasonable range (-30 to +30)
    return max(-30, min(30, total))


# ============================================================================
# COMPLETE SHADBALA CALCULATION
# ============================================================================

# Minimum required Shadbala for each planet (in Rupas)
# 1 Rupa = 60 Virupas
SHADBALA_MINIMUM_RUPAS = {
    "Sun": 6.5,       # 390 Virupas
    "Moon": 6.0,      # 360 Virupas
    "Mars": 5.0,      # 300 Virupas
    "Mercury": 7.0,   # 420 Virupas
    "Jupiter": 6.5,   # 390 Virupas
    "Venus": 5.5,     # 330 Virupas
    "Saturn": 5.0     # 300 Virupas
}


def compute_full_shadbala(
    planets: Dict,
    lagna_sign: str,
    birth_datetime: Optional[datetime] = None,
    is_day_birth: bool = True
) -> Dict:
    """
    Compute complete Shadbala for all planets.

    Args:
        planets: Planet positions with longitude, house, dignity, etc.
        lagna_sign: Ascendant sign
        birth_datetime: Birth date/time for temporal calculations
        is_day_birth: Whether birth was during day (6am-6pm)

    Returns:
        Complete Shadbala analysis for all planets
    """
    shadbala = {}

    # Default values for temporal calculations
    if birth_datetime:
        weekday = birth_datetime.weekday()
        hour_of_day = birth_datetime.hour + birth_datetime.minute / 60
        moon_phase_day = 8  # Would need actual calculation
    else:
        weekday = 0
        hour_of_day = 12
        moon_phase_day = 8

    for planet in PLANETS:
        if planet not in planets:
            continue

        data = planets[planet]
        longitude = data.get("longitude", 0)
        house = data.get("house", 1)
        dignity = data.get("dignity", "neutral")
        is_retrograde = data.get("is_retrograde", False)

        # Get navamsa sign if available
        navamsa = data.get("d9_sign_num", int((longitude % 30) / 3.33) + 1)

        # 1. Sthana Bala
        sthana = compute_sthana_bala(planet, longitude, house, dignity, navamsa)

        # 2. Dig Bala
        dig = compute_dig_bala(planet, house)

        # 3. Kala Bala
        kala = compute_kala_bala(
            planet=planet,
            is_day_birth=is_day_birth,
            moon_phase_day=moon_phase_day,
            hour_of_day=hour_of_day,
            weekday=weekday
        )

        # 4. Cheshta Bala
        cheshta = compute_cheshta_bala(planet, is_retrograde)

        # 5. Naisargika Bala
        naisargika = compute_naisargika_bala(planet)

        # 6. Drig Bala (simplified - would need aspect calculations)
        drig = 0  # Placeholder - requires full aspect analysis

        # Total in Virupas
        total_virupas = (
            sthana["total"] + dig + kala["total"] +
            cheshta + naisargika + drig
        )

        # Convert to Rupas
        total_rupas = total_virupas / 60

        # Check if adequate
        minimum_rupas = SHADBALA_MINIMUM_RUPAS.get(planet, 5.0)
        is_adequate = total_rupas >= minimum_rupas

        # Calculate ratio (planet strength / minimum required)
        strength_ratio = total_rupas / minimum_rupas

        shadbala[planet] = {
            "sthana_bala": sthana,
            "dig_bala": round(dig, 2),
            "kala_bala": kala,
            "cheshta_bala": round(cheshta, 2),
            "naisargika_bala": round(naisargika, 2),
            "drig_bala": round(drig, 2),
            "total_virupas": round(total_virupas, 2),
            "total_rupas": round(total_rupas, 2),
            "minimum_rupas": minimum_rupas,
            "is_adequate": is_adequate,
            "strength_ratio": round(strength_ratio, 2),
            "strength_category": _get_strength_category(strength_ratio)
        }

    # Summary
    adequate_count = sum(1 for p in shadbala.values() if p.get("is_adequate", False))
    strongest = max(shadbala.items(), key=lambda x: x[1]["total_rupas"])
    weakest = min(shadbala.items(), key=lambda x: x[1]["total_rupas"])

    return {
        "planets": shadbala,
        "summary": {
            "adequate_planets": adequate_count,
            "total_planets": len(shadbala),
            "strongest_planet": {
                "planet": strongest[0],
                "rupas": strongest[1]["total_rupas"]
            },
            "weakest_planet": {
                "planet": weakest[0],
                "rupas": weakest[1]["total_rupas"]
            },
            "overall_assessment": _get_overall_assessment(shadbala)
        }
    }


def _get_strength_category(ratio: float) -> str:
    """Categorize planet strength based on ratio to minimum."""
    if ratio >= 1.5:
        return "very_strong"
    elif ratio >= 1.2:
        return "strong"
    elif ratio >= 1.0:
        return "adequate"
    elif ratio >= 0.8:
        return "weak"
    else:
        return "very_weak"


def _get_overall_assessment(shadbala: Dict) -> str:
    """Generate overall Shadbala assessment."""
    adequate = sum(1 for p in shadbala.values() if p.get("is_adequate", False))
    total = len(shadbala)

    if adequate >= 6:
        return "excellent"
    elif adequate >= 4:
        return "good"
    elif adequate >= 2:
        return "average"
    else:
        return "weak"


def get_shadbala_for_timing(
    shadbala: Dict,
    topic_houses: List[int],
    planet_significations: Dict[str, List[int]]
) -> Dict:
    """
    Extract Shadbala data relevant for timing analysis.

    Args:
        shadbala: Full Shadbala from compute_full_shadbala()
        topic_houses: Houses relevant to the topic
        planet_significations: Which planets signify which houses

    Returns:
        Dict with relevant planet strengths and modifiers
    """
    relevant_planets = set()

    for planet, houses in planet_significations.items():
        if any(h in houses for h in topic_houses):
            relevant_planets.add(planet)

    result = {"planets": {}, "overall_modifier": 1.0}
    total_ratio = 0

    for planet in relevant_planets:
        if planet in shadbala.get("planets", {}):
            data = shadbala["planets"][planet]
            result["planets"][planet] = {
                "rupas": data["total_rupas"],
                "adequate": data["is_adequate"],
                "ratio": data["strength_ratio"],
                "category": data["strength_category"]
            }
            total_ratio += data["strength_ratio"]

    if result["planets"]:
        avg_ratio = total_ratio / len(result["planets"])
        # Convert ratio to modifier (0.7 - 1.3 range)
        result["overall_modifier"] = 0.7 + (avg_ratio - 0.5) * 0.6
        result["overall_modifier"] = max(0.7, min(1.3, result["overall_modifier"]))

    return result
