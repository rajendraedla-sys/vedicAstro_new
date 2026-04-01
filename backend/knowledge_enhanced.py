"""
Enhanced JyotishAI Knowledge Base
Deep analysis rules for:
- Physical trait verification (Nadi-style)
- Nakshatra-based relationships and children
- Observable life event correlations
- Dasha timing precision
- Self-learning rules

Sources:
- P.V.R. Narasimha Rao's textbooks
- Classical texts: BPHS, Jataka Parijata, Phaladeepika
- Nadi Jyotish principles
"""

from typing import Dict, List, Tuple, Optional
from datetime import datetime

# ═══════════════════════════════════════════════════════════════════════════════
# PHYSICAL TRAITS BY LAGNA - Nadi-style verification
# ═══════════════════════════════════════════════════════════════════════════════

LAGNA_PHYSICAL_TRAITS = {
    "Aries": {
        "face_shape": "oval_angular",
        "face_description": "Oval face with angular features, prominent forehead",
        "build": "athletic",
        "build_description": "Medium to athletic build, active physique",
        "height": "medium_tall",
        "height_description": "Medium to above average height",
        "complexion": "ruddy",
        "complexion_description": "Ruddy or fair complexion, often flushed",
        "eyes": "sharp",
        "eyes_description": "Sharp, alert eyes with quick movements",
        "distinguishing": "Prominent eyebrows, quick gait, restless energy",
        "hair": "Coarse, often reddish tint or early graying",
        "voice": "Commanding, sometimes sharp",
        "marks": "Scar or mark on head/face likely"
    },
    "Taurus": {
        "face_shape": "round_square",
        "face_description": "Square or round face with full features",
        "build": "stocky",
        "build_description": "Solid, sturdy build with tendency to weight gain",
        "height": "medium",
        "height_description": "Medium height, well-proportioned",
        "complexion": "fair",
        "complexion_description": "Fair to cream complexion, clear skin",
        "eyes": "large_calm",
        "eyes_description": "Large, beautiful, calm eyes",
        "distinguishing": "Thick neck, pleasant voice, sensual lips",
        "hair": "Thick, dark, lustrous hair",
        "voice": "Pleasant, melodious, musical quality",
        "marks": "Mark on throat or neck area"
    },
    "Gemini": {
        "face_shape": "oval_long",
        "face_description": "Oval or long face with expressive features",
        "build": "slim",
        "build_description": "Slim, agile build with restless energy",
        "height": "tall",
        "height_description": "Tall or above average",
        "complexion": "fair",
        "complexion_description": "Fair complexion, youthful appearance",
        "eyes": "expressive",
        "eyes_description": "Bright, expressive, darting eyes",
        "distinguishing": "Expressive hands, youthful appearance, nervous gestures",
        "hair": "Fine, light-colored or thin",
        "voice": "Quick speech, articulate",
        "marks": "Mark on arms or shoulders"
    },
    "Cancer": {
        "face_shape": "round",
        "face_description": "Round, moon-like face with soft features",
        "build": "soft_medium",
        "build_description": "Soft, medium build, chest prominent",
        "height": "short_medium",
        "height_description": "Short to medium height",
        "complexion": "pale",
        "complexion_description": "Pale or fair, sometimes watery complexion",
        "eyes": "large_watery",
        "eyes_description": "Large, watery, emotional eyes",
        "distinguishing": "Round face, prominent chest, nurturing demeanor",
        "hair": "Soft, sometimes thin",
        "voice": "Soft, emotional, sometimes whiny",
        "marks": "Mark on chest or breast area"
    },
    "Leo": {
        "face_shape": "oval_regal",
        "face_description": "Oval face with regal, commanding features",
        "build": "well_built",
        "build_description": "Well-built, strong, impressive physique",
        "height": "medium_tall",
        "height_description": "Medium to tall with commanding presence",
        "complexion": "fair_golden",
        "complexion_description": "Fair to golden, warm complexion",
        "eyes": "piercing",
        "eyes_description": "Piercing, confident, lion-like eyes",
        "distinguishing": "Prominent hair/mane, broad shoulders, regal bearing",
        "hair": "Thick, often wavy, mane-like",
        "voice": "Deep, authoritative, commanding",
        "marks": "Mark on upper back or spine area"
    },
    "Virgo": {
        "face_shape": "oval_delicate",
        "face_description": "Oval face with delicate, refined features",
        "build": "slim_medium",
        "build_description": "Slender, well-proportioned, neat appearance",
        "height": "medium",
        "height_description": "Medium height",
        "complexion": "olive_fair",
        "complexion_description": "Clear, refined complexion, olive to fair",
        "eyes": "analytical",
        "eyes_description": "Clear, analytical, observant eyes",
        "distinguishing": "Delicate hands, thoughtful expression, neat appearance",
        "hair": "Fine, well-kept",
        "voice": "Precise, measured speech",
        "marks": "Mark on hip or abdomen area"
    },
    "Libra": {
        "face_shape": "oval_balanced",
        "face_description": "Well-balanced, symmetrical face",
        "build": "proportioned",
        "build_description": "Well-proportioned, balanced physique",
        "height": "medium_tall",
        "height_description": "Medium to tall",
        "complexion": "fair",
        "complexion_description": "Fair, attractive complexion",
        "eyes": "charming",
        "eyes_description": "Charming, balanced, attractive eyes",
        "distinguishing": "Dimples, balanced features, graceful movements",
        "hair": "Attractive, well-styled",
        "voice": "Sweet, diplomatic, pleasant",
        "marks": "Mark on lower back or kidney area"
    },
    "Scorpio": {
        "face_shape": "angular_intense",
        "face_description": "Angular face with intense, magnetic features",
        "build": "muscular_medium",
        "build_description": "Compact, muscular, hidden strength",
        "height": "medium",
        "height_description": "Medium height, powerful presence",
        "complexion": "medium_dark",
        "complexion_description": "Medium to dark, magnetic complexion",
        "eyes": "piercing_magnetic",
        "eyes_description": "Deep, piercing, hypnotic eyes - the most distinctive",
        "distinguishing": "Piercing gaze, magnetic presence, secretive demeanor",
        "hair": "Dark, thick",
        "voice": "Deep, penetrating, persuasive",
        "marks": "Mark on genitals or hidden area"
    },
    "Sagittarius": {
        "face_shape": "long_oval",
        "face_description": "Long, oval face with optimistic expression",
        "build": "athletic_tall",
        "build_description": "Athletic, well-built, especially thighs",
        "height": "tall",
        "height_description": "Tall or above average",
        "complexion": "ruddy_fair",
        "complexion_description": "Ruddy or fair, often tanned",
        "eyes": "bright_optimistic",
        "eyes_description": "Bright, optimistic, far-seeing eyes",
        "distinguishing": "Long face, prominent thighs, jovial expression",
        "hair": "Thick, sometimes sparse on forehead",
        "voice": "Loud, enthusiastic, philosophical",
        "marks": "Mark on thighs or hips"
    },
    "Capricorn": {
        "face_shape": "angular_bony",
        "face_description": "Angular face with prominent bones",
        "build": "lean_thin",
        "build_description": "Lean, thin, bony structure",
        "height": "short_medium",
        "height_description": "Short to medium, gains height with age",
        "complexion": "dark_medium",
        "complexion_description": "Dark to medium, weathered look",
        "eyes": "serious",
        "eyes_description": "Serious, calculating, deep-set eyes",
        "distinguishing": "Prominent bones, serious expression, ages in reverse",
        "hair": "Dark, coarse, often thin",
        "voice": "Serious, measured, authoritative",
        "marks": "Mark on knees or joints"
    },
    "Aquarius": {
        "face_shape": "irregular_handsome",
        "face_description": "Irregular but handsome/attractive face",
        "build": "tall_irregular",
        "build_description": "Tall, sometimes irregular build",
        "height": "tall",
        "height_description": "Tall or above average",
        "complexion": "fair",
        "complexion_description": "Fair, sometimes unusual coloring",
        "eyes": "dreamy",
        "eyes_description": "Dreamy, distant, unusual eyes",
        "distinguishing": "Unusual features, dreamy expression, detached demeanor",
        "hair": "Often unusual style or color",
        "voice": "Detached, intellectual, unique",
        "marks": "Mark on ankles or lower legs"
    },
    "Pisces": {
        "face_shape": "soft_round",
        "face_description": "Soft, round face with dreamy expression",
        "build": "soft_plump",
        "build_description": "Soft, sometimes plump, gentle physique",
        "height": "short_medium",
        "height_description": "Short to medium height",
        "complexion": "pale_fair",
        "complexion_description": "Pale, fair, sometimes pasty",
        "eyes": "large_dreamy",
        "eyes_description": "Large, dreamy, watery eyes - very expressive",
        "distinguishing": "Large eyes, gentle expression, small feet",
        "hair": "Fine, soft, sometimes oily",
        "voice": "Soft, gentle, sometimes unclear",
        "marks": "Mark on feet"
    }
}

# Trust scoring for physical trait matches
TRAIT_MATCH_SCORES = {
    "exact_match": 10,
    "close_match": 7,
    "partial_match": 4,
    "no_match": 0,
    "contradicts": -5
}

# ═══════════════════════════════════════════════════════════════════════════════
# NAKSHATRA RELATIONSHIPS - For marriage and children
# ═══════════════════════════════════════════════════════════════════════════════

NAKSHATRA_COMPATIBILITY = {
    # Yoni (Animal) matching - 14 types
    "yoni_pairs": {
        "Ashwa": ("Horse", ["Ashwini", "Shatabhisha"]),
        "Gaja": ("Elephant", ["Bharani", "Revati"]),
        "Mesha": ("Sheep", ["Pushya", "Krittika"]),
        "Sarpa": ("Serpent", ["Rohini", "Mrigashira"]),
        "Shwan": ("Dog", ["Mula", "Ardra"]),
        "Marjara": ("Cat", ["Ashlesha", "Punarvasu"]),
        "Mushaka": ("Rat", ["Magha", "Purva Phalguni"]),
        "Gau": ("Cow", ["Uttara Phalguni", "Uttara Bhadrapada"]),
        "Mahisha": ("Buffalo", ["Hasta", "Swati"]),
        "Vyaghra": ("Tiger", ["Chitra", "Vishakha"]),
        "Mriga": ("Deer", ["Jyeshtha", "Anuradha"]),
        "Vanara": ("Monkey", ["Purva Ashadha", "Shravana"]),
        "Nakula": ("Mongoose", ["Uttara Ashadha", "Abhijit"]),
        "Simha": ("Lion", ["Purva Bhadrapada", "Dhanishtha"]),
    },

    # Enemy yonis (marriage NOT recommended)
    "yoni_enemies": [
        ("Horse", "Buffalo"),
        ("Elephant", "Lion"),
        ("Sheep", "Monkey"),
        ("Serpent", "Mongoose"),
        ("Dog", "Deer"),
        ("Cat", "Rat"),
        ("Cow", "Tiger"),
    ],

    # Nadi matching (3 types) - CRITICAL for children
    "nadi": {
        "Vata": ["Ashwini", "Ardra", "Punarvasu", "Uttara Phalguni", "Hasta",
                 "Jyeshtha", "Mula", "Shatabhisha", "Purva Bhadrapada"],
        "Pitta": ["Bharani", "Mrigashira", "Pushya", "Purva Phalguni", "Chitra",
                  "Anuradha", "Purva Ashadha", "Dhanishtha", "Uttara Bhadrapada"],
        "Kapha": ["Krittika", "Rohini", "Ashlesha", "Magha", "Swati", "Vishakha",
                  "Uttara Ashadha", "Shravana", "Revati"],
    }
}

# Children potential by 5th house and Jupiter condition
CHILDREN_INDICATORS = {
    "strong_5th_lord": {
        "in_own_sign": "High probability of children, especially if aspected by Jupiter",
        "exalted": "Strong children indication, early conception likely",
        "in_kendra": "Good for children, timing depends on dasha",
        "in_trikona": "Favorable, children bring fortune"
    },
    "jupiter_position": {
        "5th_house": "Natural significator placed well - very favorable",
        "aspecting_5th": "Blesses 5th house matters including children",
        "in_own_sign": "Strong children yoga when connected to 5th",
        "debilitated": "Delays in children, may need remedies"
    },
    "afflictions": {
        "saturn_5th": "Delays in children, possibly through older age",
        "rahu_5th": "Unusual circumstances around children, foreign connection",
        "ketu_5th": "Spiritual children, or detachment from progeny",
        "mars_5th": "Children may be competitive, possible medical intervention"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# DASHA TIMING RULES - Deep analysis
# ═══════════════════════════════════════════════════════════════════════════════

DASHA_EVENT_CORRELATIONS = {
    "marriage_timing": {
        "primary_indicators": [
            "Dasha/Antardasha of 7th lord",
            "Dasha of Venus (natural marriage karaka)",
            "Dasha of planets in 7th house",
            "Dasha of Dara Karaka (DK)",
            "Navamsa 7th lord dasha"
        ],
        "supporting_transits": [
            "Jupiter transiting 7th from Moon or Lagna",
            "Saturn transiting 7th or aspecting 7th",
            "Double transit (Jupiter-Saturn) on 7th house"
        ],
        "age_windows": {
            "venus_dasha": "Most common for marriage",
            "jupiter_dasha": "Auspicious, dharmic marriage",
            "rahu_dasha": "Unconventional or sudden marriage",
            "saturn_dasha": "Delayed but stable marriage"
        }
    },
    "career_change_timing": {
        "primary_indicators": [
            "Dasha/Antardasha of 10th lord",
            "Dasha of planets in 10th house",
            "Sun dasha (authority changes)",
            "Saturn dasha (career restructuring)",
            "Rahu dasha (sudden changes)"
        ],
        "supporting_transits": [
            "Saturn transit over 10th or 10th lord",
            "Jupiter aspecting 10th house",
            "Rahu/Ketu axis touching 1st-7th or 4th-10th"
        ]
    },
    "children_timing": {
        "primary_indicators": [
            "Dasha of 5th lord",
            "Dasha of Jupiter (putra karaka)",
            "Dasha of planets in 5th house",
            "Saptamsa (D-7) 5th lord dasha"
        ],
        "supporting_transits": [
            "Jupiter transiting 5th from Moon",
            "Jupiter aspecting 5th house",
            "5th lord receiving benefic aspects"
        ]
    },
    "health_crisis_timing": {
        "primary_indicators": [
            "Dasha of 6th lord (disease)",
            "Dasha of 8th lord (chronic issues)",
            "Mars dasha (accidents, surgery)",
            "Saturn dasha (chronic conditions)",
            "Dasha of maraka lords (2nd/7th)"
        ],
        "supporting_transits": [
            "Saturn over natal Sun or Moon",
            "Rahu/Ketu over ascendant",
            "Mars transit over 6th or 8th house"
        ]
    },
    "property_timing": {
        "primary_indicators": [
            "Dasha of 4th lord",
            "Mars dasha (land, real estate)",
            "Dasha of planets in 4th house",
            "Venus dasha (vehicles, luxury property)"
        ],
        "supporting_transits": [
            "Jupiter transit over 4th house",
            "Saturn aspecting 4th (delayed but permanent)",
            "Mars transiting 4th (quick but stressful purchase)"
        ]
    }
}

# Antardasha interactions
ANTARDASHA_RULES = {
    "general_principle": "Antardasha planet modifies mahadasha results based on their relationship",
    "friend_antardasha": "Enhances positive results of mahadasha",
    "enemy_antardasha": "Creates obstacles and challenges during the period",
    "neutral_antardasha": "Results are mixed, depends on house positions",

    "specific_combinations": {
        "Sun-Moon": "Recognition in public life, mother-father balance",
        "Sun-Mars": "Authority, conflicts, high energy period",
        "Sun-Saturn": "Government pressure, father-career conflicts",
        "Moon-Mars": "Emotional intensity, property matters",
        "Moon-Venus": "Relationships, artistic pursuits, pleasures",
        "Mars-Saturn": "Hard work, obstacles, accidents possible",
        "Jupiter-Venus": "Prosperity, relationships, knowledge",
        "Saturn-Rahu": "Challenging period, foreign connections",
        "Rahu-Ketu": "Highly spiritual or chaotic, transformative"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# GOCHARA (TRANSIT) VALIDATION RULES
# ═══════════════════════════════════════════════════════════════════════════════

GOCHARA_FROM_MOON = {
    "Sun": {
        "favorable": [3, 6, 10, 11],
        "unfavorable": [1, 2, 4, 5, 7, 8, 9, 12],
        "vedha_from": {3: 9, 6: 12, 10: 4, 11: 5}
    },
    "Moon": {
        "favorable": [1, 3, 6, 7, 10, 11],
        "unfavorable": [2, 4, 5, 8, 9, 12],
        "vedha_from": {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8}
    },
    "Mars": {
        "favorable": [3, 6, 11],
        "unfavorable": [1, 2, 4, 5, 7, 8, 9, 10, 12],
        "vedha_from": {3: 12, 6: 9, 11: 5}
    },
    "Mercury": {
        "favorable": [2, 4, 6, 8, 10, 11],
        "unfavorable": [1, 3, 5, 7, 9, 12],
        "vedha_from": {2: 5, 4: 3, 6: 9, 8: 1, 10: 8, 11: 12}
    },
    "Jupiter": {
        "favorable": [2, 5, 7, 9, 11],
        "unfavorable": [1, 3, 4, 6, 8, 10, 12],
        "vedha_from": {2: 12, 5: 4, 7: 3, 9: 10, 11: 8}
    },
    "Venus": {
        "favorable": [1, 2, 3, 4, 5, 8, 9, 11, 12],
        "unfavorable": [6, 7, 10],
        "vedha_from": {1: 8, 2: 7, 3: 1, 4: 10, 5: 9, 8: 5, 9: 11, 11: 6, 12: 3}
    },
    "Saturn": {
        "favorable": [3, 6, 11],
        "unfavorable": [1, 2, 4, 5, 7, 8, 9, 10, 12],
        "vedha_from": {3: 12, 6: 9, 11: 5}
    },
    "Rahu": {
        "favorable": [3, 6, 10, 11],
        "unfavorable": [1, 2, 4, 5, 7, 8, 9, 12],
        "vedha_from": {}
    },
    "Ketu": {
        "favorable": [3, 6, 10, 11],
        "unfavorable": [1, 2, 4, 5, 7, 8, 9, 12],
        "vedha_from": {}
    }
}

# Event type to house correlation for Gochara validation
EVENT_GOCHARA_HOUSES = {
    "marriage": [7, 2, 11],
    "career_change": [10, 6, 2],
    "child_birth": [5, 9, 11],
    "health": [6, 8, 1],
    "relocation": [4, 9, 12],
    "property": [4, 2, 11],
    "loss": [8, 12, 6],
    "education": [4, 5, 9]
}

# ═══════════════════════════════════════════════════════════════════════════════
# OBSERVABLE LIFE CORRELATIONS
# ═══════════════════════════════════════════════════════════════════════════════

CAREER_PLANET_CORRELATION = {
    "Sun": ["government", "politics", "administration", "leadership", "medicine_surgery"],
    "Moon": ["nursing", "hospitality", "marine", "dairy", "public_relations", "psychology"],
    "Mars": ["military", "police", "engineering", "surgery", "sports", "real_estate"],
    "Mercury": ["business", "writing", "teaching", "accounting", "communication", "IT"],
    "Jupiter": ["law", "education", "banking", "religion", "consulting", "philosophy"],
    "Venus": ["arts", "entertainment", "fashion", "luxury", "design", "hospitality"],
    "Saturn": ["labor", "mining", "agriculture", "manufacturing", "judiciary", "research"],
    "Rahu": ["technology", "foreign_trade", "diplomacy", "aviation", "research", "occult"],
    "Ketu": ["spirituality", "research", "occult", "mathematics", "programming", "detectives"]
}

HOUSE_CAREER_INDICATORS = {
    1: "Self-employed, personality-based careers",
    2: "Banking, finance, food industry, family business",
    3: "Media, communication, sales, writing, siblings' business",
    4: "Real estate, property, vehicles, agriculture, education",
    5: "Entertainment, speculation, teaching children, creative arts",
    6: "Service, healthcare, military, legal disputes, pets",
    7: "Business partnerships, counseling, foreign trade, law",
    8: "Insurance, occult, research, inheritance management",
    9: "Higher education, law, religion, international business",
    10: "Government, corporate leadership, reputation-based careers",
    11: "Network-based income, large organizations, elder siblings' business",
    12: "Foreign countries, hospitals, spiritual organizations, losses management"
}

# ═══════════════════════════════════════════════════════════════════════════════
# SELF-LEARNING RULES
# ═══════════════════════════════════════════════════════════════════════════════

YOGA_STRENGTH_WEIGHTS = {
    # Initial weights - adjusted through learning
    "Gaja_Kesari": 0.85,
    "Raja_Yoga": 0.90,
    "Dhana_Yoga": 0.80,
    "Viparita_Raja": 0.70,
    "Neecha_Bhanga": 0.75,
    "Pancha_Mahapurusha": 0.88,
    "Kemadruma": 0.60,  # Negative yoga
    "Daridra": 0.55,    # Negative yoga
}

PREDICTION_ACCURACY_FACTORS = {
    "birth_time_reliability": {
        "hospital_record": 1.0,
        "birth_certificate": 0.95,
        "family_memory": 0.70,
        "approximate": 0.40,
        "rectified": 0.85
    },
    "dasha_confirmation_weight": {
        "3_events_matched": 0.75,
        "5_events_matched": 0.85,
        "7_events_matched": 0.92,
        "10_events_matched": 0.98
    },
    "physical_trait_match": {
        "5_traits_matched": 0.90,
        "3_traits_matched": 0.75,
        "1_trait_matched": 0.50
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def get_physical_traits(lagna: str) -> Dict:
    """Get complete physical trait profile for a Lagna."""
    return LAGNA_PHYSICAL_TRAITS.get(lagna, LAGNA_PHYSICAL_TRAITS["Aries"])


def calculate_trait_match_score(lagna: str, user_traits: Dict) -> Tuple[int, List[str]]:
    """
    Calculate trust score based on physical trait matches.
    Returns (score, list_of_matched_traits)
    """
    expected = get_physical_traits(lagna)
    score = 0
    matched = []

    trait_keys = ["face_shape", "build", "height", "complexion", "eyes"]

    for key in trait_keys:
        user_value = user_traits.get(key, "").lower()
        expected_value = expected.get(key, "").lower()

        if user_value and expected_value:
            if user_value in expected_value or expected_value in user_value:
                score += TRAIT_MATCH_SCORES["exact_match"]
                matched.append(key)
            elif any(word in user_value for word in expected_value.split("_")):
                score += TRAIT_MATCH_SCORES["partial_match"]
                matched.append(f"{key}_partial")

    return score, matched


def validate_event_with_dasha(event_type: str, event_year: int, dasha_lord: str,
                               antardasha_lord: str, chart_data: Dict) -> Dict:
    """
    Validate a life event against dasha/antardasha lords.
    Returns validation result with explanation.
    Deep analysis of multiple factors.
    """
    # Natural karakas for event types
    EVENT_KARAKAS = {
        "marriage": ["Venus", "Jupiter", "Moon"],
        "career_change": ["Sun", "Saturn", "Mercury", "Mars"],
        "child_birth": ["Jupiter", "Moon", "Venus"],
        "relocation": ["Moon", "Rahu", "Saturn", "Ketu"],
        "health": ["Sun", "Mars", "Saturn", "Ketu"],
        "property": ["Mars", "Saturn", "Venus", "Moon"],
        "education": ["Mercury", "Jupiter", "Venus"],
        "loss": ["Saturn", "Ketu", "Rahu", "Mars"]
    }

    matched = False
    match_strength = 0  # 0-100 scale
    explanation = []

    lagna = chart_data.get("lagna", "Aries")
    event_houses = EVENT_GOCHARA_HOUSES.get(event_type, [10])
    karakas = EVENT_KARAKAS.get(event_type, [])

    # Check 1: Is dasha lord the house lord of relevant house?
    for house in event_houses:
        house_lord = get_house_lord(lagna, house)
        if dasha_lord == house_lord:
            matched = True
            match_strength += 40
            explanation.append(f"{dasha_lord} is lord of {house}th house (primary for {event_type})")
            break
        if antardasha_lord == house_lord:
            matched = True
            match_strength += 25
            explanation.append(f"{antardasha_lord} (antardasha) is lord of {house}th house")

    # Check 2: Is dasha lord a natural karaka for this event?
    if dasha_lord in karakas:
        matched = True
        match_strength += 30
        explanation.append(f"{dasha_lord} is natural karaka for {event_type}")
    if antardasha_lord in karakas:
        match_strength += 15
        explanation.append(f"{antardasha_lord} (antardasha) supports {event_type}")

    # Check 3: Check dasha lord's position in chart
    planets = chart_data.get("planets", {})
    dasha_planet_data = planets.get(dasha_lord, {})
    dasha_planet_house = dasha_planet_data.get("house", 0)

    if dasha_planet_house in event_houses:
        matched = True
        match_strength += 20
        explanation.append(f"{dasha_lord} placed in {dasha_planet_house}th house")

    # Check 4: Specific antardasha combinations
    antar_combo = f"{dasha_lord}-{antardasha_lord}"
    antar_explanation = ANTARDASHA_RULES.get("specific_combinations", {}).get(antar_combo, "")
    if antar_explanation:
        match_strength += 10
        explanation.append(f"Period characteristic: {antar_explanation}")

    # Determine trust delta based on match strength
    if match_strength >= 60:
        trust_delta = 12
        match_quality = "strong"
    elif match_strength >= 30:
        trust_delta = 8
        match_quality = "moderate"
    elif matched:
        trust_delta = 5
        match_quality = "weak"
    else:
        trust_delta = 3
        match_quality = "noted"

    return {
        "matched": matched,
        "match_strength": match_strength,
        "match_quality": match_quality,
        "dasha_lord": dasha_lord,
        "antardasha_lord": antardasha_lord,
        "explanation": " | ".join(explanation) if explanation else f"Event during {dasha_lord}-{antardasha_lord} period noted for analysis",
        "trust_delta": trust_delta,
        "relevant_houses": event_houses,
        "karakas_checked": karakas
    }


def get_house_lord(lagna: str, house: int) -> str:
    """Get the lord of a house based on Lagna."""
    sign_lords = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
        "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
        "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
        "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
    }
    signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
             "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

    lagna_idx = signs.index(lagna) if lagna in signs else 0
    house_sign = signs[(lagna_idx + house - 1) % 12]

    return sign_lords.get(house_sign, "Sun")


def get_nakshatra_nadi(nakshatra: str) -> str:
    """Get the Nadi (Vata/Pitta/Kapha) of a nakshatra."""
    for nadi, nakshatras in NAKSHATRA_COMPATIBILITY["nadi"].items():
        if nakshatra in nakshatras:
            return nadi
    return "Unknown"


def check_nadi_compatibility(nakshatra1: str, nakshatra2: str) -> Dict:
    """Check Nadi compatibility between two nakshatras (critical for children)."""
    nadi1 = get_nakshatra_nadi(nakshatra1)
    nadi2 = get_nakshatra_nadi(nakshatra2)

    if nadi1 == nadi2:
        return {
            "compatible": False,
            "nadi_dosha": True,
            "explanation": f"Both have {nadi1} Nadi - Nadi Dosha present, children may have health issues",
            "remedies": ["Nadi Dosha puja", "Specific mantra japa", "Charitable donations"]
        }
    else:
        return {
            "compatible": True,
            "nadi_dosha": False,
            "explanation": f"{nadi1} and {nadi2} Nadis are compatible - good for children",
            "score": 8
        }


def get_children_prediction(chart_data: Dict) -> Dict:
    """Analyze children potential from chart."""
    planets = chart_data.get("planets", {})
    lagna = chart_data.get("lagna", "Aries")

    fifth_lord = get_house_lord(lagna, 5)
    fifth_lord_data = planets.get(fifth_lord, {})
    jupiter_data = planets.get("Jupiter", {})

    indicators = []
    score = 50  # Base score

    # Check 5th lord strength
    if fifth_lord_data.get("dignity") in ["own", "exalted"]:
        score += 20
        indicators.append(f"5th lord {fifth_lord} is strong - favorable for children")

    # Check Jupiter (Putra Karaka)
    jupiter_house = jupiter_data.get("house", 0)
    if jupiter_house == 5:
        score += 15
        indicators.append("Jupiter in 5th house - excellent for children")
    elif jupiter_house in [1, 4, 7, 10]:
        score += 10
        indicators.append("Jupiter in kendra - supports 5th house matters")

    # Check for afflictions
    for planet in ["Saturn", "Rahu", "Ketu"]:
        p_data = planets.get(planet, {})
        if p_data.get("house") == 5:
            score -= 10
            indicators.append(f"{planet} in 5th - may cause delays or complications")

    return {
        "potential_score": min(score, 100),
        "indicators": indicators,
        "fifth_lord": fifth_lord,
        "jupiter_position": f"House {jupiter_house}",
        "timing_hint": f"Children likely during {fifth_lord} or Jupiter dasha periods"
    }


def get_career_indicators(chart_data: Dict) -> Dict:
    """Analyze career indicators from chart."""
    planets = chart_data.get("planets", {})
    lagna = chart_data.get("lagna", "Aries")

    tenth_lord = get_house_lord(lagna, 10)
    tenth_lord_data = planets.get(tenth_lord, {})

    # Find planets in 10th
    planets_in_10th = [p for p, data in planets.items() if data.get("house") == 10]

    # Determine likely career fields
    career_fields = []
    for planet in [tenth_lord] + planets_in_10th:
        fields = CAREER_PLANET_CORRELATION.get(planet, [])
        career_fields.extend(fields)

    # Get house indications
    amatya_karaka = chart_data.get("amatya_karaka", tenth_lord)

    return {
        "tenth_lord": tenth_lord,
        "tenth_lord_sign": tenth_lord_data.get("sign", ""),
        "planets_in_10th": planets_in_10th,
        "likely_fields": list(set(career_fields))[:5],
        "amatya_karaka": amatya_karaka,
        "career_timing": f"Major career events in {tenth_lord} or Sun dasha"
    }


# ═══════════════════════════════════════════════════════════════════════════════
# NAME - NAKSHATRA MATCHING (Vedic Naming Conventions)
# ═══════════════════════════════════════════════════════════════════════════════

# Each nakshatra has specific syllables (aksharas) for naming
# BPHS Ch.84 verified syllables - see backend/classical_texts/nakshatra_syllables_bphs.json
NAKSHATRA_NAME_SYLLABLES = {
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

def check_name_nakshatra_match(name: str, nakshatra: str) -> Dict:
    """
    Check if a name matches the recommended syllables for a nakshatra.
    This is an important Vedic practice for naming children.
    """
    if not name or not nakshatra:
        return {"match": False, "error": "Name or nakshatra not provided"}

    syllables = NAKSHATRA_NAME_SYLLABLES.get(nakshatra, [])
    if not syllables:
        # Try partial match
        for nak, syls in NAKSHATRA_NAME_SYLLABLES.items():
            if nakshatra.lower() in nak.lower():
                syllables = syls
                break

    if not syllables:
        return {"match": False, "error": f"Unknown nakshatra: {nakshatra}", "valid_nakshatras": list(NAKSHATRA_NAME_SYLLABLES.keys())}

    name_start = name.strip()[:2].lower() if len(name) >= 2 else name.strip().lower()

    # Check if name starts with any recommended syllable
    matched_syllable = None
    for syl in syllables:
        if name_start.startswith(syl.lower()) or name.lower().startswith(syl.lower()):
            matched_syllable = syl
            break

    return {
        "match": matched_syllable is not None,
        "name": name,
        "nakshatra": nakshatra,
        "recommended_syllables": syllables,
        "matched_syllable": matched_syllable,
        "name_starts_with": name_start.upper(),
        "interpretation": f"Name '{name}' {'matches' if matched_syllable else 'does not match'} {nakshatra} nakshatra. "
                         f"Recommended starting syllables: {', '.join(syllables)}",
        "significance": "Names matching birth nakshatra syllables are believed to bring harmony and success in Vedic tradition."
    }


def get_recommended_names(nakshatra: str, gender: str = "neutral") -> Dict:
    """Get recommended name syllables for a nakshatra."""
    syllables = NAKSHATRA_NAME_SYLLABLES.get(nakshatra, [])
    if not syllables:
        for nak, syls in NAKSHATRA_NAME_SYLLABLES.items():
            if nakshatra.lower() in nak.lower():
                syllables = syls
                nakshatra = nak
                break

    if not syllables:
        return {"error": f"Unknown nakshatra: {nakshatra}"}

    # Common name endings by gender
    male_endings = ["n", "sh", "v", "m", "raj", "dev", "kumar"]
    female_endings = ["a", "i", "ya", "ta", "sha", "devi", "lata"]

    suggestions = []
    for syl in syllables:
        if gender.lower() == "male":
            suggestions.extend([f"{syl}rav", f"{syl}raj", f"{syl}nath", f"{syl}dev"])
        elif gender.lower() == "female":
            suggestions.extend([f"{syl}sha", f"{syl}lata", f"{syl}ya", f"{syl}ta"])
        else:
            suggestions.extend([f"{syl}...", f"{syl}..."])

    return {
        "nakshatra": nakshatra,
        "recommended_syllables": syllables,
        "sample_suggestions": suggestions[:8],
        "note": "These are starting syllables. Complete the name as per family tradition."
    }


def analyze_family_names(chart_data: Dict, family_members: List[Dict]) -> Dict:
    """
    Analyze how well family member names match their nakshatras.
    family_members: [{"name": "...", "relation": "father/mother/child", "nakshatra": "..."}]
    """
    results = []
    total_match = 0

    for member in family_members:
        name = member.get("name", "")
        nakshatra = member.get("nakshatra", "")
        relation = member.get("relation", "unknown")

        if name and nakshatra:
            match_result = check_name_nakshatra_match(name, nakshatra)
            match_result["relation"] = relation
            results.append(match_result)
            if match_result.get("match"):
                total_match += 1

    return {
        "total_members": len(family_members),
        "names_matched": total_match,
        "match_percentage": round(total_match / len(family_members) * 100, 1) if family_members else 0,
        "members": results,
        "interpretation": f"{total_match} of {len(family_members)} family names match their nakshatra syllables."
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIDENCE CALCULATION
# ═══════════════════════════════════════════════════════════════════════════════

def calculate_prediction_confidence(
    birth_time_source: str,
    events_matched: int,
    physical_traits_matched: int,
    yoga_strength: float = 0.8
) -> float:
    """
    Calculate overall prediction confidence based on multiple factors.
    Returns 0.0 to 1.0
    """
    # Base reliability from birth time source
    time_factor = PREDICTION_ACCURACY_FACTORS["birth_time_reliability"].get(
        birth_time_source, 0.5
    )

    # Event confirmation factor
    if events_matched >= 10:
        event_factor = 0.98
    elif events_matched >= 7:
        event_factor = 0.92
    elif events_matched >= 5:
        event_factor = 0.85
    elif events_matched >= 3:
        event_factor = 0.75
    else:
        event_factor = 0.50

    # Physical traits factor
    if physical_traits_matched >= 5:
        trait_factor = 0.90
    elif physical_traits_matched >= 3:
        trait_factor = 0.75
    else:
        trait_factor = 0.50

    # Combine factors with weights
    confidence = (
        time_factor * 0.3 +
        event_factor * 0.4 +
        trait_factor * 0.2 +
        yoga_strength * 0.1
    )

    return round(confidence, 2)
