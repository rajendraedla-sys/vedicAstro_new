"""
Vedic Name Rules Engine
========================

Classical Vedic rules for name-nakshatra-rashi correlations.

Each Rashi spans 30 degrees and contains portions of 2-3 nakshatras (9 padas total).
The syllables for naming come from the nakshatras within each rashi.

References:
- BPHS Chapter 26-27 (Nakshatra effects)
- Jataka Parijata (Name selection rules)
- Nadi texts (Name-destiny correlation)
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

# =============================================================================
# RASHI-NAKSHATRA MAPPING (Which nakshatras fall in each rashi)
# =============================================================================

RASHI_NAKSHATRA_MAPPING = {
    "Aries": {
        "nakshatras": [
            ("Ashwini", [1, 2, 3, 4]),      # All 4 padas
            ("Bharani", [1, 2, 3, 4]),       # All 4 padas
            ("Krittika", [1])                 # Only 1st pada
        ],
        "degrees": "0-30",
        "lord": "Mars",
        "element": "Fire"
    },
    "Taurus": {
        "nakshatras": [
            ("Krittika", [2, 3, 4]),         # Padas 2-4
            ("Rohini", [1, 2, 3, 4]),        # All 4 padas
            ("Mrigashira", [1, 2])           # Padas 1-2
        ],
        "degrees": "30-60",
        "lord": "Venus",
        "element": "Earth"
    },
    "Gemini": {
        "nakshatras": [
            ("Mrigashira", [3, 4]),          # Padas 3-4
            ("Ardra", [1, 2, 3, 4]),         # All 4 padas
            ("Punarvasu", [1, 2, 3])         # Padas 1-3
        ],
        "degrees": "60-90",
        "lord": "Mercury",
        "element": "Air"
    },
    "Cancer": {
        "nakshatras": [
            ("Punarvasu", [4]),              # Only 4th pada
            ("Pushya", [1, 2, 3, 4]),        # All 4 padas
            ("Ashlesha", [1, 2, 3, 4])       # All 4 padas
        ],
        "degrees": "90-120",
        "lord": "Moon",
        "element": "Water"
    },
    "Leo": {
        "nakshatras": [
            ("Magha", [1, 2, 3, 4]),         # All 4 padas
            ("Purva Phalguni", [1, 2, 3, 4]), # All 4 padas
            ("Uttara Phalguni", [1])          # Only 1st pada
        ],
        "degrees": "120-150",
        "lord": "Sun",
        "element": "Fire"
    },
    "Virgo": {
        "nakshatras": [
            ("Uttara Phalguni", [2, 3, 4]),  # Padas 2-4
            ("Hasta", [1, 2, 3, 4]),         # All 4 padas
            ("Chitra", [1, 2])               # Padas 1-2
        ],
        "degrees": "150-180",
        "lord": "Mercury",
        "element": "Earth"
    },
    "Libra": {
        "nakshatras": [
            ("Chitra", [3, 4]),              # Padas 3-4
            ("Swati", [1, 2, 3, 4]),         # All 4 padas
            ("Vishakha", [1, 2, 3])          # Padas 1-3
        ],
        "degrees": "180-210",
        "lord": "Venus",
        "element": "Air"
    },
    "Scorpio": {
        "nakshatras": [
            ("Vishakha", [4]),               # Only 4th pada
            ("Anuradha", [1, 2, 3, 4]),      # All 4 padas
            ("Jyeshtha", [1, 2, 3, 4])       # All 4 padas
        ],
        "degrees": "210-240",
        "lord": "Mars",
        "element": "Water"
    },
    "Sagittarius": {
        "nakshatras": [
            ("Mula", [1, 2, 3, 4]),          # All 4 padas
            ("Purva Ashadha", [1, 2, 3, 4]), # All 4 padas
            ("Uttara Ashadha", [1])           # Only 1st pada
        ],
        "degrees": "240-270",
        "lord": "Jupiter",
        "element": "Fire"
    },
    "Capricorn": {
        "nakshatras": [
            ("Uttara Ashadha", [2, 3, 4]),   # Padas 2-4
            ("Shravana", [1, 2, 3, 4]),      # All 4 padas
            ("Dhanishta", [1, 2])            # Padas 1-2
        ],
        "degrees": "270-300",
        "lord": "Saturn",
        "element": "Earth"
    },
    "Aquarius": {
        "nakshatras": [
            ("Dhanishta", [3, 4]),           # Padas 3-4
            ("Shatabhisha", [1, 2, 3, 4]),   # All 4 padas
            ("Purva Bhadrapada", [1, 2, 3])  # Padas 1-3
        ],
        "degrees": "300-330",
        "lord": "Saturn",
        "element": "Air"
    },
    "Pisces": {
        "nakshatras": [
            ("Purva Bhadrapada", [4]),       # Only 4th pada
            ("Uttara Bhadrapada", [1, 2, 3, 4]), # All 4 padas
            ("Revati", [1, 2, 3, 4])         # All 4 padas
        ],
        "degrees": "330-360",
        "lord": "Jupiter",
        "element": "Water"
    }
}

# =============================================================================
# NAKSHATRA SYLLABLES (Each nakshatra has 4 syllables, one per pada)
# =============================================================================

# BPHS Ch.84 verified syllables - see backend/classical_texts/nakshatra_syllables_bphs.json
NAKSHATRA_PADA_SYLLABLES = {
    # Each nakshatra: [Pada1, Pada2, Pada3, Pada4]
    "Ashwini": ["Chu", "Che", "Cho", "La"],
    "Bharani": ["Li", "Lu", "Le", "Lo"],
    "Krittika": ["A", "I", "U", "E"],  # Fixed: standardized vowels
    "Rohini": ["O", "Va", "Vi", "Vu"],
    "Mrigashira": ["Ve", "Vo", "Ka", "Ki"],
    "Ardra": ["Ku", "Gha", "Ng", "Chha"],
    "Punarvasu": ["Ke", "Ko", "Ha", "Hi"],
    "Pushya": ["Hu", "He", "Ho", "Da"],
    "Ashlesha": ["Di", "Du", "De", "Do"],
    "Magha": ["Ma", "Mi", "Mu", "Me"],
    "Purva Phalguni": ["Mo", "Ta", "Ti", "Tu"],
    "Uttara Phalguni": ["Te", "To", "Pa", "Pi"],
    "Hasta": ["Pu", "Sha", "Na", "Tha"],
    "Chitra": ["Pe", "Po", "Ra", "Ri"],
    "Swati": ["Ru", "Re", "Ro", "Ta"],
    "Vishakha": ["Ti", "Tu", "Te", "To"],
    "Anuradha": ["Na", "Ni", "Nu", "Ne"],
    "Jyeshtha": ["No", "Ya", "Yi", "Yu"],
    "Mula": ["Ye", "Yo", "Bha", "Bhi"],  # Fixed: aspirated Bha/Bhi per BPHS
    "Purva Ashadha": ["Bhu", "Dha", "Pha", "Da"],  # Fixed: Bhu, removed duplicate Dha
    "Uttara Ashadha": ["Bhe", "Bho", "Ja", "Ji"],  # Fixed: aspirated Bhe/Bho per BPHS
    "Shravana": ["Khi", "Khu", "Khe", "Kho"],  # Fixed: Kh sounds, not J per BPHS
    "Dhanishta": ["Ga", "Gi", "Gu", "Ge"],
    "Shatabhisha": ["Go", "Sa", "Si", "Su"],
    "Purva Bhadrapada": ["Se", "So", "Da", "Di"],
    "Uttara Bhadrapada": ["Du", "Tha", "Jha", "Da"],
    "Revati": ["De", "Do", "Cha", "Chi"]
}

# =============================================================================
# RASHI NAME SYLLABLES (Derived from constituent nakshatras)
# =============================================================================

def _derive_rashi_syllables() -> Dict[str, List[str]]:
    """Derive syllables for each rashi from its constituent nakshatra padas."""
    rashi_syllables = {}

    for rashi, info in RASHI_NAKSHATRA_MAPPING.items():
        syllables = []
        for nakshatra_name, padas in info["nakshatras"]:
            nak_syllables = NAKSHATRA_PADA_SYLLABLES.get(nakshatra_name, [])
            for pada in padas:
                if 1 <= pada <= len(nak_syllables):
                    syllables.append(nak_syllables[pada - 1])  # 0-indexed
        rashi_syllables[rashi] = syllables

    return rashi_syllables

RASHI_NAME_SYLLABLES = _derive_rashi_syllables()

# Alternative names for rashis (Hindi, Sanskrit)
RASHI_ALIASES = {
    "Aries": ["Mesha", "Mesh"],
    "Taurus": ["Vrishabha", "Vrishab", "Vrish"],
    "Gemini": ["Mithuna", "Mithun"],
    "Cancer": ["Karka", "Karkata", "Kark"],
    "Leo": ["Simha", "Singh"],
    "Virgo": ["Kanya"],
    "Libra": ["Tula"],
    "Scorpio": ["Vrishchika", "Vrishchik", "Vrischik"],
    "Sagittarius": ["Dhanu", "Dhanus"],
    "Capricorn": ["Makara", "Makar"],
    "Aquarius": ["Kumbha", "Kumbh"],
    "Pisces": ["Meena", "Meen"]
}

# =============================================================================
# LETTER TO NAKSHATRA/RASHI REVERSE LOOKUP
# =============================================================================

def _build_letter_mappings() -> Tuple[Dict[str, List[str]], Dict[str, List[str]]]:
    """Build reverse lookup: letter -> nakshatras and letter -> rashis."""
    letter_to_nakshatra = {}
    letter_to_rashi = {}

    # Build letter to nakshatra mapping
    for nakshatra, syllables in NAKSHATRA_PADA_SYLLABLES.items():
        for syllable in syllables:
            key = syllable.lower()
            if key not in letter_to_nakshatra:
                letter_to_nakshatra[key] = []
            if nakshatra not in letter_to_nakshatra[key]:
                letter_to_nakshatra[key].append(nakshatra)

    # Build letter to rashi mapping
    for rashi, syllables in RASHI_NAME_SYLLABLES.items():
        for syllable in syllables:
            key = syllable.lower()
            if key not in letter_to_rashi:
                letter_to_rashi[key] = []
            if rashi not in letter_to_rashi[key]:
                letter_to_rashi[key].append(rashi)

    return letter_to_nakshatra, letter_to_rashi

LETTER_TO_NAKSHATRA, LETTER_TO_RASHI = _build_letter_mappings()

# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class NameAnalysis:
    """Result of analyzing a name against Vedic rules."""
    name: str
    first_syllable: str
    matches_nakshatra: bool
    matched_nakshatra: Optional[str]
    matched_pada: Optional[int]
    matches_rashi: bool
    matched_rashi: Optional[str]
    recommended_syllables: List[str]
    interpretation: str
    harmony_score: float  # 0-1

@dataclass
class FamilyNameCorrelation:
    """Correlation between family member name and chart position."""
    relation: str  # father, mother, child, spouse
    name: str
    relevant_house: int  # 9=father, 4=mother, 5=child, 7=spouse
    house_nakshatra: str
    name_matches: bool
    correlation_strength: str  # strong, moderate, weak, none
    interpretation: str

# =============================================================================
# CORE FUNCTIONS
# =============================================================================

def normalize_rashi(rashi: str) -> Optional[str]:
    """Normalize rashi name to standard English form."""
    rashi_lower = rashi.lower().strip()

    # Check direct match
    for standard in RASHI_NAME_SYLLABLES.keys():
        if rashi_lower == standard.lower():
            return standard

    # Check aliases
    for standard, aliases in RASHI_ALIASES.items():
        if rashi_lower in [a.lower() for a in aliases]:
            return standard

    return None

def get_syllable_from_name(name: str) -> str:
    """Extract the first 1-2 characters as syllable for matching."""
    if not name:
        return ""
    name = name.strip()
    # Try 2 characters first, then 1
    return name[:2].lower() if len(name) >= 2 else name.lower()

def get_rashi_from_syllable(syllable: str) -> List[str]:
    """
    Get rashis that match a given starting syllable.
    Returns list of rashi names.
    """
    syllable = syllable.lower().strip()
    return LETTER_TO_RASHI.get(syllable, [])

def get_nakshatra_from_syllable(syllable: str) -> List[str]:
    """
    Get nakshatras that match a given starting syllable.
    Returns list of nakshatra names.
    """
    syllable = syllable.lower().strip()
    return LETTER_TO_NAKSHATRA.get(syllable, [])

def validate_name_rashi_alignment(name: str, moon_rashi: str) -> Dict:
    """
    Validate if a name aligns with the Moon Rashi.

    Args:
        name: The name to validate
        moon_rashi: The Moon's rashi (sign)

    Returns:
        Dict with alignment analysis
    """
    rashi = normalize_rashi(moon_rashi)
    if not rashi:
        return {
            "valid": False,
            "error": f"Unknown rashi: {moon_rashi}",
            "valid_rashis": list(RASHI_NAME_SYLLABLES.keys())
        }

    if not name:
        return {"valid": False, "error": "Name not provided"}

    syllable = get_syllable_from_name(name)
    rashi_syllables = RASHI_NAME_SYLLABLES.get(rashi, [])

    # Check if name starts with any rashi syllable
    matched_syllable = None
    for syl in rashi_syllables:
        if syllable.startswith(syl.lower()) or name.lower().startswith(syl.lower()):
            matched_syllable = syl
            break

    # Also check which rashis this name COULD belong to
    possible_rashis = get_rashi_from_syllable(syllable)

    return {
        "valid": True,
        "name": name,
        "moon_rashi": rashi,
        "name_syllable": syllable.upper(),
        "matches": matched_syllable is not None,
        "matched_syllable": matched_syllable,
        "rashi_syllables": rashi_syllables,
        "possible_rashis": possible_rashis,
        "interpretation": _generate_rashi_interpretation(name, rashi, matched_syllable, possible_rashis),
        "harmony_score": 1.0 if matched_syllable else (0.5 if rashi in possible_rashis else 0.2)
    }

def validate_name_nakshatra_alignment(name: str, moon_nakshatra: str) -> Dict:
    """
    Validate if a name aligns with the Moon Nakshatra.

    Args:
        name: The name to validate
        moon_nakshatra: The Moon's nakshatra

    Returns:
        Dict with alignment analysis
    """
    if moon_nakshatra not in NAKSHATRA_PADA_SYLLABLES:
        # Try fuzzy match
        for nak in NAKSHATRA_PADA_SYLLABLES.keys():
            if moon_nakshatra.lower() in nak.lower():
                moon_nakshatra = nak
                break
        else:
            return {
                "valid": False,
                "error": f"Unknown nakshatra: {moon_nakshatra}",
                "valid_nakshatras": list(NAKSHATRA_PADA_SYLLABLES.keys())
            }

    if not name:
        return {"valid": False, "error": "Name not provided"}

    syllable = get_syllable_from_name(name)
    nak_syllables = NAKSHATRA_PADA_SYLLABLES.get(moon_nakshatra, [])

    # Check match and identify pada
    matched_syllable = None
    matched_pada = None
    for idx, syl in enumerate(nak_syllables, 1):
        if syllable.startswith(syl.lower()) or name.lower().startswith(syl.lower()):
            matched_syllable = syl
            matched_pada = idx
            break

    possible_nakshatras = get_nakshatra_from_syllable(syllable)

    return {
        "valid": True,
        "name": name,
        "moon_nakshatra": moon_nakshatra,
        "name_syllable": syllable.upper(),
        "matches": matched_syllable is not None,
        "matched_syllable": matched_syllable,
        "matched_pada": matched_pada,
        "nakshatra_syllables": nak_syllables,
        "possible_nakshatras": possible_nakshatras,
        "interpretation": _generate_nakshatra_interpretation(name, moon_nakshatra, matched_syllable, matched_pada),
        "harmony_score": 1.0 if matched_syllable else (0.5 if moon_nakshatra in possible_nakshatras else 0.2)
    }

def _generate_rashi_interpretation(name: str, rashi: str, matched: Optional[str], possible: List[str]) -> str:
    """Generate human-readable interpretation for rashi name alignment."""
    if matched:
        return (f"Name '{name}' starts with '{matched}' which is auspicious for {rashi} Moon. "
                f"This alignment brings natural harmony between name vibration and lunar energy.")
    elif rashi in possible:
        return (f"Name '{name}' has partial alignment with {rashi}. "
                f"While not a primary match, there is some resonance.")
    else:
        syllables = RASHI_NAME_SYLLABLES.get(rashi, [])[:4]
        return (f"Name '{name}' does not align with {rashi} Moon sign. "
                f"Traditional syllables for {rashi}: {', '.join(syllables)}. "
                f"This may indicate the name was chosen for other reasons (family tradition, etc.).")

def _generate_nakshatra_interpretation(name: str, nakshatra: str, matched: Optional[str], pada: Optional[int]) -> str:
    """Generate human-readable interpretation for nakshatra name alignment."""
    if matched:
        return (f"Name '{name}' starts with '{matched}' (Pada {pada} of {nakshatra}). "
                f"This is the ideal alignment according to Vedic naming tradition. "
                f"The name vibration resonates with the Moon's nakshatra at birth.")
    else:
        syllables = NAKSHATRA_PADA_SYLLABLES.get(nakshatra, [])
        return (f"Name '{name}' does not match {nakshatra} nakshatra syllables. "
                f"Traditional syllables: {', '.join(syllables)} (one per pada). "
                f"A name starting with these syllables would create stronger harmony.")

# =============================================================================
# FAMILY NAME CORRELATION
# =============================================================================

# House-relation mapping for family name analysis
RELATION_HOUSE_MAPPING = {
    "father": {"house": 9, "description": "9th house represents father"},
    "mother": {"house": 4, "description": "4th house represents mother"},
    "child": {"house": 5, "description": "5th house represents children"},
    "first_child": {"house": 5, "description": "5th house for first child"},
    "second_child": {"house": 7, "description": "7th from 5th (11th) for second child"},
    "spouse": {"house": 7, "description": "7th house represents spouse"},
    "sibling": {"house": 3, "description": "3rd house represents siblings"},
    "younger_sibling": {"house": 3, "description": "3rd house for younger siblings"},
    "elder_sibling": {"house": 11, "description": "11th house for elder siblings"},
    "grandfather_paternal": {"house": 9, "description": "9th from 9th (5th) for paternal grandfather"},
    "grandmother_paternal": {"house": 4, "description": "4th from 9th (12th) for paternal grandmother"},
}

def get_house_nakshatra(chart_data: Dict, house: int) -> Optional[str]:
    """
    Get the nakshatra of the lord of a house or cusp.

    Args:
        chart_data: Chart digest with house lords and positions
        house: House number (1-12)

    Returns:
        Nakshatra name or None
    """
    # Try to get house lord's nakshatra
    planets = chart_data.get("planets", {})

    # House lord mapping (simplified - ideally from chart computation)
    house_lords = {
        1: chart_data.get("lagna_lord", ""),
        # Would need full house lord computation here
    }

    # For now, look at planet in that house
    for planet, info in planets.items():
        if isinstance(info, dict) and info.get("house") == house:
            return info.get("nakshatra")

    return None

def analyze_family_name_correlation(
    relation: str,
    name: str,
    chart_data: Dict
) -> FamilyNameCorrelation:
    """
    Analyze if a family member's name correlates with the relevant house.

    Args:
        relation: "father", "mother", "child", "spouse", etc.
        name: The family member's name
        chart_data: The native's chart data

    Returns:
        FamilyNameCorrelation with analysis
    """
    relation_info = RELATION_HOUSE_MAPPING.get(relation.lower())
    if not relation_info:
        return FamilyNameCorrelation(
            relation=relation,
            name=name,
            relevant_house=0,
            house_nakshatra="Unknown",
            name_matches=False,
            correlation_strength="none",
            interpretation=f"Unknown relation type: {relation}"
        )

    house = relation_info["house"]
    house_nakshatra = get_house_nakshatra(chart_data, house)

    if not house_nakshatra:
        return FamilyNameCorrelation(
            relation=relation,
            name=name,
            relevant_house=house,
            house_nakshatra="Unknown",
            name_matches=False,
            correlation_strength="none",
            interpretation=f"Could not determine nakshatra for house {house}"
        )

    # Check name against house nakshatra
    validation = validate_name_nakshatra_alignment(name, house_nakshatra)

    if validation.get("matches"):
        strength = "strong"
        interp = (f"{relation.title()}'s name '{name}' matches the {house}th house "
                  f"nakshatra ({house_nakshatra}). This shows karmic alignment.")
    elif validation.get("harmony_score", 0) > 0.4:
        strength = "moderate"
        interp = (f"{relation.title()}'s name has partial resonance with the {house}th "
                  f"house energy. Some alignment present.")
    else:
        strength = "weak"
        syllables = NAKSHATRA_PADA_SYLLABLES.get(house_nakshatra, [])[:2]
        interp = (f"{relation.title()}'s name '{name}' does not match {house}th house "
                  f"nakshatra ({house_nakshatra}). Names starting with {', '.join(syllables)} "
                  f"would show stronger correlation.")

    return FamilyNameCorrelation(
        relation=relation,
        name=name,
        relevant_house=house,
        house_nakshatra=house_nakshatra,
        name_matches=validation.get("matches", False),
        correlation_strength=strength,
        interpretation=interp
    )

# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def get_recommended_syllables_for_rashi(rashi: str) -> Dict:
    """Get all recommended syllables for a rashi with pada details."""
    normalized = normalize_rashi(rashi)
    if not normalized:
        return {"error": f"Unknown rashi: {rashi}"}

    info = RASHI_NAKSHATRA_MAPPING.get(normalized, {})
    syllables = RASHI_NAME_SYLLABLES.get(normalized, [])

    pada_details = []
    for nak_name, padas in info.get("nakshatras", []):
        nak_syls = NAKSHATRA_PADA_SYLLABLES.get(nak_name, [])
        for pada in padas:
            if 1 <= pada <= len(nak_syls):
                pada_details.append({
                    "nakshatra": nak_name,
                    "pada": pada,
                    "syllable": nak_syls[pada - 1]
                })

    return {
        "rashi": normalized,
        "rashi_lord": info.get("lord"),
        "element": info.get("element"),
        "syllables": syllables,
        "pada_breakdown": pada_details,
        "note": "Names starting with these syllables align with this Moon sign."
    }

def analyze_name_complete(
    name: str,
    moon_rashi: str = None,
    moon_nakshatra: str = None
) -> NameAnalysis:
    """
    Complete name analysis against both rashi and nakshatra.

    Args:
        name: Name to analyze
        moon_rashi: Moon's rashi (optional)
        moon_nakshatra: Moon's nakshatra (optional)

    Returns:
        NameAnalysis dataclass with full analysis
    """
    syllable = get_syllable_from_name(name)
    possible_nakshatras = get_nakshatra_from_syllable(syllable)
    possible_rashis = get_rashi_from_syllable(syllable)

    # Check nakshatra match
    matches_nak = False
    matched_nak = None
    matched_pada = None
    nak_syllables = []

    if moon_nakshatra:
        nak_result = validate_name_nakshatra_alignment(name, moon_nakshatra)
        matches_nak = nak_result.get("matches", False)
        matched_nak = moon_nakshatra if matches_nak else None
        matched_pada = nak_result.get("matched_pada")
        nak_syllables = nak_result.get("nakshatra_syllables", [])

    # Check rashi match
    matches_rashi = False
    matched_rashi = None
    rashi_syllables = []

    if moon_rashi:
        rashi_result = validate_name_rashi_alignment(name, moon_rashi)
        matches_rashi = rashi_result.get("matches", False)
        matched_rashi = moon_rashi if matches_rashi else None
        rashi_syllables = rashi_result.get("rashi_syllables", [])

    # Calculate harmony score
    if matches_nak:
        harmony = 1.0
    elif matches_rashi:
        harmony = 0.8
    elif moon_nakshatra in possible_nakshatras:
        harmony = 0.6
    elif moon_rashi and normalize_rashi(moon_rashi) in possible_rashis:
        harmony = 0.5
    else:
        harmony = 0.2

    # Generate interpretation
    if matches_nak:
        interp = (f"Excellent! Name '{name}' perfectly matches {moon_nakshatra} nakshatra "
                  f"(Pada {matched_pada}). This is the ideal Vedic name alignment.")
    elif matches_rashi:
        interp = (f"Good alignment! Name '{name}' matches {moon_rashi} Moon sign syllables. "
                  f"For even better alignment, consider nakshatra-specific syllables.")
    elif possible_nakshatras:
        interp = (f"Name '{name}' resonates with {', '.join(possible_nakshatras[:3])} nakshatra(s). "
                  f"{'This includes your Moon nakshatra!' if moon_nakshatra in possible_nakshatras else ''}")
    else:
        recommended = nak_syllables[:4] if nak_syllables else rashi_syllables[:4]
        interp = (f"Name '{name}' does not match traditional syllables. "
                  f"Consider: {', '.join(recommended)}" if recommended else "")

    return NameAnalysis(
        name=name,
        first_syllable=syllable.upper(),
        matches_nakshatra=matches_nak,
        matched_nakshatra=matched_nak,
        matched_pada=matched_pada,
        matches_rashi=matches_rashi,
        matched_rashi=matched_rashi,
        recommended_syllables=nak_syllables or rashi_syllables,
        interpretation=interp,
        harmony_score=harmony
    )


# =============================================================================
# MODULE EXPORTS
# =============================================================================

__all__ = [
    # Constants
    "RASHI_NAKSHATRA_MAPPING",
    "NAKSHATRA_PADA_SYLLABLES",
    "RASHI_NAME_SYLLABLES",
    "RASHI_ALIASES",
    "LETTER_TO_NAKSHATRA",
    "LETTER_TO_RASHI",
    "RELATION_HOUSE_MAPPING",

    # Data classes
    "NameAnalysis",
    "FamilyNameCorrelation",

    # Functions
    "normalize_rashi",
    "get_syllable_from_name",
    "get_rashi_from_syllable",
    "get_nakshatra_from_syllable",
    "validate_name_rashi_alignment",
    "validate_name_nakshatra_alignment",
    "analyze_family_name_correlation",
    "get_recommended_syllables_for_rashi",
    "analyze_name_complete",
]
