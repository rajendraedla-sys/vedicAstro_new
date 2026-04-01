"""
Question Classifier for Oracle Q&A
===================================

Classifies user questions by:
1. Temporal context: PAST, PRESENT, FUTURE
2. Topic: career, marriage, wealth, health, etc.
3. Intent: PREDICTION, VALIDATION, EXPLANATION, GENERAL

Used to route questions to appropriate rule sets and engines.
"""

import re
import logging
from typing import Dict, Tuple, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class TemporalContext(Enum):
    """Temporal context of a question."""
    PAST = "past"
    PRESENT = "present"
    FUTURE = "future"


class QuestionIntent(Enum):
    """Intent behind the question."""
    PREDICTION = "prediction"      # "Will I get married?" → Timing/future events
    VALIDATION = "validation"      # "Did marriage happen in Saturn dasha?" → Verify past
    EXPLANATION = "explanation"    # "Why is my career stuck?" → Understand patterns
    TIMING = "timing"              # "When will promotion happen?" → Specific timing
    GENERAL = "general"            # General inquiry


class Topic(Enum):
    """Life topic/domain."""
    CAREER = "career"
    MARRIAGE = "marriage"
    WEALTH = "wealth"
    HEALTH = "health"
    CHILDREN = "children"
    EDUCATION = "education"
    TRAVEL = "travel"
    SPIRITUAL = "spiritual"
    FAMILY = "family"
    PROPERTY = "property"
    GENERAL = "general"


@dataclass
class ClassifiedQuestion:
    """Result of question classification."""
    original: str
    temporal: TemporalContext
    topic: Topic
    intent: QuestionIntent
    confidence: float
    keywords_matched: List[str]


# Keyword patterns for temporal classification
TEMPORAL_PATTERNS = {
    TemporalContext.PAST: [
        r"\b(did|was|were|had|happened|occurred|experienced|faced)\b",
        r"\b(when did|have you|have i|in the past|previously|earlier)\b",
        r"\b(last year|last month|ago|before|already|used to)\b",
        r"\b(faced|suffered|went through|underwent)\b"
    ],
    TemporalContext.PRESENT: [
        r"\b(is|am|are|currently|now|at present|these days)\b",
        r"\b(happening|ongoing|facing|experiencing)\b",
        r"\b(today|this year|this month|right now|at the moment)\b",
        r"\b(how is|what is|why is|why am)\b"
    ],
    TemporalContext.FUTURE: [
        r"\b(will|shall|would|going to|likely to)\b",
        r"\b(when will|prediction|forecast|future|upcoming)\b",
        r"\b(next year|next month|soon|eventually|someday)\b",
        r"\b(expect|anticipate|hope|plan to)\b"
    ]
}

# Keyword patterns for topic classification
TOPIC_PATTERNS = {
    Topic.CAREER: [
        r"\b(job|career|work|profession|business|promotion|boss|employment)\b",
        r"\b(company|office|salary|position|role|colleague|workplace)\b",
        r"\b(success|achievement|recognition|authority|status|fame)\b",
        r"\b(10th house|10th lord|dashamsha|d10)\b"
    ],
    Topic.MARRIAGE: [
        r"\b(marriage|marry|married|spouse|husband|wife|partner|wedding)\b",
        r"\b(relationship|love|romance|dating|engagement)\b",
        r"\b(7th house|7th lord|navamsha|d9|kalatra|upapada)\b",
        r"\b(compatibility|soulmate|life partner)\b"
    ],
    Topic.WEALTH: [
        r"\b(money|wealth|income|financial|earnings|savings|investment)\b",
        r"\b(rich|prosperity|fortune|abundance|profit|loss)\b",
        r"\b(2nd house|11th house|dhana yoga)\b",
        r"\b(property|assets|inheritance|lottery)\b"
    ],
    Topic.HEALTH: [
        r"\b(health|illness|disease|sick|medical|body|physical)\b",
        r"\b(hospital|doctor|surgery|medicine|treatment)\b",
        r"\b(6th house|8th house|longevity|fitness)\b",
        r"\b(mental|emotional|stress|anxiety|depression)\b"
    ],
    Topic.CHILDREN: [
        r"\b(child|children|baby|son|daughter|pregnancy|progeny)\b",
        r"\b(kids|conception|fertility|adoption)\b",
        r"\b(5th house|5th lord|putra|santana)\b"
    ],
    Topic.EDUCATION: [
        r"\b(education|study|exam|degree|learning|school|college)\b",
        r"\b(university|course|qualification|scholarship)\b",
        r"\b(4th house|5th house|vidya|knowledge)\b"
    ],
    Topic.TRAVEL: [
        r"\b(travel|abroad|foreign|journey|trip|relocation|migration)\b",
        r"\b(overseas|settle|move|visa|immigration)\b",
        r"\b(9th house|12th house)\b"
    ],
    Topic.SPIRITUAL: [
        r"\b(spiritual|meditation|religious|moksha|liberation|enlightenment)\b",
        r"\b(yoga|mantra|temple|god|divine|karma)\b",
        r"\b(12th house|ketu|jupiter)\b"
    ],
    Topic.FAMILY: [
        r"\b(family|parents|mother|father|sibling|brother|sister)\b",
        r"\b(home|domestic|household|relatives)\b",
        r"\b(4th house|3rd house)\b"
    ],
    Topic.PROPERTY: [
        r"\b(property|house|land|real estate|vehicle|home)\b",
        r"\b(construction|purchase|sell|rent)\b",
        r"\b(4th house|4th lord)\b"
    ]
}

# Intent patterns
INTENT_PATTERNS = {
    QuestionIntent.PREDICTION: [
        r"\b(will|shall|going to|likely|expect|future)\b",
        r"\b(predict|prediction|forecast|outcome)\b"
    ],
    QuestionIntent.VALIDATION: [
        r"\b(did|was|correct|confirm|verify|validate)\b",
        r"\b(happened because|due to|caused by)\b"
    ],
    QuestionIntent.EXPLANATION: [
        r"\b(why|how|reason|cause|explain|understand)\b",
        r"\b(what is|what does|meaning)\b"
    ],
    QuestionIntent.TIMING: [
        r"\b(when|timing|time|period|date|year|month)\b",
        r"\b(which dasha|during|after)\b"
    ]
}


def classify_temporal(question: str) -> Tuple[TemporalContext, float, List[str]]:
    """
    Classify question by temporal context.

    Args:
        question: User's question text

    Returns:
        Tuple of (TemporalContext, confidence, matched_keywords)
    """
    q_lower = question.lower()
    scores = {ctx: 0 for ctx in TemporalContext}
    matches = {ctx: [] for ctx in TemporalContext}

    for ctx, patterns in TEMPORAL_PATTERNS.items():
        for pattern in patterns:
            found = re.findall(pattern, q_lower)
            if found:
                scores[ctx] += len(found)
                matches[ctx].extend(found)

    # Get highest scoring context
    max_ctx = max(scores, key=scores.get)
    max_score = scores[max_ctx]
    total_score = sum(scores.values())

    if total_score == 0:
        # Default to FUTURE for astrological questions
        return TemporalContext.FUTURE, 0.5, []

    confidence = max_score / total_score if total_score > 0 else 0.5

    return max_ctx, confidence, matches[max_ctx]


def classify_topic(question: str) -> Tuple[Topic, float, List[str]]:
    """
    Classify question by life topic.

    Args:
        question: User's question text

    Returns:
        Tuple of (Topic, confidence, matched_keywords)
    """
    q_lower = question.lower()
    scores = {topic: 0 for topic in Topic}
    matches = {topic: [] for topic in Topic}

    for topic, patterns in TOPIC_PATTERNS.items():
        for pattern in patterns:
            found = re.findall(pattern, q_lower)
            if found:
                scores[topic] += len(found)
                matches[topic].extend(found)

    # Get highest scoring topic
    max_topic = max(scores, key=scores.get)
    max_score = scores[max_topic]
    total_score = sum(scores.values())

    if total_score == 0:
        return Topic.GENERAL, 0.5, []

    confidence = max_score / total_score if total_score > 0 else 0.5

    return max_topic, confidence, matches[max_topic]


def classify_intent(question: str) -> Tuple[QuestionIntent, float]:
    """
    Classify question by intent.

    Args:
        question: User's question text

    Returns:
        Tuple of (QuestionIntent, confidence)
    """
    q_lower = question.lower()
    scores = {intent: 0 for intent in QuestionIntent}

    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, q_lower):
                scores[intent] += 1

    max_intent = max(scores, key=scores.get)
    max_score = scores[max_intent]

    if max_score == 0:
        return QuestionIntent.GENERAL, 0.5

    return max_intent, min(0.9, 0.5 + max_score * 0.2)


def classify_question(question: str) -> ClassifiedQuestion:
    """
    Fully classify a question.

    Args:
        question: User's question text

    Returns:
        ClassifiedQuestion with all classifications
    """
    temporal, temporal_conf, temporal_matches = classify_temporal(question)
    topic, topic_conf, topic_matches = classify_topic(question)
    intent, intent_conf = classify_intent(question)

    # Overall confidence
    confidence = (temporal_conf + topic_conf + intent_conf) / 3

    # Combine matched keywords
    keywords = list(set(temporal_matches + topic_matches))

    return ClassifiedQuestion(
        original=question,
        temporal=temporal,
        topic=topic,
        intent=intent,
        confidence=confidence,
        keywords_matched=keywords
    )


def get_rule_types_for_question(classified: ClassifiedQuestion) -> List[str]:
    """
    Get appropriate rule types based on question classification.

    Args:
        classified: ClassifiedQuestion object

    Returns:
        List of rule types to query
    """
    rule_types = []

    # Based on temporal context
    if classified.temporal == TemporalContext.PAST:
        rule_types.extend(["event_house_mapping", "dasha", "house_lord"])
    elif classified.temporal == TemporalContext.PRESENT:
        rule_types.extend(["transit", "dasha", "planet_placement", "dignity"])
    else:  # FUTURE
        rule_types.extend(["timing", "dasha", "transit", "yoga"])

    # Based on topic
    topic_rules = {
        Topic.CAREER: ["house_lord", "planet_placement"],  # 10th house focus
        Topic.MARRIAGE: ["house_lord", "yoga", "stri_jataka"],  # 7th house focus
        Topic.WEALTH: ["yoga", "house_lord"],  # Dhana yogas
        Topic.HEALTH: ["medical", "house_lord"],
        Topic.CHILDREN: ["house_lord", "yoga"],  # 5th house focus
        Topic.SPIRITUAL: ["yoga", "nakshatra"],
    }
    rule_types.extend(topic_rules.get(classified.topic, []))

    # Based on intent
    if classified.intent == QuestionIntent.TIMING:
        rule_types.extend(["timing", "transit"])
    elif classified.intent == QuestionIntent.EXPLANATION:
        rule_types.extend(["yoga", "planet_placement", "dignity"])

    # Deduplicate while preserving order
    seen = set()
    unique_rules = []
    for rt in rule_types:
        if rt not in seen:
            seen.add(rt)
            unique_rules.append(rt)

    return unique_rules


def get_houses_for_topic(topic: Topic) -> List[int]:
    """
    Get relevant houses for a topic.

    Args:
        topic: Topic enum

    Returns:
        List of house numbers
    """
    topic_houses = {
        Topic.CAREER: [10, 6, 2, 11],
        Topic.MARRIAGE: [7, 2, 11, 5],
        Topic.WEALTH: [2, 11, 5, 9],
        Topic.HEALTH: [1, 6, 8, 12],
        Topic.CHILDREN: [5, 9, 2],
        Topic.EDUCATION: [4, 5, 9],
        Topic.TRAVEL: [9, 12, 3, 7],
        Topic.SPIRITUAL: [9, 12, 5, 8],
        Topic.FAMILY: [4, 3, 9],
        Topic.PROPERTY: [4, 2, 11],
        Topic.GENERAL: [1, 10, 7, 4]
    }
    return topic_houses.get(topic, [1, 10])


# Test
if __name__ == "__main__":
    test_questions = [
        "When will I get married?",
        "Why is my career stuck?",
        "Did my father's death occur in Saturn dasha?",
        "How is my health currently?",
        "Will I get a promotion next year?",
        "When will I have children?",
        "Should I invest in property now?",
        "What spiritual practices suit me?",
        "When will I travel abroad?",
        "Why did my business fail?",
    ]

    print("=== Question Classification Tests ===\n")

    for q in test_questions:
        result = classify_question(q)
        rule_types = get_rule_types_for_question(result)
        houses = get_houses_for_topic(result.topic)

        print(f"Q: {q}")
        print(f"  Temporal: {result.temporal.value}")
        print(f"  Topic: {result.topic.value}")
        print(f"  Intent: {result.intent.value}")
        print(f"  Confidence: {result.confidence:.2f}")
        print(f"  Rule types: {rule_types[:5]}")
        print(f"  Houses: {houses}")
        print()
