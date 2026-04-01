"""
Sign Lords Constants
====================

Authoritative sign lordship mapping per Brihat Parashara Hora Shastra.

Reference: BPHS Chapter 4, Shloka 1-12 (Rashi Swarup Adhyaya)

IMPORTANT: This is the single source of truth for sign lordships.
Do not define SIGN_LORDS in other modules - import from here.
"""

from typing import Dict, List, Optional

# =============================================================================
# SIGN LORDSHIPS (BPHS Ch.4)
# =============================================================================

SIGN_LORDS: Dict[str, str] = {
    # Fire Signs
    "Aries": "Mars",      # BPHS 4.1: Mesha is ruled by Kuja (Mars)
    "Leo": "Sun",         # BPHS 4.1: Simha is ruled by Surya (Sun)
    "Sagittarius": "Jupiter",  # BPHS 4.1: Dhanu is ruled by Guru (Jupiter)

    # Earth Signs
    "Taurus": "Venus",    # BPHS 4.2: Vrishabha is ruled by Shukra (Venus)
    "Virgo": "Mercury",   # BPHS 4.2: Kanya is ruled by Budha (Mercury)
    "Capricorn": "Saturn",  # BPHS 4.2: Makara is ruled by Shani (Saturn)

    # Air Signs
    "Gemini": "Mercury",  # BPHS 4.3: Mithuna is ruled by Budha (Mercury)
    "Libra": "Venus",     # BPHS 4.3: Tula is ruled by Shukra (Venus)
    "Aquarius": "Saturn",  # BPHS 4.3: Kumbha is ruled by Shani (Saturn)

    # Water Signs
    "Cancer": "Moon",     # BPHS 4.4: Karka is ruled by Chandra (Moon)
    "Scorpio": "Mars",    # BPHS 4.4: Vrishchika is ruled by Kuja (Mars)
    "Pisces": "Jupiter",  # BPHS 4.4: Meena is ruled by Guru (Jupiter)
}

# Sign numbers (1-based, Aries = 1)
SIGN_NUMBERS: Dict[str, int] = {
    "Aries": 1, "Taurus": 2, "Gemini": 3, "Cancer": 4,
    "Leo": 5, "Virgo": 6, "Libra": 7, "Scorpio": 8,
    "Sagittarius": 9, "Capricorn": 10, "Aquarius": 11, "Pisces": 12
}

NUMBER_TO_SIGN: Dict[int, str] = {v: k for k, v in SIGN_NUMBERS.items()}


# =============================================================================
# DERIVED MAPPINGS
# =============================================================================

def get_sign_lord(sign: str) -> Optional[str]:
    """Get the ruling planet of a sign."""
    # Handle variations in sign names
    sign_normalized = sign.strip().title()
    return SIGN_LORDS.get(sign_normalized)


def get_houses_ruled_by(planet: str) -> List[int]:
    """Get the house numbers (signs) ruled by a planet."""
    houses = []
    for sign, lord in SIGN_LORDS.items():
        if lord == planet:
            houses.append(SIGN_NUMBERS[sign])
    return sorted(houses)


# Planet classifications
NATURAL_BENEFICS = ["Jupiter", "Venus", "Moon", "Mercury"]
NATURAL_MALEFICS = ["Saturn", "Mars", "Sun", "Rahu", "Ketu"]

# Note: Mercury is benefic when alone, malefic when conjunct malefics
# Note: Moon is benefic when waxing (Shukla Paksha), malefic when waning

# Planet abbreviations
PLANET_ABBREVIATIONS: Dict[str, str] = {
    "Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Mercury": "Me",
    "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa",
    "Rahu": "Ra", "Ketu": "Ke"
}

# Full names for abbreviations
ABBREVIATION_TO_PLANET: Dict[str, str] = {v: k for k, v in PLANET_ABBREVIATIONS.items()}


# =============================================================================
# ADDITIONAL LORDSHIP CONCEPTS
# =============================================================================

# Dual lordship planets (rule 2 signs)
DUAL_LORDSHIP_PLANETS = {
    "Mars": ["Aries", "Scorpio"],
    "Venus": ["Taurus", "Libra"],
    "Mercury": ["Gemini", "Virgo"],
    "Jupiter": ["Sagittarius", "Pisces"],
    "Saturn": ["Capricorn", "Aquarius"],
}

# Single lordship (luminaries)
SINGLE_LORDSHIP_PLANETS = {
    "Sun": ["Leo"],
    "Moon": ["Cancer"],
}

# Exaltation signs
EXALTATION_SIGNS: Dict[str, str] = {
    "Sun": "Aries",
    "Moon": "Taurus",
    "Mars": "Capricorn",
    "Mercury": "Virgo",
    "Jupiter": "Cancer",
    "Venus": "Pisces",
    "Saturn": "Libra",
    "Rahu": "Taurus",  # Some texts say Gemini
    "Ketu": "Scorpio",  # Some texts say Sagittarius
}

# Debilitation signs (opposite to exaltation)
DEBILITATION_SIGNS: Dict[str, str] = {
    "Sun": "Libra",
    "Moon": "Scorpio",
    "Mars": "Cancer",
    "Mercury": "Pisces",
    "Jupiter": "Capricorn",
    "Venus": "Virgo",
    "Saturn": "Aries",
    "Rahu": "Scorpio",
    "Ketu": "Taurus",
}

# Moolatrikona signs
MOOLATRIKONA_SIGNS: Dict[str, tuple] = {
    # (Sign, degree_start, degree_end)
    "Sun": ("Leo", 0, 20),
    "Moon": ("Taurus", 4, 20),
    "Mars": ("Aries", 0, 12),
    "Mercury": ("Virgo", 16, 20),
    "Jupiter": ("Sagittarius", 0, 10),
    "Venus": ("Libra", 0, 15),
    "Saturn": ("Aquarius", 0, 20),
}


# =============================================================================
# HOUSE CLASSIFICATIONS
# =============================================================================

KENDRA_HOUSES = [1, 4, 7, 10]  # Angular houses
TRIKONA_HOUSES = [1, 5, 9]  # Trinal houses
DUSTHANA_HOUSES = [6, 8, 12]  # Malefic houses
UPACHAYA_HOUSES = [3, 6, 10, 11]  # Growth houses
MARAKA_HOUSES = [2, 7]  # Death-inflicting houses


# =============================================================================
# MODULE EXPORTS
# =============================================================================

__all__ = [
    # Primary mappings
    "SIGN_LORDS",
    "SIGN_NUMBERS",
    "NUMBER_TO_SIGN",

    # Functions
    "get_sign_lord",
    "get_houses_ruled_by",

    # Classifications
    "NATURAL_BENEFICS",
    "NATURAL_MALEFICS",
    "PLANET_ABBREVIATIONS",
    "ABBREVIATION_TO_PLANET",

    # Dual/Single lordship
    "DUAL_LORDSHIP_PLANETS",
    "SINGLE_LORDSHIP_PLANETS",

    # Dignity
    "EXALTATION_SIGNS",
    "DEBILITATION_SIGNS",
    "MOOLATRIKONA_SIGNS",

    # House classifications
    "KENDRA_HOUSES",
    "TRIKONA_HOUSES",
    "DUSTHANA_HOUSES",
    "UPACHAYA_HOUSES",
    "MARAKA_HOUSES",
]
