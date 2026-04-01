"""
JyotishAI Knowledge Base
Compiled from P.V.R. Narasimha Rao's three textbooks:
  - Vedic Astrology: An Integrated Approach
  - Lessons in Vedic Astrology Vol I & II
"""

# ─────────────────────────────────────────────────────────────────────────────
# RASIS (SIGNS) — complete attributes
# ─────────────────────────────────────────────────────────────────────────────
RASI_ATTRIBUTES = {
    "Aries": {
        "symbol": "Ram", "lord": "Mars", "element": "Fire", "modality": "Movable",
        "guna": "Rajas", "varna": "Kshatriya", "direction": "East",
        "body_part": "Head", "color": "Blood-red",
        "nature": "Pitta", "seershodaya": False,
        "keywords": "Dynamic, enterprising, valiant, leadership, impulsive, restless, hasty",
        "significations": "Forests, large forehead, thick eyebrows, dry, lean, tall",
    },
    "Taurus": {
        "symbol": "Bull", "lord": "Venus", "element": "Earth", "modality": "Fixed",
        "guna": "Rajas", "varna": "Vaisya", "direction": "South",
        "body_part": "Face", "color": "White",
        "nature": "Vata", "seershodaya": False,
        "keywords": "Beautiful, stable, sluggish, loyal, luxurious, faithful, stout",
        "significations": "Meadows, plains, luxury halls, dining halls, fine teeth, large eyes",
    },
    "Gemini": {
        "symbol": "Twins", "lord": "Mercury", "element": "Air", "modality": "Dual",
        "guna": "Tamas", "varna": "Sudra", "direction": "West",
        "body_part": "Chest, arms", "color": "Grass green",
        "nature": "Mixed", "seershodaya": True,
        "keywords": "Communication, journalism, curious, learned, jovial, tall, well-built",
        "significations": "Gardens, schools, colleges, cables, telephone, newspapers",
    },
    "Cancer": {
        "symbol": "Crab", "lord": "Moon", "element": "Water", "modality": "Movable",
        "guna": "Sattva", "varna": "Brahmin", "direction": "North",
        "body_part": "Heart, breast", "color": "Pale red",
        "nature": "Kapha", "seershodaya": False,
        "keywords": "Emotional, deeply attached, mother-like, sensitive, attractive, small build",
        "significations": "Watery fields, rivers, canals, kitchen, food",
    },
    "Leo": {
        "symbol": "Lion", "lord": "Sun", "element": "Fire", "modality": "Fixed",
        "guna": "Sattva", "varna": "Kshatriya", "direction": "East",
        "body_part": "Stomach, digestion, navel", "color": "White",
        "nature": "Pitta", "seershodaya": True,
        "keywords": "Royal, self-pride, insolent, domineering, thin, dry, hot",
        "significations": "Mountains, forests, caves, deserts, palaces, parks, forts, boilers",
    },
    "Virgo": {
        "symbol": "Virgin", "lord": "Mercury", "element": "Earth", "modality": "Dual",
        "guna": "Tamas", "varna": "Vaisya", "direction": "South",
        "body_part": "Hip, appendix", "color": "Variegated",
        "nature": "Vata", "seershodaya": True,
        "keywords": "Intelligent, sharp, orator, nervous, physically weak, discretion, tactfulness",
        "significations": "Lush gardens, fields, orchards, libraries, bookstores, farms",
    },
    "Libra": {
        "symbol": "Scales", "lord": "Venus", "element": "Air", "modality": "Movable",
        "guna": "Rajas", "varna": "Sudra", "direction": "West",
        "body_part": "Groins", "color": "Black",
        "nature": "Mixed", "seershodaya": True,
        "keywords": "Balanced, wise, good talker, businessmen",
        "significations": "Markets, trade centers, banks, hotels, amusement parks, entertainment, toilets, cosmetics",
    },
    "Scorpio": {
        "symbol": "Scorpion", "lord": "Mars/Ketu", "element": "Water", "modality": "Fixed",
        "guna": "Rajas", "varna": "Brahmin", "direction": "North",
        "body_part": "Private parts", "color": "Reddish brown",
        "nature": "Kapha", "seershodaya": True,
        "keywords": "Secretive, scheming, occult, best friend or worst enemy, peevish, sensitive",
        "significations": "Holes, deep caves, mines, garages, small build, dusky complexion, bright eyes",
    },
    "Sagittarius": {
        "symbol": "Archer", "lord": "Jupiter", "element": "Fire", "modality": "Dual",
        "guna": "Sattva", "varna": "Kshatriya", "direction": "East",
        "body_part": "Thighs", "color": "Color of grass husk",
        "nature": "Pitta", "seershodaya": False,
        "keywords": "Royal, honest, genial, upright, gambler, muscular, deep eyes, sparse hair",
        "significations": "Attorneys, government offices, aircraft",
    },
    "Capricorn": {
        "symbol": "Goat", "lord": "Saturn", "element": "Earth", "modality": "Movable",
        "guna": "Tamas", "varna": "Vaisya", "direction": "South",
        "body_part": "Knees", "color": "Variegated",
        "nature": "Vata", "seershodaya": False,
        "keywords": "Witty, perfectionist, patient, organizer, cautious, secretive, pragmatic",
        "significations": "Marsh lands, watery places, alligators, beasts, bushes, slender build, long neck",
    },
    "Aquarius": {
        "symbol": "Water-bearer", "lord": "Saturn", "element": "Air", "modality": "Fixed",
        "guna": "Tamas", "varna": "Sudra", "direction": "West",
        "body_part": "Ankles", "color": "Brown (mongoose)",
        "nature": "Mixed", "seershodaya": True,
        "keywords": "Charity, philosophy, tall, bony, small eyes, hard-working, stoic, honest",
        "significations": "Mountain spring, places with water, ill-formed teeth, coarse hair",
    },
    "Pisces": {
        "symbol": "Fish", "lord": "Jupiter", "element": "Water", "modality": "Dual",
        "guna": "Sattva", "varna": "Brahmin", "direction": "North",
        "body_part": "Feet", "color": "Cream/fish color",
        "nature": "Kapha", "seershodaya": True,
        "keywords": "Short, plump, large eyes, lazy, emotional, timid, honest, irresolute, talkative, intuitive",
        "significations": "Oceans, seas, prisons, hospitals, hermitages",
    },
}

RASI_ORDER = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
              "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

# ─────────────────────────────────────────────────────────────────────────────
# PLANETS — dignities, significations, relationships
# ─────────────────────────────────────────────────────────────────────────────
PLANET_DIGNITIES = {
    "Sun":     {"own": ["Leo"],             "exalt": "Aries",       "exalt_deg": 10, "debil": "Libra",       "debil_deg": 10, "moolatrikona": "Leo"},
    "Moon":    {"own": ["Cancer"],          "exalt": "Taurus",      "exalt_deg": 3,  "debil": "Scorpio",     "debil_deg": 3,  "moolatrikona": "Taurus"},
    "Mars":    {"own": ["Aries","Scorpio"], "exalt": "Capricorn",   "exalt_deg": 28, "debil": "Cancer",      "debil_deg": 28, "moolatrikona": "Aries"},
    "Mercury": {"own": ["Gemini","Virgo"],  "exalt": "Virgo",       "exalt_deg": 15, "debil": "Pisces",      "debil_deg": 15, "moolatrikona": "Virgo"},
    "Jupiter": {"own": ["Sagittarius","Pisces"], "exalt": "Cancer", "exalt_deg": 5,  "debil": "Capricorn",   "debil_deg": 5,  "moolatrikona": "Sagittarius"},
    "Venus":   {"own": ["Taurus","Libra"],  "exalt": "Pisces",      "exalt_deg": 27, "debil": "Virgo",       "debil_deg": 27, "moolatrikona": "Libra"},
    "Saturn":  {"own": ["Capricorn","Aquarius"], "exalt": "Libra",  "exalt_deg": 20, "debil": "Aries",       "debil_deg": 20, "moolatrikona": "Aquarius"},
    "Rahu":    {"own": ["Aquarius"],        "exalt": "Gemini",      "exalt_deg": 0,  "debil": "Sagittarius", "debil_deg": 0,  "moolatrikona": "Virgo"},
    "Ketu":    {"own": ["Scorpio"],         "exalt": "Sagittarius", "exalt_deg": 0,  "debil": "Gemini",      "debil_deg": 0,  "moolatrikona": "Pisces"},
}

PLANET_SIGNIFICATIONS = {
    "Sun": {
        "governs": "Soul, authority, father, government, vitality, self-respect, bones",
        "body_part": "Bones, right eye, heart",
        "taste": "Pungent",
        "color": "Blood-red",
        "element": "Fire",
        "guna": "Sattva",
        "varna": "Kshatriya",
        "deity": "Agni (fire god)",
        "cabinet": "King",
        "avatar": "Rama",
        "dhaatu": "Bones",
        "house_significator": "9th, 10th, 11th",
        "keywords": "Leadership, ego, authority, health, father, government career, confidence",
        "digbala": "10th house (South)",
        "strengths": "Daytime, Uttara ayana",
    },
    "Moon": {
        "governs": "Mind, mother, emotions, public life, nourishment, blood, public",
        "body_part": "Blood, left eye, lungs",
        "taste": "Saline",
        "color": "Tawny",
        "element": "Water",
        "guna": "Sattva",
        "varna": "Vaisya",
        "deity": "Varuna (rain god)",
        "cabinet": "Queen/King",
        "avatar": "Krishna",
        "dhaatu": "Blood",
        "house_significator": "4th, 1st, 2nd, 11th, 9th",
        "keywords": "Emotions, mother, mind, public reputation, imagination, nourishment",
        "digbala": "4th house (North)",
        "strengths": "Night-time, Krishna paksha",
    },
    "Mars": {
        "governs": "Strength, energy, younger siblings, property, accidents, surgery, courage",
        "body_part": "Marrow, muscles, blood",
        "taste": "Bitter",
        "color": "Blood-red",
        "element": "Fire",
        "guna": "Tamas",
        "varna": "Kshatriya",
        "deity": "Subrahmanya (army chief of gods)",
        "cabinet": "Army chief",
        "avatar": "Narasimha",
        "dhaatu": "Marrow",
        "house_significator": "3rd",
        "keywords": "Action, courage, combat, property, brothers, surgery, accidents, real estate",
        "digbala": "10th house (South)",
        "strengths": "Night-time, Krishna paksha, Dakshina ayana",
    },
    "Mercury": {
        "governs": "Speech, intellect, communication, business, education, analytics, skin",
        "body_part": "Skin, nervous system",
        "taste": "Mixed",
        "color": "Grass green",
        "element": "Earth",
        "guna": "Rajas",
        "varna": "Vaisya",
        "deity": "Maha Vishnu",
        "cabinet": "Prince",
        "avatar": "Buddha",
        "dhaatu": "Skin",
        "house_significator": "6th",
        "keywords": "Intelligence, communication, trade, writing, analysis, humor, adaptability",
        "digbala": "1st house (East)",
        "strengths": "Always strong",
    },
    "Jupiter": {
        "governs": "Wisdom, knowledge, dharma, children, teachers, fat, expansion",
        "body_part": "Fat, liver",
        "taste": "Sweet",
        "color": "Tawny",
        "element": "Ether",
        "guna": "Sattva",
        "varna": "Brahmin",
        "deity": "Indra (ruler of gods)",
        "cabinet": "Minister",
        "avatar": "Vamana",
        "dhaatu": "Fat",
        "house_significator": "5th",
        "keywords": "Wisdom, guru, children, dharma, prosperity, higher education, blessings",
        "digbala": "1st house (East)",
        "strengths": "Daytime, Uttara ayana, Sukla paksha",
    },
    "Venus": {
        "governs": "Relationships, arts, luxury, spouse, pleasures, beauty, semen/reproductive",
        "body_part": "Reproductive system, eyes",
        "taste": "Sour",
        "color": "Variegated",
        "element": "Water",
        "guna": "Rajas",
        "varna": "Brahmin",
        "deity": "Sachi Devi (Indra's wife)",
        "cabinet": "Minister",
        "avatar": "Parashurama",
        "dhaatu": "Reproductive material",
        "house_significator": "7th",
        "keywords": "Love, beauty, arts, luxury, marriage, creativity, pleasures, vehicles",
        "digbala": "4th house (North)",
        "strengths": "Daytime, Uttara ayana, Sukla paksha",
    },
    "Saturn": {
        "governs": "Discipline, karma, delays, hard work, grief, servants, muscles, longevity",
        "body_part": "Muscles, tendons",
        "taste": "Astringent",
        "color": "Black",
        "element": "Air",
        "guna": "Tamas",
        "varna": "Sudra",
        "deity": "Brahma (Creator)",
        "cabinet": "Servant",
        "avatar": "Kurma (tortoise)",
        "dhaatu": "Muscles",
        "house_significator": "8th, 12th",
        "keywords": "Discipline, delays, karma, obstacles, longevity, service, masses, patience",
        "digbala": "7th house (West)",
        "strengths": "Night-time, Krishna paksha, Dakshina ayana",
    },
    "Rahu": {
        "governs": "Obsession, foreign, technology, unconventional gains, illusion, foreigners",
        "body_part": "None (shadow planet)",
        "taste": "None",
        "color": "Smoky",
        "element": "Air",
        "guna": "Tamas",
        "varna": "Outcaste",
        "deity": "None",
        "cabinet": "Army",
        "avatar": "Varaha (boar)",
        "dhaatu": "Materials",
        "house_significator": None,
        "keywords": "Foreign, obsession, material desires, innovation, disruption, sudden events, amplification",
        "digbala": None,
        "strengths": "Krishna paksha, Dakshina ayana",
    },
    "Ketu": {
        "governs": "Spirituality, past-life karma, liberation, isolation, occult, moksha",
        "body_part": "None (shadow planet)",
        "taste": "None",
        "color": "Smoke/spotted",
        "element": "Fire",
        "guna": "Tamas",
        "varna": "Outcaste",
        "deity": "None",
        "cabinet": "Army",
        "avatar": "Matsya (fish)",
        "dhaatu": "Materials",
        "house_significator": None,
        "keywords": "Liberation, past karma, spirituality, losses, isolation, occult, surrender",
        "digbala": None,
        "strengths": "Dakshina ayana",
    },
}

NATURAL_RELATIONSHIPS = {
    "Sun":     {"friends": ["Moon","Mars","Jupiter"],          "neutral": ["Mercury"],                     "enemies": ["Venus","Saturn"]},
    "Moon":    {"friends": ["Sun","Mercury"],                  "neutral": ["Mars","Jupiter","Venus","Saturn"], "enemies": []},
    "Mars":    {"friends": ["Sun","Moon","Jupiter"],           "neutral": ["Venus","Saturn"],               "enemies": ["Mercury"]},
    "Mercury": {"friends": ["Sun","Venus"],                    "neutral": ["Mars","Jupiter","Saturn"],      "enemies": ["Moon"]},
    "Jupiter": {"friends": ["Sun","Moon","Mars"],              "neutral": ["Saturn"],                      "enemies": ["Mercury","Venus"]},
    "Venus":   {"friends": ["Mercury","Saturn"],               "neutral": ["Mars","Jupiter"],               "enemies": ["Sun","Moon"]},
    "Saturn":  {"friends": ["Mercury","Venus"],                "neutral": ["Jupiter"],                     "enemies": ["Sun","Moon","Mars"]},
}

# ─────────────────────────────────────────────────────────────────────────────
# HOUSES — meanings from all key references
# ─────────────────────────────────────────────────────────────────────────────
HOUSE_SIGNIFICATIONS = {
    1:  {
        "name": "Lagna / Ascendant",
        "matters": "Physical body, complexion, appearance, head, intelligence, strength, energy, fame, success, nature of birth",
        "trikona": "Dharma (1st)",
        "category": "Kendra",
        "dusthana": False,
        "upachaya": False,
    },
    2:  {
        "name": "Dhana Bhava",
        "matters": "Wealth, assets, family, speech, eyes, mouth, face, voice, food, accumulated resources",
        "trikona": "Artha (2nd)",
        "category": "Panaphara",
        "dusthana": False,
        "upachaya": False,
    },
    3:  {
        "name": "Sahaja Bhava",
        "matters": "Younger siblings, confidants, courage, mental strength, communication, creativity, throat, ears, arms, short travels",
        "trikona": "Kama (3rd)",
        "category": "Apoklima",
        "dusthana": False,
        "upachaya": True,
    },
    4:  {
        "name": "Sukha Bhava",
        "matters": "Mother, vehicles, house, lands, immovable property, motherland, childhood, education, relatives, happiness, comforts, heart",
        "trikona": "Moksha (4th)",
        "category": "Kendra",
        "dusthana": False,
        "upachaya": False,
    },
    5:  {
        "name": "Putra Bhava",
        "matters": "Children, poorvapunya, intelligence, knowledge, devotion, mantras, stomach, authority, fame, love, emotions, speculation",
        "trikona": "Dharma (5th)",
        "category": "Panaphara",
        "dusthana": False,
        "upachaya": False,
    },
    6:  {
        "name": "Ari Bhava",
        "matters": "Enemies, service, servants, relatives, mental tension, injuries, health, diseases, agriculture, accidents, hips",
        "trikona": "Artha (6th)",
        "category": "Apoklima",
        "dusthana": True,
        "upachaya": True,
    },
    7:  {
        "name": "Yuvati Bhava",
        "matters": "Marriage, marital life, life partner, sex, passion, long journeys, partners, business, death",
        "trikona": "Kama (7th)",
        "category": "Kendra",
        "dusthana": False,
        "upachaya": False,
    },
    8:  {
        "name": "Randhra Bhava",
        "matters": "Longevity, debts, disease, ill-fame, inheritance, loss of friends, occult studies, gifts, unearned wealth, disgrace, secrets",
        "trikona": "Moksha (8th)",
        "category": "Panaphara",
        "dusthana": True,
        "upachaya": False,
    },
    9:  {
        "name": "Dharma Bhava",
        "matters": "Father, teacher, boss, fortune, religiousness, spirituality, higher studies, fortune abroad, charity, principles, intuition",
        "trikona": "Dharma (9th)",
        "category": "Apoklima",
        "dusthana": False,
        "upachaya": False,
    },
    10: {
        "name": "Karma Bhava",
        "matters": "Career, profession, karma, conduct in society, fame, honors, awards, self-respect, dignity, knees",
        "trikona": "Artha (10th)",
        "category": "Kendra",
        "dusthana": False,
        "upachaya": True,
    },
    11: {
        "name": "Labha Bhava",
        "matters": "Elder siblings, income, gains, realization of hopes, friends, ankles, fulfillment of desires",
        "trikona": "Kama (11th)",
        "category": "Panaphara",
        "dusthana": False,
        "upachaya": True,
    },
    12: {
        "name": "Vyaya Bhava",
        "matters": "Losses, expenditure, punishment, imprisonment, pleasures in bed, misfortune, meditation, donation, foreign residence, moksha",
        "trikona": "Moksha (12th)",
        "category": "Apoklima",
        "dusthana": True,
        "upachaya": False,
    },
}

# Key references for houses (7 references taught by Narasimha Rao)
HOUSE_REFERENCES = {
    "Lagna": "True self — one's personality, intentions, persistence, knowledge",
    "Chandra Lagna": "Mind's perspective — ambitions, happiness, how one mentally views life",
    "Ravi Lagna": "Soul's perspective — physical vitality, dharma, higher self",
    "Arudha Lagna (AL)": "How one is perceived in the world — status, public image",
    "Paaka Lagna": "Physical self — the lagna lord's position as reference for bodily matters",
    "Karakamsa": "Soul's seat in navamsa — inner self, moksha potential, past-life karma",
    "Ghati Lagna (GL)": "Power, authority and fame perspective",
    "Hora Lagna (HL)": "Wealth and prosperity perspective",
}

# ─────────────────────────────────────────────────────────────────────────────
# NAKSHATRAS — 27 lunar mansions with lords, Vimsottari sequence
# ─────────────────────────────────────────────────────────────────────────────
NAKSHATRAS = [
    {"index": 1,  "name": "Ashwini",          "lord": "Ketu",    "span": "Ar 00°00'–13°20'", "deity": "Ashwins (divine physicians)",      "keywords": "Speed, initiation, healing, adventure"},
    {"index": 2,  "name": "Bharani",           "lord": "Venus",   "span": "Ar 13°20'–26°40'", "deity": "Yama (god of death)",             "keywords": "Restraint, sacrifice, creativity, sensuality"},
    {"index": 3,  "name": "Krittika",          "lord": "Sun",     "span": "Ar 26°40'–Ta 10°", "deity": "Agni (fire god)",                  "keywords": "Purification, determination, nourishment, fire"},
    {"index": 4,  "name": "Rohini",            "lord": "Moon",    "span": "Ta 10°–23°20'",    "deity": "Brahma (creator)",                 "keywords": "Growth, beauty, fertility, desires, prosperity"},
    {"index": 5,  "name": "Mrigashira",        "lord": "Mars",    "span": "Ta 23°20'–Ge 06°40'","deity":"Soma (Moon god)",               "keywords": "Searching, curiosity, tenderness, gentle"},
    {"index": 6,  "name": "Ardra",             "lord": "Rahu",    "span": "Ge 06°40'–20°",    "deity": "Rudra (storm god)",               "keywords": "Storm, transformation, effort, destruction"},
    {"index": 7,  "name": "Punarvasu",         "lord": "Jupiter", "span": "Ge 20°–Cn 03°20'","deity": "Aditi (mother of gods)",           "keywords": "Return, renewal, virtue, abundance"},
    {"index": 8,  "name": "Pushya",            "lord": "Saturn",  "span": "Cn 03°20'–16°40'","deity": "Brihaspati (Jupiter, teacher)",    "keywords": "Nourishment, dharma, prosperity, spiritual growth"},
    {"index": 9,  "name": "Ashlesha",          "lord": "Mercury", "span": "Cn 16°40'–30°",   "deity": "Sarpa (serpent)",                  "keywords": "Cunning, hypnotic, mystical, secretive"},
    {"index": 10, "name": "Magha",             "lord": "Ketu",    "span": "Le 00°–13°20'",    "deity": "Pitri (ancestors)",               "keywords": "Royal, ancestral pride, authority, tradition"},
    {"index": 11, "name": "Purva Phalguni",    "lord": "Venus",   "span": "Le 13°20'–26°40'","deity": "Bhaga (god of wealth/delight)",    "keywords": "Enjoyment, pleasure, luxury, rest, creativity"},
    {"index": 12, "name": "Uttara Phalguni",   "lord": "Sun",     "span": "Le 26°40'–Vi 10°","deity": "Aryaman (friend/companion)",       "keywords": "Contracts, partnerships, benevolence, leadership"},
    {"index": 13, "name": "Hasta",             "lord": "Moon",    "span": "Vi 10°–23°20'",   "deity": "Savitri (sun god/inspiration)",    "keywords": "Skill, craftsmanship, healing, cunning"},
    {"index": 14, "name": "Chitra",            "lord": "Mars",    "span": "Vi 23°20'–Li 06°40'","deity":"Tvashtr (divine craftsman)",    "keywords": "Brilliance, beauty, craftsmanship, creativity"},
    {"index": 15, "name": "Swati",             "lord": "Rahu",    "span": "Li 06°40'–20°",   "deity": "Vayu (wind god)",                  "keywords": "Independence, trade, flexibility, scattered"},
    {"index": 16, "name": "Vishakha",          "lord": "Jupiter", "span": "Li 20°–Sc 03°20'","deity": "Indra-Agni (fire and power)",     "keywords": "Goal-oriented, determined, competitive, intense ambition"},
    {"index": 17, "name": "Anuradha",          "lord": "Saturn",  "span": "Sc 03°20'–16°40'","deity":"Mitra (friend, cosmic order)",     "keywords": "Devotion, friendship, balance, occult, success"},
    {"index": 18, "name": "Jyeshtha",          "lord": "Mercury", "span": "Sc 16°40'–30°",   "deity": "Indra (king of gods)",            "keywords": "Seniority, power, protection, chief, oldest"},
    {"index": 19, "name": "Mula",              "lord": "Ketu",    "span": "Sg 00°–13°20'",   "deity": "Nirriti (goddess of dissolution)", "keywords": "Roots, dissolution, investigation, extremes"},
    {"index": 20, "name": "Purva Ashadha",     "lord": "Venus",   "span": "Sg 13°20'–26°40'","deity":"Apas (water god)",               "keywords": "Invincibility, pride, early victory, purification"},
    {"index": 21, "name": "Uttara Ashadha",    "lord": "Sun",     "span": "Sg 26°40'–Cp 10°","deity":"Vishwa Devas (universal gods)",  "keywords": "Lasting victory, leadership, universal, final achievement"},
    {"index": 22, "name": "Shravana",          "lord": "Moon",    "span": "Cp 10°–23°20'",   "deity": "Vishnu (preserver)",             "keywords": "Listening, learning, connection, media, preservation"},
    {"index": 23, "name": "Dhanishtha",        "lord": "Mars",    "span": "Cp 23°20'–Aq 06°40'","deity":"Ashta Vasus (elemental gods)","keywords": "Wealth, fame, music, ambition, abundance"},
    {"index": 24, "name": "Shatabhisha",       "lord": "Rahu",    "span": "Aq 06°40'–20°",   "deity": "Varuna (cosmic ocean god)",      "keywords": "Healing, secrets, illusion, research, reclusive"},
    {"index": 25, "name": "Purva Bhadrapada",  "lord": "Jupiter", "span": "Aq 20°–Pi 03°20'","deity":"Aja Ekapad (one-footed goat)",   "keywords": "Fierce, passionate, transformation, two-faced"},
    {"index": 26, "name": "Uttara Bhadrapada", "lord": "Saturn",  "span": "Pi 03°20'–16°40'","deity":"Ahir Budhnya (serpent of deep)", "keywords": "Depth, patience, wisdom, fertility, abundance"},
    {"index": 27, "name": "Revati",            "lord": "Mercury", "span": "Pi 16°40'–30°",   "deity": "Pushan (god of nourishment)",   "keywords": "Completion, nourishment, protection, journey's end"},
]

NAKSHATRA_LORDS_SEQUENCE = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]

# ─────────────────────────────────────────────────────────────────────────────
# VIMSOTTARI DASHA — period lengths and sequence
# ─────────────────────────────────────────────────────────────────────────────
VIMSHOTTARI_PERIODS = {
    "Ketu":    7,
    "Venus":   20,
    "Sun":     6,
    "Moon":    10,
    "Mars":    7,
    "Rahu":    18,
    "Jupiter": 16,
    "Saturn":  19,
    "Mercury": 17,
}

VIMSHOTTARI_SEQUENCE = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]

DASHA_RESULTS_OVERVIEW = {
    "Sun":     "Dasha of Sun highlights career, authority, government dealings, father matters. Good for Leos and Aries lagnas. Health of bones and eyes may be tested.",
    "Moon":    "Dasha of Moon brings emotional sensitivity, mind-related matters, mother's wellbeing, travel near water, public life changes.",
    "Mars":    "Dasha of Mars energizes courage, property dealings, siblings, surgery risks, accidents. Good for athletic or military pursuits.",
    "Mercury": "Dasha of Mercury favors trade, education, writing, communication. Legal matters and business partnerships highlighted.",
    "Jupiter": "Dasha of Jupiter is often a period of prosperity, spiritual growth, children, teachers. One of the most benefic dasas overall.",
    "Venus":   "Dasha of Venus brings relationships, arts, luxury, vehicles, pleasure. Marriage often happens in Venus dasha.",
    "Saturn":  "Dasha of Saturn tests endurance, brings delays, karmic lessons, hard work. Results come slowly but are lasting.",
    "Rahu":    "Dasha of Rahu brings unconventional events, foreign connections, obsessions, sudden changes. Amplifies the sign's qualities.",
    "Ketu":    "Dasha of Ketu brings spiritual awakening, past-life karma, losses, isolation, liberation themes.",
}

# ─────────────────────────────────────────────────────────────────────────────
# KARAKAS — natural, chara, sthira
# ─────────────────────────────────────────────────────────────────────────────
NAISARGIKA_KARAKAS = {
    "Sun":     ["Soul", "Father", "Government", "Bones", "Authority", "9th/10th/11th house matters"],
    "Moon":    ["Mind", "Mother", "Emotions", "Public", "Liquids", "1st/4th/11th house matters"],
    "Mars":    ["Courage", "Younger siblings", "Property", "Accidents", "3rd house matters"],
    "Mercury": ["Intelligence", "Communication", "Business", "Discrimination", "6th house matters"],
    "Jupiter": ["Wisdom", "Children", "Dharma", "Teachers", "Wealth", "5th house matters"],
    "Venus":   ["Spouse", "Relationships", "Arts", "Luxury", "7th house matters"],
    "Saturn":  ["Grief", "Servants", "Longevity", "Karma", "Masses", "8th/12th house matters"],
    "Rahu":    ["Foreigners", "Technology", "Obsession", "Paternal grandmother"],
    "Ketu":    ["Spirituality", "Past karma", "Maternal grandfather", "Liberation"],
}

CHARA_KARAKA_ORDER = [
    ("Atma Karaka (AK)", "Self — highest advancement in degrees"),
    ("Amatya Karaka (AmK)", "Ministers/advisors — 2nd highest"),
    ("Bhratri Karaka (BK)", "Siblings — 3rd highest"),
    ("Matri Karaka (MK)", "Mother — 4th highest"),
    ("Pitri Karaka (PiK)", "Father — 5th highest"),
    ("Putra Karaka (PK)", "Children — 6th highest"),
    ("Jnaati Karaka (GK)", "Rivals/relatives — 7th highest"),
    ("Dara Karaka (DK)", "Spouse — lowest advancement"),
]

# ─────────────────────────────────────────────────────────────────────────────
# YOGAS — key combinations and their results
# ─────────────────────────────────────────────────────────────────────────────
PANCHA_MAHAPURUSHA_YOGAS = {
    "Ruchaka Yoga": {
        "planet": "Mars",
        "condition": "Mars in own sign (Aries/Scorpio) or exaltation (Capricorn) in a kendra (1st/4th/7th/10th)",
        "result": "Strong physique, commander-like nature, courageous, energetic, military/police success",
    },
    "Bhadra Yoga": {
        "planet": "Mercury",
        "condition": "Mercury in own sign (Gemini/Virgo) or exaltation (Virgo) in a kendra",
        "result": "Intelligence, eloquence, sharp discrimination, successful in communication and business",
    },
    "Hamsa Yoga": {
        "planet": "Jupiter",
        "condition": "Jupiter in own sign (Sagittarius/Pisces) or exaltation (Cancer) in a kendra",
        "result": "Wisdom, virtue, spiritual attainment, prosperity, philosophical nature",
    },
    "Malavya Yoga": {
        "planet": "Venus",
        "condition": "Venus in own sign (Taurus/Libra) or exaltation (Pisces) in a kendra",
        "result": "Artistic, attractive, wealthy, pleasures from fine arts, successful marriage",
    },
    "Sasa Yoga": {
        "planet": "Saturn",
        "condition": "Saturn in own sign (Capricorn/Aquarius) or exaltation (Libra) in a kendra",
        "result": "Leadership of masses, political power, longevity, karma yoga, mastery of organization",
    },
}

RAJA_YOGAS = {
    "Kendra-Trikona Raja Yoga": {
        "rule": "Lords of kendras (1st/4th/7th/10th) and trikonas (1st/5th/9th) conjoin, exchange, or aspect each other",
        "result": "Power, success, recognition, rise in career and society",
    },
    "Dhana Raja Yoga": {
        "rule": "9th and 10th lords strongly connected — conjunct or in mutual aspect",
        "result": "Wealth through career; fortunate, prosperous karma",
    },
    "Viparita Raja Yoga": {
        "rule": "Lords of dusthanas (6th/8th/12th) occupy other dusthanas without afflicting benefic houses",
        "result": "Success after suffering; unexpected reversals in one's favor; rise after fall",
    },
    "Neecha Bhanga Raja Yoga": {
        "rule": "Debilitated planet gets cancellation through: lord of debilitation sign in kendra, or exaltation lord in kendra, or the planet itself is in kendra",
        "result": "Massive success after early struggles; the weakness becomes strength",
    },
}

DHANA_YOGAS_GENERAL = """
Dhana (wealth) yogas arise when:
1. The 5th and 9th lords (trine lords) associate with 2nd and 11th lords (wealth/gains houses)
2. 2nd lord is in own/exaltation, or benefics (especially Moon, Mercury, Jupiter, Venus) are exalted in 2nd house
3. 11th house is strong with benefic planets aspecting or occupying it
4. Jupiter or Venus in the 2nd, 5th, 9th or 11th in good dignity
5. Strong 9th lord associated with 10th creates fortune through career

Specific dhana yogas by lagna:
- Aries: Sun in 5th + Saturn/Moon/Jupiter in 11th → great wealth
- Taurus: Mercury in 5th + Moon/Mars/Jupiter in 11th → great wealth
- Gemini: Venus in 5th + Mars in 11th → great wealth
- Cancer: Mars in 5th + Venus in 11th → great wealth
- Leo: Jupiter in 5th + Mercury in 11th → great wealth
- Virgo/Libra: Saturn in 5th + Sun/Moon in 11th → great wealth
- Scorpio: Jupiter in 5th + Mercury in 11th → great wealth
- Sagittarius: Mars in 5th + Venus in 11th → great wealth
- Capricorn: Venus in 5th + Mars in 11th → great wealth
- Aquarius: Mercury in 5th + Moon/Mars/Jupiter in 11th → great wealth
- Pisces: Moon in 5th + benefic in 11th → great wealth
"""

DARIDRA_YOGAS_GENERAL = """
Daridra (poverty) yogas arise when:
1. Lagna lord in 12th and 12th lord in lagna, conjoined by maraka planets (2nd or 7th lords)
2. Lagna lord in 6th and 6th lord in lagna, conjoined by marakas
3. Lagna or Moon with Ketu, lagna lord in 8th, maraka conjoining lagna lord
4. Lagna lord with malefic in dusthana (6th/8th/12th), 2nd lord debilitated or in enemy sign
5. 5th lord in 6th and 9th lord in 12th with maraka aspects
6. Malefics in lagna without 9th/10th lords, aspected by marakas
7. Benefics in malefic houses and malefics in benefic houses throughout the chart
8. Mars and Saturn both in 2nd without Mercury's aspect

Key principle: Dusthana lords afflicting lagna, lagna lord and trine lords → poverty indicators. 
Trine lord conjunction or aspect is the saving factor.
"""

CHANDRA_YOGAS = {
    "Sunafa Yoga": "Planet(s) in 2nd from Moon → Wealth, intelligence, king-like status",
    "Anafa Yoga": "Planet(s) in 12th from Moon → Virtuous, respected, comfortable life",
    "Durudhura Yoga": "Planets in both 2nd and 12th from Moon → Wealthy, generous, popular",
    "Kemadruma Yoga": "No planets in 2nd or 12th from Moon, Moon not in kendra → Poverty, mental struggles (can be cancelled)",
    "Gaja Kesari Yoga": "Jupiter in kendra from Moon → Prosperous, wise, respected like an elephant-lion",
}

RAVI_YOGAS = {
    "Vesi Yoga": "Planet(s) in 2nd from Sun (excluding Moon) → Famous, charitable, able",
    "Vasi Yoga": "Planet(s) in 12th from Sun (excluding Moon) → Contented, service-oriented",
    "Ubhayachari Yoga": "Planets in both 2nd and 12th from Sun → Distinguished, very famous",
}

# ─────────────────────────────────────────────────────────────────────────────
# ASHTAKAVARGA TABLES — benefic house positions
# ─────────────────────────────────────────────────────────────────────────────
# 1=benefic (rekha), 0=malefic (bindu)
ASHTAKAVARGA = {
    "Sun": {
        "from_Sun":  [1,1,0,1,0,0,1,1,1,1,1,0],
        "from_Moon": [0,0,1,0,0,1,0,0,0,1,1,0],
        "from_Mars": [1,1,0,1,0,0,1,1,1,1,1,0],
        "from_Merc": [0,0,1,0,1,1,0,0,1,1,1,1],
        "from_Jup":  [0,0,0,0,1,1,0,0,1,0,1,0],
        "from_Ven":  [0,0,0,0,0,1,1,0,0,0,0,1],
        "from_Sat":  [1,1,0,1,0,0,1,1,1,1,1,0],
        "from_Lag":  [0,0,1,1,0,1,0,0,0,1,1,1],
    },
    "Moon": {
        "from_Sun":  [0,0,1,0,0,1,1,1,0,1,1,0],
        "from_Moon": [1,0,1,0,0,1,1,0,1,1,1,0],
        "from_Mars": [0,1,1,0,1,1,0,0,0,1,1,0],
        "from_Merc": [1,0,1,1,1,0,1,1,0,1,1,0],
        "from_Jup":  [1,1,0,1,0,0,1,1,0,1,1,0],
        "from_Ven":  [0,0,1,1,1,0,1,0,1,1,1,0],
        "from_Sat":  [0,0,1,0,1,1,0,0,0,0,1,0],
        "from_Lag":  [0,0,1,0,0,1,0,0,0,1,1,0],
    },
}

def get_ashtakavarga_score(planet: str, house: int) -> int:
    """Calculate total Ashtakavarga score for a planet in a given house (1-12). Returns 0-8."""
    if planet not in ASHTAKAVARGA:
        return 4
    data = ASHTAKAVARGA[planet]
    total = sum(v[house - 1] for v in data.values())
    return total

# ─────────────────────────────────────────────────────────────────────────────
# AVASTHA (STATE) SYSTEM
# ─────────────────────────────────────────────────────────────────────────────
AVASTHA_AGE = {
    "odd_rasi": {(0,6): "Saisava (Child — 25% results)", (6,12): "Kumara (Adolescent — 50%)", (12,18): "Yuva (Youth — 100%)", (18,24): "Vriddha (Old — some)", (24,30): "Mrita (Dead — none)"},
    "even_rasi": {(0,6): "Mrita (Dead — none)", (6,12): "Vriddha (Old — some)", (12,18): "Yuva (Youth — 100%)", (18,24): "Kumara (Adolescent — 50%)", (24,30): "Saisava (Child — 25%)"},
}

AVASTHA_ALERTNESS = {
    "Jaagrita (Awake — full results)": "Planet in own sign or exaltation",
    "Swapna (Dreaming — medium results)": "Planet in neutral or friendly sign",
    "Sushupta (Asleep — negligible results)": "Planet in debilitation or enemy sign",
}

MOOD_AVASTHAS = {
    "Deepta": "Exaltation sign — bright, giving excellent results",
    "Swastha": "Own sign — comfortable, natural, full results",
    "Mudita": "Best friend's sign — delighted, good results",
    "Saanta": "Friend's sign — peaceful, moderate results",
    "Deena": "Neutral sign — sad/depressed, reduced results",
    "Duhkhita": "Enemy's sign — distressed, poor results",
    "Vikala": "Joined by malefics — crippled/confused results",
    "Khala": "Malefic sign — mischievous, erratic results",
    "Kopita": "Closely joined by Sun (combust) — angry, suppressed",
}

# ─────────────────────────────────────────────────────────────────────────────
# DIVISIONAL CHARTS (VARGAS)
# ─────────────────────────────────────────────────────────────────────────────
DIVISIONAL_CHARTS = {
    "D-1 (Rasi)":     "Overall life, physical existence",
    "D-2 (Hora)":     "Wealth and money",
    "D-3 (Drekkana)": "Siblings, brothers, sisters",
    "D-4":            "Residence, property, fortune",
    "D-7 (Saptamsa)": "Children and grandchildren",
    "D-9 (Navamsa)":  "Marriage, spouse, dharma, inner self, basic skills",
    "D-10 (Dasamsa)": "Career, professional achievements, karma in society",
    "D-12 (Dwadasamsa)": "Parents, ancestors, grandparents",
    "D-16 (Shodasamsa)": "Vehicles, pleasures, comforts",
    "D-20 (Vimsamsa)": "Religious activities, spiritual matters",
    "D-24 (Chaturvimsamsa)": "Education, learning, knowledge",
    "D-27 (Nakshatramsa)": "Strengths and weaknesses, inherent nature",
    "D-30 (Trimsamsa)": "Evils, punishment, diseases",
    "D-60 (Shashtyamsa)": "Past life karma, all matters",
}

# ─────────────────────────────────────────────────────────────────────────────
# ARGALA (INTERVENTION) SYSTEM
# ─────────────────────────────────────────────────────────────────────────────
ARGALA_RULES = """
Argala (decisive intervention) on a house/planet:
- 2nd house from reference: Basic sustenance ingredient (e.g., food sustains the 1st house)
- 4th house from reference: Basic factor driving mood and progress
- 11th house from reference: Catalyst for gains
- 5th house (secondary argala): Contributing factor

Obstruction (Virodhargala) from:
- 12th: obstructs 2nd argala
- 10th: obstructs 4th argala  
- 3rd: obstructs 11th argala
- 9th: obstructs 5th argala

Special: Multiple malefics in 3rd cause argala (not obstruction).
If a house has Ketu, count argala/virodhargala anti-zodiacally.
Benefic argala (subhargala) → favorable decisive influence
Malefic argala (papargala) → harmful decisive influence
"""

# ─────────────────────────────────────────────────────────────────────────────
# SPECIAL LAGNAS — computation summary
# ─────────────────────────────────────────────────────────────────────────────
SPECIAL_LAGNAS = {
    "Hora Lagna (HL)": {
        "shows": "Wealth and prosperity",
        "moves": "One rasi per hora (hour)",
        "computation": "Sun longitude at sunrise + (minutes_since_sunrise / 2) degrees",
    },
    "Ghati Lagna (GL)": {
        "shows": "Power, authority and fame",
        "moves": "One rasi per ghati (24 minutes)",
        "computation": "Sun longitude at sunrise + (minutes_since_sunrise × 5/4) degrees",
    },
    "Sree Lagna (SL)": {
        "shows": "Wealth and Lakshmi",
        "computation": "Complex formula; used with Sudasa for wealth timing",
    },
    "Bhava Lagna (BL)": {
        "shows": "General (rarely used)",
        "moves": "1 degree per 4 minutes",
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# RAG RETRIEVAL — main interface for agents
# ─────────────────────────────────────────────────────────────────────────────

def get_planet_profile(planet_name: str) -> dict:
    """Return comprehensive planet profile for agent use."""
    sig = PLANET_SIGNIFICATIONS.get(planet_name, {})
    dig = PLANET_DIGNITIES.get(planet_name, {})
    rel = NATURAL_RELATIONSHIPS.get(planet_name, {})
    kar = NAISARGIKA_KARAKAS.get(planet_name, [])
    dasha = DASHA_RESULTS_OVERVIEW.get(planet_name, "")
    return {
        "name": planet_name,
        "significations": sig,
        "dignities": dig,
        "natural_relationships": rel,
        "naisargika_karakas": kar,
        "dasha_overview": dasha,
    }

def get_rasi_profile(rasi_name: str) -> dict:
    """Return comprehensive rasi profile."""
    return RASI_ATTRIBUTES.get(rasi_name, {})

def get_house_meaning(house_num: int, reference: str = "Lagna") -> dict:
    """Return house meaning with reference context."""
    house = HOUSE_SIGNIFICATIONS.get(house_num, {})
    ref_desc = HOUSE_REFERENCES.get(reference, "See from lagna by default")
    return {
        "house": house_num,
        "reference": reference,
        "reference_meaning": ref_desc,
        **house,
    }

def get_nakshatra_by_name(name: str) -> dict:
    """Retrieve nakshatra details by name."""
    for n in NAKSHATRAS:
        if name.lower() in n["name"].lower():
            return n
    return {}

def get_nakshatra_by_moon_degree(moon_longitude: float) -> dict:
    """Return nakshatra for a given Moon longitude (0–360°)."""
    idx = int(moon_longitude / (360 / 27))
    if 0 <= idx < 27:
        return NAKSHATRAS[idx]
    return {}

def get_yoga_context(yoga_name: str) -> str:
    """Return yoga rule and result."""
    all_yogas = {}
    all_yogas.update(PANCHA_MAHAPURUSHA_YOGAS)
    all_yogas.update(RAJA_YOGAS)
    all_yogas.update(CHANDRA_YOGAS)
    all_yogas.update(RAVI_YOGAS)
    return str(all_yogas.get(yoga_name, f"Yoga '{yoga_name}' not in index — use general principles."))

def get_dasha_knowledge(planet: str) -> str:
    """Return Vimsottari dasha knowledge for a planet."""
    years = VIMSHOTTARI_PERIODS.get(planet, 0)
    overview = DASHA_RESULTS_OVERVIEW.get(planet, "")
    return f"{planet} Mahadasha = {years} years. {overview}"

def build_chart_context_for_agent(chart_data: dict, include_transits: bool = True) -> str:
    """
    Build a rich RAG context string for an agent given chart_data from chart_service.
    Includes planet profiles, house meanings, nakshatra, yogas, dasha knowledge,
    NAVAMSA (D9), DASHAMSA (D10), and GOCHARA (transits).
    """
    lines = []

    # STRICT DIGNITY REFERENCE - Prevents LLM hallucinations
    EXALTATION_SIGNS = {
        "Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn",
        "Mercury": "Virgo", "Jupiter": "Cancer", "Venus": "Pisces",
        "Saturn": "Libra", "Rahu": "Taurus", "Ketu": "Scorpio"
    }
    DEBILITATION_SIGNS = {
        "Sun": "Libra", "Moon": "Scorpio", "Mars": "Cancer",
        "Mercury": "Pisces", "Jupiter": "Capricorn", "Venus": "Virgo",
        "Saturn": "Aries", "Rahu": "Scorpio", "Ketu": "Taurus"
    }

    lagna = chart_data.get("lagna", "Unknown")
    lines.append(f"## LAGNA: {lagna}")
    rasi = get_rasi_profile(lagna)
    if rasi:
        lines.append(f"Lagna sign nature: {rasi.get('keywords','')}")
        lines.append(f"Lagna lord: {rasi.get('lord','?')} | Element: {rasi.get('element','?')} | Modality: {rasi.get('modality','?')}")

    planets = chart_data.get("planets", {})
    lines.append("\n## PLANETS (D1 - RASI CHART)")
    lines.append("IMPORTANT: Use ONLY these positions. Do NOT invent or assume positions.")
    for pname, pdata in planets.items():
        if pname == "Lagna":
            continue
        sign = pdata.get("sign", "?")
        house = pdata.get("house", 0)
        deg = pdata.get("deg", pdata.get("degree", 0))
        longitude = pdata.get("longitude", 0)
        sig = PLANET_SIGNIFICATIONS.get(pname, {})
        dig = PLANET_DIGNITIES.get(pname, {})

        # Strict dignity calculation using authoritative sources
        dignity_status = "Neutral"
        if sign in dig.get("own", []):
            dignity_status = "Own Sign (Swastha)"
        elif sign == EXALTATION_SIGNS.get(pname, ""):
            dignity_status = "Exalted (Deepta)"
        elif sign == DEBILITATION_SIGNS.get(pname, ""):
            dignity_status = "Debilitated (Duhkhita)"
        elif sign == dig.get("moolatrikona", ""):
            dignity_status = "Moolatrikona"

        lines.append(f"  {pname}: {sign} H{house} {deg:.1f}° [{dignity_status}] — {sig.get('governs','')}")

    # Include NAVAMSA (D9) positions if longitude data is available
    d9_positions = chart_data.get("d9_positions", {})
    if not d9_positions and planets:
        # Compute D9 positions from longitudes
        try:
            from . import divisional_charts
            planets_with_longitude = {p: d for p, d in planets.items() if "longitude" in d}
            if planets_with_longitude:
                d9_positions = divisional_charts.compute_all_d9_positions(planets_with_longitude)
        except ImportError:
            try:
                import divisional_charts
                planets_with_longitude = {p: d for p, d in planets.items() if "longitude" in d}
                if planets_with_longitude:
                    d9_positions = divisional_charts.compute_all_d9_positions(planets_with_longitude)
            except ImportError:
                pass

    if d9_positions:
        lines.append("\n## NAVAMSA (D9) - MARRIAGE & SOUL POTENTIAL")
        lines.append("D9 modifies D1 promise: Vargottama = max strength, weak D9 undermines strong D1")
        vargottama = []
        pushkara = []
        for pname, d9data in d9_positions.items():
            if pname == "Lagna":
                continue
            d9_sign = d9data.get("d9_sign", "?")
            d9_dignity = d9data.get("d9_dignity", "")
            is_vargottama = d9data.get("is_vargottama", False)
            is_pushkara = d9data.get("is_pushkara", False)

            status_parts = []
            if is_vargottama:
                status_parts.append("VARGOTTAMA")
                vargottama.append(pname)
            if is_pushkara:
                status_parts.append("Pushkara")
                pushkara.append(pname)
            if d9_dignity:
                status_parts.append(d9_dignity)

            status = f" [{', '.join(status_parts)}]" if status_parts else ""
            lines.append(f"  {pname}: D9 {d9_sign}{status}")

        if vargottama:
            lines.append(f"  => Vargottama planets (strongest): {', '.join(vargottama)}")
        if pushkara:
            lines.append(f"  => Pushkara Navamsa planets (auspicious): {', '.join(pushkara)}")

    # Include DASHAMSA (D10) for career analysis
    d10_positions = chart_data.get("d10_positions", {})
    if not d10_positions and planets:
        try:
            from . import divisional_charts
            d10_positions = {}
            for pname, pdata in planets.items():
                if pname == "Lagna" or "longitude" not in pdata:
                    continue
                d10 = divisional_charts.compute_d10_dashamsa(pdata["longitude"])
                d10_positions[pname] = d10
        except ImportError:
            try:
                import divisional_charts
                d10_positions = {}
                for pname, pdata in planets.items():
                    if pname == "Lagna" or "longitude" not in pdata:
                        continue
                    d10 = divisional_charts.compute_d10_dashamsa(pdata["longitude"])
                    d10_positions[pname] = d10
            except ImportError:
                pass

    if d10_positions:
        lines.append("\n## DASHAMSA (D10) - CAREER & PROFESSION")
        lines.append("D10 reveals professional karma and career direction")
        for pname, d10data in d10_positions.items():
            d10_sign = d10data.get("d10_sign", "?")
            d10_lord = d10data.get("d10_lord", "?")
            lines.append(f"  {pname}: D10 {d10_sign} (lord: {d10_lord})")

    # Include GOCHARA (current transits) if requested
    if include_transits:
        moon_sign = planets.get("Moon", {}).get("sign", "")
        if moon_sign:
            gochara_module = None
            try:
                from . import gochara as gochara_module
            except ImportError:
                try:
                    import gochara as gochara_module
                except ImportError:
                    pass

            if gochara_module:
                try:
                    transit_positions = gochara_module.get_current_planetary_positions()
                    gochara_data = gochara_module.compute_gochara_from_moon(transit_positions, moon_sign)
                    sade_sati = gochara_module.compute_sade_sati(
                        transit_positions.get("Saturn", {}).get("sign", ""),
                        moon_sign
                    )

                    lines.append(f"\n## GOCHARA - CURRENT TRANSITS (AS OF TODAY)")
                    lines.append(f"Natal Moon in {moon_sign} - all transits judged FROM Moon sign")
                    lines.append("** USE ONLY THESE POSITIONS - DO NOT INVENT TRANSIT HOUSES **")

                    # Show actual transit sign positions first
                    lines.append("\nCurrent planetary positions:")
                    for planet in ["Jupiter", "Saturn", "Rahu", "Ketu"]:
                        if planet in transit_positions:
                            t = transit_positions[planet]
                            lines.append(f"  {planet} transiting: {t.get('sign')} {t.get('degree', 0):.1f}°")

                    # Then show house from Moon
                    lines.append(f"\nHouses from natal Moon ({moon_sign}):")
                    for planet in ["Jupiter", "Saturn", "Rahu", "Ketu"]:
                        if planet in gochara_data:
                            g = gochara_data[planet]
                            house = g.get("house_from_moon", 0)
                            result = g.get("result", "neutral")
                            effect = g.get("effect", "")
                            transit_sign = transit_positions.get(planet, {}).get("sign", "")
                            lines.append(f"  {planet} in {transit_sign} = {house}th house from Moon ({result})")
                            if effect:
                                lines.append(f"    Effect: {effect}")

                    if sade_sati.get("is_active"):
                        phase = sade_sati.get("phase", "")
                        lines.append(f"\n** SADE-SATI ACTIVE ({phase} phase) - major karmic period **")
                except Exception as e:
                    lines.append(f"\n## GOCHARA: Could not compute ({str(e)[:50]})")

    ad = chart_data.get("active_dasha", {})
    if ad:
        maha = ad.get("maha_dasha", "?")
        antar = ad.get("antar_dasha", "?")
        prat = ad.get("pratyantardasha", "?")
        maha_start = ad.get("start", "")
        maha_end = ad.get("end", "")
        antar_start = ad.get("antar_start", "")
        antar_end = ad.get("antar_end", "")
        prat_start = ad.get("prat_start", "")
        prat_end = ad.get("prat_end", "")
        full_period = ad.get("full_period", f"{maha}-{antar}-{prat}")
        antar_days = ad.get("antar_days_remaining", 0)
        prat_days = ad.get("prat_days_remaining", 0)

        lines.append(f"\n## ACTIVE DASHA PERIODS (CRITICAL FOR TIMING)")
        lines.append(f"Full Period: {full_period}")
        lines.append(f"")
        lines.append(f"Mahadasha: {maha} ({maha_start} to {maha_end})")
        lines.append(f"  => Theme: {DASHA_RESULTS_OVERVIEW.get(maha,'')[:100]}")
        lines.append(f"")
        lines.append(f"Antardasha: {antar} ({antar_start} to {antar_end})")
        lines.append(f"  => Days remaining in AD: {antar_days}")
        lines.append(f"  => Effect: {DASHA_RESULTS_OVERVIEW.get(antar,'')[:100]}")
        lines.append(f"")
        lines.append(f"Pratyantardasha: {prat} ({prat_start} to {prat_end})")
        lines.append(f"  => Days remaining in PAD: {prat_days}")
        lines.append(f"  => Trigger: {DASHA_RESULTS_OVERVIEW.get(prat,'')[:80]}")
        lines.append(f"")
        lines.append("PVR Three-Level Rule:")
        lines.append(f"  - {maha} MD sets overall theme/potential")
        lines.append(f"  - {antar} AD specifies the event type")
        lines.append(f"  - {prat} PAD is the precise trigger timing")
        lines.append(f"")
        lines.append(f"** TIMING NOTE: PAD ends {prat_end} ({prat_days} days), AD ends {antar_end} ({antar_days} days) **")
        lines.append(get_dasha_knowledge(maha))

    moon_data = planets.get("Moon", {})
    nakshatra = chart_data.get("moon_nakshatra", moon_data.get("nakshatra", ""))
    if nakshatra:
        nk = get_nakshatra_by_name(nakshatra)
        if nk:
            lines.append(f"\n## MOON NAKSHATRA: {nk['name']} (lord: {nk['lord']})")
            lines.append(f"  Span: {nk['span']} | Deity: {nk['deity']}")
            lines.append(f"  Keywords: {nk['keywords']}")

    yogas = chart_data.get("yogas", [])
    if yogas:
        lines.append("\n## ACTIVE YOGAS")
        for y in yogas:
            yname = y.get("name", "")
            lines.append(f"  {yname}: {y.get('description','')}")

    lines.append("\n## HOUSE SIGNIFICATIONS REFERENCE")
    for h in [1, 2, 4, 5, 7, 9, 10]:
        hs = HOUSE_SIGNIFICATIONS.get(h, {})
        lines.append(f"  H{h} ({hs.get('name','')}): {hs.get('matters','')[:80]}...")

    lines.append("\n## KNOWLEDGE BASE SOURCE: P.V.R. Narasimha Rao — Vedic Astrology: An Integrated Approach")

    # Enrich with Qdrant semantic search (8,500+ rules + 24K PDF chunks)
    try:
        from qdrant_rag import get_qdrant_rag
        rag = get_qdrant_rag()
        if rag.available:
            qdrant_context = rag.build_chart_context(chart_data, topics=["career", "marriage", "wealth", "health"])
            if qdrant_context:
                lines.append("\n## RAG KNOWLEDGE (from 186 classical texts & 8,500+ validated rules)")
                lines.append(qdrant_context)
    except Exception as e:
        pass  # Qdrant enrichment is optional, don't break if unavailable

    return "\n".join(lines)


def get_yoga_rules_for_lagna(lagna: str) -> str:
    """Return Dhana yoga rules specific to a lagna."""
    return DHANA_YOGAS_GENERAL + f"\nNote: For {lagna} lagna, analyze 5th/9th trine lords for wealth, 2nd/11th for accumulation."


def get_textbook_principles(topic: str) -> str:
    """Return relevant textbook principles for a given topic."""
    topic_lower = topic.lower()
    if "marriage" in topic_lower or "spouse" in topic_lower or "relationship" in topic_lower:
        return """
Vedic principles for marriage/relationships (from Narasimha Rao):
- 7th house from lagna: Marriage, life partner, business partners, sex
- 7th from Chandra lagna: Mind's view of partnership
- 7th from Navamsa lagna: Core qualities of spouse
- Venus (karaka of marriage for men); Jupiter (karaka for women)
- Dara Karaka (DK): Chara karaka showing the spouse
- Upapada (A12): Arudha pada of 12th house — spouse's public image
- Marriage typically occurs during dasas of 7th lord, Venus, or planets in/aspecting 7th
- Navamsa chart (D-9) is crucial for assessing marriage quality
"""
    if "career" in topic_lower or "profession" in topic_lower:
        return """
Vedic principles for career (from Narasimha Rao):
- 10th house from lagna: Karma, career, public reputation
- 10th from Chandra lagna: Mental approach to career
- 10th from Arudha lagna: Professional status visible to world
- Ghati Lagna (GL): Power and authority — promotions connected to GL
- Dasamsa (D-10): Detailed career analysis
- Saturn: Natural significator of livelihood and karma
- Sun: Government/authority careers; Mars: Military/technical; Mercury: Business/writing
- Amatya Karaka (AmK): Shows nature of career and advisors
- Raja yoga planets give career peaks in their dasas
"""
    if "wealth" in topic_lower or "money" in topic_lower or "finance" in topic_lower:
        return """
Vedic principles for wealth (from Narasimha Rao):
- 2nd house: Accumulated wealth, savings
- 11th house: Income, gains
- 5th and 9th lords: Primary givers of wealth (trine lords)
- Hora Lagna (HL): Wealth perspective
- Hora chart (D-2): Detailed wealth analysis
- Dhana yogas: Key combinations for wealth accumulation
- Jupiter in 2nd, 5th, 9th or 11th in good dignity → prosperity
- 8th house: Unearned wealth, inheritance, sudden gains
- Ketu/Rahu on 2nd/8th axis: Money arrives and departs unpredictably
"""
    if "health" in topic_lower or "disease" in topic_lower or "illness" in topic_lower:
        return """
Vedic principles for health (from Narasimha Rao):
- 6th house: Disease, enemies, accidents, injuries
- 8th house: Chronic illness, surgery, longevity
- 1st house (lagna): Physical body and constitution
- Lagna lord strength: Overall vitality
- Mars: Accidents, injuries, surgery, blood
- Saturn: Chronic diseases, bones, cold-related
- Rahu: Mysterious/unusual diseases
- Shashthamsa (D-6): Detailed health analysis
- Body parts by sign: Ar=head, Ta=face, Ge=chest, Cn=heart, Le=stomach, Vi=hip, Li=groins, Sc=genitals, Sg=thighs, Cp=knees, Aq=ankles, Pi=feet
"""
    if "spirituality" in topic_lower or "moksha" in topic_lower or "liberation" in topic_lower:
        return """
Vedic principles for spirituality (from Narasimha Rao):
- 12th house: Moksha, liberation, spiritual retreat, meditation
- 9th house: Dharma, religion, higher knowledge, divine grace
- 5th house: Devotion, mantras, poorvapunya (past-life merits)
- Ketu: Past-life karma, spiritual liberation, isolation
- Jupiter: Guru, dharma, wisdom
- 4th/8th/12th (moksha trikona): Liberation path
- Karakamsa lagna: 12th from it → moksha indication
- Ketu in 12th from Karakamsa → very conducive to moksha
- Drigdasa: Best dasa for analyzing spiritual progress
- Vimsamsa (D-20): Religious activities and spiritual matters
"""
    return f"Topic '{topic}': Apply house lordship analysis, planetary dignities, dasha timing, and relevant divisional charts."
