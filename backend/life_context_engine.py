"""
Life Context Engine
====================

Provides age-aware, gender-sensitive, life-stage-based filtering for horoscope reports.

Key Features:
1. Calculate current age from DOB
2. Map age to life stages (childhood -> education -> career_launch -> establishment -> peak -> transition -> wisdom)
3. Gender inference from Indian names
4. Chapter importance weighting per life stage
5. Natural event age windows by gender/culture

This enables the horoscope engine to think: "This is a 34-year-old male -
marriage timing is urgent, career is primary, children questions are relevant."
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import date, datetime
from enum import Enum
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# ENUMS AND BASE DATA CLASSES
# =============================================================================

class Gender(Enum):
    MALE = "male"
    FEMALE = "female"
    UNKNOWN = "unknown"


class LifeStageType(Enum):
    CHILDHOOD = "childhood"           # 0-12
    ADOLESCENCE = "adolescence"       # 13-18
    EDUCATION = "education"           # 19-25
    CAREER_LAUNCH = "career_launch"   # 26-32
    ESTABLISHMENT = "establishment"   # 33-42
    PEAK = "peak"                     # 43-55
    TRANSITION = "transition"         # 56-65
    WISDOM = "wisdom"                 # 66+


@dataclass
class AgeRange:
    """Defines an age range for life events."""
    min_age: int
    max_age: int

    def contains(self, age: int) -> bool:
        return self.min_age <= age <= self.max_age

    def distance_from(self, age: int) -> int:
        """How far is the age from this range? 0 if inside."""
        if age < self.min_age:
            return self.min_age - age
        elif age > self.max_age:
            return age - self.max_age
        return 0


@dataclass
class LifeStageConcerns:
    """What matters at each life stage."""
    stage: LifeStageType
    primary_concerns: List[str]      # Topics that get FULL analysis
    secondary_concerns: List[str]    # Topics that get BRIEF analysis
    irrelevant_topics: List[str]     # Topics to SKIP or minimize
    focus_houses: List[int]          # Bhavas most relevant at this stage
    focus_planets: List[str]         # Planets most relevant at this stage
    chapter_weights: Dict[int, float]  # Chapter number -> importance weight (0.0-1.0)


@dataclass
class NaturalEventAges:
    """Expected ages for life events by gender and culture."""
    gender: Gender
    culture: str

    # Expected age ranges for major events
    education_start: Tuple[int, int] = (5, 6)
    education_completion: Tuple[int, int] = (21, 26)
    career_start: Tuple[int, int] = (22, 28)
    marriage_age: Tuple[int, int] = (26, 32)
    first_child_age: Tuple[int, int] = (28, 35)
    career_peak: Tuple[int, int] = (40, 55)
    retirement: Tuple[int, int] = (58, 65)

    def get_event_relevance(self, event: str, current_age: int) -> float:
        """Calculate how relevant an event is at current age (0.0-1.0)."""
        ranges = {
            "marriage": self.marriage_age,
            "children": self.first_child_age,
            "career": self.career_peak,
            "education": self.education_completion,
            "retirement": self.retirement,
            "career_start": self.career_start,
        }
        if event not in ranges:
            return 0.5

        min_age, max_age = ranges[event]

        if min_age <= current_age <= max_age:
            return 1.0  # Prime window
        elif current_age < min_age:
            # Before window - still relevant but future-focused
            distance = min_age - current_age
            return max(0.3, 1.0 - (distance * 0.05))
        else:
            # Past window - may have happened or urgently needed
            distance = current_age - max_age
            # If just past window (within 5 years), still very relevant
            if distance <= 5:
                return 0.9
            return max(0.2, 0.7 - (distance * 0.03))


@dataclass
class LifeContext:
    """Complete life context for a native."""
    dob: date
    current_age: int
    gender: Gender
    gender_confidence: float
    life_stage: LifeStageType
    concerns: LifeStageConcerns
    event_ages: NaturalEventAges
    culture: str

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "dob": self.dob.isoformat() if self.dob else None,
            "current_age": self.current_age,
            "gender": self.gender.value,
            "gender_confidence": self.gender_confidence,
            "life_stage": self.life_stage.value,
            "primary_concerns": self.concerns.primary_concerns,
            "secondary_concerns": self.concerns.secondary_concerns,
            "irrelevant_topics": self.concerns.irrelevant_topics,
            "focus_houses": self.concerns.focus_houses,
            "culture": self.culture,
        }


# =============================================================================
# LIFE STAGE CONFIGURATIONS
# =============================================================================

# Chapter numbers in HoroscopeReport:
# 1: Birth Profile, 2: Personality, 3-14: Houses 1-12, 15: Yogas,
# 16: Dasha, 17: Current Period, 18: Transit, 19: Health, 20: Remedies

LIFE_STAGE_CONFIG: Dict[LifeStageType, LifeStageConcerns] = {
    LifeStageType.CHILDHOOD: LifeStageConcerns(
        stage=LifeStageType.CHILDHOOD,
        primary_concerns=["health", "education", "family"],
        secondary_concerns=["personality", "siblings"],
        irrelevant_topics=["marriage", "career", "children", "retirement", "property"],
        focus_houses=[1, 4, 5, 6],  # Self, Mother, Intelligence, Health
        focus_planets=["Moon", "Mercury", "Jupiter"],
        chapter_weights={
            1: 1.0, 2: 1.0,      # Profile, Personality
            3: 0.9, 4: 0.6,      # 1st Self, 2nd Family
            5: 0.7, 6: 0.9,      # 3rd Siblings, 4th Mother/Education
            7: 1.0, 8: 0.8,      # 5th Intelligence, 6th Health
            9: 0.1, 10: 0.3,     # 7th Marriage (irrelevant), 8th Longevity
            11: 0.5, 12: 0.2,    # 9th Fortune, 10th Career (future)
            13: 0.4, 14: 0.3,    # 11th Gains, 12th Loss
            15: 0.7, 16: 0.8,    # Yogas, Dasha
            17: 0.6, 18: 0.5,    # Current Period, Transit
            19: 1.0, 20: 0.6,    # Health, Remedies
        }
    ),

    LifeStageType.ADOLESCENCE: LifeStageConcerns(
        stage=LifeStageType.ADOLESCENCE,
        primary_concerns=["education", "personality", "health"],
        secondary_concerns=["skills", "early_relationships"],
        irrelevant_topics=["marriage", "children", "retirement", "property"],
        focus_houses=[1, 3, 4, 5, 9],
        focus_planets=["Mercury", "Moon", "Jupiter", "Mars"],
        chapter_weights={
            1: 1.0, 2: 1.0,
            3: 1.0, 4: 0.6, 5: 0.8, 6: 1.0,
            7: 1.0, 8: 0.7, 9: 0.3, 10: 0.5,
            11: 0.9, 12: 0.6, 13: 0.6, 14: 0.4,
            15: 0.8, 16: 0.9, 17: 0.7, 18: 0.6,
            19: 0.9, 20: 0.6,
        }
    ),

    LifeStageType.EDUCATION: LifeStageConcerns(
        stage=LifeStageType.EDUCATION,
        primary_concerns=["education", "career_preparation", "personality_development"],
        secondary_concerns=["romance", "travel", "skills", "independence"],
        irrelevant_topics=["children", "retirement", "property"],
        focus_houses=[4, 5, 9, 10, 3],
        focus_planets=["Mercury", "Jupiter", "Venus", "Sun"],
        chapter_weights={
            1: 1.0, 2: 1.0,
            3: 0.9, 4: 0.7, 5: 0.8, 6: 1.0,  # 4th Education
            7: 1.0, 8: 0.7, 9: 0.5, 10: 0.6,  # 7th starting marriage interest
            11: 1.0, 12: 0.8, 13: 0.7, 14: 0.5,  # 9th Higher Ed
            15: 0.9, 16: 1.0, 17: 0.8, 18: 0.7,
            19: 0.7, 20: 0.6,
        }
    ),

    LifeStageType.CAREER_LAUNCH: LifeStageConcerns(
        stage=LifeStageType.CAREER_LAUNCH,
        primary_concerns=["career", "marriage", "wealth_building", "independence"],
        secondary_concerns=["education_completion", "travel", "relationships"],
        irrelevant_topics=["retirement", "grandchildren"],
        focus_houses=[10, 7, 2, 11, 6],
        focus_planets=["Sun", "Saturn", "Venus", "Jupiter", "Mercury"],
        chapter_weights={
            1: 1.0, 2: 1.0,
            3: 0.8, 4: 0.8, 5: 0.7, 6: 0.7,
            7: 0.7, 8: 0.7, 9: 1.0, 10: 0.7,  # 7th Marriage PRIMARY
            11: 0.8, 12: 1.0, 13: 0.9, 14: 0.6,  # 10th Career PRIMARY
            15: 0.9, 16: 1.0, 17: 1.0, 18: 0.8,
            19: 0.7, 20: 0.7,
        }
    ),

    LifeStageType.ESTABLISHMENT: LifeStageConcerns(
        stage=LifeStageType.ESTABLISHMENT,
        primary_concerns=["career_growth", "children", "property", "wealth"],
        secondary_concerns=["marriage_stability", "health_management", "parents"],
        irrelevant_topics=["education", "retirement"],
        focus_houses=[10, 5, 4, 2, 11, 7],
        focus_planets=["Jupiter", "Venus", "Saturn", "Mars", "Moon"],
        chapter_weights={
            1: 1.0, 2: 1.0,
            3: 0.8, 4: 0.9, 5: 0.7, 6: 0.9,  # 4th Property
            7: 1.0, 8: 0.8, 9: 0.9, 10: 0.7,  # 5th Children PRIMARY
            11: 0.8, 12: 1.0, 13: 1.0, 14: 0.6,  # 10th Career, 11th Gains
            15: 0.9, 16: 1.0, 17: 1.0, 18: 0.9,
            19: 0.8, 20: 0.7,
        }
    ),

    LifeStageType.PEAK: LifeStageConcerns(
        stage=LifeStageType.PEAK,
        primary_concerns=["career_peak", "wealth_accumulation", "children_welfare"],
        secondary_concerns=["health", "legacy", "authority", "children_marriage"],
        irrelevant_topics=["education", "own_marriage"],
        focus_houses=[10, 11, 2, 5, 9, 1],
        focus_planets=["Sun", "Jupiter", "Saturn", "Mars"],
        chapter_weights={
            1: 1.0, 2: 1.0,
            3: 0.9, 4: 0.9, 5: 0.7, 6: 0.8,
            7: 0.9, 8: 0.9, 9: 0.7, 10: 0.8,  # Health becoming important
            11: 0.9, 12: 1.0, 13: 1.0, 14: 0.7,  # Career Peak, Gains
            15: 0.9, 16: 1.0, 17: 1.0, 18: 0.9,
            19: 0.9, 20: 0.8,
        }
    ),

    LifeStageType.TRANSITION: LifeStageConcerns(
        stage=LifeStageType.TRANSITION,
        primary_concerns=["health", "retirement_planning", "legacy", "grandchildren"],
        secondary_concerns=["spirituality", "wealth_preservation", "children_settlement"],
        irrelevant_topics=["education", "career_start", "own_marriage", "own_children"],
        focus_houses=[1, 6, 8, 12, 9, 5],
        focus_planets=["Saturn", "Jupiter", "Ketu", "Sun", "Moon"],
        chapter_weights={
            1: 1.0, 2: 1.0,
            3: 1.0, 4: 0.8, 5: 0.6, 6: 0.8,  # Self/Health PRIMARY
            7: 0.8, 8: 1.0, 9: 0.6, 10: 1.0,  # 6th Health, 8th Longevity
            11: 1.0, 12: 0.7, 13: 0.7, 14: 1.0,  # 9th Dharma, 12th Liberation
            15: 0.8, 16: 1.0, 17: 1.0, 18: 0.9,
            19: 1.0, 20: 0.9,  # Health, Remedies very important
        }
    ),

    LifeStageType.WISDOM: LifeStageConcerns(
        stage=LifeStageType.WISDOM,
        primary_concerns=["health", "spirituality", "family_welfare", "peace"],
        secondary_concerns=["legacy", "grandchildren", "moksha"],
        irrelevant_topics=["career", "marriage", "children_birth", "education", "wealth_building"],
        focus_houses=[9, 12, 1, 8, 5],
        focus_planets=["Jupiter", "Ketu", "Saturn", "Moon"],
        chapter_weights={
            1: 1.0, 2: 1.0,
            3: 1.0, 4: 0.6, 5: 0.5, 6: 0.7,  # Self/Health PRIMARY
            7: 0.6, 8: 1.0, 9: 0.5, 10: 1.0,  # 6th Health, 8th Longevity
            11: 1.0, 12: 0.5, 13: 0.5, 14: 1.0,  # 9th Dharma, 12th Moksha
            15: 0.7, 16: 1.0, 17: 1.0, 18: 0.8,
            19: 1.0, 20: 1.0,  # Health, Remedies critical
        }
    ),
}


# =============================================================================
# NATURAL EVENT AGES BY GENDER AND CULTURE
# =============================================================================

NATURAL_EVENT_AGES_INDIAN_MALE = NaturalEventAges(
    gender=Gender.MALE,
    culture="indian",
    education_start=(5, 6),
    education_completion=(21, 26),
    career_start=(22, 28),
    marriage_age=(26, 32),
    first_child_age=(28, 36),
    career_peak=(42, 55),
    retirement=(58, 65)
)

NATURAL_EVENT_AGES_INDIAN_FEMALE = NaturalEventAges(
    gender=Gender.FEMALE,
    culture="indian",
    education_start=(5, 6),
    education_completion=(21, 25),
    career_start=(22, 26),
    marriage_age=(22, 28),
    first_child_age=(24, 32),
    career_peak=(38, 50),
    retirement=(55, 60)
)

NATURAL_EVENT_AGES_WESTERN_MALE = NaturalEventAges(
    gender=Gender.MALE,
    culture="western",
    education_start=(5, 6),
    education_completion=(22, 28),
    career_start=(22, 30),
    marriage_age=(28, 38),
    first_child_age=(30, 42),
    career_peak=(45, 60),
    retirement=(62, 70)
)

NATURAL_EVENT_AGES_WESTERN_FEMALE = NaturalEventAges(
    gender=Gender.FEMALE,
    culture="western",
    education_start=(5, 6),
    education_completion=(22, 28),
    career_start=(22, 30),
    marriage_age=(26, 35),
    first_child_age=(28, 40),
    career_peak=(42, 58),
    retirement=(60, 68)
)

# Registry for lookup
NATURAL_EVENT_AGES_REGISTRY = {
    ("indian", Gender.MALE): NATURAL_EVENT_AGES_INDIAN_MALE,
    ("indian", Gender.FEMALE): NATURAL_EVENT_AGES_INDIAN_FEMALE,
    ("indian", Gender.UNKNOWN): NATURAL_EVENT_AGES_INDIAN_MALE,  # Default
    ("western", Gender.MALE): NATURAL_EVENT_AGES_WESTERN_MALE,
    ("western", Gender.FEMALE): NATURAL_EVENT_AGES_WESTERN_FEMALE,
    ("western", Gender.UNKNOWN): NATURAL_EVENT_AGES_WESTERN_MALE,
}


# =============================================================================
# LIFE CONTEXT ENGINE
# =============================================================================

class LifeContextEngine:
    """
    Computes life context (age, stage, gender) and filters horoscope
    chapters to focus on what matters for THIS person at THIS age.

    Usage:
        engine = LifeContextEngine()
        context = engine.get_life_context(dob=date(1990, 5, 15), name="Rahul Kumar")

        # Filter report chapters
        filtered = engine.filter_chapters(chapters, context)

        # Get topic relevance
        relevance = engine.get_topic_relevance_score(context, "marriage")
    """

    # Indian name patterns for gender inference
    MALE_NAME_ENDINGS = [
        "kumar", "raj", "deep", "dev", "esh", "an", "in", "ram", "krishna",
        "mohan", "lal", "chand", "nath", "pal", "singh", "verma", "gupta",
        "sharma", "prasad", "das", "dutta", "babu", "ji", "bhai"
    ]
    FEMALE_NAME_ENDINGS = [
        "kumari", "devi", "lakshmi", "priya", "rani", "ben", "bai", "amma",
        "ya", "sha", "tha", "ni", "ti", "sri", "shri", "ka", "ki", "vi"
    ]

    MALE_FIRST_NAMES = {
        "rahul", "amit", "vijay", "rajesh", "suresh", "mahesh", "ganesh",
        "anil", "sunil", "sanjay", "ravi", "kiran", "arjun", "arun",
        "vikram", "nikhil", "rohit", "sachin", "praveen", "vinod", "rakesh",
        "manish", "mukesh", "dinesh", "ramesh", "naresh", "umesh", "lokesh",
        "prakash", "subhash", "ashok", "alok", "deepak", "vivek", "abhishek",
        "satish", "girish", "harish", "paresh", "jitesh", "hitesh", "ritesh",
        "sudhir", "mohan", "sohan", "rohan", "kishan", "gopal", "shyam",
        "krishna", "vishnu", "shiva", "ram", "lakshman", "bharat", "shatrughan"
    }
    FEMALE_FIRST_NAMES = {
        "priya", "neha", "pooja", "anjali", "sunita", "anita", "kavita",
        "meena", "seema", "rekha", "geeta", "sita", "radha", "lakshmi",
        "divya", "shreya", "sneha", "nisha", "ritu", "swati", "preeti",
        "mamta", "suman", "kiran", "jyoti", "shanti", "padma", "kamla",
        "sarita", "savita", "anupama", "archana", "rashmi", "shubha",
        "madhu", "sudha", "usha", "asha", "nirmala", "vimala", "kamala",
        "pushpa", "kusum", "saroj", "manju", "renu", "meenakshi", "parvati"
    }

    def __init__(self, culture: str = "indian"):
        """
        Initialize engine with cultural defaults.

        Args:
            culture: "indian" or "western" (affects event age expectations)
        """
        self.culture = culture
        logger.info(f"LifeContextEngine initialized with culture: {culture}")

    def calculate_age(self, dob: date) -> int:
        """Calculate current age from date of birth."""
        if not dob:
            return 35  # Default if unknown

        today = date.today()
        age = today.year - dob.year

        # Adjust if birthday hasn't occurred yet this year
        if (today.month, today.day) < (dob.month, dob.day):
            age -= 1

        return max(0, age)

    def determine_life_stage(self, age: int) -> LifeStageType:
        """Map age to life stage."""
        stage_ranges = [
            (0, 12, LifeStageType.CHILDHOOD),
            (13, 18, LifeStageType.ADOLESCENCE),
            (19, 25, LifeStageType.EDUCATION),
            (26, 32, LifeStageType.CAREER_LAUNCH),
            (33, 42, LifeStageType.ESTABLISHMENT),
            (43, 55, LifeStageType.PEAK),
            (56, 65, LifeStageType.TRANSITION),
            (66, 150, LifeStageType.WISDOM),
        ]

        for min_age, max_age, stage in stage_ranges:
            if min_age <= age <= max_age:
                return stage

        return LifeStageType.WISDOM  # Default for very old

    def infer_gender_from_name(self, name: str) -> Tuple[Gender, float]:
        """
        Infer gender from Indian name patterns.

        Returns:
            Tuple of (Gender, confidence 0.0-1.0)
        """
        if not name:
            return Gender.UNKNOWN, 0.0

        name_lower = name.lower().strip()
        parts = name_lower.split()
        first_name = parts[0] if parts else ""
        full_name = name_lower

        # Check explicit first names first (highest confidence)
        if first_name in self.MALE_FIRST_NAMES:
            return Gender.MALE, 0.95
        if first_name in self.FEMALE_FIRST_NAMES:
            return Gender.FEMALE, 0.95

        # Check for explicit gender markers in full name
        if "kumari" in full_name or "devi" in full_name:
            return Gender.FEMALE, 0.92
        if "kumar" in full_name and "kumari" not in full_name:
            return Gender.MALE, 0.92

        # Score based on endings
        male_score = 0
        female_score = 0

        for ending in self.MALE_NAME_ENDINGS:
            if first_name.endswith(ending) or full_name.endswith(ending):
                male_score += 1

        for ending in self.FEMALE_NAME_ENDINGS:
            if first_name.endswith(ending) or full_name.endswith(ending):
                female_score += 1

        if male_score > female_score:
            confidence = min(0.85, 0.5 + (male_score * 0.12))
            return Gender.MALE, confidence
        elif female_score > male_score:
            confidence = min(0.85, 0.5 + (female_score * 0.12))
            return Gender.FEMALE, confidence

        # Fallback: check if first name ends in 'a' or 'i' (common female ending)
        if len(first_name) > 3:
            if first_name.endswith('a') and not first_name.endswith(('ra', 'na', 'da', 'ta', 'la')):
                return Gender.FEMALE, 0.55
            if first_name.endswith('i') and not first_name.endswith(('ji', 'ri')):
                return Gender.FEMALE, 0.52

        return Gender.UNKNOWN, 0.0

    def get_life_context(
        self,
        dob: date,
        name: str = None,
        gender: Gender = None,
        culture: str = None
    ) -> LifeContext:
        """
        Build complete life context for a native.

        Args:
            dob: Date of birth
            name: Name (for gender inference if gender not provided)
            gender: Explicit gender (overrides inference)
            culture: Override culture setting

        Returns:
            LifeContext with all computed information
        """
        culture = culture or self.culture
        current_age = self.calculate_age(dob)
        life_stage = self.determine_life_stage(current_age)

        # Determine gender
        if gender and gender != Gender.UNKNOWN:
            final_gender = gender
            gender_confidence = 1.0
        elif name:
            final_gender, gender_confidence = self.infer_gender_from_name(name)
        else:
            final_gender = Gender.UNKNOWN
            gender_confidence = 0.0

        # Get life stage concerns
        concerns = LIFE_STAGE_CONFIG.get(
            life_stage,
            LIFE_STAGE_CONFIG[LifeStageType.ESTABLISHMENT]
        )

        # Get natural event ages
        event_ages_key = (culture, final_gender)
        event_ages = NATURAL_EVENT_AGES_REGISTRY.get(
            event_ages_key,
            NATURAL_EVENT_AGES_INDIAN_MALE
        )

        return LifeContext(
            dob=dob,
            current_age=current_age,
            gender=final_gender,
            gender_confidence=gender_confidence,
            life_stage=life_stage,
            concerns=concerns,
            event_ages=event_ages,
            culture=culture
        )

    def get_chapter_importance(self, life_context: LifeContext, chapter_number: int) -> float:
        """
        Get importance weight for a specific chapter based on life stage.

        Args:
            life_context: The native's life context
            chapter_number: Chapter number (1-20)

        Returns:
            Float weight 0.0-1.0 indicating importance
        """
        return life_context.concerns.chapter_weights.get(chapter_number, 0.5)

    def should_include_topic(
        self,
        life_context: LifeContext,
        topic: str
    ) -> Tuple[bool, str]:
        """
        Determine if a topic should be included in the report.

        Args:
            life_context: The native's life context
            topic: Topic name (marriage, career, children, etc.)

        Returns:
            Tuple of (should_include, reason)
        """
        topic_lower = topic.lower()

        if topic_lower in life_context.concerns.irrelevant_topics:
            return False, f"Not relevant at {life_context.life_stage.value} stage (age {life_context.current_age})"

        if topic_lower in life_context.concerns.primary_concerns:
            return True, f"Primary concern at age {life_context.current_age}"

        if topic_lower in life_context.concerns.secondary_concerns:
            return True, f"Secondary concern at {life_context.life_stage.value} stage"

        return True, "General relevance"

    def get_topic_relevance_score(
        self,
        life_context: LifeContext,
        topic: str
    ) -> float:
        """
        Get relevance score for a topic (0.0-1.0).

        Considers:
        1. Life stage primary/secondary concerns
        2. Natural event age proximity
        3. Gender-specific adjustments
        """
        topic_lower = topic.lower()
        base_score = 0.5

        # Life stage adjustment
        if topic_lower in life_context.concerns.primary_concerns:
            base_score = 1.0
        elif topic_lower in life_context.concerns.secondary_concerns:
            base_score = 0.75
        elif topic_lower in life_context.concerns.irrelevant_topics:
            base_score = 0.1

        # Natural event age adjustment
        event_relevance = life_context.event_ages.get_event_relevance(
            topic_lower, life_context.current_age
        )

        # Combine scores (60% life stage, 40% event timing)
        final_score = (base_score * 0.6) + (event_relevance * 0.4)

        return min(1.0, final_score)

    def filter_chapters(
        self,
        chapters: List[Dict],
        life_context: LifeContext,
        min_importance: float = 0.3
    ) -> List[Dict]:
        """
        Filter and prioritize chapters based on life context.

        Args:
            chapters: List of chapter dictionaries from HoroscopeEngine
            life_context: Native's life context
            min_importance: Minimum importance threshold to include

        Returns:
            Filtered and sorted list of chapters with importance scores
        """
        filtered = []

        for chapter in chapters:
            # Get chapter number (handle both field names)
            chapter_num = chapter.get("chapter_number") or chapter.get("chapter") or 0
            importance = self.get_chapter_importance(life_context, chapter_num)

            if importance >= min_importance:
                chapter_copy = chapter.copy()
                chapter_copy["life_context_importance"] = importance
                chapter_copy["life_stage_relevance"] = life_context.life_stage.value
                filtered.append(chapter_copy)

        # Sort by importance (primary chapters first)
        filtered.sort(key=lambda x: x.get("life_context_importance", 0), reverse=True)

        return filtered

    def generate_life_stage_summary(self, life_context: LifeContext) -> str:
        """
        Generate a narrative summary of the current life stage.

        Returns:
            String summary for inclusion in report header
        """
        stage_narratives = {
            LifeStageType.CHILDHOOD: "in the formative years when health, education, and family bonds are paramount",
            LifeStageType.ADOLESCENCE: "in adolescence, focusing on education, self-discovery, and developing skills",
            LifeStageType.EDUCATION: "in the education phase, completing studies and preparing for career",
            LifeStageType.CAREER_LAUNCH: "launching your career while also considering marriage and relationships",
            LifeStageType.ESTABLISHMENT: "in the establishment phase, building career, family, and wealth",
            LifeStageType.PEAK: "at the peak of career and life, focused on achievement, legacy, and family welfare",
            LifeStageType.TRANSITION: "in transition toward a new life phase, balancing health, retirement, and family",
            LifeStageType.WISDOM: "in the wisdom years, focused on health, spirituality, peace, and family welfare"
        }

        narrative = stage_narratives.get(
            life_context.life_stage,
            "at this stage of life"
        )

        gender_str = ""
        if life_context.gender != Gender.UNKNOWN:
            gender_str = f"As a {life_context.gender.value}, "

        primary = ", ".join(life_context.concerns.primary_concerns[:3])

        return (
            f"At age {life_context.current_age}, you are {narrative}. "
            f"{gender_str}this report prioritizes: {primary}."
        )

    def get_relevant_questions_for_age(
        self,
        life_context: LifeContext
    ) -> List[Dict]:
        """
        Get age-appropriate retrospective questions.

        Returns list of questions relevant to someone of this age.
        """
        age = life_context.current_age
        questions = []

        # Education questions (if age > 20)
        if age > 20:
            questions.append({
                "category": "education",
                "question": "Did you complete higher education? At what age?",
                "relevant_if_past": True,
            })

        # Career questions (if age > 25)
        if age > 25:
            questions.append({
                "category": "career",
                "question": "When did you get your first significant job?",
                "relevant_if_past": True,
            })

        # Marriage questions (if age > natural marriage window start)
        marriage_start = life_context.event_ages.marriage_age[0]
        if age > marriage_start:
            questions.append({
                "category": "marriage",
                "question": "Are you married? If yes, at what age did you marry?",
                "relevant_if_past": True,
            })

        # Children questions (if age > 30)
        if age > 30:
            questions.append({
                "category": "children",
                "question": "Do you have children? If yes, when was your first child born?",
                "relevant_if_past": True,
            })

        # Health questions (if age > 40)
        if age > 40:
            questions.append({
                "category": "health",
                "question": "Have you experienced any major health issues? At what age?",
                "relevant_if_past": True,
            })

        # Parent health questions (if age > 35)
        if age > 35:
            questions.append({
                "category": "family",
                "question": "Have you experienced the loss of a parent? At what age?",
                "relevant_if_past": True,
            })

        return questions

    # =========================================================================
    # TEMPORAL NARRATIVE METHODS (Past/Present/Future)
    # =========================================================================

    def get_past_chapters(
        self,
        life_context: LifeContext,
        dasha_data: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Get chapters/events that are PAST (already happened based on age).

        Args:
            life_context: Native's life context
            dasha_data: Optional dasha timeline data

        Returns:
            List of past events with their natural windows and likely dashas
        """
        past_events = []
        age = life_context.current_age
        event_ages = life_context.event_ages

        # Check which events have passed their natural window
        event_checks = [
            ("education_completion", event_ages.education_completion, "education"),
            ("career_start", event_ages.career_start, "career"),
            ("marriage", event_ages.marriage_age, "marriage"),
            ("first_child", event_ages.first_child_age, "children"),
        ]

        for event_name, age_range, topic in event_checks:
            min_age, max_age = age_range

            if age > min_age:
                # Event window has started or passed
                status = "completed" if age > max_age else "in_progress"
                past_events.append({
                    "event": event_name,
                    "topic": topic,
                    "natural_window": age_range,
                    "window_status": status,
                    "current_age": age,
                    "years_since_window_start": age - min_age,
                    "years_since_window_end": max(0, age - max_age),
                    "temporal_section": "past" if age > max_age else "present_past",
                    "narrative_hint": self._get_past_narrative_hint(event_name, age, age_range)
                })

        return past_events

    def get_present_chapters(
        self,
        life_context: LifeContext,
        dasha_data: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Get chapters relevant to PRESENT situation.

        Args:
            life_context: Native's life context
            dasha_data: Current dasha information

        Returns:
            List of present-focused chapter configurations
        """
        present = []

        # Current dasha period (if provided)
        current_md = dasha_data.get("current_maha_dasha", "") if dasha_data else ""
        current_ad = dasha_data.get("current_antar_dasha", "") if dasha_data else ""

        # Primary concerns are PRESENT focus
        for concern in life_context.concerns.primary_concerns:
            present.append({
                "topic": concern,
                "priority": "primary",
                "life_stage": life_context.life_stage.value,
                "current_age": life_context.current_age,
                "current_dasha": f"{current_md}-{current_ad}" if current_md else "Unknown",
                "temporal_section": "present",
                "focus_houses": life_context.concerns.focus_houses,
                "focus_planets": life_context.concerns.focus_planets,
                "narrative_hint": f"Currently focused on {concern} at age {life_context.current_age}"
            })

        # Secondary concerns also present
        for concern in life_context.concerns.secondary_concerns[:3]:
            present.append({
                "topic": concern,
                "priority": "secondary",
                "life_stage": life_context.life_stage.value,
                "temporal_section": "present",
                "narrative_hint": f"Secondary focus on {concern}"
            })

        return present

    def get_future_chapters(
        self,
        life_context: LifeContext,
        dasha_data: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Get chapters/events that are FUTURE (expected to happen).

        Args:
            life_context: Native's life context
            dasha_data: Optional dasha timeline data

        Returns:
            List of future events with timing predictions
        """
        future_events = []
        age = life_context.current_age
        event_ages = life_context.event_ages

        # Events that haven't reached their natural window
        event_checks = [
            ("education_completion", event_ages.education_completion, "education"),
            ("career_start", event_ages.career_start, "career"),
            ("marriage", event_ages.marriage_age, "marriage"),
            ("first_child", event_ages.first_child_age, "children"),
            ("career_peak", event_ages.career_peak, "career_peak"),
            ("retirement", event_ages.retirement, "retirement"),
        ]

        for event_name, age_range, topic in event_checks:
            min_age, max_age = age_range

            if age < min_age:
                # Event is in future
                future_events.append({
                    "event": event_name,
                    "topic": topic,
                    "natural_window": age_range,
                    "years_until_window": min_age - age,
                    "temporal_section": "future",
                    "urgency": "distant" if (min_age - age) > 10 else "approaching",
                    "narrative_hint": self._get_future_narrative_hint(event_name, age, age_range)
                })
            elif age >= min_age and age <= max_age:
                # Currently in window - still relevant for future analysis
                future_events.append({
                    "event": event_name,
                    "topic": topic,
                    "natural_window": age_range,
                    "years_remaining_in_window": max_age - age,
                    "temporal_section": "future_imminent",
                    "urgency": "active_window",
                    "narrative_hint": f"{event_name} window is active - {max_age - age} years remaining"
                })

        return future_events

    def generate_temporal_narrative(
        self,
        life_context: LifeContext,
        topic: str,
        dasha_data: Optional[Dict] = None
    ) -> Dict:
        """
        Generate a complete temporal narrative for a topic.

        Returns a structure with past, present, and future sections.

        Args:
            life_context: Native's life context
            topic: Topic to analyze (marriage, career, etc.)
            dasha_data: Optional dasha information

        Returns:
            Dict with past, present, future narrative sections
        """
        event_ages = life_context.event_ages
        age = life_context.current_age

        # Map topics to event age attributes
        topic_to_event = {
            "marriage": event_ages.marriage_age,
            "children": event_ages.first_child_age,
            "career": event_ages.career_start,
            "career_peak": event_ages.career_peak,
            "education": event_ages.education_completion,
            "retirement": event_ages.retirement,
        }

        event_range = topic_to_event.get(topic, (25, 40))
        min_age, max_age = event_range

        # Determine temporal context
        if age > max_age:
            temporal_status = "past"
        elif age >= min_age:
            temporal_status = "present"
        else:
            temporal_status = "future"

        # Current dasha
        current_md = dasha_data.get("current_maha_dasha", "Unknown") if dasha_data else "Unknown"
        current_ad = dasha_data.get("current_antar_dasha", "") if dasha_data else ""

        narrative = {
            "topic": topic,
            "current_age": age,
            "natural_window": event_range,
            "temporal_status": temporal_status,
            "current_dasha": f"{current_md}-{current_ad}" if current_ad else current_md,

            "past": {
                "header": "What Happened (Past)",
                "content": self._generate_past_section(topic, age, event_range, life_context),
                "has_content": age > min_age
            },

            "present": {
                "header": "Current Situation (Present)",
                "content": self._generate_present_section(topic, age, event_range, life_context, dasha_data),
                "has_content": True  # Always have present
            },

            "future": {
                "header": "Timing Recommendation (Future)",
                "content": self._generate_future_section(topic, age, event_range, life_context),
                "has_content": age < max_age + 10  # Still relevant if within 10 years of window
            }
        }

        return narrative

    def _get_past_narrative_hint(self, event: str, age: int, age_range: Tuple[int, int]) -> str:
        """Generate hint for past narrative section."""
        min_age, max_age = age_range
        years_past = age - max_age

        if years_past <= 0:
            return f"The {event.replace('_', ' ')} window ({min_age}-{max_age}) is currently active."
        elif years_past <= 5:
            return f"The {event.replace('_', ' ')} window ended {years_past} years ago. Event may have occurred recently."
        else:
            return f"The natural {event.replace('_', ' ')} window ({min_age}-{max_age}) passed {years_past} years ago."

    def _get_future_narrative_hint(self, event: str, age: int, age_range: Tuple[int, int]) -> str:
        """Generate hint for future narrative section."""
        min_age, max_age = age_range
        years_until = min_age - age

        if years_until <= 3:
            return f"{event.replace('_', ' ')} window approaching in {years_until} years (age {min_age}-{max_age})."
        else:
            return f"{event.replace('_', ' ')} expected during ages {min_age}-{max_age} ({years_until} years from now)."

    def _generate_past_section(
        self,
        topic: str,
        age: int,
        event_range: Tuple[int, int],
        life_context: LifeContext
    ) -> str:
        """Generate past section narrative."""
        min_age, max_age = event_range

        if age < min_age:
            return f"The natural {topic} window ({min_age}-{max_age}) has not yet begun."

        years_since_start = age - min_age
        years_past_window = max(0, age - max_age)

        if years_past_window > 0:
            return (
                f"Your natural {topic} window ({min_age}-{max_age}) occurred "
                f"{years_since_start} years ago. During this period, the dasha "
                f"periods running would have influenced the timing and outcome of "
                f"{topic}-related events."
            )
        else:
            return (
                f"You entered your natural {topic} window {years_since_start} years ago "
                f"(ages {min_age}-{max_age}). You are currently in this active window."
            )

    def _generate_present_section(
        self,
        topic: str,
        age: int,
        event_range: Tuple[int, int],
        life_context: LifeContext,
        dasha_data: Optional[Dict]
    ) -> str:
        """Generate present section narrative."""
        current_md = dasha_data.get("current_maha_dasha", "Unknown") if dasha_data else "Unknown"
        current_ad = dasha_data.get("current_antar_dasha", "") if dasha_data else ""

        dasha_str = f"{current_md}-{current_ad}" if current_ad else current_md
        stage = life_context.life_stage.value

        relevance = life_context.event_ages.get_event_relevance(topic, age)

        return (
            f"You are currently in the {stage} life stage at age {age}. "
            f"Running {dasha_str} period. {topic.capitalize()} relevance: {relevance*100:.0f}%. "
            f"Primary concerns at this stage: {', '.join(life_context.concerns.primary_concerns[:3])}."
        )

    def _generate_future_section(
        self,
        topic: str,
        age: int,
        event_range: Tuple[int, int],
        life_context: LifeContext
    ) -> str:
        """Generate future section narrative."""
        min_age, max_age = event_range

        if age > max_age:
            years_past = age - max_age
            if years_past <= 5:
                return (
                    f"While the natural {topic} window has passed, there may still be "
                    f"opportunities during favorable dasha periods. Look for Jupiter or "
                    f"Venus periods connected to relevant houses."
                )
            else:
                return (
                    f"The primary {topic} window has passed. Future focus should be on "
                    f"related areas: stability, growth, or the next life stage priorities."
                )
        elif age >= min_age:
            years_left = max_age - age
            return (
                f"You have {years_left} years remaining in the optimal {topic} window. "
                f"Look for favorable dasha periods and transits during this time."
            )
        else:
            years_until = min_age - age
            return (
                f"Your {topic} window begins in {years_until} years (ages {min_age}-{max_age}). "
                f"Preparation during current period will influence outcomes when window opens."
            )


# =============================================================================
# TEMPORAL CHAPTER DATA CLASS
# =============================================================================

@dataclass
class TemporalChapter:
    """A chapter with Past/Present/Future sections."""
    topic: str
    title: str

    # Context
    native_age: int
    life_stage: str
    current_dasha: str

    # Temporal sections
    past_narrative: str
    present_narrative: str
    future_narrative: str

    # Key data
    natural_event_window: Tuple[int, int]
    temporal_status: str  # past, present, future
    relevance_score: float

    # Additional
    key_planets: List[str] = field(default_factory=list)
    key_houses: List[int] = field(default_factory=list)
    confidence: float = 0.7


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def get_life_context_engine(culture: str = "indian") -> LifeContextEngine:
    """Get a LifeContextEngine instance."""
    return LifeContextEngine(culture=culture)


def parse_dob(dob_str: str) -> Optional[date]:
    """Parse date of birth string to date object."""
    if not dob_str:
        return None

    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%Y/%m/%d",
        "%d.%m.%Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(dob_str, fmt).date()
        except ValueError:
            continue

    logger.warning(f"Could not parse DOB: {dob_str}")
    return None
