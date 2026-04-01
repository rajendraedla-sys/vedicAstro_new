"""
Tattva Health Engine
====================

Maps Vedic astrology to Ayurvedic health analysis using:
1. Pancha Tattva (5 Elements): Prithvi (Earth), Jala (Water), Agni (Fire), Vayu (Air), Akasha (Ether)
2. Tridosha (3 Humors): Vata (Air+Ether), Pitta (Fire+Water), Kapha (Water+Earth)
3. Planet-Element correlations
4. Nakshatra-Element correlations (all 27)
5. Rashi-Element correlations (all 12)
6. Disease patterns by element imbalance

Classical References:
- Brihat Parashara Hora Shastra Ch.80 (Medical Astrology)
- Roots of Nadi Astrology (Satyanarayan Naik) pp.196-199
- Jataka Parijata (Medical indications)
- Ayurvedic texts (Charaka Samhita, Sushruta Samhita)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# PANCHA TATTVA (5 ELEMENTS) DEFINITIONS
# =============================================================================

class Tattva(Enum):
    """The five cosmic elements (Pancha Maha Bhuta)"""
    PRITHVI = "Earth"    # Stability, structure, bones, smell
    JALA = "Water"       # Fluidity, cohesion, blood, taste
    AGNI = "Fire"        # Transformation, digestion, sight
    VAYU = "Air"         # Movement, nervous system, touch
    AKASHA = "Ether"     # Space, expansion, hearing


class Dosha(Enum):
    """The three Ayurvedic humors (Tridosha)"""
    VATA = "Vata"      # Air + Ether: Movement, nervous system, creativity
    PITTA = "Pitta"    # Fire + Water: Metabolism, transformation, intelligence
    KAPHA = "Kapha"    # Water + Earth: Structure, lubrication, stability


# =============================================================================
# TATTVA-BODY MAPPING
# =============================================================================

TATTVA_BODY_MAPPING: Dict[str, Dict] = {
    "Earth": {
        "tattva": Tattva.PRITHVI,
        "body_parts": ["bones", "muscles", "teeth", "nails", "skin", "hair", "large intestine"],
        "sense_organ": "nose",
        "sense": "smell",
        "dosha": "Kapha",
        "qualities": ["heavy", "stable", "dense", "solid", "rough"],
        "governs": "structure and stability",
        "balanced": "strong bones, healthy teeth, stable mind, groundedness",
        "imbalanced": "obesity, sluggishness, stiffness, obstinacy, bone disorders"
    },
    "Water": {
        "tattva": Tattva.JALA,
        "body_parts": ["blood", "lymph", "saliva", "plasma", "urine", "sweat", "reproductive fluids", "kidneys"],
        "sense_organ": "tongue",
        "sense": "taste",
        "dosha": "Kapha/Pitta",
        "qualities": ["cool", "liquid", "soft", "flowing", "moist"],
        "governs": "fluidity and cohesion",
        "balanced": "healthy circulation, good hydration, emotional balance",
        "imbalanced": "edema, diabetes, urinary issues, excessive emotions, coldness"
    },
    "Fire": {
        "tattva": Tattva.AGNI,
        "body_parts": ["digestive system", "liver", "eyes", "heart", "small intestine", "metabolism"],
        "sense_organ": "eyes",
        "sense": "sight",
        "dosha": "Pitta",
        "qualities": ["hot", "sharp", "light", "dry", "penetrating"],
        "governs": "transformation and digestion",
        "balanced": "strong digestion, clear vision, intelligence, courage",
        "imbalanced": "inflammation, fever, acidity, anger, skin rashes, ulcers"
    },
    "Air": {
        "tattva": Tattva.VAYU,
        "body_parts": ["nervous system", "lungs", "heart action", "joints", "muscles movement", "skin touch"],
        "sense_organ": "skin",
        "sense": "touch",
        "dosha": "Vata",
        "qualities": ["dry", "light", "cold", "subtle", "mobile"],
        "governs": "movement and circulation",
        "balanced": "flexibility, creativity, quick thinking, adaptability",
        "imbalanced": "anxiety, insomnia, joint pain, gas, constipation, tremors"
    },
    "Ether": {
        "tattva": Tattva.AKASHA,
        "body_parts": ["spaces in body", "ear canal", "throat", "pores", "cellular spaces"],
        "sense_organ": "ears",
        "sense": "hearing",
        "dosha": "Vata",
        "qualities": ["subtle", "light", "soft", "all-pervading", "expansive"],
        "governs": "space and expansion",
        "balanced": "clear communication, spiritual awareness, openness",
        "imbalanced": "hearing problems, thyroid issues, emptiness, fear, detachment"
    }
}


# =============================================================================
# PLANET-TATTVA MAPPING
# =============================================================================

PLANET_TATTVA_MAPPING: Dict[str, Dict] = {
    "Sun": {
        "primary_tattva": "Fire",
        "secondary_tattva": None,
        "dosha": "Pitta",
        "dosha_subtype": "Jwara Pitta",  # Fever-causing Pitta
        "body_parts": ["heart", "spine", "eyes", "head", "bones", "stomach"],
        "diseases": [
            "bile disorders", "diarrhea", "eye disease", "headache", "fever",
            "loss of appetite", "heart disease", "thirst", "sun stroke", "high BP"
        ],
        "balanced_health": "Strong vitality, good digestion, healthy eyes, leadership confidence",
        "imbalanced_health": "Heart problems, vision issues, inflammatory conditions, ego-related stress"
    },
    "Moon": {
        "primary_tattva": "Water",
        "secondary_tattva": None,
        "dosha": "Kapha",
        "dosha_subtype": "Sleshma Kapha",  # Mucous Kapha
        "body_parts": ["mind", "blood", "breasts", "stomach", "lymph", "left eye", "womb"],
        "diseases": [
            "eye diseases", "cold/cough", "blood impurities", "venereal disease",
            "skin disease", "lunacy", "influenza", "phlegm", "smallpox/measles",
            "mental disorder", "epilepsy", "typhoid", "sinus", "dropsy", "swellings"
        ],
        "balanced_health": "Emotional stability, good sleep, healthy fluid balance, nurturing nature",
        "imbalanced_health": "Mental disturbances, water retention, hormonal imbalances, mood swings"
    },
    "Mars": {
        "primary_tattva": "Fire",
        "secondary_tattva": None,
        "dosha": "Pitta",
        "dosha_subtype": "Teevra Pitta",  # Intense/Sharp Pitta
        "body_parts": ["blood", "muscles", "bone marrow", "genitals", "head", "bile"],
        "diseases": [
            "accidents", "blood defects", "cuts", "wounds", "dog bite", "piles",
            "blood pressure", "heart disease", "constipation", "anemia", "bile disorders",
            "inflammation", "surgery", "burns", "fevers"
        ],
        "balanced_health": "Physical strength, courage, healthy blood, good muscle tone",
        "imbalanced_health": "Accidents, surgeries, blood disorders, aggressive behavior, inflammation"
    },
    "Mercury": {
        "primary_tattva": "Earth",
        "secondary_tattva": "Air",
        "dosha": "Vata",
        "dosha_subtype": "Shighra Vata",  # Quick/Fast Vata
        "body_parts": ["skin", "nervous system", "speech", "hands", "intestines", "lungs"],
        "diseases": [
            "stomach disorder", "skin diseases", "eczema", "itches", "scabies",
            "ring worm", "leucoderma", "leprosy", "intestinal complaints",
            "mental disorder", "sore throat", "tonsils", "dumbness", "baldness",
            "speech disorders", "nervous tremors"
        ],
        "balanced_health": "Sharp intellect, good communication, healthy skin, balanced nerves",
        "imbalanced_health": "Skin problems, nervous disorders, speech issues, mental restlessness"
    },
    "Jupiter": {
        "primary_tattva": "Ether",
        "secondary_tattva": "Water",
        "dosha": "Kapha",
        "dosha_subtype": "Jeeva Kapha",  # Life-giving Kapha
        "body_parts": ["liver", "fat tissue", "ears", "thighs", "hips", "arterial system"],
        "diseases": [
            "liver complaints", "jaundice", "hernia", "bronchitis", "obesity",
            "diabetes", "tumors", "ear problems", "fat accumulation"
        ],
        "balanced_health": "Good liver function, wisdom, optimism, healthy weight, spiritual growth",
        "imbalanced_health": "Liver issues, obesity, diabetes, overindulgence, complacency"
    },
    "Venus": {
        "primary_tattva": "Water",
        "secondary_tattva": "Air",
        "dosha": "Kapha",
        "dosha_subtype": "Drava Kapha",  # Fluid/Liquid Kapha
        "body_parts": ["reproductive organs", "kidneys", "face", "cheeks", "throat", "semen/ovum"],
        "diseases": [
            "diabetes", "semen disorder", "anemia", "ovary diseases",
            "venereal diseases", "uterine disorders", "eye diseases", "phlegm",
            "kidney problems", "reproductive issues"
        ],
        "balanced_health": "Reproductive health, beauty, balanced hormones, artistic sensibility",
        "imbalanced_health": "Reproductive disorders, kidney issues, overindulgence in pleasure"
    },
    "Saturn": {
        "primary_tattva": "Air",
        "secondary_tattva": "Earth",
        "dosha": "Vata",
        "dosha_subtype": "Manda Vata",  # Slow/Heavy Vata
        "body_parts": ["bones", "teeth", "joints", "knees", "legs", "spleen", "nerves"],
        "diseases": [
            "rheumatism", "arthritis", "lethargy", "gas troubles", "defective speech",
            "tooth ailments", "indigestion", "ulcer", "asthma", "chronic diseases",
            "paralysis", "deafness", "cold"
        ],
        "balanced_health": "Strong bones, discipline, longevity, patience, hard work capacity",
        "imbalanced_health": "Joint problems, chronic diseases, depression, aging issues, stiffness"
    },
    "Rahu": {
        "primary_tattva": "Air",
        "secondary_tattva": None,
        "dosha": "Vata",
        "dosha_subtype": "Visha Vata",  # Toxic/Poisonous Vata
        "body_parts": ["skin", "breathing", "legs", "feet"],
        "diseases": [
            "accidents", "sexual perversity", "cataract", "tooth ailments",
            "leprosy", "body pains", "stammering", "intestine problems",
            "rheumatism", "pox", "sudden death", "insanity", "snake bite",
            "mysterious diseases", "poisoning"
        ],
        "balanced_health": "Innovation, research ability, foreign connections, material success",
        "imbalanced_health": "Mysterious ailments, obsessive behavior, toxic conditions, addictions"
    },
    "Ketu": {
        "primary_tattva": "Fire",
        "secondary_tattva": "Air",
        "dosha": "Pitta",
        "dosha_subtype": "Vrana Pitta",  # Wound/Ulcer Pitta
        "body_parts": ["skin", "spine", "nerves", "intestines"],
        "diseases": [
            "body pains", "tumor", "growths", "wounds", "leprosy", "itches",
            "suicidal tendencies", "stomach ache", "small pox", "piles",
            "cancer", "sudden death", "skin eruptions", "insect bites", "viral fever",
            "karmic diseases"
        ],
        "balanced_health": "Spiritual insight, liberation, psychic abilities, detachment",
        "imbalanced_health": "Skin diseases, mysterious surgeries, karmic health issues, accidents"
    }
}


# =============================================================================
# NAKSHATRA-TATTVA MAPPING (All 27 Nakshatras)
# =============================================================================

NAKSHATRA_TATTVA_MAPPING: Dict[str, Dict] = {
    # Ashwini to Bharani (Aries nakshatras)
    "Ashwini": {"tattva": "Fire", "secondary": "Air", "dosha": "Vata", "body_part": "head/brain", "health_tendency": "head injuries, mental agility"},
    "Bharani": {"tattva": "Earth", "secondary": "Water", "dosha": "Pitta", "body_part": "head/forehead", "health_tendency": "reproductive health focus"},
    "Krittika": {"tattva": "Fire", "secondary": None, "dosha": "Pitta", "body_part": "neck/throat", "health_tendency": "throat issues, digestive fire"},

    # Rohini to Mrigashira (Taurus nakshatras)
    "Rohini": {"tattva": "Water", "secondary": "Earth", "dosha": "Kapha", "body_part": "face/eyes", "health_tendency": "eye problems, beauty/skin"},
    "Mrigashira": {"tattva": "Air", "secondary": "Ether", "dosha": "Vata", "body_part": "face/chin", "health_tendency": "nervous sensitivity"},

    # Ardra to Punarvasu (Gemini nakshatras)
    "Ardra": {"tattva": "Water", "secondary": "Air", "dosha": "Vata", "body_part": "arms/shoulders", "health_tendency": "emotional instability, storms"},
    "Punarvasu": {"tattva": "Ether", "secondary": "Water", "dosha": "Vata", "body_part": "fingers/nose", "health_tendency": "respiratory, regeneration"},

    # Pushya to Ashlesha (Cancer nakshatras)
    "Pushya": {"tattva": "Water", "secondary": "Earth", "dosha": "Kapha", "body_part": "lungs/stomach", "health_tendency": "nurturing, chest health"},
    "Ashlesha": {"tattva": "Water", "secondary": "Fire", "dosha": "Kapha", "body_part": "joints/nails", "health_tendency": "kundalini, poison, skin"},

    # Magha to Purva Phalguni (Leo nakshatras)
    "Magha": {"tattva": "Fire", "secondary": "Air", "dosha": "Pitta", "body_part": "heart/back", "health_tendency": "heart, ancestral karma"},
    "Purva Phalguni": {"tattva": "Fire", "secondary": "Water", "dosha": "Pitta", "body_part": "reproductive/spine", "health_tendency": "reproductive vitality"},
    "Uttara Phalguni": {"tattva": "Fire", "secondary": "Earth", "dosha": "Pitta", "body_part": "spine/intestines", "health_tendency": "digestive, structural"},

    # Hasta to Chitra (Virgo nakshatras)
    "Hasta": {"tattva": "Air", "secondary": "Fire", "dosha": "Vata", "body_part": "hands/arms", "health_tendency": "dexterity, skin sensitivity"},
    "Chitra": {"tattva": "Fire", "secondary": "Earth", "dosha": "Pitta", "body_part": "forehead/neck", "health_tendency": "beauty, metabolism"},

    # Swati to Vishakha (Libra nakshatras)
    "Swati": {"tattva": "Air", "secondary": "Ether", "dosha": "Vata", "body_part": "chest/breathing", "health_tendency": "respiratory, independence"},
    "Vishakha": {"tattva": "Fire", "secondary": "Air", "dosha": "Pitta", "body_part": "arms/breasts", "health_tendency": "transformation, determination"},

    # Anuradha to Jyeshtha (Scorpio nakshatras)
    "Anuradha": {"tattva": "Water", "secondary": "Fire", "dosha": "Pitta", "body_part": "breasts/stomach", "health_tendency": "emotional depth, devotion"},
    "Jyeshtha": {"tattva": "Fire", "secondary": "Air", "dosha": "Pitta", "body_part": "neck/reproductive", "health_tendency": "power center, intensity"},

    # Mula to Purva Ashadha (Sagittarius nakshatras)
    "Mula": {"tattva": "Air", "secondary": "Fire", "dosha": "Vata", "body_part": "feet/hips", "health_tendency": "root issues, destruction/rebirth"},
    "Purva Ashadha": {"tattva": "Water", "secondary": "Fire", "dosha": "Pitta", "body_part": "thighs/back", "health_tendency": "vitality, invincibility"},
    "Uttara Ashadha": {"tattva": "Fire", "secondary": "Earth", "dosha": "Pitta", "body_part": "thighs/knees", "health_tendency": "endurance, leadership"},

    # Shravana to Dhanishta (Capricorn nakshatras)
    "Shravana": {"tattva": "Ether", "secondary": "Air", "dosha": "Vata", "body_part": "ears/genitals", "health_tendency": "hearing, receptivity"},
    "Dhanishta": {"tattva": "Air", "secondary": "Ether", "dosha": "Vata", "body_part": "back/anus", "health_tendency": "rhythm, hollow organs"},

    # Shatabhisha to Purva Bhadrapada (Aquarius nakshatras)
    "Shatabhisha": {"tattva": "Ether", "secondary": "Air", "dosha": "Vata", "body_part": "calves/jaws", "health_tendency": "healing, 100 physicians"},
    "Purva Bhadrapada": {"tattva": "Fire", "secondary": "Ether", "dosha": "Vata", "body_part": "legs/ribs", "health_tendency": "transformation, intensity"},

    # Uttara Bhadrapada to Revati (Pisces nakshatras)
    "Uttara Bhadrapada": {"tattva": "Water", "secondary": "Ether", "dosha": "Kapha", "body_part": "sides/soles", "health_tendency": "deep wisdom, feet"},
    "Revati": {"tattva": "Water", "secondary": "Ether", "dosha": "Kapha", "body_part": "feet/abdomen", "health_tendency": "completion, protection"}
}


# =============================================================================
# RASHI-TATTVA MAPPING (All 12 Signs)
# =============================================================================

RASHI_TATTVA_MAPPING: Dict[str, Dict] = {
    "Aries": {"tattva": "Fire", "quality": "cardinal", "dosha": "Pitta", "body_part": "head", "lord": "Mars"},
    "Taurus": {"tattva": "Earth", "quality": "fixed", "dosha": "Kapha", "body_part": "face/throat", "lord": "Venus"},
    "Gemini": {"tattva": "Air", "quality": "mutable", "dosha": "Vata", "body_part": "shoulders/arms", "lord": "Mercury"},
    "Cancer": {"tattva": "Water", "quality": "cardinal", "dosha": "Kapha", "body_part": "chest/breasts", "lord": "Moon"},
    "Leo": {"tattva": "Fire", "quality": "fixed", "dosha": "Pitta", "body_part": "heart/spine", "lord": "Sun"},
    "Virgo": {"tattva": "Earth", "quality": "mutable", "dosha": "Vata", "body_part": "intestines/navel", "lord": "Mercury"},
    "Libra": {"tattva": "Air", "quality": "cardinal", "dosha": "Vata", "body_part": "lower abdomen/kidneys", "lord": "Venus"},
    "Scorpio": {"tattva": "Water", "quality": "fixed", "dosha": "Pitta", "body_part": "genitals", "lord": "Mars"},
    "Sagittarius": {"tattva": "Fire", "quality": "mutable", "dosha": "Pitta", "body_part": "thighs/hips", "lord": "Jupiter"},
    "Capricorn": {"tattva": "Earth", "quality": "cardinal", "dosha": "Vata", "body_part": "knees", "lord": "Saturn"},
    "Aquarius": {"tattva": "Air", "quality": "fixed", "dosha": "Vata", "body_part": "calves/ankles", "lord": "Saturn"},
    "Pisces": {"tattva": "Water", "quality": "mutable", "dosha": "Kapha", "body_part": "feet", "lord": "Jupiter"}
}


# =============================================================================
# ELEMENT DISEASE PATTERNS
# =============================================================================

ELEMENT_DISEASE_PATTERNS: Dict[str, Dict] = {
    "Fire_Excess": {
        "symptoms": ["inflammation", "fever", "burning sensation", "anger", "impatience", "skin rashes"],
        "diseases": ["hyperacidity", "ulcers", "heart disease", "liver inflammation", "eye problems", "hypertension"],
        "body_parts_affected": ["heart", "liver", "eyes", "small intestine", "blood"],
        "planetary_causes": ["Sun afflicted", "Mars afflicted", "Ketu affliction"],
        "remedies": ["cooling foods", "moonlight exposure", "water therapy", "calming practices"]
    },
    "Fire_Deficiency": {
        "symptoms": ["poor digestion", "cold extremities", "lack of motivation", "depression", "low metabolism"],
        "diseases": ["indigestion", "hypothyroidism", "chronic fatigue", "poor circulation"],
        "body_parts_affected": ["digestive system", "metabolism", "eyes"],
        "planetary_causes": ["Weak Sun", "Debilitated Mars"],
        "remedies": ["spicy foods", "sun exposure", "exercise", "warming herbs"]
    },
    "Water_Excess": {
        "symptoms": ["water retention", "excessive emotions", "lethargy", "coldness", "congestion"],
        "diseases": ["edema", "diabetes", "obesity", "respiratory congestion", "hypothyroidism"],
        "body_parts_affected": ["kidneys", "lymph", "reproductive organs", "lungs"],
        "planetary_causes": ["Moon affliction", "Venus affliction", "Jupiter excess"],
        "remedies": ["drying foods", "exercise", "reduced salt", "warming practices"]
    },
    "Water_Deficiency": {
        "symptoms": ["dehydration", "dry skin", "constipation", "emotional dryness", "infertility"],
        "diseases": ["kidney stones", "urinary infections", "skin dryness", "reproductive issues"],
        "body_parts_affected": ["kidneys", "blood", "reproductive system", "skin"],
        "planetary_causes": ["Weak Moon", "Afflicted Venus"],
        "remedies": ["increased fluids", "cooling foods", "moisturizing", "emotional nurturing"]
    },
    "Air_Excess": {
        "symptoms": ["anxiety", "restlessness", "insomnia", "gas", "joint pain", "tremors"],
        "diseases": ["anxiety disorders", "arthritis", "nervous disorders", "paralysis", "asthma"],
        "body_parts_affected": ["nervous system", "joints", "lungs", "skin"],
        "planetary_causes": ["Saturn affliction", "Rahu affliction", "Mercury affliction"],
        "remedies": ["grounding practices", "warm oil massage", "routine", "calming foods"]
    },
    "Air_Deficiency": {
        "symptoms": ["stagnation", "poor circulation", "sluggish thinking", "lack of creativity"],
        "diseases": ["poor circulation", "mental dullness", "respiratory weakness"],
        "body_parts_affected": ["nervous system", "lungs", "circulation"],
        "planetary_causes": ["Weak Mercury", "Afflicted Saturn"],
        "remedies": ["breathing exercises", "movement", "stimulating herbs", "travel"]
    },
    "Earth_Excess": {
        "symptoms": ["heaviness", "obesity", "stubbornness", "attachment", "slowness"],
        "diseases": ["obesity", "tumors", "bone overgrowth", "lethargy", "depression"],
        "body_parts_affected": ["bones", "muscles", "fat tissue", "teeth"],
        "planetary_causes": ["Jupiter excess", "Saturn in earth signs", "Venus affliction"],
        "remedies": ["fasting", "light foods", "exercise", "detachment practices"]
    },
    "Earth_Deficiency": {
        "symptoms": ["weakness", "instability", "ungroundedness", "bone weakness", "anxiety"],
        "diseases": ["osteoporosis", "anemia", "weight loss", "dental problems"],
        "body_parts_affected": ["bones", "teeth", "muscles", "blood"],
        "planetary_causes": ["Weak Saturn", "Afflicted Mercury"],
        "remedies": ["grounding foods", "root vegetables", "stability practices", "minerals"]
    },
    "Ether_Excess": {
        "symptoms": ["spaciness", "disconnection", "hearing issues", "thyroid imbalance", "emptiness"],
        "diseases": ["thyroid disorders", "hearing loss", "vertigo", "spiritual crisis"],
        "body_parts_affected": ["ears", "throat", "thyroid", "spaces in body"],
        "planetary_causes": ["Ketu affliction", "Jupiter excess in ether signs"],
        "remedies": ["grounding", "embodiment practices", "routine", "physical work"]
    },
    "Ether_Deficiency": {
        "symptoms": ["congestion", "feeling cramped", "lack of space", "poor communication"],
        "diseases": ["throat problems", "ear infections", "feeling suffocated"],
        "body_parts_affected": ["throat", "ears", "cellular spaces"],
        "planetary_causes": ["Weak Jupiter", "Saturn constriction"],
        "remedies": ["space creation", "chanting", "opening practices", "meditation"]
    }
}


# =============================================================================
# MEDICAL COMBINATION RULES (from Nadi texts)
# =============================================================================

MEDICAL_COMBINATIONS: List[Dict] = [
    {
        "id": "MED001",
        "combination": ["Rahu", "Mercury", "Jupiter_or_Venus"],
        "relationship": "conjunction/trine/opposition",
        "disease": "Ear diseases",
        "mechanism": "Rahu (toxin) + Mercury (nerves) + benefic = hearing problems"
    },
    {
        "id": "MED002",
        "combination": ["Saturn_or_Rahu", "Mars"],
        "relationship": "conjunction/trine/opposition",
        "disease": "Dental problems",
        "mechanism": "Mars (surgery) + Saturn/Rahu (chronic) = teeth issues"
    },
    {
        "id": "MED003",
        "combination": ["Saturn_or_Rahu_or_Ketu", "Sun_or_Moon"],
        "relationship": "conjunction/trine/opposition",
        "disease": "Eye problems",
        "mechanism": "Nodes/Saturn afflicting luminaries (eyes) = vision problems"
    },
    {
        "id": "MED004",
        "combination": ["Moon_or_Venus", "Jupiter_or_Saturn"],
        "relationship": "conjunction/trine/opposition",
        "disease": "Cold and respiratory problems",
        "mechanism": "Kapha planets mutual affliction = respiratory issues"
    },
    {
        "id": "MED005",
        "combination": ["Saturn", "Moon", "Ketu"],
        "relationship": "conjunction/trine/opposition",
        "disease": "Bronchitis/Asthma",
        "mechanism": "Saturn (chronic) + Moon (fluid) + Ketu (obstruction) = chronic respiratory"
    },
    {
        "id": "MED006",
        "combination": ["Moon", "Venus", "Ketu", "Saturn_or_Jupiter"],
        "relationship": "any_two_linked",
        "disease": "Uterus problems (female)",
        "mechanism": "Venus+Moon (female reproductive) + nodes = gynecological issues"
    },
    {
        "id": "MED007",
        "combination": ["Rahu", "Moon_or_Venus", "Saturn_or_Jupiter"],
        "relationship": "trine/opposition",
        "disease": "Urinary/bladder infection",
        "mechanism": "Rahu (toxin) + Moon/Venus (fluid) + Saturn (chronic) = UTI"
    },
    {
        "id": "MED008",
        "combination": ["Ketu", "Moon_or_Venus", "Saturn_or_Jupiter", "Mars"],
        "relationship": "trine/opposition",
        "disease": "Kidney stones",
        "mechanism": "Ketu (blockage) + kidney combo + Mars (stone) = kidney stones"
    },
    {
        "id": "MED009",
        "combination": ["Mars", "Moon", "Rahu"],
        "relationship": "conjunction/trine",
        "disease": "Blood impurities and mental problems",
        "mechanism": "Mars (blood) + Moon (mind) + Rahu (toxin) = blood/mental issues"
    },
    {
        "id": "MED010",
        "combination": ["Jupiter", "Mars", "Rahu_or_Ketu"],
        "relationship": "trine/conjunction/opposition",
        "disease": "Blood pressure and digestive problems",
        "mechanism": "Jupiter (liver) + Mars (inflammation) + nodes = BP/digestion"
    },
    {
        "id": "MED011",
        "combination": ["Mars", "Sun", "Rahu_or_Ketu", "Jupiter"],
        "relationship": "any_two_linked",
        "disease": "Heart problems (male)",
        "mechanism": "Sun (heart) + Mars (inflammation) + nodes + Jupiter = cardiac"
    },
    {
        "id": "MED012",
        "combination": ["Moon", "Venus", "Jupiter_or_Saturn"],
        "relationship": "conjunction/opposition/trine",
        "disease": "Diabetes",
        "mechanism": "Moon+Venus (sweet/fluid) + Jupiter/Saturn (expansion/restriction) = sugar disorders"
    },
    {
        "id": "MED013",
        "combination": ["Saturn_or_Jupiter", "Rahu_or_Ketu"],
        "relationship": "conjunction/trine",
        "disease": "Rheumatic/joint pains",
        "mechanism": "Slow planets + nodes = chronic joint/bone diseases"
    },
    {
        "id": "MED014",
        "combination": ["Moon", "Rahu_or_Ketu"],
        "relationship": "conjunction/aspect",
        "disease": "Psychological problems",
        "mechanism": "Moon (mind) afflicted by nodes = mental health disorders"
    },
    {
        "id": "MED015",
        "combination": ["Moon", "Mars", "Ketu"],
        "relationship": "conjunction/trine",
        "disease": "Cancer indicator",
        "mechanism": "Moon (growth) + Mars (abnormal) + Ketu (mysterious) = cancer risk"
    }
]


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class ElementBalance:
    """Result of element balance calculation"""
    fire: float = 0.0
    water: float = 0.0
    air: float = 0.0
    earth: float = 0.0
    ether: float = 0.0
    dominant_element: str = ""
    deficient_element: str = ""
    balance_score: float = 0.0  # 0-1, 1 being perfectly balanced


@dataclass
class DoshaBalance:
    """Result of dosha (Vata/Pitta/Kapha) calculation"""
    vata: float = 0.0
    pitta: float = 0.0
    kapha: float = 0.0
    dominant_dosha: str = ""
    imbalanced_dosha: str = ""
    prakruti: str = ""  # Birth constitution
    vikruti: str = ""   # Current imbalance


@dataclass
class HealthPrediction:
    """Health prediction based on chart analysis"""
    vulnerable_body_parts: List[str] = field(default_factory=list)
    disease_tendencies: List[str] = field(default_factory=list)
    protective_factors: List[str] = field(default_factory=list)
    element_imbalances: List[str] = field(default_factory=list)
    dosha_analysis: Optional[DoshaBalance] = None
    element_analysis: Optional[ElementBalance] = None
    medical_combinations_active: List[Dict] = field(default_factory=list)
    timing_vulnerabilities: List[Dict] = field(default_factory=list)
    ayurvedic_recommendations: List[str] = field(default_factory=list)
    confidence: float = 0.0


# =============================================================================
# CALCULATION FUNCTIONS
# =============================================================================

def calculate_element_balance(chart_data: Dict) -> ElementBalance:
    """
    Calculate element balance from planetary positions.

    Args:
        chart_data: Dictionary containing planetary positions with houses and signs

    Returns:
        ElementBalance with scores for each element and analysis
    """
    element_scores = {"Fire": 0.0, "Water": 0.0, "Air": 0.0, "Earth": 0.0, "Ether": 0.0}

    planets = chart_data.get("planets", {})
    lagna = chart_data.get("lagna", "")
    moon_sign = chart_data.get("moon_sign", "")

    # Weight factors
    PLANET_WEIGHTS = {
        "Sun": 1.5, "Moon": 1.5, "Mars": 1.0, "Mercury": 1.0,
        "Jupiter": 1.2, "Venus": 1.0, "Saturn": 1.0, "Rahu": 0.7, "Ketu": 0.7
    }

    # 1. Calculate from planetary placements
    for planet, data in planets.items():
        if isinstance(data, dict):
            sign = data.get("sign", "")
            nakshatra = data.get("nakshatra", "")
        else:
            continue

        weight = PLANET_WEIGHTS.get(planet, 1.0)

        # Add from planet's inherent element
        if planet in PLANET_TATTVA_MAPPING:
            primary_tattva = PLANET_TATTVA_MAPPING[planet]["primary_tattva"]
            if primary_tattva:
                element_scores[primary_tattva] += weight * 1.5

            secondary_tattva = PLANET_TATTVA_MAPPING[planet].get("secondary_tattva")
            if secondary_tattva:
                element_scores[secondary_tattva] += weight * 0.5

        # Add from sign placement
        if sign in RASHI_TATTVA_MAPPING:
            sign_tattva = RASHI_TATTVA_MAPPING[sign]["tattva"]
            element_scores[sign_tattva] += weight * 1.0

        # Add from nakshatra
        if nakshatra in NAKSHATRA_TATTVA_MAPPING:
            nak_tattva = NAKSHATRA_TATTVA_MAPPING[nakshatra]["tattva"]
            element_scores[nak_tattva] += weight * 0.7

    # 2. Add from Lagna
    if lagna in RASHI_TATTVA_MAPPING:
        lagna_tattva = RASHI_TATTVA_MAPPING[lagna]["tattva"]
        element_scores[lagna_tattva] += 2.0  # Lagna is important

    # 3. Add from Moon sign (mind/emotions)
    if moon_sign in RASHI_TATTVA_MAPPING:
        moon_tattva = RASHI_TATTVA_MAPPING[moon_sign]["tattva"]
        element_scores[moon_tattva] += 1.5

    # Normalize scores
    total = sum(element_scores.values())
    if total > 0:
        for element in element_scores:
            element_scores[element] = round(element_scores[element] / total * 100, 1)

    # Find dominant and deficient
    sorted_elements = sorted(element_scores.items(), key=lambda x: x[1], reverse=True)
    dominant = sorted_elements[0][0]
    deficient = sorted_elements[-1][0]

    # Calculate balance score (how close to equal distribution)
    ideal = 20.0  # 100/5 elements
    deviations = sum(abs(score - ideal) for score in element_scores.values())
    balance_score = max(0, 1 - (deviations / 160))  # 160 is max possible deviation

    return ElementBalance(
        fire=element_scores["Fire"],
        water=element_scores["Water"],
        air=element_scores["Air"],
        earth=element_scores["Earth"],
        ether=element_scores["Ether"],
        dominant_element=dominant,
        deficient_element=deficient,
        balance_score=round(balance_score, 2)
    )


def calculate_dosha_balance(chart_data: Dict) -> DoshaBalance:
    """
    Calculate Ayurvedic dosha balance from chart.

    Vata = Saturn + Mercury + Rahu (Air/Ether planets)
    Pitta = Mars + Sun + Ketu (Fire planets)
    Kapha = Jupiter + Venus + Moon (Water/Earth planets)
    """
    dosha_scores = {"Vata": 0.0, "Pitta": 0.0, "Kapha": 0.0}

    planets = chart_data.get("planets", {})

    DOSHA_PLANETS = {
        "Vata": ["Saturn", "Mercury", "Rahu"],
        "Pitta": ["Mars", "Sun", "Ketu"],
        "Kapha": ["Jupiter", "Venus", "Moon"]
    }

    # Calculate strength of each dosha based on planet positions
    for dosha, dosha_planets in DOSHA_PLANETS.items():
        for planet in dosha_planets:
            if planet in planets:
                data = planets[planet]
                house = data.get("house", 0) if isinstance(data, dict) else 0

                # Planets in kendras (1,4,7,10) are strong
                if house in [1, 4, 7, 10]:
                    dosha_scores[dosha] += 2.0
                # Planets in trikonas (1,5,9) are auspicious
                elif house in [5, 9]:
                    dosha_scores[dosha] += 1.5
                # Planets in dusthanas (6,8,12) indicate affliction
                elif house in [6, 8, 12]:
                    dosha_scores[dosha] += 1.0  # Still counts but may indicate imbalance
                else:
                    dosha_scores[dosha] += 1.0

    # Normalize
    total = sum(dosha_scores.values())
    if total > 0:
        for dosha in dosha_scores:
            dosha_scores[dosha] = round(dosha_scores[dosha] / total * 100, 1)

    sorted_doshas = sorted(dosha_scores.items(), key=lambda x: x[1], reverse=True)
    dominant = sorted_doshas[0][0]

    # Determine prakruti (constitution) based on dominant combination
    if dosha_scores["Vata"] > 40:
        prakruti = "Vata"
    elif dosha_scores["Pitta"] > 40:
        prakruti = "Pitta"
    elif dosha_scores["Kapha"] > 40:
        prakruti = "Kapha"
    else:
        # Dual constitution
        prakruti = f"{sorted_doshas[0][0]}-{sorted_doshas[1][0]}"

    return DoshaBalance(
        vata=dosha_scores["Vata"],
        pitta=dosha_scores["Pitta"],
        kapha=dosha_scores["Kapha"],
        dominant_dosha=dominant,
        prakruti=prakruti,
        vikruti=""  # Would need current transit analysis
    )


def check_medical_combinations(chart_data: Dict) -> List[Dict]:
    """
    Check for active medical combinations in the chart.

    Returns list of active disease-indicating combinations.
    """
    active_combinations = []
    planets = chart_data.get("planets", {})

    # Build planet position map
    planet_positions = {}
    for planet, data in planets.items():
        if isinstance(data, dict):
            planet_positions[planet] = {
                "house": data.get("house", 0),
                "sign": data.get("sign", ""),
                "degree": data.get("degree", 0)
            }

    # Check each medical combination
    for combo in MEDICAL_COMBINATIONS:
        # Simplified check - just see if planets are in challenging positions
        combo_planets = []
        for item in combo["combination"]:
            # Handle OR conditions like "Saturn_or_Rahu"
            if "_or_" in item:
                options = item.split("_or_")
                for opt in options:
                    if opt in planet_positions:
                        combo_planets.append(opt)
                        break
            elif item in planet_positions:
                combo_planets.append(item)

        # If enough planets from combination are present and in challenging houses
        if len(combo_planets) >= 2:
            houses = [planet_positions[p]["house"] for p in combo_planets if p in planet_positions]

            # Check if planets are in conjunction (same house) or aspect (trine/opposition)
            if len(set(houses)) == 1:  # Conjunction
                active_combinations.append({
                    "id": combo["id"],
                    "disease": combo["disease"],
                    "planets_involved": combo_planets,
                    "relationship": "conjunction",
                    "mechanism": combo["mechanism"],
                    "severity": "moderate"
                })

    return active_combinations


def get_health_predictions(chart_data: Dict) -> HealthPrediction:
    """
    Generate comprehensive health predictions from chart.

    Args:
        chart_data: Full chart data with planets, houses, aspects

    Returns:
        HealthPrediction with vulnerabilities, tendencies, and recommendations
    """
    element_balance = calculate_element_balance(chart_data)
    dosha_balance = calculate_dosha_balance(chart_data)
    medical_combos = check_medical_combinations(chart_data)

    vulnerable_parts = []
    disease_tendencies = []
    protective_factors = []
    element_imbalances = []
    recommendations = []

    # 1. Analyze element imbalances
    if element_balance.fire > 30:
        element_imbalances.append("Fire_Excess")
        disease_tendencies.extend(ELEMENT_DISEASE_PATTERNS["Fire_Excess"]["diseases"][:3])
        recommendations.extend(ELEMENT_DISEASE_PATTERNS["Fire_Excess"]["remedies"])
    elif element_balance.fire < 15:
        element_imbalances.append("Fire_Deficiency")
        disease_tendencies.extend(ELEMENT_DISEASE_PATTERNS["Fire_Deficiency"]["diseases"][:2])
        recommendations.extend(ELEMENT_DISEASE_PATTERNS["Fire_Deficiency"]["remedies"])

    if element_balance.water > 30:
        element_imbalances.append("Water_Excess")
        disease_tendencies.extend(ELEMENT_DISEASE_PATTERNS["Water_Excess"]["diseases"][:3])
    elif element_balance.water < 15:
        element_imbalances.append("Water_Deficiency")
        disease_tendencies.extend(ELEMENT_DISEASE_PATTERNS["Water_Deficiency"]["diseases"][:2])

    if element_balance.air > 30:
        element_imbalances.append("Air_Excess")
        disease_tendencies.extend(ELEMENT_DISEASE_PATTERNS["Air_Excess"]["diseases"][:3])
    elif element_balance.air < 15:
        element_imbalances.append("Air_Deficiency")

    # 2. Analyze dosha imbalances
    if dosha_balance.vata > 45:
        disease_tendencies.extend(["anxiety", "joint pain", "constipation", "insomnia"])
        recommendations.append("Follow Vata-pacifying diet and routine")
    if dosha_balance.pitta > 45:
        disease_tendencies.extend(["inflammation", "acidity", "skin rashes", "anger issues"])
        recommendations.append("Follow Pitta-pacifying diet with cooling foods")
    if dosha_balance.kapha > 45:
        disease_tendencies.extend(["obesity", "lethargy", "congestion", "diabetes risk"])
        recommendations.append("Follow Kapha-pacifying diet with light, warm foods")

    # 3. Identify vulnerable body parts from lagna
    lagna = chart_data.get("lagna", "")
    if lagna in RASHI_TATTVA_MAPPING:
        lagna_body = RASHI_TATTVA_MAPPING[lagna]["body_part"]
        vulnerable_parts.append(f"Lagna ({lagna}): {lagna_body}")

    # 4. Check 6th house (diseases) and 8th house (chronic)
    planets = chart_data.get("planets", {})
    for planet, data in planets.items():
        if isinstance(data, dict):
            house = data.get("house", 0)
            if house == 6:  # Disease house
                planet_diseases = PLANET_TATTVA_MAPPING.get(planet, {}).get("diseases", [])
                disease_tendencies.extend(planet_diseases[:2])
                vulnerable_parts.append(f"6th house ({planet}): potential health challenges")
            elif house == 8:  # Chronic diseases
                planet_diseases = PLANET_TATTVA_MAPPING.get(planet, {}).get("diseases", [])
                disease_tendencies.extend(planet_diseases[:2])

    # 5. Add protective factors (benefics in good houses)
    for planet in ["Jupiter", "Venus"]:
        if planet in planets:
            data = planets[planet]
            if isinstance(data, dict):
                house = data.get("house", 0)
                if house in [1, 4, 5, 9, 10]:
                    protective_factors.append(f"{planet} in {house}th house provides health protection")

    # Calculate confidence
    confidence = 0.7  # Base confidence
    if len(medical_combos) > 0:
        confidence += 0.1
    if len(element_imbalances) > 0:
        confidence += 0.1
    confidence = min(confidence, 0.95)

    return HealthPrediction(
        vulnerable_body_parts=list(set(vulnerable_parts)),
        disease_tendencies=list(set(disease_tendencies))[:10],  # Limit to top 10
        protective_factors=protective_factors,
        element_imbalances=element_imbalances,
        dosha_analysis=dosha_balance,
        element_analysis=element_balance,
        medical_combinations_active=medical_combos,
        timing_vulnerabilities=[],  # Would need dasha analysis
        ayurvedic_recommendations=list(set(recommendations))[:5],
        confidence=round(confidence, 2)
    )


def get_element_from_nakshatra(nakshatra: str) -> Optional[str]:
    """Get primary element associated with a nakshatra."""
    if nakshatra in NAKSHATRA_TATTVA_MAPPING:
        return NAKSHATRA_TATTVA_MAPPING[nakshatra]["tattva"]
    return None


def get_dosha_from_planet(planet: str) -> Optional[str]:
    """Get dosha associated with a planet."""
    if planet in PLANET_TATTVA_MAPPING:
        return PLANET_TATTVA_MAPPING[planet]["dosha"]
    return None


def get_body_parts_from_rashi(rashi: str) -> Optional[str]:
    """Get body parts ruled by a rashi."""
    if rashi in RASHI_TATTVA_MAPPING:
        return RASHI_TATTVA_MAPPING[rashi]["body_part"]
    return None


# =============================================================================
# EXPORT FUNCTIONS
# =============================================================================

def get_tattva_report(chart_data: Dict) -> Dict:
    """
    Generate a complete Tattva/Ayurvedic health report.

    Args:
        chart_data: Chart data with planets, lagna, moon sign, nakshatras

    Returns:
        Dictionary with complete health analysis
    """
    health_pred = get_health_predictions(chart_data)

    return {
        "element_balance": {
            "fire": health_pred.element_analysis.fire if health_pred.element_analysis else 0,
            "water": health_pred.element_analysis.water if health_pred.element_analysis else 0,
            "air": health_pred.element_analysis.air if health_pred.element_analysis else 0,
            "earth": health_pred.element_analysis.earth if health_pred.element_analysis else 0,
            "ether": health_pred.element_analysis.ether if health_pred.element_analysis else 0,
            "dominant": health_pred.element_analysis.dominant_element if health_pred.element_analysis else "",
            "deficient": health_pred.element_analysis.deficient_element if health_pred.element_analysis else "",
            "balance_score": health_pred.element_analysis.balance_score if health_pred.element_analysis else 0
        },
        "dosha_balance": {
            "vata": health_pred.dosha_analysis.vata if health_pred.dosha_analysis else 0,
            "pitta": health_pred.dosha_analysis.pitta if health_pred.dosha_analysis else 0,
            "kapha": health_pred.dosha_analysis.kapha if health_pred.dosha_analysis else 0,
            "dominant_dosha": health_pred.dosha_analysis.dominant_dosha if health_pred.dosha_analysis else "",
            "prakruti": health_pred.dosha_analysis.prakruti if health_pred.dosha_analysis else ""
        },
        "vulnerable_body_parts": health_pred.vulnerable_body_parts,
        "disease_tendencies": health_pred.disease_tendencies,
        "protective_factors": health_pred.protective_factors,
        "element_imbalances": health_pred.element_imbalances,
        "medical_combinations": health_pred.medical_combinations_active,
        "ayurvedic_recommendations": health_pred.ayurvedic_recommendations,
        "confidence": health_pred.confidence
    }
