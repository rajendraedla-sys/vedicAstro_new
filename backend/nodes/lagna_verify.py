"""
LAGNA_VERIFY Node

First validation step after chart computation. Asks 2-3 physical
questions based on Lagna sign to verify chart accuracy.

Hard mismatch routes to RECTIFYING state.
Confirmation proceeds to OBSERVING state.
"""

from typing import Dict, List, Optional, Literal
from datetime import datetime, timezone


# Physical traits for all 12 Lagna signs
LAGNA_PHYSICAL_TRAITS = {
    "Aries": {
        "build": "medium to athletic",
        "complexion": "ruddy or wheatish",
        "element": "Fire",
        "distinguishing_feature": "mark or scar on head/face",
        "distinguishing_question": "Do you have any mark, scar, or birthmark on your head or face?",
        "temperament": "quick, impulsive, energetic",
        "face_shape": "angular or oval with prominent forehead",
        "height": "medium to tall",
        "eyes": "sharp, alert eyes",
        "gait": "quick, purposeful walk"
    },
    "Taurus": {
        "build": "well-built, sturdy",
        "complexion": "fair to wheatish",
        "element": "Earth",
        "distinguishing_feature": "prominent neck or throat",
        "distinguishing_question": "Do people notice your neck, voice quality, or throat area?",
        "temperament": "steady, patient, sensual",
        "face_shape": "square or round with full features",
        "height": "medium, well-proportioned",
        "eyes": "large, calm, attractive eyes",
        "gait": "slow, deliberate, graceful"
    },
    "Gemini": {
        "build": "lean, agile",
        "complexion": "fair to medium",
        "element": "Air",
        "distinguishing_feature": "expressive hands and arms",
        "distinguishing_question": "Do you talk with your hands a lot, or have been told you're very expressive?",
        "temperament": "versatile, communicative, restless",
        "face_shape": "oval, youthful appearance",
        "height": "medium to tall, slim",
        "eyes": "quick-moving, curious eyes",
        "gait": "quick, sometimes nervous"
    },
    "Cancer": {
        "build": "soft, rounded",
        "complexion": "fair to pale",
        "element": "Water",
        "distinguishing_feature": "round face or prominent chest",
        "distinguishing_question": "Do you have a round face, or has your chest/stomach area been a defining feature?",
        "temperament": "emotional, nurturing, protective",
        "face_shape": "round, moon-like features",
        "height": "medium, often fuller figure",
        "eyes": "soft, emotional, watery eyes",
        "gait": "side-to-side, careful"
    },
    "Leo": {
        "build": "broad-shouldered, commanding",
        "complexion": "fair to golden-toned",
        "element": "Fire",
        "distinguishing_feature": "thick hair or mane-like appearance",
        "distinguishing_question": "Is your hair thick or prominent? Do people notice your hair or 'mane'?",
        "temperament": "dignified, dramatic, confident",
        "face_shape": "broad forehead, strong jaw",
        "height": "medium to tall, commanding presence",
        "eyes": "bright, confident, magnetic eyes",
        "gait": "proud, confident strut"
    },
    "Virgo": {
        "build": "slender, well-proportioned",
        "complexion": "clear, refined",
        "element": "Earth",
        "distinguishing_feature": "delicate hands or analytical expression",
        "distinguishing_question": "Do you have delicate or well-shaped hands? Are you often told you look thoughtful?",
        "temperament": "analytical, precise, modest",
        "face_shape": "oval, refined features",
        "height": "medium, neat appearance",
        "eyes": "clear, observant, intelligent eyes",
        "gait": "measured, precise"
    },
    "Libra": {
        "build": "well-balanced, attractive",
        "complexion": "fair, clear",
        "element": "Air",
        "distinguishing_feature": "symmetrical features or dimples",
        "distinguishing_question": "Do you have symmetrical features, dimples, or are often told you're attractive?",
        "temperament": "charming, diplomatic, indecisive",
        "face_shape": "oval, well-proportioned",
        "height": "medium, graceful",
        "eyes": "balanced, pleasant, artistic eyes",
        "gait": "graceful, balanced"
    },
    "Scorpio": {
        "build": "medium to tall, magnetic presence",
        "complexion": "wheatish to dark",
        "element": "Water",
        "distinguishing_feature": "intense or piercing eyes",
        "distinguishing_question": "Are your eyes often described as intense, piercing, or magnetic?",
        "temperament": "intense, secretive, powerful",
        "face_shape": "angular, strong features",
        "height": "medium, compact muscular",
        "eyes": "deep-set, penetrating, hypnotic eyes",
        "gait": "deliberate, powerful"
    },
    "Sagittarius": {
        "build": "tall, athletic",
        "complexion": "fair to wheatish",
        "element": "Fire",
        "distinguishing_feature": "prominent thighs or large smile",
        "distinguishing_question": "Do you have strong legs/thighs, or are you known for your big smile and optimism?",
        "temperament": "optimistic, adventurous, philosophical",
        "face_shape": "long, open, friendly",
        "height": "tall, lanky or athletic",
        "eyes": "bright, cheerful, far-seeing eyes",
        "gait": "long strides, purposeful"
    },
    "Capricorn": {
        "build": "lean, bony structure",
        "complexion": "dark to wheatish",
        "element": "Earth",
        "distinguishing_feature": "prominent cheekbones or knees",
        "distinguishing_question": "Do you have prominent cheekbones, or have knee-related issues or distinctive knees?",
        "temperament": "serious, ambitious, disciplined",
        "face_shape": "angular, mature appearance",
        "height": "medium, looks older than age early",
        "eyes": "serious, deep-set, calculating eyes",
        "gait": "careful, steady, sometimes slow"
    },
    "Aquarius": {
        "build": "tall, unique appearance",
        "complexion": "fair to medium",
        "element": "Air",
        "distinguishing_feature": "unique or unconventional appearance",
        "distinguishing_question": "Do people say you look unique, different, or have an unconventional style?",
        "temperament": "independent, eccentric, humanitarian",
        "face_shape": "square or unique bone structure",
        "height": "tall, often thin",
        "eyes": "distant, dreamy, intellectual eyes",
        "gait": "irregular, unpredictable"
    },
    "Pisces": {
        "build": "soft, fluid",
        "complexion": "pale to fair",
        "element": "Water",
        "distinguishing_feature": "large or dreamy eyes",
        "distinguishing_question": "Do you have large, dreamy eyes that people find captivating or 'soulful'?",
        "temperament": "sensitive, artistic, escapist",
        "face_shape": "soft, rounded, gentle",
        "height": "medium, often fuller figure",
        "eyes": "large, watery, compassionate eyes",
        "gait": "flowing, sometimes shuffling"
    }
}

# Weight assignments for verification questions
QUESTION_WEIGHTS = {
    "build": 25,       # Primary physical indicator
    "complexion": 20,  # Secondary indicator
    "distinguishing": 15,  # Specific feature
    "height": 10,      # Supporting indicator
    "eyes": 10,        # Confirmatory
    "temperament": 10  # Personality correlation
}


def get_lagna_physical_traits(lagna: str) -> Dict:
    """
    Get expected physical traits for a Lagna sign.

    Args:
        lagna: Lagna sign name

    Returns:
        Dict of physical traits
    """
    return LAGNA_PHYSICAL_TRAITS.get(lagna, {
        "build": "varies",
        "complexion": "varies",
        "element": "Unknown",
        "distinguishing_feature": "not specified",
        "distinguishing_question": "What is your most distinguishing physical feature?",
        "temperament": "varies",
        "face_shape": "varies",
        "height": "varies",
        "eyes": "varies",
        "gait": "varies"
    })


def generate_lagna_questions(lagna: str, lagna_nakshatra: str = None) -> List[Dict]:
    """
    Generate physical verification questions for a Lagna.

    Args:
        lagna: Lagna sign name
        lagna_nakshatra: Optional nakshatra for additional specificity

    Returns:
        List of verification questions
    """
    traits = get_lagna_physical_traits(lagna)

    questions = [
        {
            "id": "lagna_build",
            "question": f"Your {lagna} Lagna suggests a {traits['build']} build. Does this match your physical frame?",
            "expected": traits["build"],
            "weight": QUESTION_WEIGHTS["build"],
            "type": "physical",
            "category": "build",
            "options": ["Yes, accurately", "Somewhat", "Not really", "Not at all"]
        },
        {
            "id": "lagna_complexion",
            "question": f"The {traits['element']} element of {lagna} indicates {traits['complexion']} complexion. Is this accurate?",
            "expected": traits["complexion"],
            "weight": QUESTION_WEIGHTS["complexion"],
            "type": "physical",
            "category": "complexion",
            "options": ["Yes, accurately", "Somewhat", "Not really", "Not at all"]
        },
        {
            "id": "lagna_distinguishing",
            "question": traits["distinguishing_question"],
            "expected": traits["distinguishing_feature"],
            "weight": QUESTION_WEIGHTS["distinguishing"],
            "type": "physical",
            "category": "distinguishing",
            "options": ["Yes", "Somewhat", "No", "Not applicable"]
        }
    ]

    # Add height question for signs with distinctive height
    if lagna in ["Sagittarius", "Aquarius", "Leo"]:
        questions.append({
            "id": "lagna_height",
            "question": f"{lagna} rising often gives {traits['height']} stature. Does this match?",
            "expected": traits["height"],
            "weight": QUESTION_WEIGHTS["height"],
            "type": "physical",
            "category": "height",
            "options": ["Yes", "Somewhat", "No"]
        })

    # Add eye question for signs with distinctive eyes
    if lagna in ["Scorpio", "Pisces", "Cancer", "Leo"]:
        questions.append({
            "id": "lagna_eyes",
            "question": f"Does the description '{traits['eyes']}' match your eyes?",
            "expected": traits["eyes"],
            "weight": QUESTION_WEIGHTS["eyes"],
            "type": "physical",
            "category": "eyes",
            "options": ["Yes, exactly", "Somewhat", "Not really"]
        })

    return questions


async def lagna_verify_node(state: Dict) -> Dict:
    """
    LAGNA_VERIFY: First validation step after chart computation.

    Asks 2-3 physical questions based on Lagna sign.
    Hard mismatch routes to RECTIFYING.
    Confirmation proceeds to OBSERVING.

    Args:
        state: Current session state

    Returns:
        Updated state with verification questions
    """
    chart = state.get("chart_digest", {})
    lagna = chart.get("lagna", "")
    lagna_nakshatra = chart.get("lagna_nakshatra", "")

    if not lagna:
        return {
            "errors": state.get("errors", []) + ["No Lagna found in chart"],
            "current_state": "COMPUTING",
            "messages": [{
                "type": "error",
                "content": "Unable to verify Lagna - chart computation incomplete"
            }]
        }

    # Get physical traits
    traits = get_lagna_physical_traits(lagna)

    # Generate verification questions
    questions = generate_lagna_questions(lagna, lagna_nakshatra)

    return {
        "messages": [{
            "type": "lagna_verify",
            "role": "assistant",
            "content": f"I've computed your chart with {lagna} Lagna. Let me verify this with a few physical description questions.",
            "questions": questions,
            "lagna": lagna,
            "lagna_nakshatra": lagna_nakshatra,
            "traits": traits,
            "instruction": "Please answer these physical description questions to verify your Lagna is correctly calculated.",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }],
        "pending_questions": questions,
        "current_state": "LAGNA_VERIFY"
    }


async def process_lagna_response(state: Dict, responses: List[Dict]) -> Dict:
    """
    Process user responses to Lagna verification questions.

    Scoring:
    - "Yes, accurately" / "Yes" = 100% of weight
    - "Somewhat" = 50% of weight
    - "Not really" = 25% of weight
    - "Not at all" / "No" = 0% of weight (counts as hard mismatch)

    Routing:
    - match_ratio >= 0.7 and no hard mismatches: OBSERVING with full trust
    - match_ratio >= 0.5 and hard_mismatches < 2: OBSERVING with caution
    - else: RECTIFYING

    Args:
        state: Current session state
        responses: User responses to verification questions

    Returns:
        Updated state with routing decision
    """
    total_weight = 0
    matched_weight = 0
    hard_mismatches = 0
    response_details = []

    for response in responses:
        q_weight = response.get("weight", 10)
        total_weight += q_weight
        answer = response.get("answer", "").lower()

        score = 0
        if answer in ["yes, accurately", "yes", "yes, exactly"]:
            score = 1.0
            matched_weight += q_weight
        elif answer in ["somewhat", "partial"]:
            score = 0.5
            matched_weight += q_weight * 0.5
        elif answer in ["not really"]:
            score = 0.25
            matched_weight += q_weight * 0.25
        elif answer in ["not at all", "no"]:
            score = 0
            hard_mismatches += 1

        response_details.append({
            "question_id": response.get("id"),
            "answer": answer,
            "score": score,
            "weight": q_weight,
            "category": response.get("category")
        })

    match_ratio = matched_weight / total_weight if total_weight > 0 else 0

    # Determine routing
    current_trust = state.get("trust_score", 0)

    # Hard mismatch: Multiple "not at all" or low match with any hard mismatch
    if hard_mismatches >= 2 or (hard_mismatches >= 1 and match_ratio < 0.4):
        return {
            "lagna_confirmed": False,
            "lagna_mismatch": True,
            "lagna_verification_responses": response_details,
            "current_state": "RECTIFYING",
            "trust_score": current_trust,  # No trust change
            "messages": [{
                "type": "lagna_mismatch",
                "role": "assistant",
                "content": "The physical description doesn't match well with the calculated Lagna. This suggests the birth time may need adjustment. Let me investigate alternative times.",
                "match_ratio": round(match_ratio, 2),
                "hard_mismatches": hard_mismatches,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }],
            "warnings": state.get("warnings", []) + ["Lagna mismatch detected - rectification needed"]
        }

    # Partial match: Proceed with caution flag
    if match_ratio < 0.7:
        return {
            "lagna_confirmed": True,
            "lagna_mismatch": False,
            "lagna_verification_responses": response_details,
            "trust_score": current_trust + 10,  # Modest trust increase
            "current_state": "OBSERVING",
            "caution_flags": state.get("caution_flags", []) + ["partial_lagna_match"],
            "messages": [{
                "type": "lagna_partial",
                "role": "assistant",
                "content": "Partial physical match noted. The Lagna seems mostly correct, though I'll keep the birth time accuracy in mind as we proceed.",
                "match_ratio": round(match_ratio, 2),
                "caution_flag": True,
                "trust_delta": 10,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }

    # Full match: Proceed with confidence
    trust_delta = 25 if match_ratio >= 0.85 else 20

    return {
        "lagna_confirmed": True,
        "lagna_mismatch": False,
        "lagna_verification_responses": response_details,
        "trust_score": current_trust + trust_delta,
        "current_state": "OBSERVING",
        "messages": [{
            "type": "lagna_confirmed",
            "role": "assistant",
            "content": f"Excellent! The physical description matches well with your {state.get('chart_digest', {}).get('lagna', '')} Lagna. The chart appears accurate. Let me now understand more about your life.",
            "match_ratio": round(match_ratio, 2),
            "trust_delta": trust_delta,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }


def get_rectification_hints(state: Dict) -> Dict:
    """
    Get hints for birth time rectification based on Lagna mismatch.

    Args:
        state: Session state with mismatch details

    Returns:
        Hints for rectification agent
    """
    responses = state.get("lagna_verification_responses", [])
    chart = state.get("chart_digest", {})
    current_lagna = chart.get("lagna", "")
    lagna_degree = chart.get("lagna_degree", 15)

    hints = {
        "current_lagna": current_lagna,
        "lagna_degree": lagna_degree,
        "mismatched_traits": [],
        "suggested_direction": None
    }

    # Analyze which traits mismatched
    for resp in responses:
        if resp.get("score", 1) < 0.5:
            hints["mismatched_traits"].append(resp.get("category"))

    # If Lagna degree is near boundary, suggest checking adjacent sign
    if lagna_degree < 3:
        hints["suggested_direction"] = "earlier"
        hints["note"] = "Lagna near sign boundary - earlier birth time would give previous sign"
    elif lagna_degree > 27:
        hints["suggested_direction"] = "later"
        hints["note"] = "Lagna near sign boundary - later birth time would give next sign"

    return hints
