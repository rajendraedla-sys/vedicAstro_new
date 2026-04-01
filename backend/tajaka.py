"""
Tajaka Annual Chart (Varshaphala) Computation Module

Implements the Tajaka system for annual predictions based on Solar Return.
This system computes the chart for the exact moment the Sun returns to
its natal position each year (Solar Return / Varshaphala).

Key components:
- Solar Return Chart
- Muntha (Progressed Ascendant)
- Sahams (Arabic Parts)
- Tajaka Yogas
- Year Lord and aspects
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime
import math


# Tajaka Yogas - combinations specific to annual charts
TAJAKA_YOGAS = {
    "ikkabal": {
        "name": "Ikkabal Yoga",
        "formation": "Benefic in angles (1, 4, 7, 10) from Year Lord",
        "effect": "Success, recognition, and fulfillment in the year",
        "strength": "strong"
    },
    "induvara": {
        "name": "Induvara Yoga",
        "formation": "Benefics in 2, 5, 8, 11 from Year Lord",
        "effect": "Good fortune, wealth, and overall prosperity",
        "strength": "strong"
    },
    "ithasala": {
        "name": "Ithasala Yoga",
        "formation": "Faster planet approaches slower planet within orb",
        "effect": "Events will materialize, desires fulfilled",
        "strength": "strong"
    },
    "ishrafa": {
        "name": "Ishrafa Yoga",
        "formation": "Faster planet separates from slower planet",
        "effect": "Events will NOT materialize, matters remain incomplete",
        "strength": "weak"
    },
    "nakta": {
        "name": "Nakta Yoga",
        "formation": "Third planet transfers light between two separating planets",
        "effect": "Matters materialize through intermediary",
        "strength": "moderate"
    },
    "yamaya": {
        "name": "Yamaya Yoga",
        "formation": "Third planet transfers light between two applying planets",
        "effect": "Mixed results, intermediary delays outcome",
        "strength": "moderate"
    },
    "manaoo": {
        "name": "Manaoo Yoga",
        "formation": "Planet cannot perfect aspect due to retrograde",
        "effect": "Desires abandoned, events don't materialize",
        "strength": "weak"
    },
    "kamboola": {
        "name": "Kamboola Yoga",
        "formation": "Moon applies to Year Lord within 12 degrees",
        "effect": "Excellent results, wishes fulfilled through Moon's help",
        "strength": "strong"
    },
    "gairi_kamboola": {
        "name": "Gairi Kamboola Yoga",
        "formation": "Moon separates from Year Lord",
        "effect": "Moderate success with delays",
        "strength": "moderate"
    },
    "khalasara": {
        "name": "Khalasara Yoga",
        "formation": "Moon combust or weak, applies to Year Lord",
        "effect": "Results come with difficulties",
        "strength": "weak"
    },
    "radda": {
        "name": "Radda Yoga",
        "formation": "Significator retrograde, cannot perfect application",
        "effect": "Failure, obstacles, rejection",
        "strength": "weak"
    },
    "duphali_kuttha": {
        "name": "Duphali Kuttha Yoga",
        "formation": "Malefics in 6, 8, 12 from Year Lord",
        "effect": "Obstacles overcome, enemies defeated after struggle",
        "strength": "moderate"
    },
    "tambira": {
        "name": "Tambira Yoga",
        "formation": "Sun and Moon in good aspect",
        "effect": "Excellent for authority, government favor",
        "strength": "strong"
    },
    "kuttha": {
        "name": "Kuttha Yoga",
        "formation": "Malefics aspect Year Lord without benefic aspect",
        "effect": "Difficulties and obstacles during the year",
        "strength": "weak"
    },
    "durphali": {
        "name": "Durphali Yoga",
        "formation": "Year Lord hemmed between malefics",
        "effect": "Troubles, health issues, failures",
        "strength": "weak"
    }
}

# Sahams (Arabic Parts) used in Tajaka
SAHAMS = {
    "punya": {
        "name": "Punya Saham (Fortune)",
        "formula": "Ascendant + Moon - Sun",
        "signification": "General fortune and luck during the year"
    },
    "vidya": {
        "name": "Vidya Saham (Education)",
        "formula": "Jupiter + Moon - Sun (day) / Jupiter + Sun - Moon (night)",
        "signification": "Education, learning, and intellectual pursuits"
    },
    "yashas": {
        "name": "Yashas Saham (Fame)",
        "formula": "Ascendant + Jupiter - Sun",
        "signification": "Fame, reputation, and public recognition"
    },
    "mitra": {
        "name": "Mitra Saham (Friends)",
        "formula": "Ascendant + Moon - Mercury",
        "signification": "Friendships and beneficial associations"
    },
    "gaurava": {
        "name": "Gaurava Saham (Honor)",
        "formula": "Ascendant + Jupiter - Moon",
        "signification": "Honor, respect, and dignified position"
    },
    "pitri": {
        "name": "Pitri Saham (Father)",
        "formula": "Ascendant + Saturn - Sun",
        "signification": "Father's wellbeing and relationship"
    },
    "matri": {
        "name": "Matri Saham (Mother)",
        "formula": "Ascendant + Moon - Saturn (day) / Ascendant + Saturn - Moon (night)",
        "signification": "Mother's wellbeing and relationship"
    },
    "bandhu": {
        "name": "Bandhu Saham (Relatives)",
        "formula": "Ascendant + Mars - Saturn",
        "signification": "Relationships with relatives"
    },
    "karma": {
        "name": "Karma Saham (Profession)",
        "formula": "Ascendant + Mars - Sun",
        "signification": "Career and professional success"
    },
    "roga": {
        "name": "Roga Saham (Disease)",
        "formula": "Ascendant + Mars - Saturn",
        "signification": "Health and disease indicators"
    },
    "kali": {
        "name": "Kali Saham (Strife)",
        "formula": "Ascendant + Mars - Jupiter",
        "signification": "Conflicts and discord during the year"
    },
    "vivaha": {
        "name": "Vivaha Saham (Marriage)",
        "formula": "Ascendant + Venus - Saturn",
        "signification": "Marriage prospects during the year"
    },
    "santana": {
        "name": "Santana Saham (Children)",
        "formula": "Ascendant + Jupiter - Saturn (Male) / Ascendant + Jupiter - Moon (Female)",
        "signification": "Children and progeny matters"
    },
    "ayu": {
        "name": "Ayu Saham (Longevity)",
        "formula": "Ascendant + Jupiter - Saturn",
        "signification": "Life force and vitality during the year"
    },
    "paradesh": {
        "name": "Paradesh Saham (Foreign Travel)",
        "formula": "Ascendant + Mars - Saturn",
        "signification": "Foreign travel and journeys"
    }
}

# Year Lords (Varshesha) by weekday of birthday
WEEKDAY_YEAR_LORDS = {
    0: "Sun",      # Sunday
    1: "Moon",     # Monday
    2: "Mars",     # Tuesday
    3: "Mercury",  # Wednesday
    4: "Jupiter",  # Thursday
    5: "Venus",    # Friday
    6: "Saturn"    # Saturday
}

# Pancha-vargiya bala (five-fold strength) for Tajaka
PANCHA_VARGIYA_POSITIONS = {
    "own_sign": 1.5,
    "exalted": 2.0,
    "moolatrikona": 1.5,
    "friend_sign": 1.0,
    "neutral_sign": 0.75,
    "enemy_sign": 0.5,
    "debilitated": 0.25
}


def normalize_degree(degree: float) -> float:
    """Normalize degree to 0-360 range."""
    return degree % 360


def degree_to_sign(degree: float) -> Tuple[str, float]:
    """Convert absolute degree to sign and degree within sign."""
    signs = [
        "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
        "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    degree = normalize_degree(degree)
    sign_index = int(degree // 30)
    degree_in_sign = degree % 30
    return signs[sign_index], degree_in_sign


def compute_muntha(natal_ascendant_sign_num: int, current_year_age: int) -> Dict:
    """
    Compute Muntha (Progressed Ascendant) for Varshaphala.

    Muntha progresses one sign per year from the natal Ascendant.
    It's a sensitive point indicating the focus area for the year.

    Args:
        natal_ascendant_sign_num: Sign number (1-12) of natal Ascendant
        current_year_age: Current running year (age)

    Returns:
        Dict with Muntha position and interpretation
    """
    signs = [
        "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
        "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]

    # Muntha is at natal Asc for 1st year, progresses 1 sign per year
    muntha_sign_num = ((natal_ascendant_sign_num - 1 + current_year_age - 1) % 12) + 1
    muntha_sign = signs[muntha_sign_num - 1]

    # Muntha house from Varsha Lagna
    muntha_house = muntha_sign_num  # Simplified - actual depends on Varsha Lagna

    # Interpretation based on house
    house_interpretations = {
        1: "Excellent year for self, health, and new beginnings",
        2: "Focus on wealth, family, and resources",
        3: "Year of courage, siblings, short travels, communications",
        4: "Domestic matters, property, mother, emotional security",
        5: "Children, romance, creativity, speculation, intelligence",
        6: "Health vigilance needed, competition, service, enemies",
        7: "Partnerships, marriage, business deals, legal matters",
        8: "Transformation, inheritance, sudden changes, occult",
        9: "Fortune, higher learning, spirituality, long travels, father",
        10: "Career peak, public recognition, professional achievements",
        11: "Gains, fulfillment of desires, elder siblings, social networks",
        12: "Expenses, isolation, foreign residence, spiritual liberation"
    }

    return {
        "muntha_sign": muntha_sign,
        "muntha_sign_num": muntha_sign_num,
        "muntha_house": muntha_house,
        "interpretation": house_interpretations.get(muntha_house, ""),
        "note": "Muntha position is a key indicator of the year's theme"
    }


def compute_year_lord(birthday_weekday: int, varsha_planets: Dict) -> Dict:
    """
    Compute the Year Lord (Varshesha) for the annual chart.

    The Year Lord is determined by the weekday of the solar return.

    Args:
        birthday_weekday: Weekday of birthday (0=Sunday, 6=Saturday)
        varsha_planets: Planetary positions in the Varshaphala chart

    Returns:
        Dict with Year Lord details
    """
    year_lord = WEEKDAY_YEAR_LORDS.get(birthday_weekday, "Sun")

    # Get Year Lord's position from Varshaphala chart
    year_lord_data = varsha_planets.get(year_lord, {})

    strength_indicators = []
    if year_lord_data:
        sign = year_lord_data.get("sign", "")
        house = year_lord_data.get("house", 0)

        # Assess strength based on house position
        if house in [1, 4, 7, 10]:
            strength_indicators.append("Angular - strong position")
        elif house in [2, 5, 8, 11]:
            strength_indicators.append("Succedent - moderate position")
        elif house in [3, 6, 9, 12]:
            strength_indicators.append("Cadent - needs support")

        if house in [6, 8, 12]:
            strength_indicators.append("In dusthana - challenges indicated")

    return {
        "year_lord": year_lord,
        "position": year_lord_data,
        "strength_indicators": strength_indicators,
        "interpretation": f"Year ruled by {year_lord} - themes of {get_planet_themes(year_lord)}"
    }


def get_planet_themes(planet: str) -> str:
    """Get thematic keywords for a planet as Year Lord."""
    themes = {
        "Sun": "authority, recognition, health, government",
        "Moon": "emotions, public life, travel, mother",
        "Mars": "energy, courage, property, competition",
        "Mercury": "communication, business, education, skills",
        "Jupiter": "wisdom, expansion, fortune, children",
        "Venus": "relationships, arts, luxury, happiness",
        "Saturn": "discipline, hardship, structure, karma"
    }
    return themes.get(planet, "")


def compute_saham(
    name: str,
    ascendant_degree: float,
    planet_degrees: Dict,
    is_day_chart: bool = True
) -> Dict:
    """
    Compute a specific Saham (Arabic Part).

    Args:
        name: Name of the Saham
        ascendant_degree: Degree of Ascendant (0-360)
        planet_degrees: Dict mapping planet names to their degrees
        is_day_chart: True if chart is cast during day

    Returns:
        Dict with Saham position and interpretation
    """
    saham_info = SAHAMS.get(name)
    if not saham_info:
        return {"error": f"Unknown Saham: {name}"}

    # Get required planetary degrees
    sun = planet_degrees.get("Sun", 0)
    moon = planet_degrees.get("Moon", 0)
    jupiter = planet_degrees.get("Jupiter", 0)
    saturn = planet_degrees.get("Saturn", 0)
    mars = planet_degrees.get("Mars", 0)
    mercury = planet_degrees.get("Mercury", 0)
    venus = planet_degrees.get("Venus", 0)

    # Compute Saham based on formula
    saham_degree = 0

    if name == "punya":
        saham_degree = ascendant_degree + moon - sun
    elif name == "vidya":
        if is_day_chart:
            saham_degree = jupiter + moon - sun
        else:
            saham_degree = jupiter + sun - moon
    elif name == "yashas":
        saham_degree = ascendant_degree + jupiter - sun
    elif name == "mitra":
        saham_degree = ascendant_degree + moon - mercury
    elif name == "gaurava":
        saham_degree = ascendant_degree + jupiter - moon
    elif name == "pitri":
        saham_degree = ascendant_degree + saturn - sun
    elif name == "matri":
        if is_day_chart:
            saham_degree = ascendant_degree + moon - saturn
        else:
            saham_degree = ascendant_degree + saturn - moon
    elif name == "bandhu":
        saham_degree = ascendant_degree + mars - saturn
    elif name == "karma":
        saham_degree = ascendant_degree + mars - sun
    elif name == "roga":
        saham_degree = ascendant_degree + mars - saturn
    elif name == "kali":
        saham_degree = ascendant_degree + mars - jupiter
    elif name == "vivaha":
        saham_degree = ascendant_degree + venus - saturn
    elif name == "santana":
        # Simplified - actual varies by gender
        saham_degree = ascendant_degree + jupiter - saturn
    elif name == "ayu":
        saham_degree = ascendant_degree + jupiter - saturn
    elif name == "paradesh":
        saham_degree = ascendant_degree + mars - saturn

    saham_degree = normalize_degree(saham_degree)
    sign, degree_in_sign = degree_to_sign(saham_degree)

    return {
        "name": saham_info["name"],
        "degree": round(saham_degree, 2),
        "sign": sign,
        "degree_in_sign": round(degree_in_sign, 2),
        "signification": saham_info["signification"],
        "formula": saham_info["formula"]
    }


def compute_all_sahams(
    ascendant_degree: float,
    planet_degrees: Dict,
    is_day_chart: bool = True
) -> Dict:
    """
    Compute all Sahams for the annual chart.

    Args:
        ascendant_degree: Degree of Varsha Lagna
        planet_degrees: Dict mapping planet names to their degrees
        is_day_chart: True if chart is cast during day

    Returns:
        Dict with all Sahams computed
    """
    sahams = {}
    for name in SAHAMS.keys():
        sahams[name] = compute_saham(name, ascendant_degree, planet_degrees, is_day_chart)
    return sahams


def check_ithasala_yoga(
    planet1: str,
    planet2: str,
    planet1_data: Dict,
    planet2_data: Dict,
    orb: float = 12.0
) -> Dict:
    """
    Check for Ithasala Yoga (applying aspect) between two planets.

    Ithasala occurs when a faster planet applies to a slower planet
    within the specified orb. This indicates that the matter will materialize.

    Args:
        planet1: First planet name
        planet2: Second planet name
        planet1_data: Position data for planet1
        planet2_data: Position data for planet2
        orb: Orb of influence in degrees

    Returns:
        Dict with Ithasala analysis
    """
    # Planet speeds (average degrees per day)
    speeds = {
        "Moon": 13.0, "Mercury": 1.5, "Venus": 1.2, "Sun": 1.0,
        "Mars": 0.5, "Jupiter": 0.08, "Saturn": 0.03,
        "Rahu": -0.053, "Ketu": -0.053
    }

    speed1 = speeds.get(planet1, 0)
    speed2 = speeds.get(planet2, 0)

    deg1 = planet1_data.get("longitude", 0)
    deg2 = planet2_data.get("longitude", 0)

    is_retrograde1 = planet1_data.get("retrograde", False)
    is_retrograde2 = planet2_data.get("retrograde", False)

    if is_retrograde1:
        speed1 = -abs(speed1)
    if is_retrograde2:
        speed2 = -abs(speed2)

    # Determine faster and slower planet
    if abs(speed1) > abs(speed2):
        faster, slower = planet1, planet2
        faster_deg, slower_deg = deg1, deg2
        faster_speed = speed1
    else:
        faster, slower = planet2, planet1
        faster_deg, slower_deg = deg2, deg1
        faster_speed = speed2

    # Calculate separation
    separation = (slower_deg - faster_deg) % 360
    if separation > 180:
        separation = 360 - separation

    # Check if applying or separating
    is_applying = faster_speed > 0 and faster_deg < slower_deg
    is_within_orb = separation <= orb

    if is_applying and is_within_orb:
        yoga_type = "ithasala"
        effect = "Matter will materialize, success indicated"
    elif not is_applying and is_within_orb:
        yoga_type = "ishrafa"
        effect = "Matter separating, opportunity may be lost"
    else:
        yoga_type = "none"
        effect = "No significant aspect connection"

    return {
        "yoga": yoga_type,
        "planets": [faster, slower],
        "faster_planet": faster,
        "slower_planet": slower,
        "separation": round(separation, 2),
        "is_applying": is_applying,
        "is_within_orb": is_within_orb,
        "effect": effect
    }


def compute_tajaka_yogas(varsha_planets: Dict, year_lord: str) -> List[Dict]:
    """
    Compute Tajaka Yogas present in the Varshaphala chart.

    Args:
        varsha_planets: Planetary positions in Varshaphala chart
        year_lord: The Year Lord planet

    Returns:
        List of active Tajaka Yogas
    """
    yogas = []
    benefics = ["Jupiter", "Venus", "Mercury", "Moon"]
    malefics = ["Saturn", "Mars", "Rahu", "Ketu"]

    year_lord_data = varsha_planets.get(year_lord, {})
    year_lord_house = year_lord_data.get("house", 0)

    # Check Ikkabal Yoga - benefics in angles from Year Lord
    angular_houses = [(year_lord_house + offset - 1) % 12 + 1 for offset in [0, 3, 6, 9]]
    angular_benefics = []
    for planet in benefics:
        pdata = varsha_planets.get(planet, {})
        if pdata.get("house") in angular_houses:
            angular_benefics.append(planet)

    if angular_benefics:
        yogas.append({
            "yoga": "Ikkabal Yoga",
            "planets": angular_benefics,
            "description": f"Benefics {angular_benefics} in angles from Year Lord",
            "effect": TAJAKA_YOGAS["ikkabal"]["effect"],
            "strength": "strong"
        })

    # Check Induvara Yoga - benefics in 2, 5, 8, 11 from Year Lord
    succedent_houses = [(year_lord_house + offset - 1) % 12 + 1 for offset in [1, 4, 7, 10]]
    succedent_benefics = []
    for planet in benefics:
        pdata = varsha_planets.get(planet, {})
        if pdata.get("house") in succedent_houses:
            succedent_benefics.append(planet)

    if succedent_benefics:
        yogas.append({
            "yoga": "Induvara Yoga",
            "planets": succedent_benefics,
            "description": f"Benefics {succedent_benefics} in 2/5/8/11 from Year Lord",
            "effect": TAJAKA_YOGAS["induvara"]["effect"],
            "strength": "strong"
        })

    # Check Kamboola Yoga - Moon applies to Year Lord
    moon_data = varsha_planets.get("Moon", {})
    moon_deg = moon_data.get("longitude", 0)
    year_lord_deg = year_lord_data.get("longitude", 0)

    separation = abs(moon_deg - year_lord_deg)
    if separation > 180:
        separation = 360 - separation

    if separation <= 12:
        if moon_deg < year_lord_deg:  # Moon applying
            yogas.append({
                "yoga": "Kamboola Yoga",
                "planets": ["Moon", year_lord],
                "description": f"Moon applies to Year Lord {year_lord}",
                "effect": TAJAKA_YOGAS["kamboola"]["effect"],
                "strength": "strong"
            })
        else:  # Moon separating
            yogas.append({
                "yoga": "Gairi Kamboola Yoga",
                "planets": ["Moon", year_lord],
                "description": f"Moon separates from Year Lord {year_lord}",
                "effect": TAJAKA_YOGAS["gairi_kamboola"]["effect"],
                "strength": "moderate"
            })

    # Check Kuttha Yoga - malefics aspect Year Lord without benefic aspect
    malefic_aspecting = []
    benefic_aspecting = []

    for planet, pdata in varsha_planets.items():
        if planet == year_lord:
            continue
        phouse = pdata.get("house", 0)
        # Simplified aspect check (7th house)
        aspects_year_lord = abs(phouse - year_lord_house) == 6

        if aspects_year_lord:
            if planet in malefics:
                malefic_aspecting.append(planet)
            elif planet in benefics:
                benefic_aspecting.append(planet)

    if malefic_aspecting and not benefic_aspecting:
        yogas.append({
            "yoga": "Kuttha Yoga",
            "planets": malefic_aspecting,
            "description": f"Malefics {malefic_aspecting} aspect Year Lord without benefic relief",
            "effect": TAJAKA_YOGAS["kuttha"]["effect"],
            "strength": "weak"
        })

    # Check Duphali Kuttha - malefics in 6, 8, 12 from Year Lord
    dusthana_houses = [(year_lord_house + offset - 1) % 12 + 1 for offset in [5, 7, 11]]
    dusthana_malefics = []
    for planet in malefics:
        pdata = varsha_planets.get(planet, {})
        if pdata.get("house") in dusthana_houses:
            dusthana_malefics.append(planet)

    if dusthana_malefics:
        yogas.append({
            "yoga": "Duphali Kuttha Yoga",
            "planets": dusthana_malefics,
            "description": f"Malefics {dusthana_malefics} in 6/8/12 from Year Lord",
            "effect": TAJAKA_YOGAS["duphali_kuttha"]["effect"],
            "strength": "moderate"
        })

    return yogas


def compute_varshaphala(
    natal_sun_degree: float,
    birth_date: datetime,
    current_year: int,
    natal_ascendant_sign_num: int,
    varsha_planets: Dict,
    varsha_ascendant_degree: float,
    birthday_weekday: int,
    is_day_chart: bool = True
) -> Dict:
    """
    Compute complete Varshaphala (Annual Chart) analysis.

    Args:
        natal_sun_degree: Exact degree of natal Sun
        birth_date: Date of birth
        current_year: Year for which Varshaphala is computed
        natal_ascendant_sign_num: Sign number of natal Ascendant
        varsha_planets: Planetary positions at Solar Return moment
        varsha_ascendant_degree: Ascendant degree at Solar Return
        birthday_weekday: Weekday of Solar Return
        is_day_chart: True if Solar Return occurs during day

    Returns:
        Dict with complete Varshaphala analysis
    """
    # Calculate current running year (age)
    current_year_age = current_year - birth_date.year

    # Compute Muntha
    muntha = compute_muntha(natal_ascendant_sign_num, current_year_age)

    # Compute Year Lord
    year_lord_analysis = compute_year_lord(birthday_weekday, varsha_planets)
    year_lord = year_lord_analysis["year_lord"]

    # Compute Sahams
    planet_degrees = {
        planet: data.get("longitude", 0)
        for planet, data in varsha_planets.items()
    }
    sahams = compute_all_sahams(varsha_ascendant_degree, planet_degrees, is_day_chart)

    # Compute Tajaka Yogas
    tajaka_yogas = compute_tajaka_yogas(varsha_planets, year_lord)

    # Compute key Ithasala combinations
    ithasala_combinations = []
    main_planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    for i, p1 in enumerate(main_planets):
        for p2 in main_planets[i+1:]:
            if p1 in varsha_planets and p2 in varsha_planets:
                result = check_ithasala_yoga(
                    p1, p2,
                    varsha_planets[p1],
                    varsha_planets[p2]
                )
                if result["yoga"] != "none":
                    ithasala_combinations.append(result)

    # Overall assessment
    strong_yogas = sum(1 for y in tajaka_yogas if y.get("strength") == "strong")
    weak_yogas = sum(1 for y in tajaka_yogas if y.get("strength") == "weak")

    if strong_yogas > weak_yogas:
        overall = "favorable"
        description = "Strong Tajaka yogas indicate a positive year"
    elif weak_yogas > strong_yogas:
        overall = "challenging"
        description = "Challenging yogas indicate obstacles during the year"
    else:
        overall = "mixed"
        description = "Mixed influences throughout the year"

    return {
        "year": current_year,
        "running_year_age": current_year_age,
        "muntha": muntha,
        "year_lord": year_lord_analysis,
        "varsha_lagna": {
            "degree": round(varsha_ascendant_degree, 2),
            "sign": degree_to_sign(varsha_ascendant_degree)[0]
        },
        "sahams": sahams,
        "tajaka_yogas": tajaka_yogas,
        "ithasala_combinations": ithasala_combinations,
        "summary": {
            "overall_assessment": overall,
            "description": description,
            "strong_yogas_count": strong_yogas,
            "weak_yogas_count": weak_yogas,
            "key_focus": muntha["interpretation"]
        }
    }


def get_varshaphala_summary(varshaphala: Dict) -> str:
    """
    Generate a summary of Varshaphala for agent context.

    Args:
        varshaphala: Computed Varshaphala results

    Returns:
        Summary string for agent prompts
    """
    parts = []

    year_lord = varshaphala.get("year_lord", {}).get("year_lord", "")
    parts.append(f"Year Lord: {year_lord}")

    muntha = varshaphala.get("muntha", {})
    parts.append(f"Muntha in {muntha.get('muntha_sign', '')} (house {muntha.get('muntha_house', '')})")

    summary = varshaphala.get("summary", {})
    parts.append(f"Overall: {summary.get('overall_assessment', 'mixed')}")

    strong = len([y for y in varshaphala.get("tajaka_yogas", []) if y.get("strength") == "strong"])
    if strong:
        parts.append(f"{strong} strong yogas active")

    return "; ".join(parts)
