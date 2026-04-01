"""
Jaimini Karakas Computation Module

Implements Chara (moveable) Karakas based on planetary degrees.
The planet with the highest degree becomes Atmakaraka (AK),
and others follow in descending order.
"""

from typing import Dict, List, Tuple, Optional

# Karaka names and their meanings
KARAKA_DEFINITIONS = {
    "atmakaraka": {
        "abbreviation": "AK",
        "meaning": "Soul, self, life purpose",
        "signifies": "The soul's primary karmic lesson in this life"
    },
    "amatyakaraka": {
        "abbreviation": "AmK",
        "meaning": "Career, advisor, profession quality",
        "signifies": "The nature of one's career and professional guidance"
    },
    "bhratrikaraka": {
        "abbreviation": "BK",
        "meaning": "Siblings, courage, initiatives",
        "signifies": "Relationship with siblings and one's courage"
    },
    "matrikaraka": {
        "abbreviation": "MK",
        "meaning": "Mother, nurturing, emotions",
        "signifies": "Relationship with mother and emotional nature"
    },
    "pitrikaraka": {
        "abbreviation": "PiK",
        "meaning": "Father, authority, dharma",
        "signifies": "Relationship with father and sense of duty"
    },
    "putrakaraka": {
        "abbreviation": "PuK",
        "meaning": "Children, creativity, intelligence",
        "signifies": "Relationship with children and creative expression"
    },
    "gnatikaraka": {
        "abbreviation": "GK",
        "meaning": "Competitors, diseases, obstacles",
        "signifies": "Nature of competition and health challenges"
    },
    "darakaraka": {
        "abbreviation": "DK",
        "meaning": "Spouse, partnerships, desires",
        "signifies": "Nature of spouse and partnership dynamics"
    }
}

# Atmakaraka life lessons by planet
ATMAKARAKA_LESSONS = {
    "Sun": {
        "lesson": "Learning humility, ego dissolution, then becoming true authority",
        "theme": "The soul learns through positions of power and the proper use of authority",
        "challenge": "Overcoming pride and learning that true power comes from serving others",
        "growth": "Moving from ego-driven leadership to dharmic authority"
    },
    "Moon": {
        "lesson": "Emotional balance, family karma, nurturing without attachment",
        "theme": "The soul learns through emotional experiences and family relationships",
        "challenge": "Managing emotional volatility and attachment to comfort",
        "growth": "Developing inner peace independent of external circumstances"
    },
    "Mars": {
        "lesson": "Controlling aggression, courage without violence, discipline",
        "theme": "The soul learns through conflict, competition, and physical challenges",
        "challenge": "Channeling energy constructively, avoiding destructive anger",
        "growth": "Becoming a warrior for dharma, protecting the weak"
    },
    "Mercury": {
        "lesson": "Communication clarity, intellectual honesty, service through skill",
        "theme": "The soul learns through analysis, communication, and trade",
        "challenge": "Overcoming superficiality and scattered thinking",
        "growth": "Using intelligence for higher purposes, becoming a skilled teacher"
    },
    "Jupiter": {
        "lesson": "Expansion with wisdom, generosity without expectation",
        "theme": "The soul learns through teaching, religion, and moral development",
        "challenge": "Avoiding over-expansion, false optimism, or religious dogma",
        "growth": "Becoming a true guru who guides without ego"
    },
    "Venus": {
        "lesson": "Relationship balance, desire management, aesthetic refinement",
        "theme": "The soul learns through love, beauty, and sensory experiences",
        "challenge": "Transcending attachment to pleasure and luxury",
        "growth": "Understanding divine love through human relationships"
    },
    "Saturn": {
        "lesson": "Patience, hard work, accepting delays, karmic debts",
        "theme": "The soul learns through restriction, responsibility, and time",
        "challenge": "Overcoming fear, pessimism, and resistance to growth",
        "growth": "Understanding that lasting success comes through sustained effort"
    },
    "Rahu": {
        "lesson": "Obsession transcendence, material achievement through unconventional means",
        "theme": "The soul learns through intense worldly desires and foreign influences",
        "challenge": "Avoiding deception, obsession, and taking shortcuts",
        "growth": "Using material success as a stepping stone to spiritual growth"
    },
    "Ketu": {
        "lesson": "Detachment, liberation, accessing past-life mastery",
        "theme": "The soul learns through letting go and spiritual surrender",
        "challenge": "Avoiding confusion, escapism, and inability to engage with world",
        "growth": "Integrating spiritual wisdom into practical life"
    }
}

# Spouse qualities based on Darakaraka planet
DARAKARAKA_SPOUSE = {
    "Sun": {
        "nature": "Authoritative, proud, dignified, may be in government or leadership",
        "appearance": "Commanding presence, good bone structure, radiant",
        "relationship": "Partner seeks recognition, may have ego clashes, father figure quality"
    },
    "Moon": {
        "nature": "Emotional, caring, intuitive, connected to home and family",
        "appearance": "Soft features, expressive eyes, pleasant demeanor",
        "relationship": "Nurturing partner, emotional connection important, may be moody"
    },
    "Mars": {
        "nature": "Energetic, assertive, passionate, possibly in technical or military field",
        "appearance": "Athletic, strong features, active",
        "relationship": "Dynamic relationship, potential for conflict, passionate connection"
    },
    "Mercury": {
        "nature": "Intellectual, communicative, youthful, skilled with hands or words",
        "appearance": "Youthful look, expressive, medium build",
        "relationship": "Mental connection important, partner is friend, good communication"
    },
    "Jupiter": {
        "nature": "Wise, generous, philosophical, possibly teacher or counselor",
        "appearance": "Well-built, dignified, pleasant expression",
        "relationship": "Supportive partner, brings growth and expansion, may be religious"
    },
    "Venus": {
        "nature": "Artistic, romantic, beauty-conscious, refined tastes",
        "appearance": "Attractive, well-groomed, aesthetic sense",
        "relationship": "Harmonious partnership, focus on beauty and pleasure, romantic"
    },
    "Saturn": {
        "nature": "Mature, disciplined, responsible, possibly older or serious",
        "appearance": "Mature look, structured features, thin or tall",
        "relationship": "Karmic partnership, lessons through relationship, delays possible"
    },
    "Rahu": {
        "nature": "Unconventional, foreign influence, ambitious, different background",
        "appearance": "Unusual or striking features, magnetic",
        "relationship": "Intense attraction, unconventional partnership, cross-cultural possible"
    },
    "Ketu": {
        "nature": "Spiritual, detached, intuitive, possibly past-life connection",
        "appearance": "Otherworldly quality, thin, spiritual bearing",
        "relationship": "Karmic connection, spiritual partnership, detachment themes"
    }
}

# Career indicators based on Amatyakaraka planet
AMATYAKARAKA_CAREER = {
    "Sun": "Leadership, government, administration, politics, management",
    "Moon": "Public service, healthcare, hospitality, real estate, psychology",
    "Mars": "Engineering, military, sports, surgery, real estate development",
    "Mercury": "Communication, writing, trade, accounting, teaching, IT",
    "Jupiter": "Education, law, finance, consulting, religious work, publishing",
    "Venus": "Arts, entertainment, luxury goods, fashion, hospitality, diplomacy",
    "Saturn": "Mining, construction, labor, agriculture, judiciary, research",
    "Rahu": "Technology, foreign trade, unconventional fields, politics",
    "Ketu": "Spirituality, research, healing, alternative medicine, astrology"
}


def compute_chara_karakas(planets: Dict) -> Dict:
    """
    Compute Chara (moveable) Karakas based on planetary degrees.

    The 8 Chara Karakas are assigned based on the degree of planets
    within their respective signs. The planet with the highest degree
    becomes Atmakaraka, and others follow in descending order.

    Note: Traditional Parashara system uses 7 planets (excludes Rahu/Ketu).
    Some systems include Rahu as the 8th karaka.

    Args:
        planets: Dict of planet data with "degree" key

    Returns:
        Dict mapping karaka names to their assigned planets and details
    """
    # Get degrees for the 7 main planets (exclude Rahu/Ketu in traditional system)
    # Some use 8 planets including Rahu
    planet_degrees: List[Tuple[str, float]] = []

    for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
        if planet in planets and 'degree' in planets[planet]:
            degree = planets[planet]['degree']
            planet_degrees.append((planet, degree))

    # Optionally include Rahu (some traditions do)
    # For Rahu, use 30 - degree (reverse counting)
    if 'Rahu' in planets and 'degree' in planets['Rahu']:
        rahu_degree = 30 - planets['Rahu']['degree']
        planet_degrees.append(('Rahu', rahu_degree))

    # Sort by degree descending
    planet_degrees.sort(key=lambda x: x[1], reverse=True)

    # Assign karakas in order
    karaka_order = [
        'atmakaraka', 'amatyakaraka', 'bhratrikaraka', 'matrikaraka',
        'pitrikaraka', 'putrakaraka', 'gnatikaraka', 'darakaraka'
    ]

    karakas = {}
    for i, (planet, degree) in enumerate(planet_degrees):
        if i < len(karaka_order):
            karaka_name = karaka_order[i]
            definition = KARAKA_DEFINITIONS[karaka_name]

            karaka_data = {
                "planet": planet,
                "degree": round(degree, 2),
                "abbreviation": definition["abbreviation"],
                "meaning": definition["meaning"],
                "signifies": definition["signifies"],
                "sign": planets[planet].get("sign", ""),
                "house": planets[planet].get("house", 0),
                "nakshatra": planets[planet].get("nakshatra", "")
            }

            # Add specific interpretations
            if karaka_name == "atmakaraka":
                karaka_data["life_lesson"] = ATMAKARAKA_LESSONS.get(planet, {})
            elif karaka_name == "darakaraka":
                karaka_data["spouse_qualities"] = DARAKARAKA_SPOUSE.get(planet, {})
            elif karaka_name == "amatyakaraka":
                karaka_data["career_indications"] = AMATYAKARAKA_CAREER.get(planet, "")

            karakas[karaka_name] = karaka_data

    return karakas


def get_atmakaraka_placement(karakas: Dict, d9_positions: Optional[Dict] = None) -> Dict:
    """
    Analyze Atmakaraka placement for soul-level insights.

    The Atmakaraka's position in D-1 and especially D-9 (Karakamsa)
    is crucial for understanding life purpose.

    Args:
        karakas: Computed Chara Karakas
        d9_positions: Optional D-9 positions for Karakamsa analysis

    Returns:
        Dict with Atmakaraka placement analysis
    """
    ak = karakas.get("atmakaraka", {})
    if not ak:
        return {"error": "Atmakaraka not computed"}

    planet = ak.get("planet")
    analysis = {
        "planet": planet,
        "d1_sign": ak.get("sign"),
        "d1_house": ak.get("house"),
        "life_lesson": ak.get("life_lesson", {}),
    }

    # Karakamsa - AK's position in D-9
    if d9_positions and planet in d9_positions:
        d9_data = d9_positions[planet]
        analysis["karakamsa"] = {
            "sign": d9_data.get("d9_sign"),
            "is_vargottama": d9_data.get("is_vargottama", False),
            "interpretation": _get_karakamsa_interpretation(d9_data.get("d9_sign", ""))
        }

    return analysis


def _get_karakamsa_interpretation(sign: str) -> str:
    """Get interpretation for Karakamsa (AK in D-9) sign."""
    interpretations = {
        "Aries": "Soul seeks leadership, pioneering work, and independent achievement",
        "Taurus": "Soul seeks stability, material comfort, and artistic expression",
        "Gemini": "Soul seeks knowledge, communication, and intellectual variety",
        "Cancer": "Soul seeks emotional security, nurturing, and home",
        "Leo": "Soul seeks recognition, creativity, and self-expression",
        "Virgo": "Soul seeks service, analysis, and practical improvement",
        "Libra": "Soul seeks balance, partnerships, and aesthetic harmony",
        "Scorpio": "Soul seeks transformation, depth, and hidden knowledge",
        "Sagittarius": "Soul seeks wisdom, philosophy, and higher truth",
        "Capricorn": "Soul seeks achievement, structure, and worldly success",
        "Aquarius": "Soul seeks humanitarian work, innovation, and freedom",
        "Pisces": "Soul seeks spirituality, compassion, and transcendence"
    }
    return interpretations.get(sign, "")


def get_karaka_for_topic(karakas: Dict, topic: str) -> Optional[Dict]:
    """
    Get the relevant karaka for a life topic.

    Args:
        karakas: Computed Chara Karakas
        topic: Life topic (spouse, career, children, father, mother, etc.)

    Returns:
        Karaka data for the topic
    """
    topic_to_karaka = {
        "spouse": "darakaraka",
        "marriage": "darakaraka",
        "partner": "darakaraka",
        "career": "amatyakaraka",
        "profession": "amatyakaraka",
        "work": "amatyakaraka",
        "children": "putrakaraka",
        "creativity": "putrakaraka",
        "intelligence": "putrakaraka",
        "father": "pitrikaraka",
        "authority": "pitrikaraka",
        "mother": "matrikaraka",
        "emotions": "matrikaraka",
        "siblings": "bhratrikaraka",
        "courage": "bhratrikaraka",
        "enemies": "gnatikaraka",
        "competition": "gnatikaraka",
        "health": "gnatikaraka",
        "soul": "atmakaraka",
        "self": "atmakaraka",
        "purpose": "atmakaraka"
    }

    karaka_name = topic_to_karaka.get(topic.lower())
    if karaka_name:
        return karakas.get(karaka_name)
    return None


def get_karaka_summary(karakas: Dict) -> str:
    """
    Generate a summary of all karakas for agent context.

    Args:
        karakas: Computed Chara Karakas

    Returns:
        Summary string for agent prompts
    """
    parts = []

    ak = karakas.get("atmakaraka", {})
    if ak:
        parts.append(f"Atmakaraka (soul): {ak.get('planet')} in {ak.get('sign')}")

    dk = karakas.get("darakaraka", {})
    if dk:
        parts.append(f"Darakaraka (spouse): {dk.get('planet')}")

    amk = karakas.get("amatyakaraka", {})
    if amk:
        parts.append(f"Amatyakaraka (career): {amk.get('planet')}")

    return "; ".join(parts)


def validate_karakas_with_d9(karakas: Dict, d9_positions: Dict) -> Dict:
    """
    Validate and enhance karaka analysis with D-9 positions.

    Args:
        karakas: Computed Chara Karakas
        d9_positions: D-9 positions for all planets

    Returns:
        Enhanced karaka analysis with D-9 insights
    """
    enhanced = {}

    for karaka_name, karaka_data in karakas.items():
        planet = karaka_data.get("planet")
        if planet and planet in d9_positions:
            d9 = d9_positions[planet]
            enhanced[karaka_name] = {
                **karaka_data,
                "d9_sign": d9.get("d9_sign"),
                "d9_dignity": d9.get("d9_dignity", ""),
                "is_vargottama": d9.get("is_vargottama", False),
                "d9_strength": "strong" if d9.get("is_vargottama") or d9.get("d9_dignity") in ["exalted", "own"] else "moderate"
            }
        else:
            enhanced[karaka_name] = karaka_data

    return enhanced
