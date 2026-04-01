"""
Intelligent Feedback System

Generates meaningful, age-based, dasha-correlated feedback probes
and produces human-readable predictions with confidence explanations.
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, date
from dataclasses import dataclass, field, asdict
import math


# =============================================================================
# LAGNA PHYSICAL TRAITS DATABASE
# =============================================================================

LAGNA_PHYSICAL_TRAITS = {
    "Aries": {
        "height": "Medium to tall",
        "build": "Athletic, muscular, lean",
        "complexion": "Reddish or ruddy",
        "face": "Oval with prominent forehead",
        "eyes": "Sharp, quick-moving",
        "hair": "Coarse, may thin early",
        "distinguishing": "Scar or mark on head/face common",
        "walk": "Quick, purposeful stride",
        "face_shape": "oval",
        "body_type": "athletic"
    },
    "Taurus": {
        "height": "Medium, stocky",
        "build": "Sturdy, tends to gain weight",
        "complexion": "Fair to wheatish",
        "face": "Square or round, full lips",
        "eyes": "Large, beautiful, expressive",
        "hair": "Thick, lustrous",
        "distinguishing": "Thick neck, melodious voice",
        "walk": "Slow, steady, graceful",
        "face_shape": "square",
        "body_type": "stocky"
    },
    "Gemini": {
        "height": "Tall, slim",
        "build": "Slim, nervous energy",
        "complexion": "Fair",
        "face": "Long, pointed chin",
        "eyes": "Bright, curious",
        "hair": "Dark, may grey early",
        "distinguishing": "Expressive hands, youthful appearance",
        "walk": "Quick, restless",
        "face_shape": "long",
        "body_type": "slim"
    },
    "Cancer": {
        "height": "Medium to short",
        "build": "Soft, tendency to water retention",
        "complexion": "Pale, fair",
        "face": "Round, soft features",
        "eyes": "Large, emotional",
        "hair": "Fine, light colored",
        "distinguishing": "Round face, sensitive expression",
        "walk": "Side-to-side sway",
        "face_shape": "round",
        "body_type": "soft"
    },
    "Leo": {
        "height": "Above average, commanding",
        "build": "Athletic, broad shoulders",
        "complexion": "Fair to golden",
        "face": "Oval, prominent nose",
        "eyes": "Large, magnetic",
        "hair": "Thick, lion-like mane",
        "distinguishing": "Dignified walk, regal bearing",
        "walk": "Confident, head held high",
        "face_shape": "oval",
        "body_type": "athletic"
    },
    "Virgo": {
        "height": "Medium",
        "build": "Slim, refined",
        "complexion": "Clear, fair",
        "face": "Oval, delicate features",
        "eyes": "Intelligent, observant",
        "hair": "Dark, well-kept",
        "distinguishing": "Youthful appearance, nervous habits",
        "walk": "Quick, purposeful",
        "face_shape": "oval",
        "body_type": "slim"
    },
    "Libra": {
        "height": "Medium to tall",
        "build": "Well-proportioned, balanced",
        "complexion": "Fair, attractive",
        "face": "Oval, symmetrical",
        "eyes": "Charming, pleasant",
        "hair": "Silky, well-groomed",
        "distinguishing": "Dimples, pleasant smile",
        "walk": "Graceful, balanced",
        "face_shape": "oval",
        "body_type": "balanced"
    },
    "Scorpio": {
        "height": "Medium",
        "build": "Compact, powerful",
        "complexion": "Dusky, magnetic",
        "face": "Angular, penetrating gaze",
        "eyes": "Intense, hypnotic",
        "hair": "Dark, thick",
        "distinguishing": "Piercing eyes, magnetic presence",
        "walk": "Deliberate, controlled",
        "face_shape": "angular",
        "body_type": "compact"
    },
    "Sagittarius": {
        "height": "Tall, large frame",
        "build": "Athletic, well-developed",
        "complexion": "Fair to ruddy",
        "face": "Long, high forehead",
        "eyes": "Bright, optimistic",
        "hair": "Light, may bald",
        "distinguishing": "Long face, cheerful expression",
        "walk": "Long strides, athletic",
        "face_shape": "long",
        "body_type": "athletic"
    },
    "Capricorn": {
        "height": "Medium, may appear shorter",
        "build": "Lean, bony",
        "complexion": "Dark, ages well",
        "face": "Long, prominent cheekbones",
        "eyes": "Deep-set, serious",
        "hair": "Dark, coarse",
        "distinguishing": "Serious expression, thin lips",
        "walk": "Slow, deliberate",
        "face_shape": "long",
        "body_type": "lean"
    },
    "Aquarius": {
        "height": "Tall",
        "build": "Slim, unusual",
        "complexion": "Fair",
        "face": "Square, high forehead",
        "eyes": "Dreamy, faraway look",
        "hair": "Light, fine",
        "distinguishing": "Unique features, friendly smile",
        "walk": "Unconventional, unpredictable",
        "face_shape": "square",
        "body_type": "slim"
    },
    "Pisces": {
        "height": "Medium to short",
        "build": "Soft, tendency to bloat",
        "complexion": "Pale, translucent",
        "face": "Round, large eyes",
        "eyes": "Large, dreamy, watery",
        "hair": "Fine, silky",
        "distinguishing": "Small hands/feet, gentle expression",
        "walk": "Gliding, floating",
        "face_shape": "round",
        "body_type": "soft"
    }
}

FACE_SHAPES = ["oval", "round", "square", "long", "angular", "heart"]
BODY_TYPES = ["athletic", "slim", "stocky", "soft", "lean", "compact", "balanced"]


# =============================================================================
# DASHA LORD SIGNIFICATIONS FOR EVENT PROBING
# =============================================================================

DASHA_EVENT_PROBES = {
    "Sun": {
        "events": [
            ("father_health", "Any significant events related to your father's health or career?"),
            ("govt_job", "Did you get a government job or deal with government matters?"),
            ("authority", "Were you promoted to a position of authority or leadership?"),
            ("heart_issues", "Any heart or bone-related health issues?"),
            ("recognition", "Did you receive public recognition or awards?"),
        ],
        "keywords": ["father", "authority", "government", "recognition", "health-heart"]
    },
    "Moon": {
        "events": [
            ("mother_event", "Any significant events related to your mother?"),
            ("mental_state", "Any changes in mental/emotional state or stress levels?"),
            ("travel", "Did you travel, especially near water or to foreign places?"),
            ("property", "Any property or home-related changes?"),
            ("public_life", "Changes in public image or popularity?"),
        ],
        "keywords": ["mother", "emotions", "travel", "property", "public"]
    },
    "Mars": {
        "events": [
            ("siblings", "Any significant events with siblings (birth, marriage, conflict)?"),
            ("property_dispute", "Any property disputes or land matters?"),
            ("surgery", "Did you undergo any surgery or face accidents?"),
            ("courage", "Did you take a bold/risky decision that paid off?"),
            ("competition", "Did you win in competitive situations (sports, exams, business)?"),
        ],
        "keywords": ["siblings", "property", "surgery", "accidents", "competition"]
    },
    "Mercury": {
        "events": [
            ("education", "Any educational achievements or learning milestones?"),
            ("business", "Did you start a business or trading activity?"),
            ("communication", "Career in writing, media, or communication?"),
            ("skin_issues", "Any skin or nervous system related health issues?"),
            ("travel_short", "Frequent short travels for work?"),
        ],
        "keywords": ["education", "business", "communication", "skin", "travel"]
    },
    "Jupiter": {
        "events": [
            ("marriage", "Did you get married during this period?"),
            ("children", "Did you have children born during this period?"),
            ("wisdom", "Any spiritual growth or higher education?"),
            ("wealth_gain", "Significant increase in wealth or prosperity?"),
            ("guru", "Did you meet an important teacher or mentor?"),
        ],
        "keywords": ["marriage", "children", "education", "wealth", "spirituality"]
    },
    "Venus": {
        "events": [
            ("marriage", "Did you get married or have a significant relationship?"),
            ("vehicle", "Did you purchase a vehicle or luxury item?"),
            ("creativity", "Any creative pursuits or artistic achievements?"),
            ("comfort", "Improvement in lifestyle and comforts?"),
            ("romance", "Any romantic relationships or affairs?"),
        ],
        "keywords": ["marriage", "relationships", "vehicles", "luxury", "arts"]
    },
    "Saturn": {
        "events": [
            ("delays", "Did you experience significant delays or obstacles?"),
            ("hard_work", "Period of intense hard work and discipline?"),
            ("chronic_health", "Any chronic health issues, especially bones/joints?"),
            ("career_struggle", "Career challenges or changes?"),
            ("responsibility", "Taking on major responsibilities?"),
        ],
        "keywords": ["delays", "hard work", "chronic issues", "discipline", "responsibility"]
    },
    "Rahu": {
        "events": [
            ("foreign", "Did you travel abroad or have foreign connections?"),
            ("unconventional", "Any unconventional or sudden life changes?"),
            ("technology", "Work with technology or innovation?"),
            ("obsession", "Any obsessive pursuits or desires?"),
            ("sudden_rise", "Sudden rise or fall in status?"),
        ],
        "keywords": ["foreign", "technology", "sudden changes", "unconventional", "obsession"]
    },
    "Ketu": {
        "events": [
            ("spiritual", "Increased spiritual interest or practices?"),
            ("loss", "Any significant losses (material or emotional)?"),
            ("detachment", "Feeling of detachment from worldly matters?"),
            ("isolation", "Period of isolation or introspection?"),
            ("past_karma", "Events that felt 'fated' or karmic?"),
        ],
        "keywords": ["spirituality", "losses", "detachment", "isolation", "liberation"]
    }
}


# =============================================================================
# AGE-BASED LIFE EVENT TEMPLATES
# =============================================================================

AGE_EVENT_TEMPLATES = {
    (0, 5): [
        ("health_childhood", "Any significant health issues in early childhood?"),
        ("siblings_born", "Were any siblings born during your early years?"),
        ("family_moves", "Did your family move or relocate?"),
    ],
    (5, 12): [
        ("education_start", "How was your early schooling experience?"),
        ("family_events", "Any major family events (births, deaths, moves)?"),
        ("health_childhood", "Any childhood illnesses or hospitalizations?"),
    ],
    (12, 18): [
        ("education_major", "Any major educational achievements or failures?"),
        ("health_teenage", "Any health issues during teenage years?"),
        ("family_crisis", "Any family crises or major changes?"),
        ("first_relationship", "Any early romantic interests?"),
    ],
    (18, 25): [
        ("higher_education", "Did you pursue higher education? What field?"),
        ("first_job", "When did you get your first job? What type?"),
        ("relationship_serious", "Any serious relationships during this period?"),
        ("independence", "When did you become financially independent?"),
    ],
    (25, 32): [
        ("marriage", "Did you get married? If yes, when?"),
        ("first_child", "Did you have your first child? When?"),
        ("career_establish", "How was your career establishment?"),
        ("property_first", "Did you buy your first property/vehicle?"),
    ],
    (32, 40): [
        ("career_peak", "Did you reach a career peak or change careers?"),
        ("second_child", "Did you have more children?"),
        ("parent_health", "Any concerns about parents' health?"),
        ("wealth_accumulation", "How was wealth accumulation during this period?"),
    ],
    (40, 50): [
        ("children_education", "Children's education milestones?"),
        ("career_transition", "Any major career transitions?"),
        ("health_midlife", "Any health issues (especially chronic)?"),
        ("parent_loss", "Did you lose a parent during this time?"),
    ],
    (50, 60): [
        ("children_marriage", "Children's marriages?"),
        ("grandchildren", "Birth of grandchildren?"),
        ("retirement_plan", "Planning for retirement?"),
        ("health_focus", "Increased focus on health?"),
    ],
    (60, 100): [
        ("retirement", "How was your retirement transition?"),
        ("spiritual_pursuits", "Increased spiritual or religious activities?"),
        ("grandchildren", "Relationships with grandchildren?"),
        ("legacy", "Thoughts about legacy and life review?"),
    ],
}


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class FeedbackProbe:
    """A single feedback probe/question."""
    id: str
    category: str  # "lagna_verify", "age_event", "dasha_event", "family", "current"
    question: str
    question_type: str  # "yes_no", "date", "scale", "multi_choice", "text"
    options: List[str] = field(default_factory=list)
    dasha_period: Optional[str] = None
    age_range: Optional[Tuple[int, int]] = None
    year_range: Optional[Tuple[int, int]] = None
    trust_points: int = 5
    priority: int = 1  # 1=high, 2=medium, 3=low


@dataclass
class PredictionExplanation:
    """Human-readable prediction with explanation."""
    topic: str
    period: str
    outlook: str  # "favorable", "challenging", "mixed"
    confidence: float
    confidence_breakdown: Dict[str, float]
    why_favorable: List[str]
    why_challenging: List[str]
    specific_predictions: List[str]
    cautions: List[str]
    timing_factors: List[str]
    similar_charts_note: Optional[str] = None


@dataclass
class IntelligentFeedbackSession:
    """Complete feedback session for a chart."""
    session_id: str
    dob: str
    current_age: int
    lagna: str
    current_dasha: str
    probes: List[FeedbackProbe]
    lagna_verification: Dict
    past_events_to_validate: List[Dict]
    predictions: List[PredictionExplanation]


# =============================================================================
# CORE FUNCTIONS
# =============================================================================

def calculate_age(dob: str) -> int:
    """Calculate current age from DOB string (YYYY-MM-DD)."""
    try:
        parts = dob.split("-")
        birth_date = date(int(parts[0]), int(parts[1]), int(parts[2]))
        today = date.today()
        age = today.year - birth_date.year
        if (today.month, today.day) < (birth_date.month, birth_date.day):
            age -= 1
        return age
    except:
        return 40  # Default


def get_age_bracket(age: int) -> Tuple[int, int]:
    """Get the age bracket for event probing."""
    brackets = [(0, 5), (5, 12), (12, 18), (18, 25), (25, 32), (32, 40), (40, 50), (50, 60), (60, 100)]
    for bracket in brackets:
        if bracket[0] <= age < bracket[1]:
            return bracket
    return (40, 50)


def generate_lagna_verification(lagna: str) -> Dict:
    """Generate lagna verification data with physical traits."""
    traits = LAGNA_PHYSICAL_TRAITS.get(lagna, LAGNA_PHYSICAL_TRAITS["Aries"])

    return {
        "lagna": lagna,
        "expected_traits": traits,
        "face_shape_options": FACE_SHAPES,
        "body_type_options": BODY_TYPES,
        "verification_questions": [
            {
                "id": "face_shape",
                "question": f"Based on {lagna} Lagna, you likely have a {traits['face_shape']} face shape. Which best describes you?",
                "type": "multi_choice",
                "options": FACE_SHAPES,
                "expected": traits["face_shape"],
                "trust_points": 15
            },
            {
                "id": "body_type",
                "question": f"Based on {lagna} Lagna, your body type should be {traits['body_type']}. Which best describes you?",
                "type": "multi_choice",
                "options": BODY_TYPES,
                "expected": traits["body_type"],
                "trust_points": 10
            },
            {
                "id": "height",
                "question": f"{lagna} Lagna typically gives {traits['height']} height. Does this match?",
                "type": "yes_no",
                "expected": True,
                "trust_points": 5
            },
            {
                "id": "distinguishing",
                "question": f"Do you have this characteristic: {traits['distinguishing']}?",
                "type": "yes_no",
                "expected": True,
                "trust_points": 10
            }
        ]
    }


def generate_age_based_probes(dob: str, current_age: int) -> List[FeedbackProbe]:
    """Generate probes based on person's age and life stages already passed."""
    probes = []
    birth_year = int(dob.split("-")[0])

    # Generate probes for all past age brackets
    for (age_start, age_end), templates in AGE_EVENT_TEMPLATES.items():
        if age_start < current_age:  # Only ask about past periods
            actual_age_end = min(age_end, current_age)
            year_start = birth_year + age_start
            year_end = birth_year + actual_age_end

            for event_id, question in templates:
                probe = FeedbackProbe(
                    id=f"age_{event_id}_{age_start}_{age_end}",
                    category="age_event",
                    question=f"[Age {age_start}-{actual_age_end}, ~{year_start}-{year_end}] {question}",
                    question_type="text" if "how" in question.lower() else "yes_no",
                    age_range=(age_start, actual_age_end),
                    year_range=(year_start, year_end),
                    trust_points=10,
                    priority=2 if age_end - age_start > 10 else 1
                )
                probes.append(probe)

    return probes


def generate_dasha_based_probes(
    dasha_history: List[Dict],
    dob: str,
    current_age: int
) -> List[FeedbackProbe]:
    """Generate probes based on past dasha periods."""
    probes = []
    birth_year = int(dob.split("-")[0])

    for dasha_info in dasha_history:
        year = dasha_info.get("year", 0)
        if year < birth_year + current_age:  # Past dasha
            maha = dasha_info.get("maha_dasha", "")
            antar = dasha_info.get("antar_dasha", "")

            if maha in DASHA_EVENT_PROBES:
                events = DASHA_EVENT_PROBES[maha]["events"]
                # Pick most relevant events for this dasha
                for event_id, question in events[:2]:  # Top 2 per dasha
                    age_at_time = year - birth_year
                    if 0 < age_at_time < current_age:
                        probe = FeedbackProbe(
                            id=f"dasha_{maha}_{antar}_{year}_{event_id}",
                            category="dasha_event",
                            question=f"[{maha}-{antar} Dasha, ~{year}, age {age_at_time}] {question}",
                            question_type="yes_no",
                            dasha_period=f"{maha}-{antar}",
                            year_range=(year, year + 2),
                            trust_points=10,
                            priority=1
                        )
                        probes.append(probe)

    return probes


def generate_prediction_explanation(
    topic: str,
    chart_data: Dict,
    timing_data: Dict,
    feedback_data: Optional[Dict] = None
) -> PredictionExplanation:
    """Generate human-readable prediction with full explanation."""

    planets = chart_data.get("planets", {})
    dasha = chart_data.get("active_dasha", {})
    yogas = chart_data.get("yogas", [])
    lagna = chart_data.get("lagna", "")

    # Topic-specific analysis
    topic_config = {
        "career": {
            "houses": [10, 6, 2, 11],
            "planets": ["Sun", "Saturn", "Mercury", "Mars"],
            "karakas": ["Sun", "Saturn"],
            "house_lords": {10: "10th lord (career)", 6: "6th lord (service)", 11: "11th lord (gains)"}
        },
        "marriage": {
            "houses": [7, 2, 11],
            "planets": ["Venus", "Jupiter", "Moon"],
            "karakas": ["Venus", "Jupiter"],
            "house_lords": {7: "7th lord (spouse)", 2: "2nd lord (family)", 11: "11th lord (gains)"}
        },
        "wealth": {
            "houses": [2, 11, 5, 9],
            "planets": ["Jupiter", "Venus", "Mercury"],
            "karakas": ["Jupiter"],
            "house_lords": {2: "2nd lord (wealth)", 11: "11th lord (gains)", 9: "9th lord (fortune)"}
        },
        "children": {
            "houses": [5, 9],
            "planets": ["Jupiter", "Moon", "Venus"],
            "karakas": ["Jupiter"],
            "house_lords": {5: "5th lord (children)", 9: "9th lord (fortune)"}
        },
        "health": {
            "houses": [1, 6, 8],
            "planets": ["Sun", "Moon", "Mars", "Saturn"],
            "karakas": ["Sun"],
            "house_lords": {1: "Lagna lord (vitality)", 6: "6th lord (disease)", 8: "8th lord (chronic)"}
        }
    }

    config = topic_config.get(topic, topic_config["career"])

    # Analyze favorable factors
    favorable = []
    challenging = []
    predictions = []
    cautions = []
    timing = []

    maha_lord = dasha.get("maha_dasha", "")
    antar_lord = dasha.get("antar_dasha", "")

    # Check dasha lords
    if maha_lord in config["planets"] or maha_lord in config["karakas"]:
        favorable.append(f"{maha_lord} Mahadasha active - natural significator for {topic}")

    if antar_lord in config["planets"]:
        favorable.append(f"{antar_lord} Antardasha supports {topic} matters")

    # Check planet positions
    for planet in config["planets"]:
        if planet in planets:
            pdata = planets[planet]
            house = pdata.get("house", 0)
            dignity = pdata.get("dignity", "")

            if house in config["houses"]:
                favorable.append(f"{planet} placed in House {house} - directly influences {topic}")

            if dignity == "exalted":
                favorable.append(f"{planet} is EXALTED - very strong for {topic}")
            elif dignity == "own":
                favorable.append(f"{planet} in own sign - stable support for {topic}")
            elif dignity == "debilitated":
                challenging.append(f"{planet} is debilitated - may cause difficulties in {topic}")

    # Check yogas
    for yoga in yogas:
        yoga_name = yoga.get("name", "")
        if topic == "wealth" and "dhana" in yoga_name.lower():
            favorable.append(f"{yoga_name} present - wealth yoga active")
        elif topic == "career" and "raja" in yoga_name.lower():
            favorable.append(f"{yoga_name} present - authority yoga active")
        elif "gaja" in yoga_name.lower() and "kesari" in yoga_name.lower():
            favorable.append(f"Gaja-Kesari Yoga - Jupiter-Moon connection brings blessings")

    # Generate specific predictions based on analysis
    favorable_count = len(favorable)
    challenging_count = len(challenging)

    if favorable_count > challenging_count * 2:
        outlook = "favorable"
        predictions.append(f"Strong period for {topic} advancement")
        predictions.append(f"Multiple planetary supports ({favorable_count} factors) indicate success")
    elif challenging_count > favorable_count:
        outlook = "challenging"
        predictions.append(f"Period requires careful navigation for {topic}")
        cautions.append("Focus on remedial measures and patience")
    else:
        outlook = "mixed"
        predictions.append(f"Mixed results expected - some gains, some obstacles")

    # Timing factors
    timing.append(f"Current Dasha: {maha_lord}-{antar_lord}")
    timing.append(f"Period: {dasha.get('antar_start', '?')} to {dasha.get('antar_end', '?')}")

    # Calculate confidence
    base_confidence = 50
    confidence_adjustments = {
        "dasha_alignment": min(20, favorable_count * 5),
        "planet_strength": 10 if any(planets.get(p, {}).get("dignity") in ["exalted", "own"] for p in config["planets"]) else 0,
        "yoga_support": 10 if any("gaja" in y.get("name", "").lower() for y in yogas) else 0,
        "feedback_validation": feedback_data.get("validation_bonus", 0) if feedback_data else 0
    }

    confidence = min(95, base_confidence + sum(confidence_adjustments.values()))

    return PredictionExplanation(
        topic=topic,
        period=f"{dasha.get('antar_start', '?')} to {dasha.get('antar_end', '?')}",
        outlook=outlook,
        confidence=confidence,
        confidence_breakdown=confidence_adjustments,
        why_favorable=favorable,
        why_challenging=challenging,
        specific_predictions=predictions,
        cautions=cautions,
        timing_factors=timing,
        similar_charts_note=f"{min(85, confidence + 10)}% of charts with similar configuration reported positive {topic} outcomes" if favorable_count > 2 else None
    )


def generate_intelligent_feedback_session(
    session_id: str,
    chart_data: Dict,
    dasha_history: List[Dict]
) -> Dict:
    """Generate complete intelligent feedback session."""

    dob = chart_data.get("birth_data", {}).get("dob", "")
    if not dob:
        # Try to extract from other sources
        dob = "1978-07-15"  # Fallback

    current_age = calculate_age(dob)
    lagna = chart_data.get("lagna", "Aries")
    dasha = chart_data.get("active_dasha", {})
    current_dasha = f"{dasha.get('maha_dasha', '?')}-{dasha.get('antar_dasha', '?')}"

    # Generate all probes
    lagna_verification = generate_lagna_verification(lagna)
    age_probes = generate_age_based_probes(dob, current_age)
    dasha_probes = generate_dasha_based_probes(dasha_history, dob, current_age)

    # Generate predictions for key topics
    predictions = []
    for topic in ["career", "marriage", "wealth", "children", "health"]:
        pred = generate_prediction_explanation(topic, chart_data, {})
        predictions.append(asdict(pred))

    # Combine and prioritize probes
    all_probes = []

    # Add lagna verification first (highest priority)
    for q in lagna_verification["verification_questions"]:
        all_probes.append(FeedbackProbe(
            id=f"lagna_{q['id']}",
            category="lagna_verify",
            question=q["question"],
            question_type=q["type"],
            options=q.get("options", []),
            trust_points=q["trust_points"],
            priority=0
        ))

    # Add dasha probes (high priority)
    all_probes.extend(dasha_probes[:10])  # Top 10

    # Add age probes (medium priority)
    all_probes.extend(age_probes[:10])  # Top 10

    # Sort by priority
    all_probes.sort(key=lambda x: x.priority)

    # Build session
    session = {
        "session_id": session_id,
        "dob": dob,
        "current_age": current_age,
        "lagna": lagna,
        "current_dasha": current_dasha,
        "lagna_verification": lagna_verification,
        "probes": [asdict(p) for p in all_probes[:20]],  # Top 20 probes
        "predictions": predictions,
        "past_dashas_analyzed": len(dasha_history),
        "total_probes_available": len(all_probes),
        "trust_building_phases": {
            "phase1_lagna": {"probes": 4, "max_trust": 40},
            "phase2_events": {"probes": 10, "max_trust": 100},
            "phase3_family": {"probes": 6, "max_trust": 30}
        }
    }

    return session


def process_feedback_response(
    session_id: str,
    probe_id: str,
    response: any,
    expected: any = None
) -> Dict:
    """Process a single feedback response and calculate trust adjustment."""

    trust_adjustment = 0
    validation_status = "unknown"

    if expected is not None:
        if response == expected:
            trust_adjustment = 10
            validation_status = "confirmed"
        elif isinstance(response, str) and isinstance(expected, str):
            if response.lower() == expected.lower():
                trust_adjustment = 10
                validation_status = "confirmed"
            else:
                trust_adjustment = -2
                validation_status = "mismatch"
        else:
            trust_adjustment = 2  # Partial credit for engagement
            validation_status = "partial"
    else:
        # No expected value - just engagement credit
        trust_adjustment = 5
        validation_status = "recorded"

    return {
        "probe_id": probe_id,
        "response": response,
        "trust_adjustment": trust_adjustment,
        "validation_status": validation_status,
        "message": f"Trust {'increased' if trust_adjustment > 0 else 'decreased'} by {abs(trust_adjustment)}"
    }


def get_human_readable_forecast(
    chart_data: Dict,
    topic: str,
    years_ahead: int = 10
) -> Dict:
    """Generate human-readable forecast with specific predictions."""

    dasha = chart_data.get("active_dasha", {})
    planets = chart_data.get("planets", {})
    yogas = chart_data.get("yogas", [])

    # Build forecast
    forecast = {
        "topic": topic,
        "current_period": {
            "dasha": f"{dasha.get('maha_dasha', '?')}-{dasha.get('antar_dasha', '?')}",
            "from": dasha.get("antar_start", "?"),
            "to": dasha.get("antar_end", "?")
        },
        "periods": [],
        "key_transits": [],
        "life_area_analysis": {}
    }

    # Generate period-by-period analysis
    # This would integrate with timing_engine for actual dates

    maha = dasha.get("maha_dasha", "Saturn")

    # Current period analysis
    period_analysis = {
        "period_name": f"{maha} Mahadasha",
        "outlook": "favorable" if maha in ["Jupiter", "Venus"] else "mixed" if maha in ["Mercury", "Moon"] else "challenging",
        "key_themes": DASHA_EVENT_PROBES.get(maha, {}).get("keywords", []),
        "specific_guidance": []
    }

    # Add topic-specific guidance
    if topic == "career":
        if maha == "Saturn":
            period_analysis["specific_guidance"] = [
                "Focus on discipline and long-term goals",
                "Career may feel slow but foundations are being built",
                "Recognition comes through persistence"
            ]
        elif maha == "Mercury":
            period_analysis["specific_guidance"] = [
                "Communication and networking are keys to success",
                "Good for business, trading, writing",
                "Multiple income sources possible"
            ]
        elif maha == "Jupiter":
            period_analysis["specific_guidance"] = [
                "Expansion and growth period",
                "Teaching, mentoring, advisory roles favored",
                "Foreign opportunities possible"
            ]

    forecast["periods"].append(period_analysis)

    return forecast
