"""
Classical Jyotish Texts Knowledge Base

Contains excerpts and interpretations from:
- Brihat Parashara Hora Shastra (BPHS)
- Jataka Parijata
- Phaladeepika
- Saravali
- Uttara Kalamrita

Organized by topic for RAG retrieval.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class TextExcerpt:
    """An excerpt from a classical text."""
    id: str
    source: str
    chapter: str
    topic: str
    original_sanskrit: Optional[str]
    translation: str
    interpretation: str
    keywords: List[str]


# ============================================================================
# YOGA DEFINITIONS
# ============================================================================

YOGA_DEFINITIONS = [
    {
        "id": "yoga_gaja_kesari",
        "source": "BPHS",
        "chapter": "Yoga Adhyaya",
        "topic": "yoga",
        "name": "Gaja-Kesari Yoga",
        "original_sanskrit": None,
        "translation": "When Jupiter is in a Kendra (1, 4, 7, 10) from Moon, Gaja-Kesari Yoga is formed.",
        "interpretation": "This yoga bestows wisdom, learning, wealth, and fame. The native is eloquent, intelligent, and commands respect. The strength depends on Jupiter's dignity and aspects. If Jupiter is exalted or in own sign, results are magnified. If debilitated or combust, results are diminished.",
        "effects": [
            "Intelligence and wisdom",
            "Good reputation and fame",
            "Wealth through ethical means",
            "Respected in society",
            "Strong moral character"
        ],
        "keywords": ["jupiter", "moon", "kendra", "wisdom", "wealth", "fame"]
    },
    {
        "id": "yoga_raja",
        "source": "BPHS",
        "chapter": "Raja Yoga Adhyaya",
        "topic": "yoga",
        "name": "Raja Yoga",
        "translation": "When lords of Kendra and Trikona houses conjoin or mutually aspect, Raja Yoga is formed.",
        "interpretation": "Raja Yoga confers authority, leadership, and success in public life. The native rises to positions of power. The strength of this yoga depends on the planets involved, their dignities, and house placements. Multiple Raja Yogas compound the effect.",
        "effects": [
            "Authority and power",
            "Leadership positions",
            "Government favor",
            "Success in politics",
            "Public recognition"
        ],
        "keywords": ["kendra", "trikona", "authority", "power", "leadership", "government"]
    },
    {
        "id": "yoga_dhana",
        "source": "BPHS",
        "chapter": "Dhana Yoga Adhyaya",
        "topic": "yoga",
        "name": "Dhana Yoga",
        "translation": "When lords of 2nd and 11th houses are connected with lords of 5th and 9th, Dhana Yoga is formed.",
        "interpretation": "Dhana Yoga indicates wealth accumulation. The 2nd house governs accumulated wealth, 11th governs gains, 5th governs speculation and past merit, 9th governs fortune. Strong connections between these house lords create wealth yogas of varying strengths.",
        "effects": [
            "Wealth accumulation",
            "Financial gains",
            "Prosperity",
            "Inheritance possibilities",
            "Success in investments"
        ],
        "keywords": ["wealth", "money", "gains", "prosperity", "2nd house", "11th house"]
    },
    {
        "id": "yoga_budhaditya",
        "source": "BPHS",
        "chapter": "Yoga Adhyaya",
        "topic": "yoga",
        "name": "Budhaditya Yoga",
        "translation": "When Sun and Mercury conjoin, Budhaditya Yoga is formed.",
        "interpretation": "This yoga enhances intelligence, communication skills, and analytical abilities. The native excels in intellectual pursuits, writing, and oratory. Best results when Mercury is not combust (more than 14 degrees from Sun). Strong in houses 1, 4, 5, 7, 9, 10, 11.",
        "effects": [
            "Sharp intellect",
            "Excellent communication",
            "Success in education",
            "Writing abilities",
            "Analytical mind"
        ],
        "keywords": ["sun", "mercury", "intelligence", "communication", "education"]
    },
    {
        "id": "yoga_chandra_mangala",
        "source": "BPHS",
        "chapter": "Yoga Adhyaya",
        "topic": "yoga",
        "name": "Chandra-Mangala Yoga",
        "translation": "When Moon and Mars conjoin or are in mutual aspect, Chandra-Mangala Yoga is formed.",
        "interpretation": "This yoga creates a driven, ambitious personality with strong earning capacity. The native is courageous, energetic, and successful in business. Can indicate self-made wealth. Mars brings initiative, Moon brings public appeal.",
        "effects": [
            "Business acumen",
            "Self-made success",
            "Strong drive",
            "Earning capacity",
            "Courage and initiative"
        ],
        "keywords": ["moon", "mars", "business", "ambition", "earnings", "courage"]
    },
    {
        "id": "yoga_neechabhanga_raja",
        "source": "Phaladeepika",
        "chapter": "Neechabhanga",
        "topic": "yoga",
        "name": "Neechabhanga Raja Yoga",
        "translation": "When a debilitated planet's debilitation is cancelled and converted to strength, Neechabhanga Raja Yoga occurs.",
        "interpretation": "This powerful yoga occurs when: (1) The lord of the debilitation sign is in Kendra from Moon or Lagna, (2) The exaltation lord of the debilitated planet is in Kendra, (3) The debilitated planet is aspected by its exaltation lord. The native rises from humble beginnings to great heights.",
        "effects": [
            "Rise from adversity",
            "Transformation of weakness to strength",
            "Success after struggles",
            "Overcoming obstacles",
            "Ultimate triumph"
        ],
        "keywords": ["debilitation", "cancellation", "rise", "transformation", "struggle", "success"]
    },
    {
        "id": "yoga_viparita_raja",
        "source": "BPHS",
        "chapter": "Raja Yoga Adhyaya",
        "topic": "yoga",
        "name": "Viparita Raja Yoga",
        "translation": "When lords of 6th, 8th, or 12th houses are in 6th, 8th, or 12th, or when they conjoin, Viparita Raja Yoga is formed.",
        "interpretation": "This paradoxical yoga brings success through unconventional means. The native benefits from others' losses or rises during difficult times. Often seen in successful people who overcame great adversity or inherited from others' misfortunes.",
        "effects": [
            "Success through adversity",
            "Gains from enemies' losses",
            "Rise during difficult times",
            "Hidden strengths",
            "Unexpected elevation"
        ],
        "keywords": ["dusthana", "adversity", "unconventional", "enemies", "hidden", "rise"]
    },
    {
        "id": "yoga_pancha_mahapurusha_hamsa",
        "source": "BPHS",
        "chapter": "Pancha Mahapurusha",
        "topic": "yoga",
        "name": "Hamsa Yoga",
        "translation": "When Jupiter is in its own sign (Sagittarius/Pisces) or exaltation (Cancer) in a Kendra, Hamsa Yoga is formed.",
        "interpretation": "One of the five great person yogas. The native is learned, righteous, and commands respect. They excel in teaching, spirituality, and advisory roles. Physical characteristics include a well-proportioned body and dignified bearing.",
        "effects": [
            "Wisdom and learning",
            "Spiritual inclination",
            "Teaching abilities",
            "Righteous conduct",
            "Respected status"
        ],
        "keywords": ["jupiter", "kendra", "wisdom", "spiritual", "teaching", "dignity"]
    },
    {
        "id": "yoga_pancha_mahapurusha_malavya",
        "source": "BPHS",
        "chapter": "Pancha Mahapurusha",
        "topic": "yoga",
        "name": "Malavya Yoga",
        "translation": "When Venus is in its own sign (Taurus/Libra) or exaltation (Pisces) in a Kendra, Malavya Yoga is formed.",
        "interpretation": "One of the five great person yogas. The native enjoys luxuries, pleasures, and artistic pursuits. They are attractive, charismatic, and successful in creative fields. Strong inclination toward beauty, comfort, and relationships.",
        "effects": [
            "Artistic talents",
            "Physical beauty",
            "Material comforts",
            "Romantic success",
            "Creative abilities"
        ],
        "keywords": ["venus", "kendra", "beauty", "luxury", "art", "romance"]
    },
    {
        "id": "yoga_kala_sarpa",
        "source": "Modern",
        "chapter": "Nodal Yogas",
        "topic": "yoga",
        "name": "Kala Sarpa Yoga",
        "translation": "When all planets are hemmed between Rahu and Ketu, Kala Sarpa Yoga is formed.",
        "interpretation": "This yoga creates a life of intense experiences and karmic lessons. The native may face periodic challenges but also has potential for great achievements. The type of Kala Sarpa depends on which houses Rahu-Ketu occupy. Not universally negative; can indicate focused energy.",
        "effects": [
            "Intense life experiences",
            "Karmic challenges",
            "Periodic obstacles",
            "Deep transformation",
            "Focused energy"
        ],
        "keywords": ["rahu", "ketu", "nodes", "karma", "challenges", "transformation"]
    }
]

# ============================================================================
# NAKSHATRA DESCRIPTIONS
# ============================================================================

NAKSHATRA_DESCRIPTIONS = [
    {
        "id": "nakshatra_ashwini",
        "name": "Ashwini",
        "source": "BPHS",
        "topic": "nakshatra",
        "range": "0°00' - 13°20' Aries",
        "lord": "Ketu",
        "deity": "Ashwini Kumaras (Divine Physicians)",
        "symbol": "Horse's head",
        "translation": "Ashwini is the first nakshatra, ruled by Ketu and presided by the Ashwini Kumaras.",
        "interpretation": "Natives are quick, energetic, and have healing abilities. They are pioneers who initiate new ventures. Strong desire for speed and movement. Good for medical professions, sports, and adventure. Can be impulsive.",
        "characteristics": [
            "Quick thinking and action",
            "Healing abilities",
            "Pioneering spirit",
            "Physical vitality",
            "Love of speed and movement"
        ],
        "keywords": ["healing", "speed", "initiative", "pioneer", "vitality", "ketu"]
    },
    {
        "id": "nakshatra_bharani",
        "name": "Bharani",
        "source": "BPHS",
        "topic": "nakshatra",
        "range": "13°20' - 26°40' Aries",
        "lord": "Venus",
        "deity": "Yama (God of Death/Dharma)",
        "symbol": "Yoni (female reproductive organ)",
        "translation": "Bharani is the second nakshatra, ruled by Venus and presided by Yama.",
        "interpretation": "Natives have strong creative and transformative abilities. They understand life-death cycles. Can be extreme in nature - either very disciplined or indulgent. Good for creative arts, transformation work. Strong sense of duty and morality.",
        "characteristics": [
            "Creative power",
            "Understanding of transformation",
            "Strong sense of duty",
            "Extremes in behavior",
            "Nurturing capabilities"
        ],
        "keywords": ["venus", "transformation", "creation", "duty", "dharma", "extremes"]
    },
    {
        "id": "nakshatra_rohini",
        "name": "Rohini",
        "source": "BPHS",
        "topic": "nakshatra",
        "range": "10°00' - 23°20' Taurus",
        "lord": "Moon",
        "deity": "Brahma (Creator)",
        "symbol": "Ox cart, chariot",
        "translation": "Rohini is the fourth nakshatra, Moon's favorite, ruled by Moon itself.",
        "interpretation": "Natives are attractive, creative, and materially blessed. Strong artistic abilities and appreciation for beauty. Can be possessive and jealous. Excel in creative fields, agriculture, beauty industry. The most fertile and productive nakshatra.",
        "characteristics": [
            "Physical beauty",
            "Artistic talents",
            "Material abundance",
            "Creative expression",
            "Fertility and growth"
        ],
        "keywords": ["moon", "beauty", "creativity", "abundance", "fertility", "art"]
    },
    {
        "id": "nakshatra_pushya",
        "name": "Pushya",
        "source": "BPHS",
        "topic": "nakshatra",
        "range": "3°20' - 16°40' Cancer",
        "lord": "Saturn",
        "deity": "Brihaspati (Jupiter, preceptor of gods)",
        "symbol": "Cow's udder, lotus, arrow, circle",
        "translation": "Pushya is the eighth nakshatra, considered most auspicious for initiating activities.",
        "interpretation": "Natives are nurturing, supportive, and spiritually inclined. They excel in counseling, teaching, and caregiving. Saturn's rulership adds discipline to Cancer's nurturing. Known as the most auspicious nakshatra for beginning new ventures.",
        "characteristics": [
            "Nurturing nature",
            "Spiritual wisdom",
            "Teaching abilities",
            "Discipline with compassion",
            "Auspicious beginnings"
        ],
        "keywords": ["saturn", "nurturing", "spiritual", "auspicious", "counseling", "wisdom"]
    },
    {
        "id": "nakshatra_magha",
        "name": "Magha",
        "source": "BPHS",
        "topic": "nakshatra",
        "range": "0°00' - 13°20' Leo",
        "lord": "Ketu",
        "deity": "Pitris (Ancestors)",
        "symbol": "Royal throne, palanquin",
        "translation": "Magha is the tenth nakshatra, representing royal lineage and ancestral connections.",
        "interpretation": "Natives have leadership qualities and respect for tradition. They often come from notable families or create legacy. Strong connection to ancestors and heritage. Can be proud and authoritative. Excel in positions of authority and traditional roles.",
        "characteristics": [
            "Leadership qualities",
            "Ancestral connections",
            "Royal bearing",
            "Traditional values",
            "Legacy creation"
        ],
        "keywords": ["ketu", "ancestors", "royalty", "leadership", "tradition", "legacy"]
    },
    {
        "id": "nakshatra_chitra",
        "name": "Chitra",
        "source": "BPHS",
        "topic": "nakshatra",
        "range": "23°20' Virgo - 6°40' Libra",
        "lord": "Mars",
        "deity": "Vishvakarma (Divine Architect)",
        "symbol": "Bright jewel, pearl",
        "translation": "Chitra is the fourteenth nakshatra, associated with creativity and craftsmanship.",
        "interpretation": "Natives are creative, artistic, and have eye for beauty and design. They excel in architecture, fashion, and visual arts. Mars rulership adds drive to creative pursuits. Can be perfectionist and critical. Often physically attractive.",
        "characteristics": [
            "Artistic creativity",
            "Design abilities",
            "Physical attractiveness",
            "Perfectionist tendencies",
            "Craftsmanship"
        ],
        "keywords": ["mars", "creativity", "design", "beauty", "architecture", "craftsmanship"]
    }
]

# ============================================================================
# DASHA INTERPRETATIONS
# ============================================================================

DASHA_INTERPRETATIONS = [
    {
        "id": "dasha_sun",
        "source": "BPHS",
        "chapter": "Dasha Phala",
        "topic": "dasha",
        "planet": "Sun",
        "duration": "6 years",
        "translation": "Sun Mahadasha brings focus on authority, self-expression, and career.",
        "interpretation": "During Sun dasha, the native experiences increased focus on career, authority, and self-expression. Government dealings, father's matters, and health of heart/eyes become prominent. Results depend on Sun's placement, dignity, and aspects. Well-placed Sun brings recognition and leadership; afflicted Sun brings ego conflicts and health issues.",
        "positive_indications": [
            "Career advancement",
            "Government favor",
            "Leadership roles",
            "Recognition and fame",
            "Father's blessings"
        ],
        "challenging_indications": [
            "Ego conflicts",
            "Health issues (heart, eyes)",
            "Conflicts with authority",
            "Father's health concerns",
            "Excessive pride"
        ],
        "keywords": ["authority", "career", "father", "ego", "government", "recognition"]
    },
    {
        "id": "dasha_moon",
        "source": "BPHS",
        "chapter": "Dasha Phala",
        "topic": "dasha",
        "planet": "Moon",
        "duration": "10 years",
        "translation": "Moon Mahadasha brings focus on mind, emotions, mother, and public dealings.",
        "interpretation": "During Moon dasha, emotional life, mental peace, and public interactions become prominent. Mother's matters, home, comforts, and travel are highlighted. Well-placed Moon brings popularity, emotional fulfillment, and property gains. Afflicted Moon brings mental unrest, domestic issues, and emotional turbulence.",
        "positive_indications": [
            "Emotional fulfillment",
            "Popularity and public success",
            "Property gains",
            "Mother's blessings",
            "Mental peace"
        ],
        "challenging_indications": [
            "Mental unrest",
            "Emotional turbulence",
            "Domestic issues",
            "Mother's health concerns",
            "Fickleness"
        ],
        "keywords": ["mind", "emotions", "mother", "public", "home", "travel"]
    },
    {
        "id": "dasha_mars",
        "source": "BPHS",
        "chapter": "Dasha Phala",
        "topic": "dasha",
        "planet": "Mars",
        "duration": "7 years",
        "translation": "Mars Mahadasha brings focus on energy, courage, property, and siblings.",
        "interpretation": "During Mars dasha, physical energy, courage, and initiative are heightened. Property matters, siblings, and competitive activities become prominent. Well-placed Mars brings success in competition, property gains, and physical vitality. Afflicted Mars brings accidents, conflicts, surgery, and legal troubles.",
        "positive_indications": [
            "Physical vitality",
            "Property acquisition",
            "Success in competition",
            "Courage and initiative",
            "Sibling support"
        ],
        "challenging_indications": [
            "Accidents and injuries",
            "Conflicts and arguments",
            "Surgical interventions",
            "Legal troubles",
            "Anger issues"
        ],
        "keywords": ["energy", "property", "siblings", "courage", "competition", "accidents"]
    },
    {
        "id": "dasha_jupiter",
        "source": "BPHS",
        "chapter": "Dasha Phala",
        "topic": "dasha",
        "planet": "Jupiter",
        "duration": "16 years",
        "translation": "Jupiter Mahadasha brings focus on wisdom, children, fortune, and spiritual growth.",
        "interpretation": "During Jupiter dasha, wisdom, fortune, and expansion are emphasized. Children's matters, higher education, and spiritual pursuits become prominent. Well-placed Jupiter brings tremendous fortune, wise counsel, and spiritual growth. Afflicted Jupiter brings over-expansion, weight gain, liver issues, and false optimism.",
        "positive_indications": [
            "Fortune and luck",
            "Children's happiness",
            "Spiritual growth",
            "Higher education success",
            "Wisdom and guidance"
        ],
        "challenging_indications": [
            "Over-expansion",
            "Weight gain",
            "Liver issues",
            "False optimism",
            "Extravagance"
        ],
        "keywords": ["wisdom", "children", "fortune", "spiritual", "education", "expansion"]
    },
    {
        "id": "dasha_saturn",
        "source": "BPHS",
        "chapter": "Dasha Phala",
        "topic": "dasha",
        "planet": "Saturn",
        "duration": "19 years",
        "translation": "Saturn Mahadasha brings focus on discipline, karma, service, and long-term achievements.",
        "interpretation": "During Saturn dasha, hard work, discipline, and karmic lessons dominate. Career through persistent effort, service to others, and dealing with limitations become prominent. Well-placed Saturn brings lasting achievements and authority earned through merit. Afflicted Saturn brings delays, chronic issues, and heavy responsibilities.",
        "positive_indications": [
            "Lasting achievements",
            "Career through merit",
            "Discipline and structure",
            "Property and assets",
            "Wisdom through experience"
        ],
        "challenging_indications": [
            "Delays and obstacles",
            "Chronic health issues",
            "Heavy responsibilities",
            "Depression or pessimism",
            "Separations"
        ],
        "keywords": ["discipline", "karma", "delays", "career", "persistence", "responsibility"]
    }
]

# ============================================================================
# HOUSE SIGNIFICATIONS
# ============================================================================

HOUSE_SIGNIFICATIONS = [
    {
        "id": "house_1",
        "source": "BPHS",
        "topic": "houses",
        "house": 1,
        "name": "Lagna/Ascendant",
        "translation": "The first house represents self, body, personality, and beginnings.",
        "interpretation": "The first house (Tanu Bhava) signifies the native's physical body, appearance, personality, and overall life direction. It is the most important house as it colors all other houses. The Lagna lord's placement is crucial for overall life success.",
        "significations": [
            "Physical body and appearance",
            "Personality and temperament",
            "General health and vitality",
            "New beginnings",
            "Self-expression"
        ],
        "keywords": ["self", "body", "personality", "health", "beginnings"]
    },
    {
        "id": "house_7",
        "source": "BPHS",
        "topic": "houses",
        "house": 7,
        "name": "Yuvati Bhava",
        "translation": "The seventh house represents marriage, partnerships, and public dealings.",
        "interpretation": "The seventh house governs marriage, spouse, business partnerships, and all one-to-one relationships. It also represents foreign residence and the native's interaction with the public. The 7th lord and planets here indicate the nature of partnerships.",
        "significations": [
            "Marriage and spouse",
            "Business partnerships",
            "Public dealings",
            "Foreign residence",
            "Legal contracts"
        ],
        "keywords": ["marriage", "spouse", "partnership", "public", "foreign"]
    },
    {
        "id": "house_10",
        "source": "BPHS",
        "topic": "houses",
        "house": 10,
        "name": "Karma Bhava",
        "translation": "The tenth house represents career, status, authority, and public recognition.",
        "interpretation": "The tenth house governs career, profession, social status, and authority. It shows the native's karma in this life and their public image. The 10th lord and planets here indicate career direction and potential for fame.",
        "significations": [
            "Career and profession",
            "Social status",
            "Authority and power",
            "Public image",
            "Father's fortune"
        ],
        "keywords": ["career", "status", "authority", "profession", "fame"]
    }
]

# ============================================================================
# PLANETARY SIGNIFICATIONS
# ============================================================================

PLANET_SIGNIFICATIONS = [
    {
        "id": "planet_jupiter",
        "source": "BPHS",
        "topic": "planets",
        "planet": "Jupiter",
        "sanskrit": "Guru/Brihaspati",
        "translation": "Jupiter is the great benefic, representing wisdom, fortune, and expansion.",
        "interpretation": "Jupiter (Guru) is the significator of wisdom, wealth, children, fortune, and spirituality. A strong Jupiter blesses the native with good fortune, wise counsel, and spiritual inclination. It represents teachers, advisors, and religious figures.",
        "significations": [
            "Wisdom and knowledge",
            "Children and progeny",
            "Fortune and luck",
            "Spirituality and dharma",
            "Teachers and gurus"
        ],
        "body_parts": ["Liver", "Fat tissue", "Hips", "Arterial system"],
        "keywords": ["wisdom", "fortune", "children", "spiritual", "guru", "expansion"]
    },
    {
        "id": "planet_saturn",
        "source": "BPHS",
        "topic": "planets",
        "planet": "Saturn",
        "sanskrit": "Shani",
        "translation": "Saturn is the great taskmaster, representing discipline, karma, and longevity.",
        "interpretation": "Saturn (Shani) is the significator of discipline, hard work, karma, longevity, and service. A strong Saturn gives the native persistence, authority earned through merit, and long life. It represents servants, the elderly, and working class.",
        "significations": [
            "Discipline and structure",
            "Karma and lessons",
            "Longevity",
            "Service and labor",
            "Delays and obstacles"
        ],
        "body_parts": ["Bones", "Joints", "Teeth", "Knees", "Chronic conditions"],
        "keywords": ["discipline", "karma", "longevity", "delays", "service", "structure"]
    }
]


class ClassicalTextsKB:
    """
    Knowledge base of classical Jyotish texts.
    """

    def __init__(self):
        """Initialize with all texts."""
        self.yogas = {y["id"]: y for y in YOGA_DEFINITIONS}
        self.nakshatras = {n["id"]: n for n in NAKSHATRA_DESCRIPTIONS}
        self.dashas = {d["id"]: d for d in DASHA_INTERPRETATIONS}
        self.houses = {h["id"]: h for h in HOUSE_SIGNIFICATIONS}
        self.planets = {p["id"]: p for p in PLANET_SIGNIFICATIONS}

    def get_yoga(self, yoga_name: str) -> Optional[Dict]:
        """Get yoga definition by name."""
        for yoga in YOGA_DEFINITIONS:
            if yoga["name"].lower() == yoga_name.lower():
                return yoga
        return None

    def get_nakshatra(self, nakshatra_name: str) -> Optional[Dict]:
        """Get nakshatra description by name."""
        for nak in NAKSHATRA_DESCRIPTIONS:
            if nak["name"].lower() == nakshatra_name.lower():
                return nak
        return None

    def get_dasha_interpretation(self, planet: str) -> Optional[Dict]:
        """Get dasha interpretation for a planet."""
        for dasha in DASHA_INTERPRETATIONS:
            if dasha["planet"].lower() == planet.lower():
                return dasha
        return None

    def search_by_keyword(
        self,
        keyword: str,
        category: Optional[str] = None
    ) -> List[Dict]:
        """
        Search all texts by keyword.

        Args:
            keyword: Search term
            category: Optional filter (yoga, nakshatra, dasha, house, planet)

        Returns:
            List of matching documents
        """
        results = []
        keyword_lower = keyword.lower()

        collections = []
        if category:
            if category == "yoga":
                collections = [YOGA_DEFINITIONS]
            elif category == "nakshatra":
                collections = [NAKSHATRA_DESCRIPTIONS]
            elif category == "dasha":
                collections = [DASHA_INTERPRETATIONS]
            elif category == "house":
                collections = [HOUSE_SIGNIFICATIONS]
            elif category == "planet":
                collections = [PLANET_SIGNIFICATIONS]
        else:
            collections = [
                YOGA_DEFINITIONS,
                NAKSHATRA_DESCRIPTIONS,
                DASHA_INTERPRETATIONS,
                HOUSE_SIGNIFICATIONS,
                PLANET_SIGNIFICATIONS
            ]

        for collection in collections:
            for item in collection:
                # Check keywords
                keywords = item.get("keywords", [])
                if keyword_lower in [k.lower() for k in keywords]:
                    results.append(item)
                    continue

                # Check interpretation
                interpretation = item.get("interpretation", "").lower()
                if keyword_lower in interpretation:
                    results.append(item)
                    continue

                # Check name/planet
                name = item.get("name", item.get("planet", "")).lower()
                if keyword_lower in name:
                    results.append(item)

        return results

    def get_all_documents(self) -> List[Dict]:
        """Get all documents for indexing."""
        all_docs = []

        for yoga in YOGA_DEFINITIONS:
            all_docs.append({
                "content": f"{yoga['name']}: {yoga['interpretation']}",
                "source": f"BPHS - {yoga['name']}",
                "metadata": {"type": "yoga", "id": yoga["id"]}
            })

        for nak in NAKSHATRA_DESCRIPTIONS:
            all_docs.append({
                "content": f"{nak['name']}: {nak['interpretation']}",
                "source": f"BPHS - {nak['name']}",
                "metadata": {"type": "nakshatra", "id": nak["id"]}
            })

        for dasha in DASHA_INTERPRETATIONS:
            all_docs.append({
                "content": f"{dasha['planet']} Dasha: {dasha['interpretation']}",
                "source": f"BPHS - {dasha['planet']} Dasha",
                "metadata": {"type": "dasha", "id": dasha["id"]}
            })

        for house in HOUSE_SIGNIFICATIONS:
            all_docs.append({
                "content": f"House {house['house']}: {house['interpretation']}",
                "source": f"BPHS - House {house['house']}",
                "metadata": {"type": "house", "id": house["id"]}
            })

        for planet in PLANET_SIGNIFICATIONS:
            all_docs.append({
                "content": f"{planet['planet']}: {planet['interpretation']}",
                "source": f"BPHS - {planet['planet']}",
                "metadata": {"type": "planet", "id": planet["id"]}
            })

        return all_docs


def get_classical_texts_kb() -> ClassicalTextsKB:
    """Get classical texts knowledge base instance."""
    return ClassicalTextsKB()


def search_classical_texts(
    query: str,
    category: Optional[str] = None
) -> List[Dict]:
    """
    Search classical texts.

    Args:
        query: Search query
        category: Optional category filter

    Returns:
        List of matching texts
    """
    kb = ClassicalTextsKB()
    return kb.search_by_keyword(query, category)
