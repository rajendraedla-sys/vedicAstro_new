"""
Deep Matrix Constants
=====================

Shared constants for astrological feature extraction.
"""

from typing import Dict, List, Set

# ============================================================================
# CELESTIAL BODIES
# ============================================================================

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
PLANETS_WITHOUT_NODES = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
INNER_PLANETS = ["Mercury", "Venus"]
OUTER_PLANETS = ["Mars", "Jupiter", "Saturn"]
LUMINARIES = ["Sun", "Moon"]
NODES = ["Rahu", "Ketu"]

# Planet indices for feature arrays
PLANET_INDEX = {planet: i for i, planet in enumerate(PLANETS)}

# ============================================================================
# SIGNS (RASIS)
# ============================================================================

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

SIGN_INDEX = {sign: i for i, sign in enumerate(SIGNS)}

# Sign elements
FIRE_SIGNS = {"Aries", "Leo", "Sagittarius"}
EARTH_SIGNS = {"Taurus", "Virgo", "Capricorn"}
AIR_SIGNS = {"Gemini", "Libra", "Aquarius"}
WATER_SIGNS = {"Cancer", "Scorpio", "Pisces"}

SIGN_ELEMENT = {
    "Aries": "fire", "Taurus": "earth", "Gemini": "air", "Cancer": "water",
    "Leo": "fire", "Virgo": "earth", "Libra": "air", "Scorpio": "water",
    "Sagittarius": "fire", "Capricorn": "earth", "Aquarius": "air", "Pisces": "water"
}

# Sign modality
MOVABLE_SIGNS = {"Aries", "Cancer", "Libra", "Capricorn"}  # Cardinal
FIXED_SIGNS = {"Taurus", "Leo", "Scorpio", "Aquarius"}
DUAL_SIGNS = {"Gemini", "Virgo", "Sagittarius", "Pisces"}  # Mutable

SIGN_MODALITY = {
    "Aries": "movable", "Taurus": "fixed", "Gemini": "dual",
    "Cancer": "movable", "Leo": "fixed", "Virgo": "dual",
    "Libra": "movable", "Scorpio": "fixed", "Sagittarius": "dual",
    "Capricorn": "movable", "Aquarius": "fixed", "Pisces": "dual"
}

# Sign lords
SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
    "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
    "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
    "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}

# ============================================================================
# NAKSHATRAS
# ============================================================================

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

NAKSHATRA_INDEX = {nak: i for i, nak in enumerate(NAKSHATRAS)}

# Nakshatra lords (Vimshottari dasha system)
NAKSHATRA_LORDS = {
    "Ashwini": "Ketu", "Bharani": "Venus", "Krittika": "Sun",
    "Rohini": "Moon", "Mrigashira": "Mars", "Ardra": "Rahu",
    "Punarvasu": "Jupiter", "Pushya": "Saturn", "Ashlesha": "Mercury",
    "Magha": "Ketu", "Purva Phalguni": "Venus", "Uttara Phalguni": "Sun",
    "Hasta": "Moon", "Chitra": "Mars", "Swati": "Rahu",
    "Vishakha": "Jupiter", "Anuradha": "Saturn", "Jyeshtha": "Mercury",
    "Mula": "Ketu", "Purva Ashadha": "Venus", "Uttara Ashadha": "Sun",
    "Shravana": "Moon", "Dhanishta": "Mars", "Shatabhisha": "Rahu",
    "Purva Bhadrapada": "Jupiter", "Uttara Bhadrapada": "Saturn", "Revati": "Mercury"
}

# Nakshatra span in degrees (each is 13°20' = 13.3333°)
NAKSHATRA_SPAN = 360.0 / 27.0  # 13.3333...

# ============================================================================
# HOUSES
# ============================================================================

HOUSES = list(range(1, 13))  # 1 to 12

# House categories
KENDRA_HOUSES = {1, 4, 7, 10}  # Angular
TRIKONA_HOUSES = {1, 5, 9}  # Trine
DUSTHANA_HOUSES = {6, 8, 12}  # Malefic houses
UPACHAYA_HOUSES = {3, 6, 10, 11}  # Growth houses
PANAPARA_HOUSES = {2, 5, 8, 11}  # Succedent
APOKLIMA_HOUSES = {3, 6, 9, 12}  # Cadent
MARAKA_HOUSES = {2, 7}  # Death-inflicting

# House karakas (natural significators)
HOUSE_KARAKAS = {
    1: "Sun",      # Self, body
    2: "Jupiter",  # Wealth, speech
    3: "Mars",     # Siblings, courage
    4: "Moon",     # Mother, happiness
    5: "Jupiter",  # Children, intelligence
    6: "Mars",     # Enemies, disease
    7: "Venus",    # Spouse, partnerships
    8: "Saturn",   # Longevity, transformation
    9: "Jupiter",  # Fortune, father
    10: "Mercury", # Career, authority
    11: "Jupiter", # Gains, aspirations
    12: "Saturn"   # Losses, liberation
}

# ============================================================================
# PLANET DIGNITIES
# ============================================================================

EXALTATION_SIGNS = {
    "Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn",
    "Mercury": "Virgo", "Jupiter": "Cancer", "Venus": "Pisces",
    "Saturn": "Libra", "Rahu": "Taurus", "Ketu": "Scorpio"
}

EXALTATION_DEGREES = {
    "Sun": 10, "Moon": 3, "Mars": 28, "Mercury": 15,
    "Jupiter": 5, "Venus": 27, "Saturn": 20, "Rahu": 20, "Ketu": 20
}

DEBILITATION_SIGNS = {
    "Sun": "Libra", "Moon": "Scorpio", "Mars": "Cancer",
    "Mercury": "Pisces", "Jupiter": "Capricorn", "Venus": "Virgo",
    "Saturn": "Aries", "Rahu": "Scorpio", "Ketu": "Taurus"
}

DEBILITATION_DEGREES = {
    "Sun": 10, "Moon": 3, "Mars": 28, "Mercury": 15,
    "Jupiter": 5, "Venus": 27, "Saturn": 20, "Rahu": 20, "Ketu": 20
}

OWN_SIGNS = {
    "Sun": ["Leo"],
    "Moon": ["Cancer"],
    "Mars": ["Aries", "Scorpio"],
    "Mercury": ["Gemini", "Virgo"],
    "Jupiter": ["Sagittarius", "Pisces"],
    "Venus": ["Taurus", "Libra"],
    "Saturn": ["Capricorn", "Aquarius"],
    "Rahu": ["Aquarius"],  # Traditional assignment
    "Ketu": ["Scorpio"]
}

MOOLATRIKONA_SIGNS = {
    "Sun": ("Leo", 0, 20),       # Leo 0-20°
    "Moon": ("Taurus", 4, 30),   # Taurus 4-30°
    "Mars": ("Aries", 0, 12),    # Aries 0-12°
    "Mercury": ("Virgo", 16, 20),# Virgo 16-20°
    "Jupiter": ("Sagittarius", 0, 10),  # Sagittarius 0-10°
    "Venus": ("Libra", 0, 15),   # Libra 0-15°
    "Saturn": ("Aquarius", 0, 20),  # Aquarius 0-20°
}

# ============================================================================
# NATURAL BENEFICS & MALEFICS
# ============================================================================

NATURAL_BENEFICS = {"Jupiter", "Venus", "Moon", "Mercury"}  # Mercury when alone
NATURAL_MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

# ============================================================================
# PLANETARY RELATIONSHIPS (Natural)
# ============================================================================

NATURAL_FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
    "Rahu": {"Mercury", "Venus", "Saturn"},
    "Ketu": {"Mars", "Jupiter"}
}

NATURAL_ENEMIES = {
    "Sun": {"Saturn", "Venus"},
    "Moon": set(),  # Moon has no natural enemies
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon", "Mars"},
    "Rahu": {"Sun", "Moon", "Mars"},
    "Ketu": {"Moon"}
}

NATURAL_NEUTRALS = {
    "Sun": {"Mercury"},
    "Moon": {"Mars", "Jupiter", "Venus", "Saturn"},
    "Mars": {"Venus", "Saturn"},
    "Mercury": {"Mars", "Jupiter", "Saturn"},
    "Jupiter": {"Saturn"},
    "Venus": {"Mars", "Jupiter"},
    "Saturn": {"Jupiter"},
    "Rahu": {"Jupiter"},
    "Ketu": {"Mercury", "Venus", "Saturn"}
}

# ============================================================================
# COMBUSTION ORBS (degrees from Sun)
# ============================================================================

COMBUSTION_ORBS = {
    "Moon": 12,
    "Mars": 17,
    "Mercury": 14,  # Often combust, less harmful
    "Jupiter": 11,
    "Venus": 10,
    "Saturn": 15
}

# Cazimi (in heart of Sun) - extreme closeness strengthens
CAZIMI_ORB = 0.28  # 17 arcminutes

# ============================================================================
# ASPECT SYSTEM (Vedic)
# ============================================================================

# Special aspects (house count from aspecting planet)
MARS_ASPECTS = {4: 0.75, 7: 1.0, 8: 1.0}
JUPITER_ASPECTS = {5: 1.0, 7: 1.0, 9: 1.0}
SATURN_ASPECTS = {3: 0.75, 7: 1.0, 10: 1.0}
RAHU_ASPECTS = {5: 1.0, 7: 1.0, 9: 1.0}  # Like Jupiter
KETU_ASPECTS = {5: 1.0, 7: 1.0, 9: 1.0}  # Like Jupiter

# All planets have full 7th aspect
DEFAULT_ASPECTS = {7: 1.0}

PLANET_ASPECTS = {
    "Sun": DEFAULT_ASPECTS,
    "Moon": DEFAULT_ASPECTS,
    "Mars": MARS_ASPECTS,
    "Mercury": DEFAULT_ASPECTS,
    "Jupiter": JUPITER_ASPECTS,
    "Venus": DEFAULT_ASPECTS,
    "Saturn": SATURN_ASPECTS,
    "Rahu": RAHU_ASPECTS,
    "Ketu": KETU_ASPECTS
}

# ============================================================================
# VIMSHOTTARI DASHA PERIODS (years)
# ============================================================================

DASHA_YEARS = {
    "Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
    "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17
}

DASHA_SEQUENCE = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]

# ============================================================================
# SHADBALA COMPONENTS
# ============================================================================

SHADBALA_MINIMUM_RUPAS = {
    "Sun": 6.5, "Moon": 6.0, "Mars": 5.0,
    "Mercury": 7.0, "Jupiter": 6.5, "Venus": 5.5, "Saturn": 5.0
}

# Dig Bala strongest houses
DIG_BALA_HOUSES = {
    "Sun": 10, "Moon": 4, "Mars": 10, "Mercury": 1,
    "Jupiter": 1, "Venus": 4, "Saturn": 7
}

# ============================================================================
# KARAKA SYSTEM
# ============================================================================

# Natural karakas (Naisargika)
NATURAL_KARAKAS = {
    "Atma": "Sun",           # Soul
    "Manas": "Moon",         # Mind
    "Bhratru": "Mars",       # Siblings
    "Vidya": "Mercury",      # Learning
    "Putra": "Jupiter",      # Children
    "Kalatra": "Venus",      # Spouse
    "Ayu": "Saturn",         # Longevity
    "Pitru": "Sun",          # Father
    "Matru": "Moon",         # Mother
    "Dhana": "Jupiter",      # Wealth
    "Karma": "Saturn",       # Action/Career
    "Moksha": "Ketu"         # Liberation
}

# House karakas
BHAVA_KARAKAS = {
    1: ["Sun"],                    # Self
    2: ["Jupiter", "Mercury"],     # Wealth, speech
    3: ["Mars"],                   # Siblings
    4: ["Moon", "Venus"],          # Mother, happiness
    5: ["Jupiter"],                # Children
    6: ["Mars", "Saturn"],         # Enemies, disease
    7: ["Venus"],                  # Spouse
    8: ["Saturn"],                 # Longevity
    9: ["Jupiter", "Sun"],         # Fortune, father
    10: ["Sun", "Mercury", "Jupiter", "Saturn"],  # Career
    11: ["Jupiter"],               # Gains
    12: ["Saturn", "Ketu"]         # Losses, liberation
}

# ============================================================================
# YOGA COMBINATIONS (Key Yogas)
# ============================================================================

# Raja Yogas: Lords of kendra (1,4,7,10) and trikona (5,9) together
# Dhana Yogas: Lords of 2, 5, 9, 11 connected with Lagna lord

PANCHA_MAHAPURUSHA_YOGAS = {
    "Hamsa": ("Jupiter", KENDRA_HOUSES, {"Sagittarius", "Pisces", "Cancer"}),
    "Malavya": ("Venus", KENDRA_HOUSES, {"Taurus", "Libra", "Pisces"}),
    "Ruchaka": ("Mars", KENDRA_HOUSES, {"Aries", "Scorpio", "Capricorn"}),
    "Bhadra": ("Mercury", KENDRA_HOUSES, {"Gemini", "Virgo"}),
    "Sasa": ("Saturn", KENDRA_HOUSES, {"Capricorn", "Aquarius", "Libra"})
}

# ============================================================================
# DIVISIONAL CHART RANGES
# ============================================================================

DIVISIONAL_CHARTS = {
    "D1": 1,    # Rasi - Body, general
    "D9": 9,    # Navamsa - Spouse, fortune
    "D10": 10,  # Dashamsa - Career
    "D7": 7,    # Saptamsa - Children
    "D12": 12,  # Dwadashamsa - Parents
    "D30": 30,  # Trimshamsa - Evil, misfortune
    "D60": 60   # Shashtiamsha - Karma, past life
}

# ============================================================================
# GOCHARA (TRANSIT) FAVORABLE HOUSES
# ============================================================================

GOCHARA_FAVORABLE = {
    "Sun": [3, 6, 10, 11],
    "Moon": [1, 3, 6, 7, 10, 11],
    "Mars": [3, 6, 11],
    "Mercury": [2, 4, 6, 8, 10, 11],
    "Jupiter": [2, 5, 7, 9, 11],
    "Venus": [1, 2, 3, 4, 5, 8, 9, 11, 12],
    "Saturn": [3, 6, 11],
    "Rahu": [3, 6, 10, 11],
    "Ketu": [3, 6, 11]
}

# Transit durations in days (approximate)
TRANSIT_DURATIONS = {
    "Sun": 30, "Moon": 2.25, "Mars": 45, "Mercury": 25,
    "Jupiter": 365, "Venus": 25, "Saturn": 912, "Rahu": 547, "Ketu": 547
}
