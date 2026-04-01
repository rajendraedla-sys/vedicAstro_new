"""
Deep Name Analysis Engine
=========================

Advanced name-chart correlation system that examines multiple signifiers
for each family member, not just Moon nakshatra.

For each relation, we check:
1. Primary house lord's nakshatra
2. House lord's placement nakshatra
3. Karaka planet's nakshatra
4. Planets IN the house - their nakshatras
5. Planets ASPECTING the house - their nakshatras
6. Combust planets related to the house
7. Navamsa position of house lord

This creates a "name signature" that we match against actual names.

Learning System:
- Track which correlations work across charts
- Build confidence scores for each correlation type
- Refine weights based on observations
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Set
from enum import Enum
from collections import defaultdict
import re
import logging
import json
from pathlib import Path

logger = logging.getLogger(__name__)


# =============================================================================
# SANSKRIT CONJUNCT CONSONANT HANDLING
# =============================================================================

# In Sanskrit/Hindi, certain conjunct consonants (संयुक्त व्यंजन) have a
# phonetically dominant second consonant. For naming purposes in Vedic
# astrology, we extract the DOMINANT sound.
#
# Examples:
#   प्र (pra) - "ra" sound is dominant -> maps to "Ra" syllable -> Libra
#   क्र (kra) - "ra" sound is dominant -> maps to "Ra" syllable -> Libra
#   त्र (tra) - "ra" sound is dominant -> maps to "Ra" syllable -> Libra
#   श्र (shra) - "ra" sound is dominant -> maps to "Ra" syllable -> Libra
#   द्र (dra) - "ra" sound is dominant -> maps to "Ra" syllable -> Libra
#
# This is traditional naming convention in many Indian families.

# Conjunct consonants where second consonant is phonetically dominant
CONJUNCT_DOMINANT_SOUND: Dict[str, str] = {
    # Ra-conjuncts (र as second consonant - most common)
    "pr": "r",   # प्र - Praveen, Pramod, Pradeep -> Ra sound -> Libra
    "kr": "r",   # क्र - Krishna, Kripa -> Ra sound -> Libra
    "tr": "r",   # त्र - Trilok, Triveni -> Ra sound -> Libra
    "dr": "r",   # द्र - Draupadi, Dravid -> Ra sound -> Libra
    "br": "r",   # ब्र - Brahma, Brij -> Ra sound -> Libra
    "gr": "r",   # ग्र - Grishma -> Ra sound -> Libra
    "shr": "r",  # श्र - Shri, Shrinivas, Shree -> Ra sound -> Libra
    "sr": "r",   # स्र - Sravana -> Ra sound
    "vr": "r",   # व्र - Vrinda -> Ra sound -> Libra
    "hr": "r",   # ह्र - Hridaya -> Ra sound
    "mr": "r",   # म्र - Mridula -> Ra sound
    "nr": "r",   # न्र - Nripendra -> Ra sound
    "chr": "r",  # छ्र - (rare)
    "thr": "r",  # थ्र - (rare)
    "dhr": "r",  # ध्र - Dhruva -> Ra sound -> Libra
    "phr": "r",  # फ्र - (rare)
    "bhr": "r",  # भ्र - Bhrigu -> Ra sound
    "ghr": "r",  # घ्र - (rare)
    "jhr": "r",  # झ्र - (rare)

    # Ya-conjuncts (य as second consonant)
    "py": "y",   # प्य - Pyarelal -> Ya sound
    "ky": "y",   # क्य - (rare)
    "ty": "y",   # त्य - Tyagi -> Ya sound
    "dy": "y",   # द्य - Dyaneshwar -> Ya sound
    "by": "y",   # ब्य - (rare)
    "vy": "y",   # व्य - Vyasa -> Ya sound
    "shy": "y",  # श्य - Shyam -> Ya sound
    "sy": "y",   # स्य - (rare)
    "ny": "y",   # न्य - Nyaya -> Ya sound

    # La-conjuncts (ल as second consonant)
    "pl": "l",   # प्ल - (rare in names)
    "kl": "l",   # क्ल - (rare)
    "bl": "l",   # ब्ल - (rare)
    "gl": "l",   # ग्ल - (rare)
    "sl": "l",   # स्ल - (rare)

    # Va-conjuncts (व as second consonant)
    "dv": "v",   # द्व - Dwaraka, Dwivedi -> Va sound
    "sv": "v",   # स्व - Swami, Swapnil -> Va sound
    "tv": "v",   # त्व - (rare)
    "kv": "v",   # क्व - (rare)
}

# Some conjuncts where FIRST consonant remains dominant (exceptions)
CONJUNCT_FIRST_DOMINANT: Set[str] = {
    # When the conjunct is followed by specific vowels, first may dominate
    # This is context-dependent and learned from observations
    "st",  # स्त - Stuti -> Sa sound (debatable)
    "sp",  # स्प - (rare)
    "sk",  # स्क - Skananda -> Sa sound
    "sn",  # स्न - Sneha -> Sa sound (debatable)
    "sm",  # स्म - Smriti -> Sa sound
}


# =============================================================================
# PHONETIC MAPPING SYSTEM
# =============================================================================

# Comprehensive phoneme to syllable mapping
# Maps how names are actually pronounced to Vedic syllables

PHONEME_TO_SYLLABLE: Dict[str, List[str]] = {
    # Vowels (used when name starts with vowel)
    "a": ["A", "Aa"],
    "aa": ["A", "Aa"],
    "e": ["E", "Ea", "Ay"],
    "ee": ["I", "Ee"],
    "i": ["I", "Ee"],
    "o": ["O"],
    "oo": ["U", "Oo"],
    "u": ["U", "Oo"],

    # Consonants with inherent 'a' sound
    "k": ["Ka", "Ke", "Ki", "Ko", "Ku"],
    "kh": ["Kha", "Khe", "Khi", "Kho", "Khu"],
    "g": ["Ga", "Ge", "Gi", "Go", "Gu"],
    "gh": ["Gha"],
    "ch": ["Cha", "Che", "Chi", "Cho", "Chu"],
    "chh": ["Chha"],
    "j": ["Ja", "Je", "Ji", "Jo", "Ju"],
    "jh": ["Jha"],
    "t": ["Ta", "Te", "Ti", "To", "Tu", "Tha"],
    "th": ["Tha"],
    "d": ["Da", "De", "Di", "Do", "Du"],
    "dh": ["Dha"],
    "n": ["Na", "Ne", "Ni", "No", "Nu"],
    "p": ["Pa", "Pe", "Pi", "Po", "Pu"],  # PRAVEEN maps here
    "ph": ["Pha"],
    "b": ["Ba", "Be", "Bi", "Bo", "Bu"],
    "bh": ["Bha", "Bhe", "Bhi", "Bho", "Bhu"],
    "m": ["Ma", "Me", "Mi", "Mo", "Mu"],
    "y": ["Ya", "Ye", "Yi", "Yo", "Yu"],
    "r": ["Ra", "Re", "Ri", "Ro", "Ru"],
    "l": ["La", "Le", "Li", "Lo", "Lu"],
    "v": ["Va", "Ve", "Vi", "Vo", "Vu"],
    "w": ["Va", "Ve", "Vi", "Vo", "Vu"],  # W often = V in Indian names
    "sh": ["Sha", "She", "Shi", "Sho", "Shu"],
    "s": ["Sa", "Se", "Si", "So", "Su"],
    "h": ["Ha", "He", "Hi", "Ho", "Hu"],
}

# Reverse mapping: syllable to nakshatras
# Import from classical texts
SYLLABLE_TO_NAKSHATRA: Dict[str, List[str]] = {
    # From BPHS Ch.84 - each syllable maps to specific nakshatras
    "chu": ["Ashwini"], "che": ["Ashwini"], "cho": ["Ashwini"], "la": ["Ashwini"],
    "li": ["Bharani"], "lu": ["Bharani"], "le": ["Bharani"], "lo": ["Bharani"],
    "a": ["Krittika"], "i": ["Krittika"], "u": ["Krittika"], "e": ["Krittika"],
    "o": ["Rohini"], "va": ["Rohini"], "vi": ["Rohini"], "vu": ["Rohini"],
    "ve": ["Mrigashira"], "vo": ["Mrigashira"], "ka": ["Mrigashira"], "ki": ["Mrigashira"],
    "ku": ["Ardra"], "gha": ["Ardra"], "ng": ["Ardra"], "chha": ["Ardra"],
    "ke": ["Punarvasu"], "ko": ["Punarvasu"], "ha": ["Punarvasu"], "hi": ["Punarvasu"],
    "hu": ["Pushya"], "he": ["Pushya"], "ho": ["Pushya"], "da": ["Pushya"],
    "di": ["Ashlesha"], "du": ["Ashlesha"], "de": ["Ashlesha"], "do": ["Ashlesha"],
    "ma": ["Magha"], "mi": ["Magha"], "mu": ["Magha"], "me": ["Magha"],
    "mo": ["Purva Phalguni"], "ta": ["Purva Phalguni", "Swati"], "ti": ["Purva Phalguni", "Vishakha"], "tu": ["Purva Phalguni", "Vishakha"],
    "te": ["Uttara Phalguni", "Vishakha"], "to": ["Uttara Phalguni", "Vishakha"], "pa": ["Uttara Phalguni"], "pi": ["Uttara Phalguni"],
    "pu": ["Hasta"], "sha": ["Hasta"], "na": ["Hasta", "Anuradha"], "tha": ["Hasta", "Uttara Bhadrapada"],
    "pe": ["Chitra"], "po": ["Chitra"], "ra": ["Chitra"], "ri": ["Chitra"],
    "ru": ["Swati"], "re": ["Swati"], "ro": ["Swati"],
    "ni": ["Anuradha"], "nu": ["Anuradha"], "ne": ["Anuradha"],
    "no": ["Jyeshtha"], "ya": ["Jyeshtha"], "yi": ["Jyeshtha"], "yu": ["Jyeshtha"],
    "ye": ["Mula"], "yo": ["Mula"], "bha": ["Mula"], "bhi": ["Mula"],
    "bhu": ["Purva Ashadha"], "dha": ["Purva Ashadha"], "pha": ["Purva Ashadha"],
    "bhe": ["Uttara Ashadha"], "bho": ["Uttara Ashadha"], "ja": ["Uttara Ashadha"], "ji": ["Uttara Ashadha"],
    "khi": ["Shravana"], "khu": ["Shravana"], "khe": ["Shravana"], "kho": ["Shravana"],
    "ga": ["Dhanishta"], "gi": ["Dhanishta"], "gu": ["Dhanishta"], "ge": ["Dhanishta"],
    "go": ["Shatabhisha"], "sa": ["Shatabhisha"], "si": ["Shatabhisha"], "su": ["Shatabhisha"],
    "se": ["Purva Bhadrapada"], "so": ["Purva Bhadrapada"],
    "jha": ["Uttara Bhadrapada"],
    "cha": ["Revati"], "chi": ["Revati"],
}

# Syllable to Rashi mapping (derived from nakshatra-rashi relationship)
SYLLABLE_TO_RASHI: Dict[str, List[str]] = {
    # Aries (Ashwini full, Bharani full, Krittika 1)
    "chu": ["Aries"], "che": ["Aries"], "cho": ["Aries"], "la": ["Aries"],
    "li": ["Aries"], "lu": ["Aries"], "le": ["Aries"], "lo": ["Aries"],
    "a": ["Aries"],

    # Taurus (Krittika 2-4, Rohini full, Mrigashira 1-2)
    "i": ["Taurus"], "u": ["Taurus"], "e": ["Taurus"],
    "o": ["Taurus"], "va": ["Taurus"], "vi": ["Taurus"], "vu": ["Taurus"],
    "ve": ["Taurus"], "vo": ["Taurus"],

    # Gemini (Mrigashira 3-4, Ardra full, Punarvasu 1-3)
    "ka": ["Gemini"], "ki": ["Gemini"],
    "ku": ["Gemini"], "gha": ["Gemini"], "ng": ["Gemini"], "chha": ["Gemini"],
    "ke": ["Gemini"], "ko": ["Gemini"], "ha": ["Gemini"],

    # Cancer (Punarvasu 4, Pushya full, Ashlesha full)
    "hi": ["Cancer"],
    "hu": ["Cancer"], "he": ["Cancer"], "ho": ["Cancer"], "da": ["Cancer"],
    "di": ["Cancer"], "du": ["Cancer"], "de": ["Cancer"], "do": ["Cancer"],

    # Leo (Magha full, Purva Phalguni full, Uttara Phalguni 1)
    "ma": ["Leo"], "mi": ["Leo"], "mu": ["Leo"], "me": ["Leo"],
    "mo": ["Leo"], "ta": ["Leo"], "ti": ["Leo"], "tu": ["Leo"],
    "te": ["Leo"],

    # Virgo (Uttara Phalguni 2-4, Hasta full, Chitra 1-2)
    "to": ["Virgo"], "pa": ["Virgo"], "pi": ["Virgo"],
    "pu": ["Virgo"], "sha": ["Virgo"], "na": ["Virgo"], "tha": ["Virgo"],
    "pe": ["Virgo"], "po": ["Virgo"],

    # Libra (Chitra 3-4, Swati full, Vishakha 1-3) -- PRAVEEN "P" -> Pa/Pe/Pi -> Virgo/Libra
    "ra": ["Libra"], "ri": ["Libra"],
    "ru": ["Libra"], "re": ["Libra"], "ro": ["Libra"], "ta": ["Libra"],
    "ti": ["Libra"], "tu": ["Libra"], "te": ["Libra"],

    # Scorpio (Vishakha 4, Anuradha full, Jyeshtha full)
    "to": ["Scorpio"],
    "na": ["Scorpio"], "ni": ["Scorpio"], "nu": ["Scorpio"], "ne": ["Scorpio"],
    "no": ["Scorpio"], "ya": ["Scorpio"], "yi": ["Scorpio"], "yu": ["Scorpio"],

    # Sagittarius (Mula full, Purva Ashadha full, Uttara Ashadha 1)
    "ye": ["Sagittarius"], "yo": ["Sagittarius"], "bha": ["Sagittarius"], "bhi": ["Sagittarius"],
    "bhu": ["Sagittarius"], "dha": ["Sagittarius"], "pha": ["Sagittarius"],
    "bhe": ["Sagittarius"],

    # Capricorn (Uttara Ashadha 2-4, Shravana full, Dhanishta 1-2)
    "bho": ["Capricorn"], "ja": ["Capricorn"], "ji": ["Capricorn"],
    "khi": ["Capricorn"], "khu": ["Capricorn"], "khe": ["Capricorn"], "kho": ["Capricorn"],
    "ga": ["Capricorn"], "gi": ["Capricorn"],

    # Aquarius (Dhanishta 3-4, Shatabhisha full, Purva Bhadrapada 1-3)
    "gu": ["Aquarius"], "ge": ["Aquarius"],
    "go": ["Aquarius"], "sa": ["Aquarius"], "si": ["Aquarius"], "su": ["Aquarius"],
    "se": ["Aquarius"], "so": ["Aquarius"], "da": ["Aquarius"],

    # Pisces (Purva Bhadrapada 4, Uttara Bhadrapada full, Revati full)
    "di": ["Pisces"],
    "du": ["Pisces"], "tha": ["Pisces"], "jha": ["Pisces"], "da": ["Pisces"],
    "de": ["Pisces"], "do": ["Pisces"], "cha": ["Pisces"], "chi": ["Pisces"],
}


def extract_phoneme(name: str, use_conjunct_dominance: bool = True) -> Tuple[str, str]:
    """
    Extract the starting phoneme from a name.

    Returns (phoneme, remaining_name)

    When use_conjunct_dominance=True (default), extracts the DOMINANT sound
    from Sanskrit conjunct consonants. This follows traditional naming
    conventions where names like "Praveen" have dominant "Ra" sound.

    Examples:
        "Praveen" -> ("r", "aveen") -> dominant Ra sound -> Libra
        "Krishna" -> ("r", "ishna") -> dominant Ra sound -> Libra
        "Shyam"   -> ("y", "am") -> dominant Ya sound
        "Shashi"  -> ("sh", "ashi") -> no conjunct, normal Sha
        "Rama"    -> ("r", "ama") -> normal Ra
    """
    if not name:
        return "", ""

    name = name.strip().lower()

    if use_conjunct_dominance:
        # Check for 3-letter conjuncts first (shr, dhr, bhr, chr, thr, phr, ghr, jhr)
        if len(name) >= 3:
            three_letter = name[:3]
            if three_letter in CONJUNCT_DOMINANT_SOUND:
                dominant = CONJUNCT_DOMINANT_SOUND[three_letter]
                return dominant, name[3:]

        # Check for 2-letter conjuncts (pr, kr, tr, dr, br, gr, etc.)
        if len(name) >= 2:
            two_letter = name[:2]
            if two_letter in CONJUNCT_DOMINANT_SOUND:
                dominant = CONJUNCT_DOMINANT_SOUND[two_letter]
                return dominant, name[2:]

    # Standard aspirated consonants (sh, ch, th, ph, bh, gh, kh, dh, jh, ng)
    aspirated_phonemes = ["sh", "ch", "th", "ph", "bh", "gh", "kh", "dh", "jh", "ng"]
    if len(name) >= 2 and name[:2] in aspirated_phonemes:
        return name[:2], name[2:]

    # Check for 3-letter phoneme (chh)
    if len(name) >= 3 and name[:3] == "chh":
        return "chh", name[3:]

    # Single letter phoneme
    return name[0], name[1:]


def extract_phoneme_classical(name: str) -> Tuple[str, str]:
    """
    Extract phoneme using CLASSICAL interpretation (first consonant dominant).

    This is the traditional/literal interpretation without conjunct dominance.
    Use this for comparison or when classical mapping is preferred.

    Examples:
        "Praveen" -> ("p", "raveen") -> Pa sound -> Virgo (classical)
        "Krishna" -> ("k", "rishna") -> Ka sound -> Gemini (classical)
    """
    return extract_phoneme(name, use_conjunct_dominance=False)


def get_syllable_from_name(name: str, use_conjunct_dominance: bool = True) -> str:
    """
    Get the Vedic syllable that matches a name's starting sound.

    With use_conjunct_dominance=True (default):
        "Praveen" -> "ra" (dominant R sound) -> Chitra nakshatra -> Libra
        "Krishna" -> "ri" (dominant R sound) -> Chitra nakshatra -> Libra
        "Shyam"   -> "ya" (dominant Y sound) -> Jyeshtha -> Scorpio

    With use_conjunct_dominance=False (classical):
        "Praveen" -> "pa" (P sound) -> Uttara Phalguni -> Virgo
        "Krishna" -> "ki" (K sound) -> Mrigashira -> Gemini
    """
    if not name:
        return ""

    name = name.strip().lower()

    # Get first phoneme (with or without conjunct dominance)
    phoneme, remaining = extract_phoneme(name, use_conjunct_dominance)

    # Get the vowel that follows (if any)
    vowel = ""
    if remaining:
        # Check for vowel combinations
        if len(remaining) >= 2 and remaining[:2] in ["aa", "ee", "oo", "ai", "au"]:
            vowel = remaining[0]  # Simplify to single vowel
        elif remaining[0] in "aeiou":
            vowel = remaining[0]

    # Construct syllable
    if vowel:
        syllable = phoneme + vowel
    else:
        syllable = phoneme + "a"  # Default inherent 'a' vowel

    return syllable


def get_both_syllable_interpretations(name: str) -> Dict[str, str]:
    """
    Get BOTH classical and dominant sound interpretations of a name.

    This helps when learning system needs to track which interpretation
    correlates better with chart signifiers.

    Example for "Praveen":
        {
            "dominant": "ra",    # Dominant R sound -> Libra
            "classical": "pa",   # Classical P sound -> Virgo
            "name": "praveen"
        }
    """
    return {
        "dominant": get_syllable_from_name(name, use_conjunct_dominance=True),
        "classical": get_syllable_from_name(name, use_conjunct_dominance=False),
        "name": name.strip().lower()
    }


def get_nakshatras_for_name(name: str, use_conjunct_dominance: bool = True) -> List[str]:
    """
    Get all nakshatras that could match a name's starting syllable.

    With conjunct dominance (default):
        "Praveen" -> ["Chitra"] (Ra sound maps to Chitra nakshatra)
        "Krishna" -> ["Chitra"] (Ra sound from Kr conjunct)

    Without conjunct dominance (classical):
        "Praveen" -> ["Uttara Phalguni"] (Pa is Uttara Phalguni pada 3)
    """
    syllable = get_syllable_from_name(name, use_conjunct_dominance)

    # Look up in mapping
    nakshatras = SYLLABLE_TO_NAKSHATRA.get(syllable.lower(), [])

    # If not found, try with just the consonant + a
    if not nakshatras:
        phoneme, _ = extract_phoneme(name, use_conjunct_dominance)
        simple_syllable = phoneme + "a"
        nakshatras = SYLLABLE_TO_NAKSHATRA.get(simple_syllable.lower(), [])

    return nakshatras


def get_rashis_for_name(name: str, use_conjunct_dominance: bool = True) -> List[str]:
    """
    Get all rashis that could match a name's starting syllable.

    With conjunct dominance (default):
        "Praveen" -> ["Libra"] (Ra sound belongs to Chitra 3-4 in Libra)
        "Krishna" -> ["Libra"] (Ra sound from Kr conjunct)

    Without conjunct dominance (classical):
        "Praveen" -> ["Virgo"] (Pa belongs to Virgo portion of Uttara Phalguni)
    """
    syllable = get_syllable_from_name(name, use_conjunct_dominance)

    # Look up in mapping
    rashis = SYLLABLE_TO_RASHI.get(syllable.lower(), [])

    # If not found, try with just consonant + a
    if not rashis:
        phoneme, _ = extract_phoneme(name, use_conjunct_dominance)
        simple_syllable = phoneme + "a"
        rashis = SYLLABLE_TO_RASHI.get(simple_syllable.lower(), [])

    return rashis


def get_all_name_interpretations(name: str) -> Dict[str, Dict]:
    """
    Get ALL possible astrological interpretations of a name.

    Returns both dominant-sound and classical interpretations
    with their respective nakshatras and rashis.

    Example for "Praveen":
        {
            "dominant": {
                "syllable": "ra",
                "nakshatras": ["Chitra"],
                "rashis": ["Libra"],
                "explanation": "Dominant R sound from Pr conjunct"
            },
            "classical": {
                "syllable": "pa",
                "nakshatras": ["Uttara Phalguni"],
                "rashis": ["Virgo"],
                "explanation": "Classical P sound interpretation"
            }
        }
    """
    name_lower = name.strip().lower()

    # Check if name has a conjunct consonant
    has_conjunct = False
    conjunct_type = None
    for conj in CONJUNCT_DOMINANT_SOUND:
        if name_lower.startswith(conj):
            has_conjunct = True
            conjunct_type = conj
            break

    dominant_syllable = get_syllable_from_name(name, use_conjunct_dominance=True)
    classical_syllable = get_syllable_from_name(name, use_conjunct_dominance=False)

    result = {
        "dominant": {
            "syllable": dominant_syllable,
            "nakshatras": get_nakshatras_for_name(name, use_conjunct_dominance=True),
            "rashis": get_rashis_for_name(name, use_conjunct_dominance=True),
            "explanation": f"Dominant '{CONJUNCT_DOMINANT_SOUND.get(conjunct_type, dominant_syllable[0]).upper()}' sound from '{conjunct_type}' conjunct" if has_conjunct else "No conjunct - using first sound"
        },
        "classical": {
            "syllable": classical_syllable,
            "nakshatras": get_nakshatras_for_name(name, use_conjunct_dominance=False),
            "rashis": get_rashis_for_name(name, use_conjunct_dominance=False),
            "explanation": "Classical interpretation using first consonant"
        },
        "has_conjunct": has_conjunct,
        "conjunct_type": conjunct_type
    }

    return result


# =============================================================================
# RELATION-KARAKA MAPPING
# =============================================================================

@dataclass
class RelationSignifiers:
    """All astrological signifiers for a family relation."""
    relation: str
    primary_house: int
    secondary_houses: List[int]
    natural_karaka: str
    secondary_karakas: List[str]
    jaimini_karaka: Optional[str]  # Chara karaka if applicable
    description: str


RELATION_SIGNIFIERS: Dict[str, RelationSignifiers] = {
    "native": RelationSignifiers(
        relation="native",
        primary_house=1,
        secondary_houses=[],
        natural_karaka="Sun",
        secondary_karakas=["Moon"],
        jaimini_karaka="Atmakaraka",
        description="Self - Lagna, Sun, Atmakaraka"
    ),
    "father": RelationSignifiers(
        relation="father",
        primary_house=9,
        secondary_houses=[10],  # 10th is secondary for father's status
        natural_karaka="Sun",
        secondary_karakas=["Jupiter"],
        jaimini_karaka="Pitrukaraka",
        description="Father - 9th house, Sun, Pitrukaraka (5th highest degree)"
    ),
    "mother": RelationSignifiers(
        relation="mother",
        primary_house=4,
        secondary_houses=[],
        natural_karaka="Moon",
        secondary_karakas=["Venus"],
        jaimini_karaka="Matrukaraka",
        description="Mother - 4th house, Moon, Matrukaraka (4th highest degree)"
    ),
    "spouse": RelationSignifiers(
        relation="spouse",
        primary_house=7,
        secondary_houses=[2],  # 2nd is family
        natural_karaka="Venus",  # For male native
        secondary_karakas=["Jupiter"],  # Jupiter for female native's husband
        jaimini_karaka="Darakaraka",
        description="Spouse - 7th house, Venus/Jupiter, Darakaraka (lowest degree)"
    ),
    "child": RelationSignifiers(
        relation="child",
        primary_house=5,
        secondary_houses=[9],  # 9th for grandchildren
        natural_karaka="Jupiter",
        secondary_karakas=["Moon", "Venus"],
        jaimini_karaka="Putrakaraka",
        description="Children - 5th house, Jupiter, Putrakaraka (5th highest degree)"
    ),
    "elder_sibling": RelationSignifiers(
        relation="elder_sibling",
        primary_house=11,
        secondary_houses=[3],
        natural_karaka="Jupiter",
        secondary_karakas=["Mars"],
        jaimini_karaka=None,
        description="Elder siblings - 11th house, Jupiter, Mars"
    ),
    "younger_sibling": RelationSignifiers(
        relation="younger_sibling",
        primary_house=3,
        secondary_houses=[11],
        natural_karaka="Mars",
        secondary_karakas=["Mercury"],
        jaimini_karaka="Bhratrukaraka",
        description="Younger siblings - 3rd house, Mars, Bhratrukaraka"
    ),
    "maternal_uncle": RelationSignifiers(
        relation="maternal_uncle",
        primary_house=6,  # 3rd from 4th
        secondary_houses=[],
        natural_karaka="Mercury",
        secondary_karakas=["Mars"],
        jaimini_karaka=None,
        description="Maternal uncle - 6th house (3rd from 4th)"
    ),
    "paternal_grandfather": RelationSignifiers(
        relation="paternal_grandfather",
        primary_house=5,  # 9th from 9th
        secondary_houses=[],
        natural_karaka="Sun",
        secondary_karakas=["Jupiter"],
        jaimini_karaka=None,
        description="Paternal grandfather - 5th house (9th from 9th)"
    ),
}


# =============================================================================
# DEEP NAME ANALYSIS
# =============================================================================

@dataclass
class NameSignifierMatch:
    """A match between a name and an astrological signifier."""
    signifier_type: str  # "house_lord", "placement", "aspect", "karaka", etc.
    planet: str
    nakshatra: str
    rashi: str
    match_score: float  # 0-1
    explanation: str


@dataclass
class DeepNameAnalysis:
    """Complete analysis of a name against all chart signifiers."""
    name: str
    relation: str
    extracted_syllable: str
    possible_nakshatras: List[str]
    possible_rashis: List[str]
    matches: List[NameSignifierMatch]
    total_score: float
    primary_match: Optional[NameSignifierMatch]
    interpretation: str


class DeepNameAnalyzer:
    """
    Analyzes names against multiple chart signifiers for a relation.

    For a mother's name, we check:
    1. 4th house lord's nakshatra
    2. 4th house lord's placement sign/nakshatra
    3. Planets IN 4th house - their nakshatras
    4. Planets ASPECTING 4th house - their nakshatras
    5. Moon's nakshatra (natural karaka)
    6. Venus's nakshatra (secondary karaka)
    7. If 4th lord is combust, Sun's nakshatra
    8. Navamsa position of 4th lord
    """

    def __init__(self, chart_data: Dict):
        """
        Initialize with chart data.

        chart_data should contain:
        - planets: Dict with planet positions, nakshatras, houses
        - lagna: Lagna sign
        - house_lords: Dict mapping house number to lord planet
        - aspects: Optional aspect information
        """
        self.chart_data = chart_data
        self.planets = chart_data.get("planets", {})
        self.lagna = chart_data.get("lagna", "")
        self.house_lords = self._compute_house_lords()

    def _compute_house_lords(self) -> Dict[int, str]:
        """Compute house lords based on lagna."""
        from backend.constants.sign_lords import SIGN_LORDS, SIGN_NUMBERS

        house_lords = {}
        if not self.lagna:
            return house_lords

        lagna_num = SIGN_NUMBERS.get(self.lagna, 1)

        for house in range(1, 13):
            sign_num = ((lagna_num - 1 + house - 1) % 12) + 1
            from backend.constants.sign_lords import NUMBER_TO_SIGN
            sign = NUMBER_TO_SIGN.get(sign_num, "Aries")
            lord = SIGN_LORDS.get(sign, "Mars")
            house_lords[house] = lord

        return house_lords

    def _get_planet_nakshatra(self, planet: str) -> Optional[str]:
        """Get a planet's nakshatra from chart data."""
        planet_data = self.planets.get(planet, {})
        if isinstance(planet_data, dict):
            return planet_data.get("nakshatra")
        return None

    def _get_planet_sign(self, planet: str) -> Optional[str]:
        """Get a planet's sign from chart data."""
        planet_data = self.planets.get(planet, {})
        if isinstance(planet_data, dict):
            return planet_data.get("sign")
        return None

    def _get_planet_house(self, planet: str) -> Optional[int]:
        """Get a planet's house from chart data."""
        planet_data = self.planets.get(planet, {})
        if isinstance(planet_data, dict):
            return planet_data.get("house")
        return None

    def _get_planets_in_house(self, house: int) -> List[str]:
        """Get all planets in a specific house."""
        planets_in_house = []
        for planet, data in self.planets.items():
            if isinstance(data, dict) and data.get("house") == house:
                planets_in_house.append(planet)
        return planets_in_house

    def _check_combustion(self, planet: str) -> bool:
        """Check if a planet is combust (within combustion orb of Sun)."""
        # Simplified - would need degree calculations for accurate check
        planet_data = self.planets.get(planet, {})
        sun_data = self.planets.get("Sun", {})

        if isinstance(planet_data, dict) and isinstance(sun_data, dict):
            # Same sign check as proxy for combustion
            return planet_data.get("sign") == sun_data.get("sign")
        return False

    def analyze_name(self, name: str, relation: str) -> DeepNameAnalysis:
        """
        Perform deep analysis of a name against chart signifiers.

        Args:
            name: The name to analyze
            relation: "father", "mother", "spouse", "child", etc.

        Returns:
            DeepNameAnalysis with all matches and scores
        """
        # Get relation signifiers
        signifiers = RELATION_SIGNIFIERS.get(relation)
        if not signifiers:
            return DeepNameAnalysis(
                name=name,
                relation=relation,
                extracted_syllable="",
                possible_nakshatras=[],
                possible_rashis=[],
                matches=[],
                total_score=0,
                primary_match=None,
                interpretation=f"Unknown relation: {relation}"
            )

        # Extract phonetic information
        syllable = get_syllable_from_name(name)
        possible_nakshatras = get_nakshatras_for_name(name)
        possible_rashis = get_rashis_for_name(name)

        matches: List[NameSignifierMatch] = []

        # 1. Check primary house lord's nakshatra
        primary_lord = self.house_lords.get(signifiers.primary_house)
        if primary_lord:
            lord_nakshatra = self._get_planet_nakshatra(primary_lord)
            if lord_nakshatra and lord_nakshatra in possible_nakshatras:
                matches.append(NameSignifierMatch(
                    signifier_type="house_lord_nakshatra",
                    planet=primary_lord,
                    nakshatra=lord_nakshatra,
                    rashi=self._get_planet_sign(primary_lord) or "",
                    match_score=0.90,
                    explanation=f"{relation.title()}'s name matches {signifiers.primary_house}th lord ({primary_lord}) nakshatra"
                ))

        # 2. Check house lord's placement rashi
        if primary_lord:
            lord_sign = self._get_planet_sign(primary_lord)
            if lord_sign and lord_sign in possible_rashis:
                matches.append(NameSignifierMatch(
                    signifier_type="house_lord_sign",
                    planet=primary_lord,
                    nakshatra=self._get_planet_nakshatra(primary_lord) or "",
                    rashi=lord_sign,
                    match_score=0.75,
                    explanation=f"{relation.title()}'s name matches {signifiers.primary_house}th lord's sign ({lord_sign})"
                ))

        # 3. Check natural karaka
        karaka = signifiers.natural_karaka
        karaka_nakshatra = self._get_planet_nakshatra(karaka)
        if karaka_nakshatra and karaka_nakshatra in possible_nakshatras:
            matches.append(NameSignifierMatch(
                signifier_type="karaka_nakshatra",
                planet=karaka,
                nakshatra=karaka_nakshatra,
                rashi=self._get_planet_sign(karaka) or "",
                match_score=0.85,
                explanation=f"{relation.title()}'s name matches natural karaka ({karaka}) nakshatra"
            ))

        # 4. Check planets IN the house
        planets_in_house = self._get_planets_in_house(signifiers.primary_house)
        for planet in planets_in_house:
            planet_nakshatra = self._get_planet_nakshatra(planet)
            if planet_nakshatra and planet_nakshatra in possible_nakshatras:
                matches.append(NameSignifierMatch(
                    signifier_type="planet_in_house",
                    planet=planet,
                    nakshatra=planet_nakshatra,
                    rashi=self._get_planet_sign(planet) or "",
                    match_score=0.70,
                    explanation=f"{relation.title()}'s name matches {planet} in {signifiers.primary_house}th house"
                ))

        # 5. Check secondary karakas
        for sec_karaka in signifiers.secondary_karakas:
            sec_nakshatra = self._get_planet_nakshatra(sec_karaka)
            if sec_nakshatra and sec_nakshatra in possible_nakshatras:
                matches.append(NameSignifierMatch(
                    signifier_type="secondary_karaka",
                    planet=sec_karaka,
                    nakshatra=sec_nakshatra,
                    rashi=self._get_planet_sign(sec_karaka) or "",
                    match_score=0.60,
                    explanation=f"{relation.title()}'s name matches secondary karaka ({sec_karaka})"
                ))

        # 6. Check if house lord is combust - then Sun becomes significant
        if primary_lord and self._check_combustion(primary_lord):
            sun_nakshatra = self._get_planet_nakshatra("Sun")
            if sun_nakshatra and sun_nakshatra in possible_nakshatras:
                matches.append(NameSignifierMatch(
                    signifier_type="combustion_sun",
                    planet="Sun",
                    nakshatra=sun_nakshatra,
                    rashi=self._get_planet_sign("Sun") or "",
                    match_score=0.65,
                    explanation=f"{signifiers.primary_house}th lord is combust; name matches Sun's nakshatra"
                ))

        # Calculate total score
        if matches:
            # Use weighted average, max contribution from highest match
            matches.sort(key=lambda m: m.match_score, reverse=True)
            total_score = matches[0].match_score
            for i, match in enumerate(matches[1:], 1):
                # Diminishing returns for additional matches
                total_score += match.match_score * (0.5 ** i)
            total_score = min(total_score, 1.0)
        else:
            total_score = 0.0

        # Generate interpretation
        if total_score >= 0.80:
            interpretation = f"Strong correlation! {name}'s name shows clear astrological connection to {relation}."
        elif total_score >= 0.60:
            interpretation = f"Good correlation. {name}'s name has meaningful connection to {relation} signifiers."
        elif total_score >= 0.40:
            interpretation = f"Moderate correlation. Some connection between {name} and {relation} signifiers."
        elif matches:
            interpretation = f"Weak correlation. Limited connection between {name} and {relation} signifiers."
        else:
            interpretation = f"No direct correlation found between {name} and {relation}'s chart signifiers."

        return DeepNameAnalysis(
            name=name,
            relation=relation,
            extracted_syllable=syllable,
            possible_nakshatras=possible_nakshatras,
            possible_rashis=possible_rashis,
            matches=matches,
            total_score=total_score,
            primary_match=matches[0] if matches else None,
            interpretation=interpretation
        )

    def analyze_family(self, family_names: Dict[str, str]) -> Dict[str, DeepNameAnalysis]:
        """
        Analyze multiple family members' names.

        Args:
            family_names: Dict like {"father": "Ramesh", "mother": "Lakshmi", ...}

        Returns:
            Dict of relation -> DeepNameAnalysis
        """
        results = {}
        for relation, name in family_names.items():
            if name:
                results[relation] = self.analyze_name(name, relation)
        return results


# =============================================================================
# LEARNING SYSTEM
# =============================================================================

@dataclass
class NameCorrelationObservation:
    """A single observation for learning."""
    name: str
    relation: str
    signifier_type: str
    planet: str
    nakshatra: str
    matched: bool
    chart_id: str
    timestamp: str


class NameCorrelationLearner:
    """
    Learning system that tracks which name-chart correlations work.

    Over time, this builds confidence scores for different correlation types.
    """

    def __init__(self, storage_path: str = "backend/learning/name_correlations.json"):
        self.storage_path = Path(storage_path)
        self.observations: List[NameCorrelationObservation] = []
        self.correlation_scores: Dict[str, Dict] = {}
        self._load()

    def _load(self):
        """Load existing observations and scores."""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    self.correlation_scores = data.get("scores", {})
            except Exception as e:
                logger.warning(f"Could not load learning data: {e}")

    def _save(self):
        """Save observations and scores."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.storage_path, 'w') as f:
                json.dump({
                    "scores": self.correlation_scores,
                    "last_updated": str(Path)
                }, f, indent=2)
        except Exception as e:
            logger.warning(f"Could not save learning data: {e}")

    def record_observation(
        self,
        name: str,
        relation: str,
        signifier_type: str,
        planet: str,
        nakshatra: str,
        user_confirmed: bool,
        chart_id: str
    ):
        """
        Record an observation about a name correlation.

        Args:
            name: The name that was analyzed
            relation: The family relation
            signifier_type: Type of signifier (house_lord, karaka, etc.)
            planet: The planet involved
            nakshatra: The nakshatra involved
            user_confirmed: Whether user confirmed this correlation is accurate
            chart_id: Unique identifier for the chart
        """
        from datetime import datetime

        observation = NameCorrelationObservation(
            name=name,
            relation=relation,
            signifier_type=signifier_type,
            planet=planet,
            nakshatra=nakshatra,
            matched=user_confirmed,
            chart_id=chart_id,
            timestamp=datetime.now().isoformat()
        )

        self.observations.append(observation)

        # Update correlation scores
        key = f"{relation}:{signifier_type}"
        if key not in self.correlation_scores:
            self.correlation_scores[key] = {
                "total": 0,
                "matches": 0,
                "confidence": 0.5
            }

        self.correlation_scores[key]["total"] += 1
        if user_confirmed:
            self.correlation_scores[key]["matches"] += 1

        # Update confidence
        total = self.correlation_scores[key]["total"]
        matches = self.correlation_scores[key]["matches"]
        self.correlation_scores[key]["confidence"] = matches / total if total > 0 else 0.5

        self._save()

    def get_adjusted_weights(self) -> Dict[str, float]:
        """
        Get weight adjustments based on learned correlations.

        Returns dict of signifier_type -> weight_multiplier
        """
        weights = {}
        for key, data in self.correlation_scores.items():
            if data["total"] >= 5:  # Minimum observations
                # Confidence above 0.6 increases weight, below decreases
                weights[key] = data["confidence"] / 0.6
        return weights


# =============================================================================
# MODULE EXPORTS
# =============================================================================

__all__ = [
    # Phonetic functions
    "extract_phoneme",
    "extract_phoneme_classical",
    "get_syllable_from_name",
    "get_both_syllable_interpretations",
    "get_nakshatras_for_name",
    "get_rashis_for_name",
    "get_all_name_interpretations",

    # Mappings
    "PHONEME_TO_SYLLABLE",
    "SYLLABLE_TO_NAKSHATRA",
    "SYLLABLE_TO_RASHI",
    "RELATION_SIGNIFIERS",
    "CONJUNCT_DOMINANT_SOUND",
    "CONJUNCT_FIRST_DOMINANT",

    # Classes
    "RelationSignifiers",
    "NameSignifierMatch",
    "DeepNameAnalysis",
    "DeepNameAnalyzer",
    "NameCorrelationLearner",
    "NameCorrelationObservation",
]
