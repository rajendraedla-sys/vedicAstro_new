"""
Life Profile Embedding Model (256-dimensional)

Converts confirmed life events and profile data into a 256-dimensional vector.
Used alongside chart embeddings for dual-vector similarity search.

Feature Groups (256 total):
- Career features (50 dims): Industry, function, progression
- Relationship features (40 dims): Marriage, children, family
- Health features (30 dims): Chronic conditions, major events
- Education features (25 dims): Level, field, achievements
- Financial features (25 dims): Wealth events, patterns
- Life events timeline (50 dims): Key event patterns
- Personality traits (36 dims): Observed characteristics
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import numpy as np


# Constants
EMBEDDING_DIM = 256

# Career categories
INDUSTRIES = [
    "technology", "finance", "healthcare", "education", "government",
    "manufacturing", "retail", "media", "legal", "consulting",
    "real_estate", "hospitality", "agriculture", "energy", "transportation",
    "arts", "sports", "nonprofit", "research", "other"
]

CAREER_FUNCTIONS = [
    "leadership", "management", "technical", "creative", "analytical",
    "sales", "operations", "administrative", "research", "teaching",
    "medical", "legal", "financial", "marketing", "engineering",
    "consulting", "entrepreneurship", "service", "skilled_trade", "other"
]

CAREER_LEVELS = [
    "entry", "junior", "mid", "senior", "lead",
    "manager", "director", "vp", "c_level", "founder"
]

# Relationship categories
RELATIONSHIP_STATUS = [
    "single", "dating", "engaged", "married", "separated",
    "divorced", "widowed", "remarried"
]

# Education levels
EDUCATION_LEVELS = [
    "primary", "secondary", "high_school", "vocational",
    "bachelors", "masters", "doctorate", "professional", "self_taught"
]

# Life event categories
EVENT_CATEGORIES = [
    "birth", "education", "career_start", "promotion", "career_change",
    "marriage", "childbirth", "divorce", "health_crisis", "accident",
    "relocation", "property_purchase", "financial_gain", "financial_loss",
    "recognition", "spiritual_event", "family_death", "travel", "legal_matter",
    "other"
]

# Personality traits (from observations)
PERSONALITY_TRAITS = [
    "ambitious", "analytical", "artistic", "assertive", "calm",
    "caring", "charismatic", "competitive", "confident", "creative",
    "detail_oriented", "diplomatic", "disciplined", "emotional", "empathetic",
    "energetic", "flexible", "focused", "generous", "independent",
    "intellectual", "introverted", "intuitive", "leader", "logical",
    "optimistic", "organized", "patient", "perfectionist", "persistent",
    "practical", "reserved", "resilient", "social", "spiritual", "traditional"
]


@dataclass
class LifeEvent:
    """Represents a confirmed life event."""
    category: str
    date: str
    age: int
    description: str
    impact: str  # "major", "moderate", "minor"
    domain: str  # "career", "relationship", "health", etc.
    confirmed: bool


@dataclass
class LifeProfile:
    """Complete life profile for embedding."""
    user_id: int
    career_history: List[Dict]
    relationships: Dict
    education: List[Dict]
    health_events: List[Dict]
    financial_events: List[Dict]
    life_events: List[LifeEvent]
    personality_observations: List[str]
    confirmed_events_count: int


class LifeEmbeddingModel:
    """
    Generates 256-dimensional embeddings from life profiles.
    """

    def __init__(self):
        """Initialize the embedding model."""
        self.dim = EMBEDDING_DIM

    def generate_embedding(self, profile: Dict) -> np.ndarray:
        """
        Generate 256-dim embedding from life profile.

        Args:
            profile: Life profile data

        Returns:
            256-dimensional numpy array (normalized)
        """
        features = []

        # 1. Career features (50 dims)
        career_features = self._encode_career(profile.get("career", {}))
        features.extend(career_features)

        # 2. Relationship features (40 dims)
        relationship_features = self._encode_relationships(profile.get("relationships", {}))
        features.extend(relationship_features)

        # 3. Health features (30 dims)
        health_features = self._encode_health(profile.get("health", {}))
        features.extend(health_features)

        # 4. Education features (25 dims)
        education_features = self._encode_education(profile.get("education", []))
        features.extend(education_features)

        # 5. Financial features (25 dims)
        financial_features = self._encode_financial(profile.get("financial", {}))
        features.extend(financial_features)

        # 6. Life events timeline (50 dims)
        timeline_features = self._encode_timeline(profile.get("life_events", []))
        features.extend(timeline_features)

        # 7. Personality traits (36 dims)
        personality_features = self._encode_personality(profile.get("personality", []))
        features.extend(personality_features)

        # Ensure exactly 256 dimensions
        embedding = np.array(features, dtype=np.float32)

        if len(embedding) < self.dim:
            embedding = np.pad(embedding, (0, self.dim - len(embedding)))
        elif len(embedding) > self.dim:
            embedding = embedding[:self.dim]

        # L2 normalize
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm

        return embedding

    def _encode_career(self, career: Dict) -> List[float]:
        """
        Encode career features (50 dimensions).

        - Industry one-hot (20 dims)
        - Function one-hot (20 dims)
        - Level encoding (1 dim)
        - Years of experience (1 dim)
        - Career changes count (1 dim)
        - Success indicators (7 dims)
        """
        features = []

        # Industry one-hot (20 dims)
        industry = career.get("industry", "other")
        industry_onehot = [0.0] * 20
        if industry in INDUSTRIES:
            industry_onehot[INDUSTRIES.index(industry)] = 1.0
        features.extend(industry_onehot)

        # Function one-hot (20 dims)
        function = career.get("function", "other")
        function_onehot = [0.0] * 20
        if function in CAREER_FUNCTIONS:
            function_onehot[CAREER_FUNCTIONS.index(function)] = 1.0
        features.extend(function_onehot)

        # Level (1 dim)
        level = career.get("level", "mid")
        level_idx = CAREER_LEVELS.index(level) if level in CAREER_LEVELS else 2
        features.append(level_idx / 9.0)

        # Years experience (1 dim)
        years = career.get("years_experience", 5)
        features.append(min(1.0, years / 40.0))

        # Career changes (1 dim)
        changes = career.get("career_changes", 0)
        features.append(min(1.0, changes / 5.0))

        # Success indicators (7 dims)
        features.append(1.0 if career.get("has_leadership", False) else 0.0)
        features.append(1.0 if career.get("has_recognition", False) else 0.0)
        features.append(1.0 if career.get("is_entrepreneur", False) else 0.0)
        features.append(1.0 if career.get("international_work", False) else 0.0)
        features.append(1.0 if career.get("rapid_advancement", False) else 0.0)
        features.append(1.0 if career.get("stable_tenure", False) else 0.0)
        features.append(career.get("satisfaction", 0.5))

        return features

    def _encode_relationships(self, relationships: Dict) -> List[float]:
        """
        Encode relationship features (40 dimensions).

        - Status encoding (8 dims)
        - Marriage details (10 dims)
        - Children (6 dims)
        - Family dynamics (16 dims)
        """
        features = []

        # Status one-hot (8 dims)
        status = relationships.get("status", "single")
        status_onehot = [0.0] * 8
        if status in RELATIONSHIP_STATUS:
            status_onehot[RELATIONSHIP_STATUS.index(status)] = 1.0
        features.extend(status_onehot)

        # Marriage details (10 dims)
        features.append(1.0 if relationships.get("ever_married", False) else 0.0)
        features.append(min(1.0, relationships.get("times_married", 0) / 3.0))
        features.append(relationships.get("marriage_age", 25) / 50.0)
        features.append(min(1.0, relationships.get("marriage_duration", 0) / 30.0))
        features.append(1.0 if relationships.get("happy_marriage", False) else 0.0)
        features.append(1.0 if relationships.get("arranged_marriage", False) else 0.0)
        features.append(1.0 if relationships.get("inter_caste", False) else 0.0)
        features.append(1.0 if relationships.get("divorce", False) else 0.0)
        features.append(1.0 if relationships.get("widowed", False) else 0.0)
        features.append(1.0 if relationships.get("remarried", False) else 0.0)

        # Children (6 dims)
        features.append(1.0 if relationships.get("has_children", False) else 0.0)
        features.append(min(1.0, relationships.get("num_children", 0) / 5.0))
        features.append(min(1.0, relationships.get("num_sons", 0) / 3.0))
        features.append(min(1.0, relationships.get("num_daughters", 0) / 3.0))
        features.append(relationships.get("first_child_age", 28) / 50.0)
        features.append(1.0 if relationships.get("children_success", False) else 0.0)

        # Family dynamics (16 dims)
        features.append(relationships.get("family_harmony", 0.5))
        features.append(1.0 if relationships.get("joint_family", False) else 0.0)
        features.append(1.0 if relationships.get("close_to_parents", False) else 0.0)
        features.append(1.0 if relationships.get("sibling_support", False) else 0.0)
        features.append(1.0 if relationships.get("family_conflicts", False) else 0.0)
        features.append(1.0 if relationships.get("inheritance_issues", False) else 0.0)
        features.append(1.0 if relationships.get("foreign_spouse", False) else 0.0)
        features.append(relationships.get("relationship_satisfaction", 0.5))
        features.extend([0.5] * 8)  # Reserved

        return features

    def _encode_health(self, health: Dict) -> List[float]:
        """
        Encode health features (30 dimensions).

        - General health (5 dims)
        - Chronic conditions (10 dims)
        - Major events (10 dims)
        - Lifestyle (5 dims)
        """
        features = []

        # General health (5 dims)
        features.append(health.get("overall_health", 0.7))
        features.append(health.get("vitality", 0.7))
        features.append(health.get("mental_health", 0.7))
        features.append(1.0 if health.get("physically_active", False) else 0.0)
        features.append(1.0 if health.get("longevity_indicators", False) else 0.0)

        # Chronic conditions (10 dims)
        conditions = health.get("chronic_conditions", [])
        condition_types = [
            "heart", "diabetes", "respiratory", "digestive", "neurological",
            "musculoskeletal", "skin", "hormonal", "autoimmune", "other"
        ]
        for ctype in condition_types:
            features.append(1.0 if ctype in conditions else 0.0)

        # Major events (10 dims)
        features.append(1.0 if health.get("major_surgery", False) else 0.0)
        features.append(1.0 if health.get("hospitalization", False) else 0.0)
        features.append(1.0 if health.get("accident", False) else 0.0)
        features.append(1.0 if health.get("near_death", False) else 0.0)
        features.append(min(1.0, health.get("hospitalizations_count", 0) / 5.0))
        features.append(health.get("recovery_speed", 0.7))
        features.append(1.0 if health.get("mental_health_treatment", False) else 0.0)
        features.append(1.0 if health.get("addiction_history", False) else 0.0)
        features.append(health.get("current_medications", 0) / 10.0)
        features.append(1.0 if health.get("regular_checkups", False) else 0.0)

        # Lifestyle (5 dims)
        features.append(1.0 if health.get("vegetarian", False) else 0.0)
        features.append(1.0 if health.get("regular_exercise", False) else 0.0)
        features.append(1.0 if health.get("meditation", False) else 0.0)
        features.append(1.0 if health.get("smoking", False) else 0.0)
        features.append(1.0 if health.get("alcohol", False) else 0.0)

        return features

    def _encode_education(self, education: List) -> List[float]:
        """
        Encode education features (25 dimensions).

        - Level (9 dims one-hot)
        - Field indicators (8 dims)
        - Achievement indicators (8 dims)
        """
        features = []

        # Get highest education
        highest_level = "high_school"
        if education:
            for edu in education:
                level = edu.get("level", "")
                if level in EDUCATION_LEVELS:
                    if EDUCATION_LEVELS.index(level) > EDUCATION_LEVELS.index(highest_level):
                        highest_level = level

        # Level one-hot (9 dims)
        level_onehot = [0.0] * 9
        if highest_level in EDUCATION_LEVELS:
            level_onehot[EDUCATION_LEVELS.index(highest_level)] = 1.0
        features.extend(level_onehot)

        # Field indicators (8 dims)
        fields = []
        for edu in education:
            fields.append(edu.get("field", ""))

        field_types = [
            "science", "engineering", "medicine", "arts", "commerce",
            "law", "management", "humanities"
        ]
        for ftype in field_types:
            features.append(1.0 if ftype in " ".join(fields).lower() else 0.0)

        # Achievement indicators (8 dims)
        has_foreign = any(edu.get("foreign", False) for edu in education)
        has_scholarship = any(edu.get("scholarship", False) for edu in education)
        has_honors = any(edu.get("honors", False) for edu in education)
        has_research = any(edu.get("research", False) for edu in education)

        features.append(1.0 if has_foreign else 0.0)
        features.append(1.0 if has_scholarship else 0.0)
        features.append(1.0 if has_honors else 0.0)
        features.append(1.0 if has_research else 0.0)
        features.append(min(1.0, len(education) / 5.0))  # Education count
        features.append(0.5)  # Academic performance placeholder
        features.append(0.5)  # Continuous learning
        features.append(0.5)  # Professional certifications

        return features

    def _encode_financial(self, financial: Dict) -> List[float]:
        """
        Encode financial features (25 dimensions).

        - Wealth indicators (10 dims)
        - Income patterns (8 dims)
        - Financial events (7 dims)
        """
        features = []

        # Wealth indicators (10 dims)
        wealth_level = financial.get("wealth_level", "middle")
        wealth_map = {"poor": 0.1, "lower_middle": 0.3, "middle": 0.5,
                      "upper_middle": 0.7, "wealthy": 0.9, "ultra_wealthy": 1.0}
        features.append(wealth_map.get(wealth_level, 0.5))

        features.append(1.0 if financial.get("owns_property", False) else 0.0)
        features.append(min(1.0, financial.get("properties_count", 0) / 5.0))
        features.append(1.0 if financial.get("owns_vehicle", False) else 0.0)
        features.append(1.0 if financial.get("investments", False) else 0.0)
        features.append(1.0 if financial.get("business_owner", False) else 0.0)
        features.append(1.0 if financial.get("inherited_wealth", False) else 0.0)
        features.append(1.0 if financial.get("self_made", False) else 0.0)
        features.append(financial.get("financial_security", 0.5))
        features.append(1.0 if financial.get("foreign_assets", False) else 0.0)

        # Income patterns (8 dims)
        features.append(financial.get("income_stability", 0.5))
        features.append(financial.get("income_growth", 0.5))
        features.append(1.0 if financial.get("multiple_income", False) else 0.0)
        features.append(1.0 if financial.get("passive_income", False) else 0.0)
        features.append(1.0 if financial.get("high_earner", False) else 0.0)
        features.append(1.0 if financial.get("regular_savings", False) else 0.0)
        features.append(1.0 if financial.get("debt_free", False) else 0.0)
        features.append(financial.get("financial_discipline", 0.5))

        # Financial events (7 dims)
        features.append(1.0 if financial.get("major_windfall", False) else 0.0)
        features.append(1.0 if financial.get("major_loss", False) else 0.0)
        features.append(1.0 if financial.get("bankruptcy", False) else 0.0)
        features.append(1.0 if financial.get("litigation_financial", False) else 0.0)
        features.append(min(1.0, financial.get("financial_ups", 0) / 5.0))
        features.append(min(1.0, financial.get("financial_downs", 0) / 5.0))
        features.append(financial.get("overall_trajectory", 0.5))

        return features

    def _encode_timeline(self, events: List) -> List[float]:
        """
        Encode life events timeline (50 dimensions).

        - Event category distribution (20 dims)
        - Age-based patterns (15 dims)
        - Event intensity (10 dims)
        - Impact patterns (5 dims)
        """
        features = []

        # Event category distribution (20 dims)
        category_counts = {cat: 0 for cat in EVENT_CATEGORIES}
        for event in events:
            cat = event.get("category", "other")
            if cat in category_counts:
                category_counts[cat] += 1

        total_events = max(1, len(events))
        for cat in EVENT_CATEGORIES:
            features.append(category_counts[cat] / total_events)

        # Age-based patterns (15 dims) - events per 5-year period
        age_buckets = [0] * 15
        for event in events:
            age = event.get("age", 0)
            bucket = min(14, age // 5)
            age_buckets[bucket] += 1

        max_bucket = max(1, max(age_buckets))
        for count in age_buckets:
            features.append(count / max_bucket)

        # Event intensity (10 dims)
        major_count = sum(1 for e in events if e.get("impact") == "major")
        moderate_count = sum(1 for e in events if e.get("impact") == "moderate")
        features.append(major_count / max(1, len(events)))
        features.append(moderate_count / max(1, len(events)))
        features.append(min(1.0, len(events) / 30.0))
        features.append(1.0 if any(e.get("category") == "health_crisis" for e in events) else 0.0)
        features.append(1.0 if any(e.get("category") == "career_change" for e in events) else 0.0)
        features.append(1.0 if any(e.get("category") == "relocation" for e in events) else 0.0)
        features.append(1.0 if any(e.get("category") == "legal_matter" for e in events) else 0.0)
        features.append(1.0 if any(e.get("category") == "spiritual_event" for e in events) else 0.0)
        features.append(0.5)  # Reserved
        features.append(0.5)  # Reserved

        # Impact patterns (5 dims)
        positive_events = sum(1 for e in events if e.get("sentiment") == "positive")
        negative_events = sum(1 for e in events if e.get("sentiment") == "negative")
        features.append(positive_events / max(1, len(events)))
        features.append(negative_events / max(1, len(events)))
        features.append(1.0 if major_count >= 3 else 0.0)  # Many major events
        features.append(0.5)  # Reserved
        features.append(0.5)  # Reserved

        return features

    def _encode_personality(self, traits: List) -> List[float]:
        """
        Encode personality traits (36 dimensions).

        One-hot for observed personality traits.
        """
        features = [0.0] * 36

        for trait in traits:
            if trait in PERSONALITY_TRAITS:
                idx = PERSONALITY_TRAITS.index(trait)
                features[idx] = 1.0

        return features

    def compute_similarity(
        self,
        embedding1: np.ndarray,
        embedding2: np.ndarray
    ) -> float:
        """Compute cosine similarity between two embeddings."""
        dot = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot / (norm1 * norm2))


def generate_life_embedding(profile: Dict) -> np.ndarray:
    """
    Convenience function to generate life embedding.

    Args:
        profile: Life profile data

    Returns:
        256-dimensional numpy array
    """
    model = LifeEmbeddingModel()
    return model.generate_embedding(profile)


def compute_life_similarity(profile1: Dict, profile2: Dict) -> float:
    """
    Compute similarity between two life profiles.

    Args:
        profile1: First life profile
        profile2: Second life profile

    Returns:
        Similarity score (0 to 1)
    """
    model = LifeEmbeddingModel()
    emb1 = model.generate_embedding(profile1)
    emb2 = model.generate_embedding(profile2)
    return model.compute_similarity(emb1, emb2)
