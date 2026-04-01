"""
Complete Ashtakavarga Computation Module

Implements the full Ashtakavarga system:
- Individual planet Bhinnashtakavarga (BAV)
- Sarvashtakavarga (SAV) totals
- Transit bindu gate system
- Kakshya analysis

Based on classical Jyotish texts (Brihat Parashara Hora Shastra).
"""

from typing import Dict, List, Tuple, Optional


# Ashtakavarga contribution tables
# Each planet gives bindus to certain houses counted FROM its position
# These are the classical rules from BPHS

# Houses where each planet gives bindus FROM ITSELF
SELF_BINDU_HOUSES = {
    "Sun": [1, 2, 4, 7, 8, 9, 10, 11],      # Sun gives bindus to these houses from Sun
    "Moon": [3, 6, 7, 8, 10, 11],
    "Mars": [1, 2, 4, 7, 8, 10, 11],
    "Mercury": [1, 3, 5, 6, 9, 10, 11, 12],
    "Jupiter": [1, 2, 3, 4, 7, 8, 10, 11],
    "Venus": [1, 2, 3, 4, 5, 8, 9, 11, 12],
    "Saturn": [3, 5, 6, 11]
}

# Houses where each planet gives bindus to other planets' Ashtakavarga
# Format: {giver_planet: {receiver_planet: [houses from giver]}}
CONTRIBUTION_RULES = {
    "Sun": {
        "Sun": [1, 2, 4, 7, 8, 9, 10, 11],
        "Moon": [3, 6, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [5, 6, 9, 11],
        "Venus": [6, 7, 12],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11]
    },
    "Moon": {
        "Sun": [3, 6, 7, 8, 10, 11],
        "Moon": [1, 3, 6, 7, 10, 11],
        "Mars": [2, 3, 5, 6, 9, 10, 11],
        "Mercury": [1, 3, 4, 5, 7, 8, 10, 11],
        "Jupiter": [1, 4, 7, 8, 10, 11, 12],
        "Venus": [3, 4, 5, 7, 9, 10, 11],
        "Saturn": [3, 5, 6, 11]
    },
    "Mars": {
        "Sun": [1, 2, 4, 7, 8, 9, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [3, 5, 6, 11],
        "Jupiter": [6, 10, 11, 12],
        "Venus": [6, 8, 11, 12],
        "Saturn": [1, 4, 7, 8, 9, 10, 11]
    },
    "Mercury": {
        "Sun": [5, 6, 9, 11, 12],
        "Moon": [2, 4, 6, 8, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [1, 3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [6, 8, 11, 12],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 11],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11]
    },
    "Jupiter": {
        "Sun": [1, 2, 3, 4, 7, 8, 9, 10, 11],
        "Moon": [2, 5, 7, 9, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [1, 2, 4, 5, 6, 9, 10, 11],
        "Jupiter": [1, 2, 3, 4, 7, 8, 10, 11],
        "Venus": [2, 5, 6, 9, 10, 11],
        "Saturn": [3, 5, 6, 12]
    },
    "Venus": {
        "Sun": [8, 11, 12],
        "Moon": [1, 2, 3, 4, 5, 8, 9, 11, 12],
        "Mars": [3, 5, 6, 9, 11, 12],
        "Mercury": [3, 5, 6, 9, 11],
        "Jupiter": [5, 8, 9, 10, 11],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 11, 12],
        "Saturn": [3, 4, 5, 8, 9, 10, 11]
    },
    "Saturn": {
        "Sun": [1, 2, 4, 7, 8, 9, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [3, 5, 6, 10, 11, 12],
        "Mercury": [6, 8, 9, 10, 11, 12],
        "Jupiter": [5, 6, 11, 12],
        "Venus": [6, 11, 12],
        "Saturn": [3, 5, 6, 11]
    },
    "Lagna": {  # Ascendant also contributes
        "Sun": [3, 4, 6, 10, 11, 12],
        "Moon": [3, 6, 10, 11],
        "Mars": [1, 3, 6, 10, 11],
        "Mercury": [1, 2, 4, 6, 8, 10, 11],
        "Jupiter": [1, 2, 4, 5, 6, 7, 9, 10, 11],
        "Venus": [1, 2, 3, 4, 5, 8, 9],
        "Saturn": [1, 3, 4, 6, 10, 11]
    }
}

# Sign to number mapping
SIGN_TO_NUM = {
    "Aries": 1, "Taurus": 2, "Gemini": 3, "Cancer": 4,
    "Leo": 5, "Virgo": 6, "Libra": 7, "Scorpio": 8,
    "Sagittarius": 9, "Capricorn": 10, "Aquarius": 11, "Pisces": 12
}

NUM_TO_SIGN = {v: k for k, v in SIGN_TO_NUM.items()}


def compute_bhinnashtakavarga(
    planets: Dict,
    lagna_sign: str
) -> Dict[str, Dict[int, int]]:
    """
    Compute Bhinnashtakavarga (individual planet Ashtakavarga).

    Args:
        planets: Dict of planet positions {planet: {sign: str, ...}}
        lagna_sign: Ascendant sign name

    Returns:
        Dict with each planet's bindu count per house
        {planet: {1: bindus, 2: bindus, ...}}
    """
    bav = {}

    # Get sign numbers for all planets
    planet_signs = {}
    for planet, data in planets.items():
        if planet in ["Rahu", "Ketu", "Lagna"]:
            continue
        sign = data.get("sign", "")
        if sign in SIGN_TO_NUM:
            planet_signs[planet] = SIGN_TO_NUM[sign]

    # Add Lagna
    if lagna_sign in SIGN_TO_NUM:
        planet_signs["Lagna"] = SIGN_TO_NUM[lagna_sign]

    # Calculate BAV for each planet
    for receiver in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
        bav[receiver] = {house: 0 for house in range(1, 13)}

        # Each contributing planet
        for giver, giver_sign_num in planet_signs.items():
            if giver not in CONTRIBUTION_RULES:
                continue
            if receiver not in CONTRIBUTION_RULES[giver]:
                continue

            beneficial_houses = CONTRIBUTION_RULES[giver][receiver]

            # Calculate actual houses from giver's position
            for bhava in beneficial_houses:
                # House number in the chart (1-12)
                actual_house = ((giver_sign_num - 1 + bhava - 1) % 12) + 1
                bav[receiver][actual_house] += 1

    return bav


def compute_sarvashtakavarga(bav: Dict[str, Dict[int, int]]) -> Dict[int, int]:
    """
    Compute Sarvashtakavarga (total bindus per house).

    Args:
        bav: Bhinnashtakavarga from compute_bhinnashtakavarga()

    Returns:
        Dict with total bindus per house {1: total, 2: total, ...}
    """
    sav = {house: 0 for house in range(1, 13)}

    for planet, house_bindus in bav.items():
        for house, bindus in house_bindus.items():
            sav[house] += bindus

    return sav


def get_transit_bindu_gate(
    bav: Dict[str, Dict[int, int]],
    transiting_planet: str,
    transit_house: int
) -> Tuple[str, int]:
    """
    Determine transit gate status based on bindu count.

    Transit house bindu gates:
    - 6+ bindus: "excellent" - strong positive results
    - 4-5 bindus: "open" - normal positive results
    - 2-3 bindus: "partial" - mixed results
    - 0-1 bindus: "blocked" - challenging transit

    Args:
        bav: Bhinnashtakavarga
        transiting_planet: Planet in transit
        transit_house: House being transited (1-12)

    Returns:
        Tuple of (gate_status, bindu_count)
    """
    if transiting_planet not in bav:
        return "unknown", 0

    bindus = bav[transiting_planet].get(transit_house, 0)

    if bindus >= 6:
        gate = "excellent"
    elif bindus >= 4:
        gate = "open"
    elif bindus >= 2:
        gate = "partial"
    else:
        gate = "blocked"

    return gate, bindus


def compute_kakshya_strength(
    planet_degree: float,
    house_bindus: int
) -> Dict:
    """
    Compute Kakshya (sub-division) strength within a sign.

    Each sign is divided into 8 Kakshyas of 3°45' each,
    ruled by Saturn, Jupiter, Mars, Sun, Venus, Mercury, Moon, Lagna.

    Args:
        planet_degree: Degree within sign (0-30)
        house_bindus: Bindu count for this house

    Returns:
        Dict with kakshya info
    """
    # Kakshya lords in order
    KAKSHYA_LORDS = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon", "Lagna"]

    # Each kakshya is 3.75 degrees (3°45')
    kakshya_num = int(planet_degree / 3.75)
    kakshya_num = min(7, kakshya_num)  # 0-7

    kakshya_lord = KAKSHYA_LORDS[kakshya_num]
    kakshya_start = kakshya_num * 3.75
    kakshya_end = kakshya_start + 3.75

    return {
        "kakshya_number": kakshya_num + 1,  # 1-8
        "kakshya_lord": kakshya_lord,
        "kakshya_range": f"{kakshya_start:.2f}° - {kakshya_end:.2f}°",
        "bindus_in_house": house_bindus,
        "kakshya_active": house_bindus >= 4
    }


def get_house_strength_assessment(sav: Dict[int, int]) -> Dict[int, str]:
    """
    Assess strength of each house based on SAV bindus.

    Classification:
    - 30+ bindus: "excellent"
    - 25-29 bindus: "strong"
    - 20-24 bindus: "average"
    - 15-19 bindus: "weak"
    - <15 bindus: "afflicted"

    Args:
        sav: Sarvashtakavarga

    Returns:
        Dict of house assessments
    """
    assessments = {}

    for house, bindus in sav.items():
        if bindus >= 30:
            assessment = "excellent"
        elif bindus >= 25:
            assessment = "strong"
        elif bindus >= 20:
            assessment = "average"
        elif bindus >= 15:
            assessment = "weak"
        else:
            assessment = "afflicted"

        assessments[house] = assessment

    return assessments


def compute_full_ashtakavarga(
    planets: Dict,
    lagna_sign: str
) -> Dict:
    """
    Compute complete Ashtakavarga analysis.

    Args:
        planets: Planet positions
        lagna_sign: Ascendant sign

    Returns:
        Complete Ashtakavarga data structure
    """
    # Bhinnashtakavarga
    bav = compute_bhinnashtakavarga(planets, lagna_sign)

    # Sarvashtakavarga
    sav = compute_sarvashtakavarga(bav)

    # House assessments
    house_strength = get_house_strength_assessment(sav)

    # Total bindu count
    total_bindus = sum(sav.values())

    # Find strongest and weakest houses
    strongest_house = max(sav, key=sav.get)
    weakest_house = min(sav, key=sav.get)

    # Planet-wise totals
    planet_totals = {}
    for planet, house_data in bav.items():
        planet_totals[planet] = sum(house_data.values())

    # Find strongest and weakest planets
    strongest_planet = max(planet_totals, key=planet_totals.get)
    weakest_planet = min(planet_totals, key=planet_totals.get)

    return {
        "bhinnashtakavarga": bav,
        "sarvashtakavarga": sav,
        "house_strength": house_strength,
        "total_bindus": total_bindus,
        "average_per_house": round(total_bindus / 12, 1),
        "strongest_house": {
            "house": strongest_house,
            "bindus": sav[strongest_house],
            "assessment": house_strength[strongest_house]
        },
        "weakest_house": {
            "house": weakest_house,
            "bindus": sav[weakest_house],
            "assessment": house_strength[weakest_house]
        },
        "planet_totals": planet_totals,
        "strongest_planet": {
            "planet": strongest_planet,
            "total_bindus": planet_totals[strongest_planet]
        },
        "weakest_planet": {
            "planet": weakest_planet,
            "total_bindus": planet_totals[weakest_planet]
        },
        "summary": {
            "overall_strength": "strong" if total_bindus >= 300 else "average" if total_bindus >= 250 else "weak",
            "note": _get_ashtakavarga_note(total_bindus, house_strength)
        }
    }


def _get_ashtakavarga_note(total: int, house_strength: Dict) -> str:
    """Generate interpretive note for Ashtakavarga."""
    afflicted_houses = [h for h, s in house_strength.items() if s == "afflicted"]
    excellent_houses = [h for h, s in house_strength.items() if s == "excellent"]

    if total >= 300 and not afflicted_houses:
        return "Overall strong chart with good bindu distribution"
    elif afflicted_houses:
        house_names = {
            1: "self/health", 2: "wealth/family", 3: "siblings/courage",
            4: "home/mother", 5: "children/creativity", 6: "enemies/health",
            7: "spouse/partnerships", 8: "longevity/obstacles", 9: "fortune/father",
            10: "career/status", 11: "gains/income", 12: "losses/moksha"
        }
        areas = [house_names.get(h, f"house {h}") for h in afflicted_houses[:2]]
        return f"Areas needing attention: {', '.join(areas)}"
    elif excellent_houses:
        return f"Strong houses: {', '.join(str(h) for h in excellent_houses)}"
    else:
        return "Average bindu distribution"


def analyze_transit_with_ashtakavarga(
    ashtakavarga: Dict,
    transit_positions: Dict
) -> Dict:
    """
    Analyze current transits using Ashtakavarga bindu gates.

    Args:
        ashtakavarga: Full Ashtakavarga from compute_full_ashtakavarga()
        transit_positions: Current transit positions {planet: house_num}

    Returns:
        Transit analysis with bindu gates
    """
    bav = ashtakavarga.get("bhinnashtakavarga", {})

    analysis = {}
    for planet, house in transit_positions.items():
        if planet not in bav:
            continue

        gate, bindus = get_transit_bindu_gate(bav, planet, house)

        analysis[planet] = {
            "transit_house": house,
            "bindus": bindus,
            "gate": gate,
            "interpretation": _get_transit_interpretation(planet, gate)
        }

    return analysis


def _get_transit_interpretation(planet: str, gate: str) -> str:
    """Generate transit interpretation based on gate status."""
    interpretations = {
        "excellent": {
            "Jupiter": "Excellent period for expansion, learning, and spiritual growth",
            "Saturn": "Hard work yields concrete, lasting results",
            "Mars": "High energy and initiative lead to success",
            "Sun": "Authority and recognition enhanced",
            "Moon": "Emotional stability and public support",
            "Mercury": "Clear thinking, successful communications",
            "Venus": "Relationships, creativity, and pleasures flourish"
        },
        "open": {
            "Jupiter": "Good opportunities for growth and wisdom",
            "Saturn": "Steady progress through discipline",
            "Mars": "Energy well-directed",
            "Sun": "Normal confidence and vitality",
            "Moon": "Stable emotional period",
            "Mercury": "Clear communication flow",
            "Venus": "Harmonious relationships"
        },
        "partial": {
            "Jupiter": "Mixed results, some opportunities",
            "Saturn": "Challenges but manageable",
            "Mars": "Energy needs careful direction",
            "Sun": "Some ego challenges",
            "Moon": "Emotional fluctuations",
            "Mercury": "Miscommunications possible",
            "Venus": "Relationship adjustments needed"
        },
        "blocked": {
            "Jupiter": "Expansion blocked, introspection needed",
            "Saturn": "Heavy responsibilities, delays",
            "Mars": "Conflict potential, accidents",
            "Sun": "Low vitality, authority challenges",
            "Moon": "Emotional stress",
            "Mercury": "Mental confusion, misunderstandings",
            "Venus": "Relationship difficulties"
        }
    }

    return interpretations.get(gate, {}).get(planet, f"{gate} transit for {planet}")
