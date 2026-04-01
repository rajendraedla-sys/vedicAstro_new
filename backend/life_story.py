"""
Life Story Generator
====================

Transforms birth chart data into personalized life narratives.
Each dasha period becomes a "chapter" in the user's life story.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, date
import json

# Planetary significations for narrative generation
PLANET_THEMES = {
    "Sun": {
        "keywords": ["authority", "father", "government", "leadership", "ego", "health", "soul"],
        "life_areas": ["career recognition", "relationship with father", "self-confidence", "vitality"],
        "positive": "shine, lead, gain recognition, connect with authority figures",
        "challenging": "ego conflicts, health issues (heart/eyes), father troubles",
        "story_arc": "finding your inner light and authority"
    },
    "Moon": {
        "keywords": ["mother", "emotions", "mind", "home", "travel", "public", "nurturing"],
        "life_areas": ["emotional wellbeing", "home life", "mother relationship", "mental peace"],
        "positive": "emotional fulfillment, travel, public success, property gains",
        "challenging": "mental stress, mother's health, frequent changes, emotional turbulence",
        "story_arc": "nurturing yourself and others, finding emotional home"
    },
    "Mars": {
        "keywords": ["energy", "courage", "brothers", "property", "competition", "surgery", "accidents"],
        "life_areas": ["property matters", "sibling relations", "physical energy", "conflicts"],
        "positive": "courage, property gains, victory over enemies, technical skills",
        "challenging": "accidents, surgeries, conflicts, anger issues, blood disorders",
        "story_arc": "channeling warrior energy productively"
    },
    "Mercury": {
        "keywords": ["communication", "intelligence", "business", "education", "siblings", "nervous system"],
        "life_areas": ["education", "communication skills", "business acumen", "mental agility"],
        "positive": "learning, writing, business success, clever solutions, good speech",
        "challenging": "nervous disorders, skin issues, indecision, scattered focus",
        "story_arc": "developing wisdom through learning and expression"
    },
    "Jupiter": {
        "keywords": ["wisdom", "children", "guru", "fortune", "expansion", "dharma", "wealth"],
        "life_areas": ["children", "higher education", "spiritual growth", "wealth accumulation"],
        "positive": "luck, children, wisdom, wealth growth, spiritual progress, good teachers",
        "challenging": "over-expansion, weight gain, liver issues, false gurus",
        "story_arc": "expanding through wisdom and faith"
    },
    "Venus": {
        "keywords": ["love", "marriage", "luxury", "arts", "beauty", "vehicles", "comfort"],
        "life_areas": ["marriage/relationships", "artistic pursuits", "material comforts", "pleasures"],
        "positive": "love, marriage, luxury, artistic success, beautiful possessions",
        "challenging": "relationship troubles, over-indulgence, reproductive issues",
        "story_arc": "learning to love and be loved, appreciating beauty"
    },
    "Saturn": {
        "keywords": ["karma", "discipline", "delays", "chronic", "servants", "hard work", "longevity"],
        "life_areas": ["career foundations", "karmic lessons", "discipline development", "long-term goals"],
        "positive": "lasting success through hard work, discipline, property gains",
        "challenging": "delays, chronic health issues, depression, loneliness, obstacles",
        "story_arc": "building lasting foundations through perseverance"
    },
    "Rahu": {
        "keywords": ["obsession", "foreign", "technology", "unconventional", "illusion", "sudden"],
        "life_areas": ["foreign connections", "technology", "unconventional paths", "material desires"],
        "positive": "sudden gains, foreign opportunities, tech success, fame",
        "challenging": "confusion, deception, addiction, health mysteries, scandals",
        "story_arc": "breaking boundaries and exploring the unknown"
    },
    "Ketu": {
        "keywords": ["spirituality", "detachment", "past life", "liberation", "loss", "intuition"],
        "life_areas": ["spiritual growth", "letting go", "intuitive abilities", "past life karma"],
        "positive": "spiritual awakening, intuition, liberation from attachments",
        "challenging": "losses, confusion, accidents, mysterious illnesses",
        "story_arc": "releasing the past and finding spiritual truth"
    }
}

# Dasha durations
DASHA_YEARS = {
    "Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
    "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17
}

DASHA_SEQUENCE = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]

# House significations
HOUSE_MEANINGS = {
    1: "self, body, personality, beginnings",
    2: "wealth, family, speech, food",
    3: "courage, siblings, short travels, skills",
    4: "mother, home, vehicles, emotions, education",
    5: "children, intelligence, creativity, romance",
    6: "enemies, diseases, debts, service",
    7: "marriage, partnerships, business, others",
    8: "transformation, death, inheritance, mysteries",
    9: "father, fortune, higher learning, dharma",
    10: "career, status, authority, public life",
    11: "gains, friends, wishes fulfilled, income",
    12: "losses, foreign lands, spirituality, liberation"
}


def generate_cosmic_identity(chart_data: Dict) -> Dict:
    """Generate the hero section - user's cosmic identity."""

    lagna = chart_data.get("lagna", "Aries")
    moon_sign = chart_data.get("moon_sign", "")
    sun_sign = chart_data.get("sun_sign", "")

    # Lagna descriptions
    lagna_traits = {
        "Aries": {"element": "Fire", "traits": ["Pioneering", "Courageous", "Impulsive", "Leader"], "theme": "blazing new trails and taking initiative"},
        "Taurus": {"element": "Earth", "traits": ["Stable", "Sensual", "Patient", "Resourceful"], "theme": "building lasting security and comfort"},
        "Gemini": {"element": "Air", "traits": ["Curious", "Adaptable", "Communicative", "Witty"], "theme": "learning, connecting, and sharing ideas"},
        "Cancer": {"element": "Water", "traits": ["Nurturing", "Protective", "Emotional", "Intuitive"], "theme": "creating emotional security and caring for others"},
        "Leo": {"element": "Fire", "traits": ["Confident", "Creative", "Generous", "Dramatic"], "theme": "expressing your unique light and leading others"},
        "Virgo": {"element": "Earth", "traits": ["Analytical", "Helpful", "Perfectionist", "Practical"], "theme": "serving others through skill and attention to detail"},
        "Libra": {"element": "Air", "traits": ["Balanced", "Diplomatic", "Artistic", "Partnership-oriented"], "theme": "creating harmony and beauty in relationships"},
        "Scorpio": {"element": "Water", "traits": ["Intense", "Transformative", "Mysterious", "Powerful"], "theme": "deep transformation and uncovering hidden truths"},
        "Sagittarius": {"element": "Fire", "traits": ["Philosophical", "Adventurous", "Optimistic", "Free-spirited"], "theme": "seeking wisdom through exploration and higher learning"},
        "Capricorn": {"element": "Earth", "traits": ["Ambitious", "Disciplined", "Practical", "Authoritative"], "theme": "climbing toward achievement through persistent effort"},
        "Aquarius": {"element": "Air", "traits": ["Innovative", "Humanitarian", "Independent", "Visionary"], "theme": "revolutionizing systems for collective benefit"},
        "Pisces": {"element": "Water", "traits": ["Compassionate", "Imaginative", "Spiritual", "Sensitive"], "theme": "dissolving boundaries through love and spirituality"}
    }

    lagna_info = lagna_traits.get(lagna, lagna_traits["Aries"])

    # Generate identity narrative
    identity = {
        "lagna": lagna,
        "moon_sign": moon_sign,
        "sun_sign": sun_sign,
        "element": lagna_info["element"],
        "core_traits": lagna_info["traits"],
        "life_theme": lagna_info["theme"],
        "narrative": f"You are a {lagna} soul - {lagna_info['element'].lower()} energy shapes your approach to life. Your journey is about {lagna_info['theme']}.",
        "moon_influence": f"With Moon in {moon_sign}, your emotional nature is {_get_moon_description(moon_sign)}." if moon_sign else "",
        "sun_influence": f"Sun in {sun_sign} gives your core self {_get_sun_description(sun_sign)}." if sun_sign else ""
    }

    return identity


def _get_moon_description(moon_sign: str) -> str:
    """Get emotional description based on Moon sign."""
    descriptions = {
        "Aries": "fiery and impulsive - you feel quickly and act on emotions",
        "Taurus": "steady and comfort-seeking - you need stability to feel safe",
        "Gemini": "curious and changeable - your emotions follow your thoughts",
        "Cancer": "deeply nurturing - you feel everything intensely and remember always",
        "Leo": "dramatic and warm - you need to be seen and appreciated",
        "Virgo": "analytical about feelings - you process emotions through logic",
        "Libra": "harmony-seeking - conflict disturbs your emotional peace",
        "Scorpio": "intensely deep - you feel with transformative power",
        "Sagittarius": "optimistic and freedom-loving - you bounce back quickly",
        "Capricorn": "controlled and reserved - you don't show emotions easily",
        "Aquarius": "detached yet humanitarian - you feel for causes more than individuals",
        "Pisces": "boundlessly empathic - you absorb everyone's emotions"
    }
    return descriptions.get(moon_sign, "unique and complex")


def _get_sun_description(sun_sign: str) -> str:
    """Get core self description based on Sun sign."""
    descriptions = {
        "Aries": "a warrior's courage and pioneering spirit",
        "Taurus": "steadfast determination and appreciation for beauty",
        "Gemini": "quick wit and endless curiosity",
        "Cancer": "protective instincts and emotional depth",
        "Leo": "creative confidence and natural leadership",
        "Virgo": "analytical precision and desire to serve",
        "Libra": "diplomatic grace and love of harmony",
        "Scorpio": "penetrating insight and transformative power",
        "Sagittarius": "philosophical wisdom and adventurous optimism",
        "Capricorn": "ambitious discipline and practical authority",
        "Aquarius": "innovative vision and humanitarian ideals",
        "Pisces": "compassionate imagination and spiritual sensitivity"
    }
    return descriptions.get(sun_sign, "unique qualities")


def generate_dasha_chapters(chart_data: Dict, birth_year: int) -> List[Dict]:
    """Generate life chapters based on dasha periods."""

    current_year = datetime.now().year
    active_dasha = chart_data.get("active_dasha", {})
    current_lord = active_dasha.get("maha_dasha", "Saturn")

    # Find position in dasha sequence
    try:
        current_idx = DASHA_SEQUENCE.index(current_lord)
    except ValueError:
        current_idx = 6  # Default to Saturn

    # Parse current dasha timing
    current_start_str = active_dasha.get("start", f"{current_year - 5}-01")
    current_start_year = int(current_start_str.split("-")[0]) if current_start_str else current_year - 5

    chapters = []

    # Calculate past dashas (up to 3)
    prev_end = current_start_year
    past_chapters = []
    for i in range(1, 4):
        prev_idx = (current_idx - i + 9) % 9
        prev_lord = DASHA_SEQUENCE[prev_idx]
        prev_years = DASHA_YEARS[prev_lord]
        prev_start = prev_end - prev_years

        if prev_start >= birth_year:
            past_chapters.insert(0, _generate_chapter(prev_lord, prev_start, prev_end, "past", chart_data))
        prev_end = prev_start

    chapters.extend(past_chapters)

    # Current dasha
    current_end = current_start_year + DASHA_YEARS[current_lord]
    chapters.append(_generate_chapter(current_lord, current_start_year, current_end, "current", chart_data))

    # Future dashas (up to 2)
    next_start = current_end
    for i in range(1, 3):
        next_idx = (current_idx + i) % 9
        next_lord = DASHA_SEQUENCE[next_idx]
        next_years = DASHA_YEARS[next_lord]
        next_end = next_start + next_years

        if next_start <= current_year + 30:  # Only show next 30 years
            chapters.append(_generate_chapter(next_lord, next_start, next_end, "future", chart_data))
        next_start = next_end

    return chapters


def _generate_chapter(lord: str, start_year: int, end_year: int, status: str, chart_data: Dict) -> Dict:
    """Generate a single dasha chapter."""

    planet_info = PLANET_THEMES.get(lord, PLANET_THEMES["Saturn"])
    years = DASHA_YEARS[lord]

    # Generate chapter title and summary
    titles = {
        "Sun": "Time to Shine",
        "Moon": "Waves of Change",
        "Mars": "Warrior's Path",
        "Mercury": "Mind in Motion",
        "Jupiter": "Expansion & Blessings",
        "Venus": "Love & Beauty",
        "Saturn": "Building Foundations",
        "Rahu": "Breaking Boundaries",
        "Ketu": "Spiritual Awakening"
    }

    chapter = {
        "lord": lord,
        "title": titles.get(lord, f"{lord} Period"),
        "start_year": start_year,
        "end_year": end_year,
        "duration_years": years,
        "status": status,  # past, current, future
        "story_arc": planet_info["story_arc"],
        "summary": _generate_chapter_summary(lord, status, planet_info),
        "life_areas": planet_info["life_areas"],
        "positive_potential": planet_info["positive"],
        "challenges": planet_info["challenging"],
        "keywords": planet_info["keywords"]
    }

    return chapter


def _generate_chapter_summary(lord: str, status: str, planet_info: Dict) -> str:
    """Generate narrative summary for a dasha chapter."""

    if status == "past":
        return f"During this {lord} period, you experienced themes of {planet_info['story_arc']}. Key areas of focus were {', '.join(planet_info['life_areas'][:2])}."
    elif status == "current":
        return f"You are currently in your {lord} chapter - a time for {planet_info['story_arc']}. This period activates {', '.join(planet_info['life_areas'][:2])}. {planet_info['positive'].capitalize()} are highlighted."
    else:
        return f"Your upcoming {lord} period will bring focus on {planet_info['story_arc']}. Prepare for themes around {', '.join(planet_info['life_areas'][:2])}."


def generate_current_period_analysis(chart_data: Dict) -> Dict:
    """Generate detailed analysis of current dasha and antardasha."""

    active_dasha = chart_data.get("active_dasha", {})
    maha_lord = active_dasha.get("maha_dasha", "Saturn")
    antar_lord = active_dasha.get("antar_dasha", "Mercury")

    maha_info = PLANET_THEMES.get(maha_lord, PLANET_THEMES["Saturn"])
    antar_info = PLANET_THEMES.get(antar_lord, PLANET_THEMES["Mercury"])

    # Generate combined analysis
    analysis = {
        "mahadasha": {
            "lord": maha_lord,
            "theme": maha_info["story_arc"],
            "narrative": f"The {maha_lord} Mahadasha ({DASHA_YEARS[maha_lord]} years) sets the overall theme of your current life chapter: {maha_info['story_arc']}. This planetary energy colors all your experiences."
        },
        "antardasha": {
            "lord": antar_lord,
            "theme": antar_info["story_arc"],
            "start": active_dasha.get("antar_start", ""),
            "end": active_dasha.get("antar_end", ""),
            "narrative": f"Within this larger cycle, {antar_lord} sub-period brings a focus on {antar_info['story_arc']}. The combination of {maha_lord}-{antar_lord} creates themes of {_get_combined_theme(maha_lord, antar_lord)}."
        },
        "combined_predictions": _generate_combined_predictions(maha_lord, antar_lord, maha_info, antar_info),
        "monthly_focus": _generate_monthly_focus(maha_lord, antar_lord),
        "remedies": _generate_remedies(maha_lord, antar_lord)
    }

    return analysis


def _get_combined_theme(maha: str, antar: str) -> str:
    """Get combined theme for mahadasha-antardasha combination."""

    # Simplified combination themes
    combinations = {
        ("Sun", "Moon"): "balancing authority with emotional sensitivity",
        ("Sun", "Mars"): "courageous action and leadership",
        ("Moon", "Venus"): "emotional fulfillment through love and beauty",
        ("Saturn", "Mercury"): "disciplined learning and structured communication",
        ("Jupiter", "Venus"): "abundance in relationships and wisdom",
        ("Rahu", "Ketu"): "intense karmic transformation",
    }

    key = (maha, antar)
    reverse_key = (antar, maha)

    if key in combinations:
        return combinations[key]
    elif reverse_key in combinations:
        return combinations[reverse_key]
    else:
        return f"blending {maha}'s energy with {antar}'s influence"


def _generate_combined_predictions(maha: str, antar: str, maha_info: Dict, antar_info: Dict) -> Dict:
    """Generate predictions for the combined dasha period."""

    return {
        "career": {
            "score": 70,
            "trend": "stable",
            "prediction": f"With {maha} influencing career and {antar} adding its flavor, expect {_career_prediction(maha, antar)}."
        },
        "relationships": {
            "score": 65,
            "trend": "developing",
            "prediction": f"Relationships during {maha}-{antar} period focus on {_relationship_prediction(maha, antar)}."
        },
        "health": {
            "score": 60,
            "trend": "caution",
            "prediction": f"Health areas to watch: {maha_info['challenging'].split(',')[0]} and {antar_info['challenging'].split(',')[0]}."
        },
        "wealth": {
            "score": 68,
            "trend": "growing",
            "prediction": f"Financial matters show {_wealth_prediction(maha, antar)}."
        }
    }


def _career_prediction(maha: str, antar: str) -> str:
    """Generate career prediction based on dasha lords."""
    predictions = {
        "Sun": "recognition and leadership opportunities",
        "Moon": "public-facing roles and emotional intelligence at work",
        "Mars": "competitive environments and technical challenges",
        "Mercury": "communication roles and business dealings",
        "Jupiter": "teaching, consulting, or wisdom-based work",
        "Venus": "creative industries and partnership opportunities",
        "Saturn": "slow but steady progress through hard work",
        "Rahu": "unconventional paths and sudden changes",
        "Ketu": "spiritual vocations or behind-the-scenes work"
    }
    return f"{predictions.get(maha, 'steady progress')} with {predictions.get(antar, 'supportive influences')}"


def _relationship_prediction(maha: str, antar: str) -> str:
    """Generate relationship prediction."""
    if maha == "Venus" or antar == "Venus":
        return "love, romance, and deepening bonds"
    elif maha == "Saturn" or antar == "Saturn":
        return "karmic relationships and lessons in commitment"
    elif maha == "Moon" or antar == "Moon":
        return "emotional connections and family matters"
    else:
        return "evolving dynamics and new connections"


def _wealth_prediction(maha: str, antar: str) -> str:
    """Generate wealth prediction."""
    if maha in ["Jupiter", "Venus"] or antar in ["Jupiter", "Venus"]:
        return "growth potential and fortunate opportunities"
    elif maha == "Saturn" or antar == "Saturn":
        return "slow accumulation through discipline and patience"
    elif maha == "Rahu" or antar == "Rahu":
        return "sudden gains possible but also unexpected expenses"
    else:
        return "steady flow with moderate growth"


def _generate_monthly_focus(maha: str, antar: str) -> str:
    """Generate monthly focus based on current period."""
    current_month = datetime.now().strftime("%B %Y")
    return f"This month ({current_month}), focus on {PLANET_THEMES.get(antar, {}).get('life_areas', ['general wellbeing'])[0]}. The {maha}-{antar} energy peaks around the middle of the month."


def _generate_remedies(maha: str, antar: str) -> List[str]:
    """Generate remedies for current dasha period."""

    remedies = {
        "Sun": ["Wake up at sunrise", "Offer water to Sun", "Wear ruby or red garnet", "Sunday fasting or charity"],
        "Moon": ["Keep a water body plant at home", "Wear pearl or moonstone", "Monday fasting", "Spend time near water"],
        "Mars": ["Practice physical exercise", "Wear red coral", "Tuesday fasting", "Recite Hanuman Chalisa"],
        "Mercury": ["Read and learn daily", "Wear emerald", "Wednesday fasting", "Practice mindfulness"],
        "Jupiter": ["Respect teachers and elders", "Wear yellow sapphire", "Thursday fasting", "Study scriptures"],
        "Venus": ["Appreciate art and beauty", "Wear diamond or opal", "Friday fasting", "Practice gratitude"],
        "Saturn": ["Work hard without shortcuts", "Wear blue sapphire carefully", "Saturday fasting", "Help the elderly"],
        "Rahu": ["Avoid deception", "Wear hessonite", "Donate to charities", "Practice meditation"],
        "Ketu": ["Practice detachment", "Wear cat's eye", "Pursue spiritual practices", "Let go of attachments"]
    }

    maha_remedies = remedies.get(maha, [])[:2]
    antar_remedies = remedies.get(antar, [])[:1]

    return maha_remedies + antar_remedies


def generate_life_story(chart_data: Dict, birth_year: int = 1990) -> Dict:
    """Generate complete life story from chart data."""

    return {
        "identity": generate_cosmic_identity(chart_data),
        "chapters": generate_dasha_chapters(chart_data, birth_year),
        "current_analysis": generate_current_period_analysis(chart_data),
        "generated_at": datetime.now().isoformat()
    }
