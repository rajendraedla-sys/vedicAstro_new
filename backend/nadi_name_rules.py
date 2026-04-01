"""
Nadi Name Rules Engine
======================

Classical Nadi rules for name-destiny correlations and predictions.

This module contains:
1. NAME_SYLLABLE_PREDICTIONS - What different syllables indicate about destiny
2. NAME_MISMATCH_EFFECTS - Effects when name doesn't match nakshatra
3. FAMILY_NAME_CORRELATIONS - Rules for parent/spouse/child name correlations
4. check_name_destiny_alignment() - Main analysis function

Classical References:
- Bhrigu Nandi Nadi (Name prediction rules)
- Secrets of Nadi Astrology (Name-nakshatra correlations)
- Roots of Nadi Astrology (Satyanarayan Naik)
- Jataka Parijata (Chapter on names)
- BPHS Chapter 26-27 (Nakshatra effects on naming)
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# HOUSE-RELATION MAPPING FOR FAMILY NAMES
# =============================================================================

HOUSE_RELATION_MAPPING = {
    1: {"relation": "self", "description": "Native's own nakshatra"},
    4: {"relation": "mother", "description": "Mother's name should correlate with 4th house nakshatra"},
    5: {"relation": "children", "description": "Children's names correlate with 5th house nakshatra"},
    7: {"relation": "spouse", "description": "Spouse's name correlates with 7th house nakshatra"},
    9: {"relation": "father", "description": "Father's name should correlate with 9th house nakshatra"},
    3: {"relation": "siblings", "description": "Siblings' names correlate with 3rd house nakshatra"},
    11: {"relation": "elder_sibling", "description": "Elder sibling's name correlates with 11th house"}
}


# =============================================================================
# NAKSHATRA-BASED PREDICTIONS (What each nakshatra syllable indicates)
# =============================================================================

NAKSHATRA_DESTINY_INDICATORS: Dict[str, Dict] = {
    "Ashwini": {
        "syllables": ["Chu", "Che", "Cho", "La"],
        "lord": "Ketu",
        "deity": "Ashwini Kumaras (Divine Physicians)",
        "destiny_theme": "Healing, Speed, New Beginnings",
        "positive_traits": ["quick action", "healing abilities", "pioneering spirit", "vitality"],
        "challenges": ["impatience", "restlessness", "impulsiveness"],
        "career_indications": ["medicine", "healing", "speed-related", "racing", "emergency services"],
        "life_events": ["early achievements", "quick recoveries", "fast learning"]
    },
    "Bharani": {
        "syllables": ["Li", "Lu", "Le", "Lo"],
        "lord": "Venus",
        "deity": "Yama (God of Death/Dharma)",
        "destiny_theme": "Transformation, Creation, Restraint",
        "positive_traits": ["creativity", "transformation", "endurance", "fertility"],
        "challenges": ["extremes", "struggles with restraint", "intense experiences"],
        "career_indications": ["arts", "creative fields", "judiciary", "transformation work"],
        "life_events": ["significant transformations", "creative achievements", "fertility matters"]
    },
    "Krittika": {
        "syllables": ["A", "Ee", "U", "Ea"],
        "lord": "Sun",
        "deity": "Agni (Fire God)",
        "destiny_theme": "Purification, Leadership, Cutting Through",
        "positive_traits": ["leadership", "purification", "determination", "sharp intellect"],
        "challenges": ["criticism", "burning bridges", "aggressive tendencies"],
        "career_indications": ["military", "surgery", "cooking", "fire-related", "leadership"],
        "life_events": ["cutting ties", "purification experiences", "leadership roles"]
    },
    "Rohini": {
        "syllables": ["O", "Va", "Vi", "Vu"],
        "lord": "Moon",
        "deity": "Brahma (Creator)",
        "destiny_theme": "Growth, Beauty, Material Prosperity",
        "positive_traits": ["beauty", "creativity", "growth", "charm", "material success"],
        "challenges": ["possessiveness", "jealousy", "attachment"],
        "career_indications": ["arts", "beauty", "agriculture", "fashion", "luxury goods"],
        "life_events": ["material growth", "romantic attractions", "creative success"]
    },
    "Mrigashira": {
        "syllables": ["Ve", "Vo", "Ka", "Ke"],
        "lord": "Mars",
        "deity": "Soma (Moon God)",
        "destiny_theme": "Seeking, Curiosity, Quest",
        "positive_traits": ["curiosity", "seeking", "gentle nature", "research abilities"],
        "challenges": ["restlessness", "constant seeking", "difficulty in commitment"],
        "career_indications": ["research", "travel", "exploration", "textiles"],
        "life_events": ["constant search for meaning", "travel", "intellectual pursuits"]
    },
    "Ardra": {
        "syllables": ["Ku", "Gha", "Ng", "Chha"],
        "lord": "Rahu",
        "deity": "Rudra (Storm God)",
        "destiny_theme": "Storms, Transformation, Fresh Starts",
        "positive_traits": ["transformation", "research", "intensity", "depth"],
        "challenges": ["emotional storms", "destruction before creation", "intensity"],
        "career_indications": ["research", "psychology", "storms/weather", "transformation work"],
        "life_events": ["life storms", "complete transformations", "breakdowns and breakthroughs"]
    },
    "Punarvasu": {
        "syllables": ["Ke", "Ko", "Ha", "Hi"],
        "lord": "Jupiter",
        "deity": "Aditi (Mother of Gods)",
        "destiny_theme": "Return, Renewal, Restoration",
        "positive_traits": ["restoration", "renewal", "optimism", "return of good fortune"],
        "challenges": ["over-optimism", "taking things for granted"],
        "career_indications": ["teaching", "restoration", "hospitality", "recycling"],
        "life_events": ["returns to homeland", "restoration of fortune", "second chances"]
    },
    "Pushya": {
        "syllables": ["Hu", "He", "Ho", "Da"],
        "lord": "Saturn",
        "deity": "Brihaspati (Jupiter/Guru)",
        "destiny_theme": "Nourishment, Peak Auspiciousness",
        "positive_traits": ["nourishment", "wisdom", "patience", "reliability"],
        "challenges": ["over-caution", "slow progress", "rigidity"],
        "career_indications": ["teaching", "counseling", "dairy", "nourishment-related"],
        "life_events": ["steady growth", "acquiring wisdom", "nurturing roles"]
    },
    "Ashlesha": {
        "syllables": ["Di", "Du", "De", "Do"],
        "lord": "Mercury",
        "deity": "Nagas (Serpent Deities)",
        "destiny_theme": "Kundalini, Mysticism, Entwinement",
        "positive_traits": ["mysticism", "penetrating insight", "kundalini", "psychology"],
        "challenges": ["deception", "manipulation", "hidden agendas"],
        "career_indications": ["psychology", "mysticism", "poison/medicine", "research"],
        "life_events": ["kundalini experiences", "deep psychological insights", "entanglements"]
    },
    "Magha": {
        "syllables": ["Ma", "Mi", "Mu", "Me"],
        "lord": "Ketu",
        "deity": "Pitris (Ancestors)",
        "destiny_theme": "Royal Heritage, Ancestors, Legacy",
        "positive_traits": ["authority", "royal bearing", "ancestral blessings", "leadership"],
        "challenges": ["arrogance", "attachment to status", "ancestral karma"],
        "career_indications": ["government", "royalty", "ancestral business", "heritage"],
        "life_events": ["inheritance", "ancestral connections", "positions of authority"]
    },
    "Purva Phalguni": {
        "syllables": ["Mo", "Ta", "Ti", "Tu"],
        "lord": "Venus",
        "deity": "Bhaga (God of Fortune)",
        "destiny_theme": "Enjoyment, Luxury, Relaxation",
        "positive_traits": ["enjoyment", "creativity", "partnership", "luxury"],
        "challenges": ["laziness", "overindulgence", "vanity"],
        "career_indications": ["entertainment", "arts", "luxury goods", "hospitality"],
        "life_events": ["romantic partnerships", "creative enjoyment", "luxury attainment"]
    },
    "Uttara Phalguni": {
        "syllables": ["Te", "To", "Pa", "Pi"],
        "lord": "Sun",
        "deity": "Aryaman (God of Contracts)",
        "destiny_theme": "Contracts, Patronage, Service",
        "positive_traits": ["service", "contracts", "patronage", "helping others"],
        "challenges": ["over-giving", "burnout from service"],
        "career_indications": ["social work", "contracts", "counseling", "HR"],
        "life_events": ["beneficial partnerships", "service roles", "patronage received"]
    },
    "Hasta": {
        "syllables": ["Pu", "Sha", "Na", "Tha"],
        "lord": "Moon",
        "deity": "Savitar (Solar Deity)",
        "destiny_theme": "Skill, Craftsmanship, Dexterity",
        "positive_traits": ["skill", "craftsmanship", "healing hands", "dexterity"],
        "challenges": ["cunning", "trickery", "over-cleverness"],
        "career_indications": ["crafts", "healing", "manual skills", "magic", "surgery"],
        "life_events": ["developing skills", "craftmanship achievements", "healing abilities"]
    },
    "Chitra": {
        "syllables": ["Pe", "Po", "Ra", "Ri"],
        "lord": "Mars",
        "deity": "Vishwakarma (Divine Architect)",
        "destiny_theme": "Creation, Architecture, Brilliance",
        "positive_traits": ["creativity", "beauty", "architecture", "brilliance"],
        "challenges": ["vanity", "superficiality", "self-absorption"],
        "career_indications": ["architecture", "design", "fashion", "jewelry", "technology"],
        "life_events": ["creative achievements", "building/creating", "recognition for beauty"]
    },
    "Swati": {
        "syllables": ["Ru", "Re", "Ro", "Taa"],
        "lord": "Rahu",
        "deity": "Vayu (Wind God)",
        "destiny_theme": "Independence, Movement, Self-Governance",
        "positive_traits": ["independence", "flexibility", "diplomacy", "business acumen"],
        "challenges": ["restlessness", "commitment issues", "scattered energy"],
        "career_indications": ["business", "trade", "travel", "diplomacy"],
        "life_events": ["independence", "business ventures", "travel and movement"]
    },
    "Vishakha": {
        "syllables": ["Ti", "Tu", "Te", "To"],
        "lord": "Jupiter",
        "deity": "Indra-Agni (Power and Fire)",
        "destiny_theme": "Goal-Oriented, Determination, Victory",
        "positive_traits": ["determination", "goal-achievement", "courage", "victory"],
        "challenges": ["obsession", "ruthlessness", "overambition"],
        "career_indications": ["military", "sports", "politics", "goal-oriented fields"],
        "life_events": ["achieving major goals", "victories", "transformative achievements"]
    },
    "Anuradha": {
        "syllables": ["Na", "Ni", "Nu", "Ne"],
        "lord": "Saturn",
        "deity": "Mitra (God of Friendship)",
        "destiny_theme": "Friendship, Devotion, Success Abroad",
        "positive_traits": ["friendship", "devotion", "success abroad", "numerology"],
        "challenges": ["jealousy", "controlling nature", "heartache"],
        "career_indications": ["organizations", "foreign lands", "numerology", "friendship-related"],
        "life_events": ["success abroad", "deep friendships", "devotional practices"]
    },
    "Jyeshtha": {
        "syllables": ["No", "Ya", "Yi", "Yu"],
        "lord": "Mercury",
        "deity": "Indra (King of Gods)",
        "destiny_theme": "Seniority, Protection, Achievement",
        "positive_traits": ["seniority", "protection", "achievement", "power"],
        "challenges": ["arrogance", "jealousy", "power struggles"],
        "career_indications": ["politics", "military", "protection services", "leadership"],
        "life_events": ["achieving seniority", "protective roles", "power attainment"]
    },
    "Mula": {
        "syllables": ["Ye", "Yo", "Bha", "Bhi"],
        "lord": "Ketu",
        "deity": "Nirriti (Goddess of Destruction)",
        "destiny_theme": "Roots, Foundation, Destruction for Renewal",
        "positive_traits": ["getting to roots", "research", "destruction for renewal"],
        "challenges": ["destruction", "loss", "nihilism"],
        "career_indications": ["research", "medicine (root causes)", "spirituality", "destruction work"],
        "life_events": ["uprooting", "finding root causes", "spiritual awakening"]
    },
    "Purva Ashadha": {
        "syllables": ["Bhu", "Dha", "Pha", "Dha"],
        "lord": "Venus",
        "deity": "Apas (Water Deity)",
        "destiny_theme": "Invincibility, Purification, Declaration",
        "positive_traits": ["invincibility", "purification", "victory", "declaration"],
        "challenges": ["over-confidence", "not completing things"],
        "career_indications": ["philosophy", "water-related", "purification", "declarations"],
        "life_events": ["declarations of truth", "purification experiences", "initial victories"]
    },
    "Uttara Ashadha": {
        "syllables": ["Be", "Bo", "Ja", "Ji"],
        "lord": "Sun",
        "deity": "Vishwadevas (Universal Gods)",
        "destiny_theme": "Final Victory, Universal Principles, Leadership",
        "positive_traits": ["final victory", "leadership", "universal principles", "endurance"],
        "challenges": ["rigidity", "loneliness at top", "uncompromising"],
        "career_indications": ["government", "leadership", "law", "universal causes"],
        "life_events": ["achieving final victory", "leadership positions", "universal recognition"]
    },
    "Shravana": {
        "syllables": ["Ju", "Je", "Jo", "Gha"],
        "lord": "Moon",
        "deity": "Vishnu (Preserver)",
        "destiny_theme": "Listening, Learning, Preservation",
        "positive_traits": ["listening", "learning", "preservation", "connection"],
        "challenges": ["gossip", "too much listening", "eavesdropping"],
        "career_indications": ["education", "media", "preservation", "counseling"],
        "life_events": ["learning experiences", "connections through listening", "preservation roles"]
    },
    "Dhanishta": {
        "syllables": ["Ga", "Gi", "Gu", "Ge"],
        "lord": "Mars",
        "deity": "Vasus (Eight Elemental Gods)",
        "destiny_theme": "Wealth, Fame, Musical Rhythm",
        "positive_traits": ["wealth", "fame", "rhythm", "abundance"],
        "challenges": ["materialism", "drum-beating ego", "emptiness despite wealth"],
        "career_indications": ["music", "wealth management", "real estate", "fame-related"],
        "life_events": ["wealth accumulation", "fame attainment", "musical talents"]
    },
    "Shatabhisha": {
        "syllables": ["Go", "Sa", "Si", "Su"],
        "lord": "Rahu",
        "deity": "Varuna (God of Waters/Cosmic Law)",
        "destiny_theme": "Healing, Covering, Mystery",
        "positive_traits": ["healing", "secrecy", "mysticism", "hundred physicians"],
        "challenges": ["isolation", "secrets", "addiction"],
        "career_indications": ["medicine", "healing", "marine", "mysticism"],
        "life_events": ["healing experiences", "mysterious events", "solitary achievements"]
    },
    "Purva Bhadrapada": {
        "syllables": ["Se", "So", "Da", "Di"],
        "lord": "Jupiter",
        "deity": "Aja Ekapada (One-footed Goat)",
        "destiny_theme": "Transformation, Fire, Asceticism",
        "positive_traits": ["transformation", "spiritual fire", "intensity"],
        "challenges": ["extremism", "burning nature", "instability"],
        "career_indications": ["transformation work", "occult", "research", "extreme fields"],
        "life_events": ["major transformations", "spiritual initiations", "extreme experiences"]
    },
    "Uttara Bhadrapada": {
        "syllables": ["Du", "Tha", "Jha", "Da"],
        "lord": "Saturn",
        "deity": "Ahir Budhnya (Serpent of Deep)",
        "destiny_theme": "Depth, Wisdom, Kundalini",
        "positive_traits": ["depth", "wisdom", "kundalini mastery", "restraint"],
        "challenges": ["isolation", "coldness", "withdrawal"],
        "career_indications": ["deep research", "spirituality", "counseling", "depth work"],
        "life_events": ["deep realizations", "kundalini experiences", "wisdom attainment"]
    },
    "Revati": {
        "syllables": ["De", "Do", "Cha", "Chi"],
        "lord": "Mercury",
        "deity": "Pushan (Nourisher)",
        "destiny_theme": "Protection, Journey's End, Nourishment",
        "positive_traits": ["protection", "nourishment", "safe travel", "completion"],
        "challenges": ["over-protection", "difficulty with endings", "dependency"],
        "career_indications": ["travel", "protection services", "nourishment", "completion work"],
        "life_events": ["safe completions", "protection received", "journey endings"]
    }
}


# =============================================================================
# NAME MISMATCH EFFECTS
# =============================================================================

NAME_MISMATCH_EFFECTS: Dict[str, Dict] = {
    "no_match": {
        "severity": "moderate",
        "description": "Name does not match Moon nakshatra syllables",
        "effects": [
            "May experience identity confusion in early life",
            "Takes longer to find life purpose",
            "Inner self may feel different from outer presentation",
            "Career path may not align with natural talents initially",
            "Relationships may face initial misunderstandings"
        ],
        "remedial_measures": [
            "Chant nakshatra deity's mantra",
            "Use a nickname starting with correct syllable",
            "Wear nakshatra-appropriate gemstone",
            "Perform nakshatra-specific remedies"
        ],
        "confidence_impact": -0.10  # Reduces prediction confidence by 10%
    },
    "opposite_element": {
        "severity": "significant",
        "description": "Name syllable belongs to opposite element than Moon sign",
        "effects": [
            "Internal conflict between nature and expression",
            "Health imbalances related to element conflict",
            "Relationships with same-element people may be challenging",
            "Career in matching element field brings balance"
        ],
        "remedial_measures": [
            "Balance the elements through diet and lifestyle",
            "Work with colors of both elements",
            "Practice breathing exercises for balance"
        ],
        "confidence_impact": -0.15
    },
    "enemy_lord": {
        "severity": "significant",
        "description": "Name syllable's nakshatra lord is enemy of Moon sign lord",
        "effects": [
            "Internal tension between mind and expression",
            "May face obstacles in areas ruled by enemy planets",
            "Need to consciously integrate opposing energies",
            "Growth through overcoming internal conflict"
        ],
        "remedial_measures": [
            "Propitiate both planetary lords",
            "Find common ground between planetary energies",
            "Use days/times favorable to both planets"
        ],
        "confidence_impact": -0.12
    },
    "partial_match": {
        "severity": "mild",
        "description": "Name matches rashi but not specific nakshatra pada",
        "effects": [
            "General alignment with destiny present",
            "Minor adjustments needed in specific life areas",
            "Core purpose aligned, details may vary"
        ],
        "remedial_measures": [
            "Minor nakshatra remedies sufficient",
            "Awareness of specific pada influences helps"
        ],
        "confidence_impact": -0.05
    },
    "perfect_match": {
        "severity": "none",
        "description": "Name perfectly matches Moon nakshatra pada syllable",
        "effects": [
            "Strong alignment between name and destiny",
            "Natural flow in life circumstances",
            "Easy identification of life purpose",
            "Relationships flow naturally",
            "Health tends to be stable"
        ],
        "remedial_measures": [],
        "confidence_impact": +0.10  # Increases prediction confidence
    }
}


# =============================================================================
# FAMILY NAME CORRELATION RULES
# =============================================================================

FAMILY_NAME_RULES: Dict[str, Dict] = {
    "father": {
        "house": 9,
        "description": "Father's name should correlate with 9th house nakshatra",
        "match_effects": {
            "positive": [
                "Strong dharmic connection with father",
                "Father's blessings flow naturally",
                "Inherited fortune from father's line",
                "Easy relationship with father"
            ],
            "mismatch": [
                "May have different values than father",
                "Father's blessings require effort to receive",
                "Different life path than father expected"
            ]
        },
        "karaka": "Sun",
        "analysis_weight": 0.15
    },
    "mother": {
        "house": 4,
        "description": "Mother's name should correlate with 4th house nakshatra",
        "match_effects": {
            "positive": [
                "Deep emotional bond with mother",
                "Mother's nourishment flows naturally",
                "Property and comfort from mother's line",
                "Peaceful home environment"
            ],
            "mismatch": [
                "May have emotional differences with mother",
                "Home life requires conscious effort",
                "Different emotional expression than mother"
            ]
        },
        "karaka": "Moon",
        "analysis_weight": 0.15
    },
    "spouse": {
        "house": 7,
        "description": "Spouse's name should correlate with 7th house or Venus nakshatra",
        "match_effects": {
            "positive": [
                "Natural compatibility in marriage",
                "Partnership flows harmoniously",
                "Business partnerships also favored"
            ],
            "mismatch": [
                "Marriage requires conscious effort",
                "Different approach to partnership",
                "Growth through relationship challenges"
            ]
        },
        "karaka": "Venus",
        "analysis_weight": 0.20
    },
    "children": {
        "house": 5,
        "description": "Children's names should correlate with 5th house nakshatra",
        "match_effects": {
            "positive": [
                "Natural understanding with children",
                "Children bring expected joy",
                "Creative expression through children"
            ],
            "mismatch": [
                "May need to adjust parenting approach",
                "Children have different path than expected",
                "Growth through parenting challenges"
            ]
        },
        "karaka": "Jupiter",
        "analysis_weight": 0.15
    },
    "siblings": {
        "house": 3,
        "description": "Siblings' names correlate with 3rd house nakshatra",
        "match_effects": {
            "positive": [
                "Natural camaraderie with siblings",
                "Easy communication and cooperation",
                "Support in ventures"
            ],
            "mismatch": [
                "Different interests than siblings",
                "Communication requires effort",
                "Different paths in life"
            ]
        },
        "karaka": "Mars",
        "analysis_weight": 0.10
    }
}


# =============================================================================
# SYLLABLE-BASED DESTINY PREDICTIONS
# =============================================================================

SYLLABLE_DESTINY_PREDICTIONS: Dict[str, Dict] = {
    # Fire syllables (Aries, Leo, Sagittarius nakshatras)
    "fire_syllables": {
        "syllables": ["Chu", "Che", "Cho", "La", "A", "Ee", "U", "Ea", "Ma", "Mi", "Mu", "Me",
                     "Mo", "Ta", "Ti", "Tu", "Ye", "Yo", "Bha", "Bhi", "Be", "Bo", "Ja", "Ji"],
        "element": "Fire",
        "general_destiny": "Leadership, pioneering, transformation, courage",
        "career_themes": ["leadership", "entrepreneurship", "military", "sports", "fire-related"],
        "relationship_style": "Passionate, direct, sometimes dominating",
        "health_focus": "Heart, eyes, inflammation, pitta balance",
        "spiritual_path": "Karma yoga, action-oriented spirituality"
    },
    # Earth syllables (Taurus, Virgo, Capricorn nakshatras)
    "earth_syllables": {
        "syllables": ["O", "Va", "Vi", "Vu", "Ve", "Vo", "Ka", "Ke", "Te", "To", "Pa", "Pi",
                     "Pu", "Sha", "Na", "Tha", "Ga", "Gi", "Gu", "Ge"],
        "element": "Earth",
        "general_destiny": "Stability, material success, building, persistence",
        "career_themes": ["business", "real estate", "agriculture", "banking", "craftsmanship"],
        "relationship_style": "Steady, loyal, sometimes possessive",
        "health_focus": "Bones, teeth, digestion, kapha balance",
        "spiritual_path": "Practical spirituality, service, grounding practices"
    },
    # Air syllables (Gemini, Libra, Aquarius nakshatras)
    "air_syllables": {
        "syllables": ["Ku", "Gha", "Ng", "Chha", "Ke", "Ko", "Ha", "Hi", "Ru", "Re", "Ro", "Taa",
                     "Go", "Sa", "Si", "Su", "Se", "So", "Da", "Di"],
        "element": "Air",
        "general_destiny": "Communication, intellect, movement, social connection",
        "career_themes": ["writing", "communication", "technology", "travel", "social work"],
        "relationship_style": "Communicative, intellectual, sometimes detached",
        "health_focus": "Nervous system, lungs, joints, vata balance",
        "spiritual_path": "Jnana yoga, intellectual spirituality, breathwork"
    },
    # Water syllables (Cancer, Scorpio, Pisces nakshatras)
    "water_syllables": {
        "syllables": ["Hu", "He", "Ho", "Da", "Di", "Du", "De", "Do", "Na", "Ni", "Nu", "Ne",
                     "No", "Ya", "Yi", "Yu", "Du", "Tha", "Jha", "Da", "De", "Do", "Cha", "Chi"],
        "element": "Water",
        "general_destiny": "Emotions, intuition, healing, transformation",
        "career_themes": ["healing", "psychology", "arts", "water-related", "spirituality"],
        "relationship_style": "Emotional, nurturing, sometimes possessive",
        "health_focus": "Reproductive, lymphatic, kidneys, kapha balance",
        "spiritual_path": "Bhakti yoga, devotional spirituality, intuition development"
    }
}


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class NameDestinyAnalysis:
    """Complete name-destiny analysis result"""
    name: str
    first_syllable: str
    moon_nakshatra: str
    moon_rashi: str

    # Match status
    matches_nakshatra: bool = False
    match_type: str = "no_match"  # perfect_match, partial_match, no_match, enemy_lord

    # Destiny indicators
    nakshatra_destiny: Optional[Dict] = None
    syllable_element: str = ""
    destiny_themes: List[str] = field(default_factory=list)
    career_indications: List[str] = field(default_factory=list)
    relationship_style: str = ""
    health_focus: str = ""
    spiritual_path: str = ""

    # Mismatch effects (if applicable)
    mismatch_effects: List[str] = field(default_factory=list)
    remedial_measures: List[str] = field(default_factory=list)

    # Family correlations
    family_name_analysis: Dict = field(default_factory=dict)

    # Confidence
    confidence_adjustment: float = 0.0
    overall_alignment_score: float = 0.0  # 0-1


@dataclass
class FamilyNameMatch:
    """Result of family member name correlation"""
    relation: str
    name: str
    house: int
    house_nakshatra: str
    house_nakshatra_syllables: List[str]
    matches: bool
    match_effects: List[str] = field(default_factory=list)
    analysis_weight: float = 0.0


# =============================================================================
# ANALYSIS FUNCTIONS
# =============================================================================

def get_syllable_from_name(name: str) -> str:
    """Extract first syllable from name for analysis."""
    if not name:
        return ""

    name = name.strip().upper()
    if len(name) == 1:
        return name

    # Common two-letter syllables
    two_letter = name[:2]
    if two_letter in ["CH", "SH", "TH", "GH", "BH", "DH", "PH", "KH", "NG"]:
        return two_letter.title()

    # Check for three-letter patterns
    if len(name) >= 3:
        three_letter = name[:3]
        if three_letter in ["CHH", "THH"]:
            return three_letter.title()

    # Default to first letter or two-letter combo
    vowels = "AEIOU"
    if name[0] in vowels:
        return name[0]
    elif len(name) > 1 and name[1] in vowels:
        return name[:2].title()
    else:
        return name[0]


def find_nakshatra_for_syllable(syllable: str) -> Optional[Tuple[str, int]]:
    """Find which nakshatra and pada a syllable belongs to."""
    syllable_upper = syllable.upper()

    for nakshatra, data in NAKSHATRA_DESTINY_INDICATORS.items():
        for idx, syl in enumerate(data["syllables"]):
            if syl.upper() == syllable_upper or syl.upper().startswith(syllable_upper):
                return (nakshatra, idx + 1)  # pada is 1-indexed

    return None


def get_element_for_syllable(syllable: str) -> str:
    """Get the element associated with a syllable."""
    syllable_upper = syllable.upper()

    for element_group, data in SYLLABLE_DESTINY_PREDICTIONS.items():
        for syl in data["syllables"]:
            if syl.upper() == syllable_upper or syl.upper().startswith(syllable_upper):
                return data["element"]

    return "Unknown"


def check_name_destiny_alignment(
    name: str,
    moon_nakshatra: str,
    moon_rashi: str,
    family_names: Optional[Dict[str, str]] = None,
    chart_data: Optional[Dict] = None
) -> NameDestinyAnalysis:
    """
    Complete name-destiny alignment analysis.

    Args:
        name: Native's name
        moon_nakshatra: Moon's nakshatra
        moon_rashi: Moon's rashi
        family_names: Dict with keys 'father', 'mother', 'spouse', 'children', 'siblings'
        chart_data: Full chart data for house nakshatra analysis

    Returns:
        NameDestinyAnalysis with complete correlation data
    """
    syllable = get_syllable_from_name(name)
    syllable_nakshatra = find_nakshatra_for_syllable(syllable)
    syllable_element = get_element_for_syllable(syllable)

    # Determine match type
    matches_nakshatra = False
    match_type = "no_match"

    if syllable_nakshatra:
        found_nakshatra, found_pada = syllable_nakshatra
        if found_nakshatra.lower() == moon_nakshatra.lower():
            matches_nakshatra = True
            match_type = "perfect_match"
        else:
            # Check if same rashi at least
            # Would need rashi lookup - simplified here
            match_type = "partial_match" if found_nakshatra else "no_match"

    # Get nakshatra destiny info
    nakshatra_destiny = NAKSHATRA_DESTINY_INDICATORS.get(moon_nakshatra, {})

    # Get destiny themes from syllable element
    element_data = None
    for group, data in SYLLABLE_DESTINY_PREDICTIONS.items():
        if data["element"] == syllable_element:
            element_data = data
            break

    # Build destiny themes
    destiny_themes = []
    career_indications = []
    relationship_style = ""
    health_focus = ""
    spiritual_path = ""

    if nakshatra_destiny:
        destiny_themes.append(nakshatra_destiny.get("destiny_theme", ""))
        career_indications.extend(nakshatra_destiny.get("career_indications", []))

    if element_data:
        destiny_themes.append(element_data.get("general_destiny", ""))
        career_indications.extend(element_data.get("career_themes", []))
        relationship_style = element_data.get("relationship_style", "")
        health_focus = element_data.get("health_focus", "")
        spiritual_path = element_data.get("spiritual_path", "")

    # Get mismatch effects
    mismatch_data = NAME_MISMATCH_EFFECTS.get(match_type, {})
    mismatch_effects = mismatch_data.get("effects", [])
    remedial_measures = mismatch_data.get("remedial_measures", [])
    confidence_adjustment = mismatch_data.get("confidence_impact", 0.0)

    # Family name analysis
    family_analysis = {}
    if family_names and chart_data:
        family_analysis = analyze_family_names(family_names, chart_data)

    # Calculate overall alignment score
    base_score = 0.5
    if match_type == "perfect_match":
        base_score = 0.9
    elif match_type == "partial_match":
        base_score = 0.7
    elif match_type == "enemy_lord":
        base_score = 0.4

    # Adjust for family correlations
    family_bonus = sum(
        fm.get("match_weight", 0) for fm in family_analysis.values()
        if fm.get("matches", False)
    )
    overall_score = min(1.0, base_score + family_bonus)

    return NameDestinyAnalysis(
        name=name,
        first_syllable=syllable,
        moon_nakshatra=moon_nakshatra,
        moon_rashi=moon_rashi,
        matches_nakshatra=matches_nakshatra,
        match_type=match_type,
        nakshatra_destiny=nakshatra_destiny,
        syllable_element=syllable_element,
        destiny_themes=list(set(destiny_themes)),
        career_indications=list(set(career_indications))[:8],
        relationship_style=relationship_style,
        health_focus=health_focus,
        spiritual_path=spiritual_path,
        mismatch_effects=mismatch_effects,
        remedial_measures=remedial_measures,
        family_name_analysis=family_analysis,
        confidence_adjustment=confidence_adjustment,
        overall_alignment_score=round(overall_score, 2)
    )


def analyze_family_names(
    family_names: Dict[str, str],
    chart_data: Dict
) -> Dict[str, Dict]:
    """
    Analyze family member names against relevant house nakshatras.

    Args:
        family_names: Dict with keys 'father', 'mother', 'spouse', etc.
        chart_data: Chart data with planet positions

    Returns:
        Dict of analysis results per family member
    """
    results = {}

    planets = chart_data.get("planets", {})

    for relation, name in family_names.items():
        if not name or relation not in FAMILY_NAME_RULES:
            continue

        rule = FAMILY_NAME_RULES[relation]
        house = rule["house"]
        karaka = rule["karaka"]

        # Find planet in that house (simplified - should check house lord/occupant)
        house_nakshatra = None
        for planet, data in planets.items():
            if isinstance(data, dict) and data.get("house") == house:
                house_nakshatra = data.get("nakshatra")
                break

        # If no planet in house, use karaka's nakshatra
        if not house_nakshatra and karaka in planets:
            karaka_data = planets.get(karaka, {})
            if isinstance(karaka_data, dict):
                house_nakshatra = karaka_data.get("nakshatra")

        if not house_nakshatra:
            continue

        # Get expected syllables for this nakshatra
        nakshatra_data = NAKSHATRA_DESTINY_INDICATORS.get(house_nakshatra, {})
        expected_syllables = nakshatra_data.get("syllables", [])

        # Check if family member's name matches
        family_syllable = get_syllable_from_name(name)
        matches = any(
            syl.upper() == family_syllable.upper() or
            syl.upper().startswith(family_syllable.upper())
            for syl in expected_syllables
        )

        # Get effects
        match_effects = rule["match_effects"]["positive" if matches else "mismatch"]

        results[relation] = {
            "name": name,
            "first_syllable": family_syllable,
            "house": house,
            "house_nakshatra": house_nakshatra,
            "expected_syllables": expected_syllables,
            "matches": matches,
            "match_effects": match_effects,
            "match_weight": rule["analysis_weight"] if matches else 0
        }

    return results


def get_name_prediction_summary(analysis: NameDestinyAnalysis) -> str:
    """Generate human-readable summary of name analysis."""
    lines = []

    lines.append(f"## Name Analysis: {analysis.name}")
    lines.append(f"**First Syllable:** {analysis.first_syllable}")
    lines.append(f"**Moon Nakshatra:** {analysis.moon_nakshatra}")
    lines.append(f"**Moon Rashi:** {analysis.moon_rashi}")
    lines.append("")

    # Match status
    if analysis.match_type == "perfect_match":
        lines.append("**Name-Nakshatra Alignment:** Perfect Match")
        lines.append(f"Your name '{analysis.name}' perfectly aligns with your Moon nakshatra.")
    elif analysis.match_type == "partial_match":
        lines.append("**Name-Nakshatra Alignment:** Partial Match")
        lines.append("Your name aligns with your Moon sign but not the specific nakshatra pada.")
    else:
        lines.append("**Name-Nakshatra Alignment:** No Direct Match")
        lines.append("Your name syllable does not match your Moon nakshatra syllables.")

    lines.append("")

    # Element
    lines.append(f"**Name Element:** {analysis.syllable_element}")

    # Destiny themes
    if analysis.destiny_themes:
        lines.append(f"**Destiny Themes:** {', '.join(analysis.destiny_themes)}")

    # Career
    if analysis.career_indications:
        lines.append(f"**Career Indications:** {', '.join(analysis.career_indications[:5])}")

    # Relationships
    if analysis.relationship_style:
        lines.append(f"**Relationship Style:** {analysis.relationship_style}")

    # Health
    if analysis.health_focus:
        lines.append(f"**Health Focus:** {analysis.health_focus}")

    # Spiritual path
    if analysis.spiritual_path:
        lines.append(f"**Spiritual Path:** {analysis.spiritual_path}")

    lines.append("")

    # Mismatch effects
    if analysis.mismatch_effects:
        lines.append("**Areas to Watch:**")
        for effect in analysis.mismatch_effects[:3]:
            lines.append(f"- {effect}")

    # Remedies
    if analysis.remedial_measures:
        lines.append("")
        lines.append("**Remedial Measures:**")
        for remedy in analysis.remedial_measures[:3]:
            lines.append(f"- {remedy}")

    # Family analysis
    if analysis.family_name_analysis:
        lines.append("")
        lines.append("**Family Name Correlations:**")
        for relation, data in analysis.family_name_analysis.items():
            status = "matches" if data.get("matches") else "differs from"
            lines.append(f"- {relation.title()}'s name ({data.get('name')}) {status} {data.get('house_nakshatra')} nakshatra")

    lines.append("")
    lines.append(f"**Overall Alignment Score:** {analysis.overall_alignment_score * 100:.0f}%")
    lines.append(f"**Prediction Confidence Adjustment:** {analysis.confidence_adjustment:+.0%}")

    return "\n".join(lines)
