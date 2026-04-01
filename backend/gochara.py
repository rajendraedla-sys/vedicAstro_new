"""
Gochara (Transits) Computation Module

Implements Vedic transit analysis FROM THE MOON SIGN (not Lagna).
This is a critical distinction in Vedic astrology - all transit effects
are judged from the natal Moon position.
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta


# Favorable houses for each planet's transit (from Moon sign)
# Based on classical texts (Brihat Parashara Hora Shastra, Phaladeepika)
GOCHARA_FAVORABLE = {
    "Sun": [3, 6, 10, 11],      # Good in upachaya houses
    "Moon": [1, 3, 6, 7, 10, 11],
    "Mars": [3, 6, 11],         # Malefic - good in 3, 6, 11
    "Mercury": [2, 4, 6, 8, 10, 11],
    "Jupiter": [2, 5, 7, 9, 11],  # Benefic - good in trines, 2, 7, 11
    "Venus": [1, 2, 3, 4, 5, 8, 9, 11, 12],
    "Saturn": [3, 6, 11],       # Malefic - good only in 3, 6, 11
    "Rahu": [3, 6, 10, 11],     # Treated as malefic
    "Ketu": [3, 6, 11]          # Treated as malefic
}

# Unfavorable houses for each planet's transit (from Moon sign)
GOCHARA_UNFAVORABLE = {
    "Sun": [1, 2, 4, 5, 7, 8, 9, 12],
    "Moon": [2, 4, 5, 8, 9, 12],
    "Mars": [1, 2, 4, 5, 7, 8, 9, 10, 12],
    "Mercury": [1, 3, 5, 7, 9, 12],
    "Jupiter": [1, 3, 4, 6, 8, 10, 12],
    "Venus": [6, 7, 10],
    "Saturn": [1, 2, 4, 5, 7, 8, 9, 10, 12],
    "Rahu": [1, 2, 4, 5, 7, 8, 9, 12],
    "Ketu": [1, 2, 4, 5, 7, 8, 9, 10, 12]
}

# Vedanga jyotisha transit results - detailed effects
TRANSIT_EFFECTS = {
    "Sun": {
        1: "Health issues, low vitality, ego challenges",
        2: "Financial stress, family tensions, speech problems",
        3: "Victory, courage, success over enemies",
        4: "Mental unrest, vehicle problems, domestic issues",
        5: "Children concerns, investment losses, mental worry",
        6: "Victory over enemies, health improvement, success",
        7: "Travel, relationship stress, fatigue",
        8: "Obstacles, fear, health issues, unexpected events",
        9: "Obstacles in fortune, father's health, pilgrimage",
        10: "Career success, recognition, professional gains",
        11: "Gains, income increase, fulfillment of desires",
        12: "Expenses, foreign travel, isolation, eye problems"
    },
    "Moon": {
        1: "Good food, comforts, pleasant experiences",
        2: "Financial obstacles, speech issues",
        3: "Success, gains, good relations",
        4: "Mental worry, fear, suspicion",
        5: "Worry about children, mental unease",
        6: "Health concerns, digestive issues",
        7: "Good fortune, happiness, gains",
        8: "Health problems, obstacles",
        9: "Stomach issues, mental unrest",
        10: "Success, achievement of goals",
        11: "Gains, happiness, celebrations",
        12: "Expenses, eye problems, sleep issues"
    },
    "Mars": {
        1: "Accidents, fever, conflicts, blood issues",
        2: "Financial loss, family disputes, eye problems",
        3: "Victory, courage, success in competition",
        4: "Health issues, accidents, property problems",
        5: "Children issues, stomach problems, enemies",
        6: "Victory over enemies, health improvement",
        7: "Marital discord, fever, travel problems",
        8: "Accidents, surgery, blood disorders, death-like experiences",
        9: "Obstacles, father issues, legal problems",
        10: "Career conflicts, authority clashes",
        11: "Gains, success, fulfillment of desires",
        12: "Expenses, hospitalization, foreign troubles"
    },
    "Jupiter": {
        1: "Expenses, displacement, obstacles",
        2: "Wealth gains, good speech, family happiness",
        3: "Displacement, obstacles in initiatives",
        4: "Relatives' troubles, mental unrest",
        5: "Children's success, intelligence, gains",
        6: "Enemies, health issues, obstacles",
        7: "Good fortune, marriage, travel, gains",
        8: "Difficulties, health issues, obstacles",
        9: "Great fortune, spiritual growth, father's blessings",
        10: "Career obstacles, demotion possible",
        11: "Massive gains, success, wish fulfillment",
        12: "Expenses, but spiritual growth possible"
    },
    "Venus": {
        1: "Comforts, luxuries, good health",
        2: "Wealth, family happiness, good food",
        3: "Success, gains, good relations",
        4: "Happiness, vehicles, comforts at home",
        5: "Romance, children's happiness, creativity",
        6: "Conflicts with women, health issues",
        7: "Relationship stress, but eventual gains",
        8: "Wealth gains, unexpected benefits",
        9: "Fortune, spiritual pleasures, pilgrimages",
        10: "Mixed results, some obstacles",
        11: "Excellent gains, luxury, celebrations",
        12: "Comforts, pleasures, but expenses"
    },
    "Saturn": {
        1: "Health issues, sorrow, displacement (Sade-Sati peak)",
        2: "Financial loss, family troubles (Sade-Sati ending)",
        3: "Victory, gains, courage, success",
        4: "Mental worry, domestic problems, vehicle issues",
        5: "Children issues, investment losses, mental stress",
        6: "Victory over enemies, health improvement",
        7: "Travel, relationship problems, business issues",
        8: "Chronic health issues, obstacles, fear",
        9: "Obstacles, father's health, legal issues",
        10: "Career challenges, hard work required",
        11: "Gains after effort, success, income increase",
        12: "Expenses, imprisonment, hospitalization (Sade-Sati start)"
    },
    "Rahu": {
        1: "Health issues, fear, accidents",
        2: "Financial loss, family discord",
        3: "Success, gains, victory",
        4: "Mental stress, property issues",
        5: "Children concerns, investment losses",
        6: "Victory over enemies",
        7: "Relationship stress, foreign connections",
        8: "Health issues, unexpected events",
        9: "Spiritual confusion, father issues",
        10: "Career success but through unconventional means",
        11: "Excellent gains, wishes fulfilled",
        12: "Expenses, foreign connections, isolation"
    },
    "Ketu": {
        1: "Health issues, spiritual awakening",
        2: "Speech problems, family issues",
        3: "Success after struggle",
        4: "Mental unrest, property issues",
        5: "Children concerns, past karma",
        6: "Victory over enemies, but health vigilance",
        7: "Relationship detachment",
        8: "Transformation, spiritual growth, health issues",
        9: "Spiritual progress, but worldly obstacles",
        10: "Career changes, unconventional path",
        11: "Gains through spiritual means",
        12: "Liberation, expenses, foreign residence"
    }
}

# Sade-Sati phases
SADE_SATI_PHASES = {
    "rising": {
        "houses": [12],
        "duration_years": 2.5,
        "description": "First phase - Saturn enters 12th from Moon",
        "effects": "Expenses increase, sleep disturbances, loss of peace of mind, "
                   "changes in residence possible. This is the beginning of the 7.5 year cycle."
    },
    "peak": {
        "houses": [1],
        "duration_years": 2.5,
        "description": "Second phase - Saturn transits over natal Moon",
        "effects": "Most intense phase. Health issues, mental stress, career challenges, "
                   "relationship strain. Major life transformations. Karmic lessons intensify."
    },
    "setting": {
        "houses": [2],
        "duration_years": 2.5,
        "description": "Third phase - Saturn enters 2nd from Moon",
        "effects": "Financial challenges, family issues, speech/communication problems. "
                   "Relief begins as Saturn moves away from Moon."
    }
}

# Approximate days for each planet to transit one sign
TRANSIT_DURATION_DAYS = {
    "Sun": 30,
    "Moon": 2.25,
    "Mars": 45,
    "Mercury": 25,  # Average, varies due to retrograde
    "Jupiter": 365,  # ~1 year per sign
    "Venus": 28,     # Average, varies due to retrograde
    "Saturn": 912,   # ~2.5 years per sign
    "Rahu": 548,     # ~18 months per sign (always retrograde)
    "Ketu": 548      # ~18 months per sign (always retrograde)
}

# Vedha points - obstructing points for favorable transits
VEDHA_POINTS = {
    "Sun": {3: 9, 6: 12, 10: 4, 11: 5},  # Sun in 3 is vedha'd by planet in 9
    "Moon": {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8},
    "Mars": {3: 12, 6: 9, 11: 5},
    "Mercury": {2: 5, 4: 3, 6: 9, 8: 1, 10: 8, 11: 12},
    "Jupiter": {2: 12, 5: 4, 7: 3, 9: 10, 11: 8},
    "Venus": {1: 8, 2: 7, 3: 1, 4: 10, 5: 9, 8: 5, 9: 11, 11: 6, 12: 3},
    "Saturn": {3: 12, 6: 9, 11: 5}
}


def compute_house_from_moon(planet_sign_num: int, moon_sign_num: int) -> int:
    """
    Compute which house a planet occupies from Moon sign.

    Args:
        planet_sign_num: Sign number (1-12) where the planet is
        moon_sign_num: Sign number (1-12) of natal Moon

    Returns:
        House number (1-12) from Moon
    """
    house = (planet_sign_num - moon_sign_num) % 12 + 1
    return house


def get_sign_number(sign_name: str) -> int:
    """Convert sign name to number (1-12)."""
    signs = [
        "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
        "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    try:
        return signs.index(sign_name) + 1
    except ValueError:
        return 0


def get_sign_name(sign_num: int) -> str:
    """Convert sign number (1-12) to name."""
    signs = [
        "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
        "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    if 1 <= sign_num <= 12:
        return signs[sign_num - 1]
    return ""


def compute_gochara_from_moon(
    transit_planets: Dict,
    natal_moon_sign: str
) -> Dict:
    """
    Compute transit positions from natal Moon sign.

    This is the core Gochara computation. All effects are judged
    from the Moon sign, not the Ascendant.

    Args:
        transit_planets: Dict of current planetary positions with "sign" key
        natal_moon_sign: The sign where natal Moon is placed

    Returns:
        Dict with transit analysis for each planet
    """
    moon_sign_num = get_sign_number(natal_moon_sign)
    if moon_sign_num == 0:
        return {"error": f"Invalid Moon sign: {natal_moon_sign}"}

    gochara = {}

    for planet, data in transit_planets.items():
        if planet not in GOCHARA_FAVORABLE:
            continue

        transit_sign = data.get("sign", "")
        transit_sign_num = get_sign_number(transit_sign)

        if transit_sign_num == 0:
            continue

        house_from_moon = compute_house_from_moon(transit_sign_num, moon_sign_num)

        is_favorable = house_from_moon in GOCHARA_FAVORABLE.get(planet, [])
        is_unfavorable = house_from_moon in GOCHARA_UNFAVORABLE.get(planet, [])

        effect = TRANSIT_EFFECTS.get(planet, {}).get(house_from_moon, "")

        gochara[planet] = {
            "transit_sign": transit_sign,
            "house_from_moon": house_from_moon,
            "is_favorable": is_favorable,
            "is_unfavorable": is_unfavorable,
            "result": "favorable" if is_favorable else ("unfavorable" if is_unfavorable else "neutral"),
            "effect": effect,
            "transit_degree": data.get("degree", 0),
            "is_retrograde": data.get("retrograde", False)
        }

        # Check for Vedha (obstruction)
        if is_favorable and planet in VEDHA_POINTS:
            vedha_house = VEDHA_POINTS[planet].get(house_from_moon)
            if vedha_house:
                gochara[planet]["vedha_from_house"] = vedha_house
                gochara[planet]["vedha_note"] = f"Benefits reduced if a planet transits house {vedha_house}"

    return gochara


def compute_sade_sati(
    saturn_sign: str,
    natal_moon_sign: str
) -> Dict:
    """
    Compute Sade-Sati (7.5 year Saturn transit) status.

    Sade-Sati occurs when Saturn transits through:
    - 12th house from Moon (Rising phase - 2.5 years)
    - 1st house from Moon (Peak phase - 2.5 years)
    - 2nd house from Moon (Setting phase - 2.5 years)

    Args:
        saturn_sign: Current sign of transiting Saturn
        natal_moon_sign: The sign where natal Moon is placed

    Returns:
        Dict with Sade-Sati analysis
    """
    moon_sign_num = get_sign_number(natal_moon_sign)
    saturn_sign_num = get_sign_number(saturn_sign)

    if moon_sign_num == 0 or saturn_sign_num == 0:
        return {"is_active": False, "error": "Invalid sign provided"}

    saturn_house = compute_house_from_moon(saturn_sign_num, moon_sign_num)

    result = {
        "is_active": False,
        "saturn_sign": saturn_sign,
        "saturn_house_from_moon": saturn_house,
        "phase": None,
        "description": None,
        "effects": None,
        "remedies": []
    }

    if saturn_house == 12:
        result["is_active"] = True
        result["phase"] = "rising"
        phase_data = SADE_SATI_PHASES["rising"]
    elif saturn_house == 1:
        result["is_active"] = True
        result["phase"] = "peak"
        phase_data = SADE_SATI_PHASES["peak"]
    elif saturn_house == 2:
        result["is_active"] = True
        result["phase"] = "setting"
        phase_data = SADE_SATI_PHASES["setting"]
    else:
        result["description"] = "Sade-Sati not active"
        return result

    result["description"] = phase_data["description"]
    result["effects"] = phase_data["effects"]

    # Add general remedies for Sade-Sati
    result["remedies"] = [
        "Worship Lord Hanuman on Saturdays",
        "Recite Shani Stotra or Hanuman Chalisa",
        "Donate black sesame seeds, mustard oil, or iron on Saturdays",
        "Wear blue sapphire (Neelam) after proper consultation",
        "Practice patience and acceptance of karmic lessons",
        "Serve the elderly and underprivileged"
    ]

    return result


def compute_small_panoti(
    saturn_sign: str,
    natal_moon_sign: str
) -> Dict:
    """
    Compute Small Panoti (Dhaiya or Kantaka Shani).

    Saturn transiting 4th or 8th from Moon causes Small Panoti,
    lasting 2.5 years each.

    Args:
        saturn_sign: Current sign of transiting Saturn
        natal_moon_sign: The sign where natal Moon is placed

    Returns:
        Dict with Small Panoti analysis
    """
    moon_sign_num = get_sign_number(natal_moon_sign)
    saturn_sign_num = get_sign_number(saturn_sign)

    if moon_sign_num == 0 or saturn_sign_num == 0:
        return {"is_active": False}

    saturn_house = compute_house_from_moon(saturn_sign_num, moon_sign_num)

    result = {
        "is_active": False,
        "saturn_house_from_moon": saturn_house,
        "type": None,
        "effects": None
    }

    if saturn_house == 4:
        result["is_active"] = True
        result["type"] = "Kantaka Shani (4th house)"
        result["effects"] = (
            "Mental unrest, domestic problems, health issues related to chest, "
            "vehicle troubles, property matters. May affect mother's health."
        )
    elif saturn_house == 8:
        result["is_active"] = True
        result["type"] = "Ashtama Shani (8th house)"
        result["effects"] = (
            "Obstacles, chronic health issues, accidents possible, "
            "hidden enemies active, transformation through difficulties. "
            "Most challenging of the Small Panoti positions."
        )

    return result


def compute_jupiter_transit(
    jupiter_sign: str,
    natal_moon_sign: str
) -> Dict:
    """
    Analyze Jupiter's transit effects from Moon.

    Jupiter transits are generally favorable in 2, 5, 7, 9, 11 from Moon.

    Args:
        jupiter_sign: Current sign of transiting Jupiter
        natal_moon_sign: The sign where natal Moon is placed

    Returns:
        Dict with Jupiter transit analysis
    """
    moon_sign_num = get_sign_number(natal_moon_sign)
    jupiter_sign_num = get_sign_number(jupiter_sign)

    if moon_sign_num == 0 or jupiter_sign_num == 0:
        return {"error": "Invalid sign provided"}

    jupiter_house = compute_house_from_moon(jupiter_sign_num, moon_sign_num)
    is_favorable = jupiter_house in GOCHARA_FAVORABLE["Jupiter"]

    effect = TRANSIT_EFFECTS["Jupiter"].get(jupiter_house, "")

    # Special notes for Jupiter transit
    special_notes = {
        2: "Excellent for wealth accumulation and family happiness",
        5: "Best for education, children, romance, and creativity",
        7: "Favorable for marriage, partnerships, and travel",
        9: "Most auspicious - brings fortune, spiritual growth, and blessings",
        11: "Excellent for gains, income growth, and wish fulfillment"
    }

    return {
        "jupiter_sign": jupiter_sign,
        "house_from_moon": jupiter_house,
        "is_favorable": is_favorable,
        "effect": effect,
        "special_note": special_notes.get(jupiter_house, ""),
        "duration": "Approximately 1 year in this sign"
    }


def compute_rahu_ketu_transit(
    rahu_sign: str,
    ketu_sign: str,
    natal_moon_sign: str
) -> Dict:
    """
    Analyze Rahu-Ketu axis transit effects.

    Rahu-Ketu always transit opposite to each other and move
    in retrograde motion, spending about 18 months in each sign.

    Args:
        rahu_sign: Current sign of transiting Rahu
        ketu_sign: Current sign of transiting Ketu
        natal_moon_sign: The sign where natal Moon is placed

    Returns:
        Dict with Rahu-Ketu transit analysis
    """
    moon_sign_num = get_sign_number(natal_moon_sign)
    rahu_sign_num = get_sign_number(rahu_sign)
    ketu_sign_num = get_sign_number(ketu_sign)

    if moon_sign_num == 0:
        return {"error": "Invalid Moon sign"}

    rahu_house = compute_house_from_moon(rahu_sign_num, moon_sign_num) if rahu_sign_num else 0
    ketu_house = compute_house_from_moon(ketu_sign_num, moon_sign_num) if ketu_sign_num else 0

    result = {
        "rahu": {
            "sign": rahu_sign,
            "house_from_moon": rahu_house,
            "is_favorable": rahu_house in GOCHARA_FAVORABLE.get("Rahu", []),
            "effect": TRANSIT_EFFECTS["Rahu"].get(rahu_house, "")
        },
        "ketu": {
            "sign": ketu_sign,
            "house_from_moon": ketu_house,
            "is_favorable": ketu_house in GOCHARA_FAVORABLE.get("Ketu", []),
            "effect": TRANSIT_EFFECTS["Ketu"].get(ketu_house, "")
        },
        "duration": "Approximately 18 months in this axis"
    }

    # Special transits
    if rahu_house == 1 or ketu_house == 1:
        result["special_alert"] = "Nodal transit over Moon - significant karmic period, eclipses especially impactful"

    return result


def compute_gochara_forecast(
    current_transits: Dict,
    natal_moon_sign: str,
    forecast_months: int = 12
) -> Dict:
    """
    Generate a transit forecast for the specified period.

    Args:
        current_transits: Current planetary positions
        natal_moon_sign: The sign where natal Moon is placed
        forecast_months: Number of months to forecast (default 12)

    Returns:
        Dict with transit forecast including upcoming major transits
    """
    current_gochara = compute_gochara_from_moon(current_transits, natal_moon_sign)

    # Analyze current Saturn position for Sade-Sati
    saturn_data = current_transits.get("Saturn", {})
    saturn_sign = saturn_data.get("sign", "")
    sade_sati = compute_sade_sati(saturn_sign, natal_moon_sign)
    small_panoti = compute_small_panoti(saturn_sign, natal_moon_sign)

    # Analyze Jupiter
    jupiter_data = current_transits.get("Jupiter", {})
    jupiter_sign = jupiter_data.get("sign", "")
    jupiter_transit = compute_jupiter_transit(jupiter_sign, natal_moon_sign)

    # Analyze Rahu-Ketu
    rahu_sign = current_transits.get("Rahu", {}).get("sign", "")
    ketu_sign = current_transits.get("Ketu", {}).get("sign", "")
    nodal_transit = compute_rahu_ketu_transit(rahu_sign, ketu_sign, natal_moon_sign)

    # Count favorable vs unfavorable transits
    favorable_count = sum(1 for p, d in current_gochara.items() if d.get("is_favorable"))
    unfavorable_count = sum(1 for p, d in current_gochara.items() if d.get("is_unfavorable"))

    # Overall assessment
    if sade_sati["is_active"] and sade_sati["phase"] == "peak":
        overall = "challenging"
        overall_description = "Peak Sade-Sati period - focus on patience and karmic lessons"
    elif sade_sati["is_active"]:
        overall = "mixed"
        overall_description = f"Sade-Sati {sade_sati['phase']} phase active - moderate challenges"
    elif small_panoti["is_active"]:
        overall = "mixed"
        overall_description = f"{small_panoti['type']} active - some obstacles expected"
    elif favorable_count > unfavorable_count + 2:
        overall = "favorable"
        overall_description = "Majority of transits are favorable - good period for initiatives"
    elif unfavorable_count > favorable_count + 2:
        overall = "challenging"
        overall_description = "Several challenging transits - proceed with caution"
    else:
        overall = "mixed"
        overall_description = "Mixed transit influences - balanced approach recommended"

    return {
        "natal_moon_sign": natal_moon_sign,
        "forecast_period_months": forecast_months,
        "current_gochara": current_gochara,
        "sade_sati": sade_sati,
        "small_panoti": small_panoti,
        "jupiter_transit": jupiter_transit,
        "rahu_ketu_transit": nodal_transit,
        "summary": {
            "overall_assessment": overall,
            "description": overall_description,
            "favorable_transits": favorable_count,
            "unfavorable_transits": unfavorable_count
        }
    }


def get_gochara_summary(gochara: Dict) -> str:
    """
    Generate a summary of current transits for agent context.

    Args:
        gochara: Computed Gochara results

    Returns:
        Summary string for agent prompts
    """
    parts = []

    # Highlight major transits
    for planet in ["Saturn", "Jupiter", "Rahu", "Ketu"]:
        if planet in gochara:
            data = gochara[planet]
            result = data.get("result", "neutral")
            house = data.get("house_from_moon", 0)
            parts.append(f"{planet} in {house}th from Moon ({result})")

    return "; ".join(parts)


def check_vedha_obstruction(
    gochara: Dict,
    all_transits: Dict,
    natal_moon_sign: str
) -> Dict:
    """
    Check for Vedha (obstruction) to favorable transits.

    When a planet is in a favorable position, another planet in the
    corresponding Vedha point can obstruct the good results.

    Args:
        gochara: Computed Gochara results
        all_transits: All current planetary positions
        natal_moon_sign: The sign where natal Moon is placed

    Returns:
        Dict with Vedha analysis
    """
    moon_sign_num = get_sign_number(natal_moon_sign)
    vedha_results = {}

    for planet, data in gochara.items():
        if not data.get("is_favorable"):
            continue

        house = data.get("house_from_moon")
        vedha_house = VEDHA_POINTS.get(planet, {}).get(house)

        if not vedha_house:
            continue

        # Check if any planet is in the vedha position
        obstructing_planets = []
        for other_planet, other_data in all_transits.items():
            if other_planet == planet:
                continue
            other_sign = other_data.get("sign", "")
            other_sign_num = get_sign_number(other_sign)
            if other_sign_num:
                other_house = compute_house_from_moon(other_sign_num, moon_sign_num)
                if other_house == vedha_house:
                    obstructing_planets.append(other_planet)

        if obstructing_planets:
            vedha_results[planet] = {
                "favorable_house": house,
                "vedha_house": vedha_house,
                "obstructing_planets": obstructing_planets,
                "effect": f"{planet}'s favorable transit in {house}th house is obstructed by {', '.join(obstructing_planets)} in {vedha_house}th house"
            }

    return vedha_results


def get_current_planetary_positions(date: datetime = None) -> Dict[str, Dict]:
    """
    Get current planetary positions for transit analysis.

    In production, this would use Swiss Ephemeris. For now, returns
    approximate positions based on average planetary motion.

    Args:
        date: Date for positions (defaults to now)

    Returns:
        Dict with planetary positions {planet: {sign, degree, sign_num}}
    """
    if date is None:
        date = datetime.now()

    # Use Swiss Ephemeris if available
    try:
        import swisseph as swe
        swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)

        # Calculate Julian Day
        jd = swe.julday(date.year, date.month, date.day, date.hour + date.minute / 60)

        SIGN_NAMES = [
            "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
            "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
        ]

        SWE_PLANETS = {
            "Sun": swe.SUN,
            "Moon": swe.MOON,
            "Mars": swe.MARS,
            "Mercury": swe.MERCURY,
            "Jupiter": swe.JUPITER,
            "Venus": swe.VENUS,
            "Saturn": swe.SATURN,
            "Rahu": swe.MEAN_NODE
        }

        positions = {}
        flags = swe.FLG_SIDEREAL | swe.FLG_SPEED

        for planet, pid in SWE_PLANETS.items():
            xx, ret = swe.calc_ut(jd, pid, flags)
            lon = xx[0]
            sign_idx = int(lon) // 30
            degree = lon % 30

            if planet == "Rahu":
                positions["Rahu"] = {
                    "sign": SIGN_NAMES[sign_idx],
                    "degree": round(degree, 2),
                    "sign_num": sign_idx + 1
                }
                # Ketu is opposite
                ketu_lon = (lon + 180) % 360
                ketu_sign_idx = int(ketu_lon) // 30
                positions["Ketu"] = {
                    "sign": SIGN_NAMES[ketu_sign_idx],
                    "degree": round(ketu_lon % 30, 2),
                    "sign_num": ketu_sign_idx + 1
                }
            else:
                positions[planet] = {
                    "sign": SIGN_NAMES[sign_idx],
                    "degree": round(degree, 2),
                    "sign_num": sign_idx + 1
                }

        return positions

    except ImportError:
        # Fallback: approximate positions based on average motion
        # These are rough approximations for demo purposes
        base_date = datetime(2024, 1, 1)
        days_elapsed = (date - base_date).days

        # Average daily motion in degrees
        DAILY_MOTION = {
            "Sun": 0.9856,
            "Moon": 13.176,
            "Mars": 0.524,
            "Mercury": 1.383,
            "Jupiter": 0.0831,
            "Venus": 1.602,
            "Saturn": 0.0335,
            "Rahu": -0.053,  # Retrograde
        }

        # Base positions on Jan 1, 2024 (approximate)
        BASE_POSITIONS = {
            "Sun": 260,    # Sagittarius
            "Moon": 45,    # Taurus
            "Mars": 270,   # Capricorn
            "Mercury": 250,# Sagittarius
            "Jupiter": 30, # Taurus
            "Venus": 240,  # Scorpio
            "Saturn": 330, # Aquarius
            "Rahu": 20,    # Aries
        }

        SIGN_NAMES = [
            "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
            "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
        ]

        positions = {}
        for planet, base_lon in BASE_POSITIONS.items():
            motion = DAILY_MOTION.get(planet, 1.0)
            current_lon = (base_lon + days_elapsed * motion) % 360
            sign_idx = int(current_lon) // 30
            degree = current_lon % 30

            if planet == "Rahu":
                positions["Rahu"] = {
                    "sign": SIGN_NAMES[sign_idx],
                    "degree": round(degree, 2),
                    "sign_num": sign_idx + 1
                }
                ketu_lon = (current_lon + 180) % 360
                ketu_sign_idx = int(ketu_lon) // 30
                positions["Ketu"] = {
                    "sign": SIGN_NAMES[ketu_sign_idx],
                    "degree": round(ketu_lon % 30, 2),
                    "sign_num": ketu_sign_idx + 1
                }
            else:
                positions[planet] = {
                    "sign": SIGN_NAMES[sign_idx],
                    "degree": round(degree, 2),
                    "sign_num": sign_idx + 1
                }

        return positions


def validate_event_against_transits(
    event_type: str,
    gochara: Dict,
    chart: Dict,
    event_date: datetime = None
) -> Dict:
    """
    Validate a life event against transit positions.

    Checks if the transits at the time of an event support the event type.

    Args:
        event_type: Type of event (marriage, job_start, child_birth, etc.)
        gochara: Current gochara/transit data
        chart: Natal chart data
        event_date: Date of the event

    Returns:
        Dict with validation results
    """
    # Event-specific favorable transits
    EVENT_TRANSIT_HOUSES = {
        "marriage": {
            "Jupiter": [2, 5, 7, 9, 11],  # Jupiter blessing 7th or trines
            "Venus": [1, 2, 4, 5, 7, 11],  # Venus in favorable houses
        },
        "job_start": {
            "Saturn": [3, 6, 11],  # Saturn supporting 10th house matters
            "Jupiter": [2, 5, 9, 11],  # Jupiter expansion
            "Sun": [3, 6, 10, 11],  # Sun authority
        },
        "career_change": {
            "Saturn": [3, 6, 11],
            "Rahu": [3, 6, 10, 11],  # Rahu brings changes
        },
        "child_birth": {
            "Jupiter": [2, 5, 7, 9, 11],  # Jupiter as putrakaraka
            "Moon": [1, 3, 6, 7, 10, 11],  # Moon for children
        },
        "education": {
            "Mercury": [2, 4, 6, 8, 10, 11],
            "Jupiter": [2, 5, 7, 9, 11],
        },
        "health": {
            "Sun": [3, 6, 10, 11],
            "Mars": [3, 6, 11],
        },
        "property": {
            "Mars": [3, 6, 11],  # Mars for property
            "Saturn": [3, 6, 11],  # Saturn for real estate
            "Jupiter": [2, 5, 7, 9, 11],  # Jupiter for gains
        },
        "relocation": {
            "Rahu": [3, 6, 10, 11],  # Rahu for changes
            "Saturn": [3, 6, 11],
            "Moon": [1, 3, 6, 7, 10, 11],
        },
        "promotion": {
            "Sun": [3, 6, 10, 11],
            "Jupiter": [2, 5, 7, 9, 11],
            "Saturn": [3, 6, 11],
        },
        "loss": {
            "Saturn": [1, 2, 4, 5, 7, 8, 9, 10, 12],  # Saturn affliction
            "Rahu": [1, 2, 4, 5, 7, 8, 9, 12],
        }
    }

    favorable_transits = EVENT_TRANSIT_HOUSES.get(event_type, {})
    current_gochara = gochara.get("current_gochara", gochara)

    matched = False
    relevant_transits = []
    supporting_factors = []
    trust_delta = 0

    for planet, favorable_houses in favorable_transits.items():
        planet_data = current_gochara.get(planet, {})
        transit_house = planet_data.get("house_from_moon", 0)

        if transit_house in favorable_houses:
            matched = True
            relevant_transits.append({
                "planet": planet,
                "house": transit_house,
                "is_favorable": True
            })
            supporting_factors.append(
                f"{planet} transit in {transit_house}th house supports {event_type}"
            )
            trust_delta += 3

    # Check for unfavorable transits that might contradict
    contradicting = []
    for planet, data in current_gochara.items():
        if isinstance(data, dict) and not data.get("is_favorable", True):
            house = data.get("house_from_moon", 0)
            # Check if this unfavorable transit contradicts the event
            if planet in favorable_transits and house not in favorable_transits.get(planet, []):
                contradicting.append(f"{planet} in {house}th (unfavorable)")

    if matched and not contradicting:
        trust_delta += 5
        explanation = f"Transit positions strongly support {event_type}"
    elif matched and contradicting:
        trust_delta += 2
        explanation = f"Mixed transit indications for {event_type}"
    else:
        trust_delta += 1
        explanation = f"Transit positions are neutral for {event_type}"

    return {
        "matched": matched,
        "relevant_transits": relevant_transits,
        "supporting_factors": supporting_factors,
        "contradicting_factors": contradicting,
        "explanation": explanation,
        "trust_delta": trust_delta,
        "event_type": event_type
    }
