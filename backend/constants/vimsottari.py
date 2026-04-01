"""
Vimsottari Dasha Constants
==========================

Authoritative Vimsottari Dasha constants per BPHS.

Reference: BPHS Chapter 45 (Vimsottari Dasa Phala Adhyaya)

The Vimsottari Dasha is a 120-year planetary period system based on
the Moon's nakshatra at birth. This is the most widely used dasha system.

IMPORTANT: This is the single source of truth for Vimsottari constants.
Do not define these in other modules - import from here.
"""

from typing import Dict, List, Optional, Tuple

# =============================================================================
# VIMSOTTARI PERIODS (BPHS Ch.45)
# =============================================================================

VIMSOTTARI_PERIODS: Dict[str, int] = {
    # Total = 120 years (Param Ayushya)
    "Ketu": 7,      # BPHS 45.3: Ketu dasha is 7 years
    "Venus": 20,    # BPHS 45.3: Shukra dasha is 20 years
    "Sun": 6,       # BPHS 45.3: Surya dasha is 6 years
    "Moon": 10,     # BPHS 45.3: Chandra dasha is 10 years
    "Mars": 7,      # BPHS 45.3: Kuja dasha is 7 years
    "Rahu": 18,     # BPHS 45.3: Rahu dasha is 18 years
    "Jupiter": 16,  # BPHS 45.3: Guru dasha is 16 years
    "Saturn": 19,   # BPHS 45.3: Shani dasha is 19 years
    "Mercury": 17,  # BPHS 45.3: Budha dasha is 17 years
}

# Standard sequence (starting from Ketu as per classical order)
VIMSOTTARI_SEQUENCE: List[str] = [
    "Ketu", "Venus", "Sun", "Moon", "Mars",
    "Rahu", "Jupiter", "Saturn", "Mercury"
]

# Total years in the cycle
TOTAL_DASHA_YEARS = 120  # 7+20+6+10+7+18+16+19+17 = 120


# =============================================================================
# NAKSHATRA-DASHA LORD MAPPING (BPHS Ch.45)
# =============================================================================

# 27 Nakshatras mapped to their ruling planets
NAKSHATRA_LORDS: Dict[str, str] = {
    # Ketu rules: Ashwini, Magha, Mula
    "Ashwini": "Ketu",
    "Magha": "Ketu",
    "Mula": "Ketu",

    # Venus rules: Bharani, Purva Phalguni, Purva Ashadha
    "Bharani": "Venus",
    "Purva Phalguni": "Venus",
    "Purva Ashadha": "Venus",

    # Sun rules: Krittika, Uttara Phalguni, Uttara Ashadha
    "Krittika": "Sun",
    "Uttara Phalguni": "Sun",
    "Uttara Ashadha": "Sun",

    # Moon rules: Rohini, Hasta, Shravana
    "Rohini": "Moon",
    "Hasta": "Moon",
    "Shravana": "Moon",

    # Mars rules: Mrigashira, Chitra, Dhanishta
    "Mrigashira": "Mars",
    "Chitra": "Mars",
    "Dhanishta": "Mars",

    # Rahu rules: Ardra, Swati, Shatabhisha
    "Ardra": "Rahu",
    "Swati": "Rahu",
    "Shatabhisha": "Rahu",

    # Jupiter rules: Punarvasu, Vishakha, Purva Bhadrapada
    "Punarvasu": "Jupiter",
    "Vishakha": "Jupiter",
    "Purva Bhadrapada": "Jupiter",

    # Saturn rules: Pushya, Anuradha, Uttara Bhadrapada
    "Pushya": "Saturn",
    "Anuradha": "Saturn",
    "Uttara Bhadrapada": "Saturn",

    # Mercury rules: Ashlesha, Jyeshtha, Revati
    "Ashlesha": "Mercury",
    "Jyeshtha": "Mercury",
    "Revati": "Mercury",
}

# Nakshatra sequence (standard order)
NAKSHATRA_SEQUENCE: List[str] = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira",
    "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha",
    "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati",
    "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha",
    "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

# Nakshatra numbers (1-27)
NAKSHATRA_NUMBERS: Dict[str, int] = {
    nak: i + 1 for i, nak in enumerate(NAKSHATRA_SEQUENCE)
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_dasha_years(planet: str) -> int:
    """Get the Mahadasha duration for a planet in years."""
    return VIMSOTTARI_PERIODS.get(planet, 0)


def get_nakshatra_lord(nakshatra: str) -> Optional[str]:
    """Get the ruling planet (dasha lord) for a nakshatra."""
    # Handle variations in nakshatra names
    nakshatra_normalized = nakshatra.strip().title()
    return NAKSHATRA_LORDS.get(nakshatra_normalized)


def get_next_dasha_lord(current_lord: str) -> str:
    """Get the next dasha lord in the Vimsottari sequence."""
    try:
        current_index = VIMSOTTARI_SEQUENCE.index(current_lord)
        next_index = (current_index + 1) % 9
        return VIMSOTTARI_SEQUENCE[next_index]
    except ValueError:
        return "Ketu"  # Default to start


def get_antardasha_duration(mahadasha_lord: str, antardasha_lord: str) -> float:
    """
    Calculate Antardasha duration in years.

    Formula: (MD years * AD years) / 120

    Args:
        mahadasha_lord: Mahadasha planet
        antardasha_lord: Antardasha planet

    Returns:
        Duration in years
    """
    md_years = VIMSOTTARI_PERIODS.get(mahadasha_lord, 0)
    ad_years = VIMSOTTARI_PERIODS.get(antardasha_lord, 0)
    return (md_years * ad_years) / TOTAL_DASHA_YEARS


def get_pratyantardasha_duration(
    mahadasha_lord: str,
    antardasha_lord: str,
    pratyantardasha_lord: str
) -> float:
    """
    Calculate Pratyantardasha duration in years.

    Formula: (MD years * AD years * PAD years) / (120 * 120)

    Args:
        mahadasha_lord: Mahadasha planet
        antardasha_lord: Antardasha planet
        pratyantardasha_lord: Pratyantardasha planet

    Returns:
        Duration in years
    """
    md_years = VIMSOTTARI_PERIODS.get(mahadasha_lord, 0)
    ad_years = VIMSOTTARI_PERIODS.get(antardasha_lord, 0)
    pad_years = VIMSOTTARI_PERIODS.get(pratyantardasha_lord, 0)
    return (md_years * ad_years * pad_years) / (TOTAL_DASHA_YEARS ** 2)


def get_dasha_balance_at_birth(
    moon_nakshatra: str,
    moon_degree_in_nakshatra: float
) -> Tuple[str, float]:
    """
    Calculate the dasha balance at birth.

    Each nakshatra spans 13°20' (800'). The proportion traversed
    determines the balance remaining in the birth dasha.

    Args:
        moon_nakshatra: Moon's nakshatra at birth
        moon_degree_in_nakshatra: Moon's degree within the nakshatra (0-13.333)

    Returns:
        Tuple of (starting_dasha_lord, years_remaining)
    """
    nakshatra_span = 13 + (20 / 60)  # 13°20' in decimal degrees

    # Get dasha lord for this nakshatra
    dasha_lord = get_nakshatra_lord(moon_nakshatra)
    if not dasha_lord:
        return "Ketu", 7.0  # Default

    # Calculate proportion remaining
    proportion_remaining = (nakshatra_span - moon_degree_in_nakshatra) / nakshatra_span
    proportion_remaining = max(0, min(1, proportion_remaining))

    # Calculate years remaining
    total_years = get_dasha_years(dasha_lord)
    years_remaining = total_years * proportion_remaining

    return dasha_lord, round(years_remaining, 2)


# =============================================================================
# DASHA PERIOD QUALITY (General Nature)
# =============================================================================

DASHA_GENERAL_NATURE: Dict[str, Dict] = {
    "Sun": {
        "nature": "royal",
        "themes": ["authority", "father", "government", "health", "soul"],
        "general_effect": "Focus on self-expression, authority, and vitality"
    },
    "Moon": {
        "nature": "nurturing",
        "themes": ["mind", "mother", "emotions", "public", "travel"],
        "general_effect": "Focus on emotions, comfort, and public relations"
    },
    "Mars": {
        "nature": "aggressive",
        "themes": ["energy", "brothers", "property", "courage", "conflict"],
        "general_effect": "Active period with energy, courage, and potential conflicts"
    },
    "Mercury": {
        "nature": "intellectual",
        "themes": ["intellect", "communication", "business", "friends", "learning"],
        "general_effect": "Focus on learning, communication, and commerce"
    },
    "Jupiter": {
        "nature": "expansive",
        "themes": ["wisdom", "children", "wealth", "dharma", "teachers"],
        "general_effect": "Period of growth, wisdom, and good fortune"
    },
    "Venus": {
        "nature": "pleasant",
        "themes": ["pleasure", "spouse", "arts", "luxury", "relationships"],
        "general_effect": "Focus on relationships, comforts, and creativity"
    },
    "Saturn": {
        "nature": "disciplined",
        "themes": ["karma", "longevity", "obstacles", "service", "structure"],
        "general_effect": "Period of hard work, discipline, and karmic lessons"
    },
    "Rahu": {
        "nature": "unconventional",
        "themes": ["foreign", "technology", "obsession", "illusion", "ambition"],
        "general_effect": "Unusual opportunities, foreign connections, obsessive pursuits"
    },
    "Ketu": {
        "nature": "spiritual",
        "themes": ["liberation", "loss", "spirituality", "past karma", "detachment"],
        "general_effect": "Period of spiritual growth through detachment and introspection"
    },
}


# =============================================================================
# MODULE EXPORTS
# =============================================================================

__all__ = [
    # Primary constants
    "VIMSOTTARI_PERIODS",
    "VIMSOTTARI_SEQUENCE",
    "NAKSHATRA_LORDS",
    "NAKSHATRA_SEQUENCE",
    "NAKSHATRA_NUMBERS",
    "TOTAL_DASHA_YEARS",

    # Functions
    "get_dasha_years",
    "get_nakshatra_lord",
    "get_next_dasha_lord",
    "get_antardasha_duration",
    "get_pratyantardasha_duration",
    "get_dasha_balance_at_birth",

    # Additional
    "DASHA_GENERAL_NATURE",
]
