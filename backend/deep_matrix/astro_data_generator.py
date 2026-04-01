"""
Astrological Data Generator & Rule Validator
=============================================

Creates synthetic training data based on classical Vedic astrology rules
to augment our limited real-world data (marriage outcomes only).

This module:
1. Encodes classical rules from BV Raman, PVR Narasimha Rao texts
2. Generates synthetic charts with known outcomes
3. Validates discovered ML rules against classical knowledge
4. Creates training data for career, health, wealth, spiritual outcomes

Classical Sources:
- Brihat Parashara Hora Shastra (BPHS)
- Brihat Jataka
- Phaladeepika
- BV Raman's "How to Judge a Horoscope"
- PVR Narasimha Rao's teachings
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, date
import json
import logging
from pathlib import Path
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# =============================================================================
# CLASSICAL RULES DATABASE
# =============================================================================

@dataclass
class ClassicalRule:
    """A rule from classical Vedic astrology texts."""
    rule_id: str
    name: str
    source: str  # BPHS, BV Raman, PVR, etc.
    event_type: str  # marriage, career, health, wealth, spiritual

    # Conditions (feature requirements)
    conditions: List[Dict[str, Any]]

    # Outcome
    outcome: str  # positive, negative, mixed
    outcome_score: float  # 0-1

    # Confidence from classical text
    classical_confidence: float  # How certain the text is

    # Description
    description: str
    sanskrit_reference: Optional[str] = None


# Marriage Rules (7th house, Venus, Darakaraka)
MARRIAGE_RULES = [
    ClassicalRule(
        rule_id="marriage_001",
        name="Venus in Own Sign in 7th",
        source="BPHS",
        event_type="marriage",
        conditions=[
            {"feature": "Venus_house", "operator": "==", "value": 7},
            {"feature": "Venus_is_own", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.9,
        classical_confidence=0.95,
        description="Venus in own sign (Taurus/Libra) in 7th house gives excellent marriage",
        sanskrit_reference="Shukra svasthe saptame kalatra sukham"
    ),
    ClassicalRule(
        rule_id="marriage_002",
        name="Venus Exalted",
        source="BPHS",
        event_type="marriage",
        conditions=[
            {"feature": "Venus_is_exalted", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.9,
        description="Exalted Venus (in Pisces) gives beautiful, devoted spouse",
    ),
    ClassicalRule(
        rule_id="marriage_003",
        name="7th Lord in Kendra",
        source="BV Raman",
        event_type="marriage",
        conditions=[
            {"feature": "house_7_lord_in_kendra", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.8,
        classical_confidence=0.85,
        description="7th lord in kendra (1,4,7,10) gives stable marriage",
    ),
    ClassicalRule(
        rule_id="marriage_004",
        name="Venus-Jupiter Conjunction",
        source="BPHS",
        event_type="marriage",
        conditions=[
            {"feature": "conjunction_Jupiter_Venus_exists", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.9,
        description="Jupiter-Venus conjunction gives dharmic, happy marriage",
    ),
    ClassicalRule(
        rule_id="marriage_005",
        name="Venus Combust",
        source="BPHS",
        event_type="marriage",
        conditions=[
            {"feature": "Venus_is_combust", "operator": "==", "value": 1}
        ],
        outcome="negative",
        outcome_score=0.3,
        classical_confidence=0.8,
        description="Combust Venus creates relationship difficulties",
    ),
    ClassicalRule(
        rule_id="marriage_006",
        name="7th Lord Debilitated",
        source="BPHS",
        event_type="marriage",
        conditions=[
            {"feature": "house_7_lord_dignity", "operator": "<=", "value": 0.2}
        ],
        outcome="negative",
        outcome_score=0.25,
        classical_confidence=0.85,
        description="Debilitated 7th lord indicates marriage problems",
    ),
    ClassicalRule(
        rule_id="marriage_007",
        name="Saturn in 7th",
        source="BV Raman",
        event_type="marriage",
        conditions=[
            {"feature": "Saturn_house", "operator": "==", "value": 7}
        ],
        outcome="mixed",
        outcome_score=0.4,
        classical_confidence=0.75,
        description="Saturn in 7th delays marriage, older or serious spouse",
    ),
    ClassicalRule(
        rule_id="marriage_008",
        name="Rahu in 7th",
        source="PVR",
        event_type="marriage",
        conditions=[
            {"feature": "Rahu_house", "operator": "==", "value": 7}
        ],
        outcome="mixed",
        outcome_score=0.45,
        classical_confidence=0.7,
        description="Rahu in 7th - unconventional marriage, foreign spouse possible",
    ),
    ClassicalRule(
        rule_id="marriage_009",
        name="Jupiter Aspects 7th",
        source="BPHS",
        event_type="marriage",
        conditions=[
            {"feature": "aspect_Jupiter_to_house_7", "operator": ">=", "value": 0.5}
        ],
        outcome="positive",
        outcome_score=0.8,
        classical_confidence=0.9,
        description="Jupiter's aspect on 7th protects and blesses marriage",
    ),
    ClassicalRule(
        rule_id="marriage_010",
        name="Mars in 7th (Kuja Dosha)",
        source="Classical",
        event_type="marriage",
        conditions=[
            {"feature": "Mars_house", "operator": "==", "value": 7}
        ],
        outcome="negative",
        outcome_score=0.35,
        classical_confidence=0.7,
        description="Mars in 7th creates Kuja Dosha - conflicts in marriage",
    ),
]

# Career Rules (10th house, Saturn, Sun, Mercury)
CAREER_RULES = [
    ClassicalRule(
        rule_id="career_001",
        name="10th Lord Exalted",
        source="BPHS",
        event_type="career",
        conditions=[
            {"feature": "house_10_lord_dignity", "operator": ">=", "value": 0.9}
        ],
        outcome="positive",
        outcome_score=0.9,
        classical_confidence=0.95,
        description="Exalted 10th lord gives exceptional career success and fame",
    ),
    ClassicalRule(
        rule_id="career_002",
        name="Sun in 10th",
        source="BV Raman",
        event_type="career",
        conditions=[
            {"feature": "Sun_house", "operator": "==", "value": 10}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.9,
        description="Sun in 10th gives government position, authority, leadership",
    ),
    ClassicalRule(
        rule_id="career_003",
        name="Saturn in 10th Own Sign",
        source="BPHS",
        event_type="career",
        conditions=[
            {"feature": "Saturn_house", "operator": "==", "value": 10},
            {"feature": "Saturn_is_own", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.9,
        description="Saturn in own sign in 10th - steady rise, long career",
    ),
    ClassicalRule(
        rule_id="career_004",
        name="Mercury-Jupiter Conjunction",
        source="PVR",
        event_type="career",
        conditions=[
            {"feature": "conjunction_Mercury_Jupiter_exists", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.8,
        classical_confidence=0.85,
        description="Mercury-Jupiter gives success in teaching, writing, consulting",
    ),
    ClassicalRule(
        rule_id="career_005",
        name="10th Lord in 6th/8th/12th",
        source="BV Raman",
        event_type="career",
        conditions=[
            {"feature": "house_10_lord_in_dusthana", "operator": "==", "value": 1}
        ],
        outcome="negative",
        outcome_score=0.3,
        classical_confidence=0.8,
        description="10th lord in dusthana causes career obstacles",
    ),
    ClassicalRule(
        rule_id="career_006",
        name="Ruchaka Yoga",
        source="BPHS",
        event_type="career",
        conditions=[
            {"feature": "yoga_ruchaka", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.9,
        description="Ruchaka Yoga (Mars in kendra in own/exalted) - military, police, sports success",
    ),
    ClassicalRule(
        rule_id="career_007",
        name="Bhadra Yoga",
        source="BPHS",
        event_type="career",
        conditions=[
            {"feature": "yoga_bhadra", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.9,
        description="Bhadra Yoga (Mercury in kendra in own/exalted) - business, commerce success",
    ),
    ClassicalRule(
        rule_id="career_008",
        name="10th Lord Retrograde",
        source="PVR",
        event_type="career",
        conditions=[
            {"feature": "house_10_lord_retrograde", "operator": "==", "value": 1}
        ],
        outcome="mixed",
        outcome_score=0.5,
        classical_confidence=0.7,
        description="Retrograde 10th lord - unconventional career path, may change fields",
    ),
]

# Wealth Rules (2nd, 11th house, Jupiter)
WEALTH_RULES = [
    ClassicalRule(
        rule_id="wealth_001",
        name="Jupiter in 2nd or 11th",
        source="BPHS",
        event_type="wealth",
        conditions=[
            {"feature": "Jupiter_house", "operator": "in", "value": [2, 11]}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.9,
        description="Jupiter in 2nd/11th brings wealth through righteous means",
    ),
    ClassicalRule(
        rule_id="wealth_002",
        name="Dhana Yoga - 2nd and 11th Lords Exchange",
        source="BPHS",
        event_type="wealth",
        conditions=[
            {"feature": "yoga_dhana", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.9,
        classical_confidence=0.95,
        description="Dhana Yoga gives substantial wealth accumulation",
    ),
    ClassicalRule(
        rule_id="wealth_003",
        name="Lakshmi Yoga",
        source="BPHS",
        event_type="wealth",
        conditions=[
            {"feature": "yoga_lakshmi", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.95,
        classical_confidence=0.95,
        description="Lakshmi Yoga - great fortune, royal comforts",
    ),
    ClassicalRule(
        rule_id="wealth_004",
        name="2nd Lord in 11th",
        source="BV Raman",
        event_type="wealth",
        conditions=[
            {"feature": "house_2_lord_house", "operator": "==", "value": 11}
        ],
        outcome="positive",
        outcome_score=0.8,
        classical_confidence=0.85,
        description="2nd lord in 11th - wealth through gains, elder siblings, friends",
    ),
    ClassicalRule(
        rule_id="wealth_005",
        name="Saturn in 11th",
        source="BV Raman",
        event_type="wealth",
        conditions=[
            {"feature": "Saturn_house", "operator": "==", "value": 11}
        ],
        outcome="positive",
        outcome_score=0.75,
        classical_confidence=0.8,
        description="Saturn in 11th - steady gains, wealth through hard work",
    ),
    ClassicalRule(
        rule_id="wealth_006",
        name="Daridra Yoga",
        source="BPHS",
        event_type="wealth",
        conditions=[
            {"feature": "yoga_daridra", "operator": "==", "value": 1}
        ],
        outcome="negative",
        outcome_score=0.15,
        classical_confidence=0.85,
        description="Daridra Yoga - poverty, financial struggles",
    ),
]

# Health Rules (6th, 8th house, Lagna Lord)
HEALTH_RULES = [
    ClassicalRule(
        rule_id="health_001",
        name="Lagna Lord Strong",
        source="BPHS",
        event_type="health",
        conditions=[
            {"feature": "house_1_lord_strength", "operator": ">=", "value": 0.7}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.9,
        description="Strong Lagna lord gives good health and vitality",
    ),
    ClassicalRule(
        rule_id="health_002",
        name="Sun Strong",
        source="BPHS",
        event_type="health",
        conditions=[
            {"feature": "Sun_total_bala", "operator": ">=", "value": 0.7}
        ],
        outcome="positive",
        outcome_score=0.8,
        classical_confidence=0.85,
        description="Strong Sun gives good constitution and vitality",
    ),
    ClassicalRule(
        rule_id="health_003",
        name="6th Lord in 6th",
        source="BV Raman",
        event_type="health",
        conditions=[
            {"feature": "house_6_lord_house", "operator": "==", "value": 6}
        ],
        outcome="positive",
        outcome_score=0.75,
        classical_confidence=0.8,
        description="6th lord in 6th (Viparita Raja) - overcomes diseases",
    ),
    ClassicalRule(
        rule_id="health_004",
        name="Malefics in 6th/8th",
        source="BPHS",
        event_type="health",
        conditions=[
            {"feature": "house_6_malefic_count", "operator": ">=", "value": 2}
        ],
        outcome="negative",
        outcome_score=0.35,
        classical_confidence=0.75,
        description="Multiple malefics in 6th indicate health issues",
    ),
    ClassicalRule(
        rule_id="health_005",
        name="Moon Afflicted",
        source="BPHS",
        event_type="health",
        conditions=[
            {"feature": "Moon_is_combust", "operator": "==", "value": 1}
        ],
        outcome="negative",
        outcome_score=0.4,
        classical_confidence=0.7,
        description="Afflicted Moon causes mental/emotional health issues",
    ),
]

# Spiritual Rules (9th, 12th house, Ketu, Jupiter)
SPIRITUAL_RULES = [
    ClassicalRule(
        rule_id="spiritual_001",
        name="Jupiter in 9th",
        source="BPHS",
        event_type="spiritual",
        conditions=[
            {"feature": "Jupiter_house", "operator": "==", "value": 9}
        ],
        outcome="positive",
        outcome_score=0.9,
        classical_confidence=0.95,
        description="Jupiter in 9th - deeply religious, wise, blessed by guru",
    ),
    ClassicalRule(
        rule_id="spiritual_002",
        name="Ketu in 12th",
        source="PVR",
        event_type="spiritual",
        conditions=[
            {"feature": "Ketu_house", "operator": "==", "value": 12}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.85,
        description="Ketu in 12th - moksha karaka placement, spiritual liberation",
    ),
    ClassicalRule(
        rule_id="spiritual_003",
        name="Hamsa Yoga",
        source="BPHS",
        event_type="spiritual",
        conditions=[
            {"feature": "yoga_hamsa", "operator": "==", "value": 1}
        ],
        outcome="positive",
        outcome_score=0.9,
        classical_confidence=0.9,
        description="Hamsa Yoga - pure, spiritual, learned in scriptures",
    ),
    ClassicalRule(
        rule_id="spiritual_004",
        name="9th Lord in 9th",
        source="BPHS",
        event_type="spiritual",
        conditions=[
            {"feature": "house_9_lord_house", "operator": "==", "value": 9}
        ],
        outcome="positive",
        outcome_score=0.85,
        classical_confidence=0.9,
        description="9th lord in 9th - fortunate, religious, father is blessed",
    ),
]

# Combine all rules
ALL_CLASSICAL_RULES = (
    MARRIAGE_RULES + CAREER_RULES + WEALTH_RULES +
    HEALTH_RULES + SPIRITUAL_RULES
)


# =============================================================================
# SYNTHETIC DATA GENERATOR
# =============================================================================

class AstroDataGenerator:
    """
    Generates synthetic astrological training data based on classical rules.

    This helps overcome the limitation of having only marriage outcome data.
    """

    def __init__(self, feature_schema=None):
        """Initialize the generator."""
        self.rules = ALL_CLASSICAL_RULES
        self.feature_schema = feature_schema
        self._load_feature_names()

    def _load_feature_names(self):
        """Load feature names from schema."""
        try:
            from backend.deep_matrix.feature_schema import FeatureSchema
            schema = FeatureSchema()
            self.feature_names = schema.feature_names
            self.feature_count = len(self.feature_names)
        except Exception as e:
            logger.warning(f"Could not load feature schema: {e}")
            self.feature_names = [f"feature_{i}" for i in range(2484)]
            self.feature_count = 2484

    def _get_feature_index(self, feature_name: str) -> int:
        """Get feature index by name."""
        # Try exact match
        if feature_name in self.feature_names:
            return self.feature_names.index(feature_name)

        # Try case-insensitive match
        lower_names = [n.lower() for n in self.feature_names]
        if feature_name.lower() in lower_names:
            return lower_names.index(feature_name.lower())

        # Try partial match
        for i, name in enumerate(self.feature_names):
            if feature_name.lower() in name.lower():
                return i

        return -1

    def generate_chart_from_rules(
        self,
        rules_to_apply: List[ClassicalRule],
        noise_level: float = 0.1
    ) -> Tuple[np.ndarray, float, str]:
        """
        Generate a synthetic chart that satisfies given rules.

        Args:
            rules_to_apply: Rules that should be true for this chart
            noise_level: Amount of random noise to add

        Returns:
            (features, outcome_score, event_type)
        """
        # Start with baseline features
        features = np.random.randn(self.feature_count) * 0.3 + 0.5
        features = np.clip(features, 0, 1)

        # Apply rule conditions
        for rule in rules_to_apply:
            for condition in rule.conditions:
                feat_name = condition["feature"]
                operator = condition["operator"]
                value = condition["value"]

                feat_idx = self._get_feature_index(feat_name)
                if feat_idx == -1:
                    continue

                # Set feature value to satisfy condition
                if operator == "==":
                    features[feat_idx] = value
                elif operator == ">=":
                    features[feat_idx] = max(features[feat_idx], value + 0.1)
                elif operator == "<=":
                    features[feat_idx] = min(features[feat_idx], value - 0.1)
                elif operator == "in":
                    features[feat_idx] = random.choice(value)

        # Add noise
        noise = np.random.randn(self.feature_count) * noise_level
        features = np.clip(features + noise, 0, 1)

        # Calculate outcome from rules
        outcome_scores = [r.outcome_score for r in rules_to_apply]
        confidences = [r.classical_confidence for r in rules_to_apply]

        # Weighted average by confidence
        weighted_outcome = sum(s * c for s, c in zip(outcome_scores, confidences))
        weighted_outcome /= sum(confidences)

        # Add some variance
        weighted_outcome = np.clip(
            weighted_outcome + np.random.randn() * 0.1,
            0, 1
        )

        event_type = rules_to_apply[0].event_type if rules_to_apply else "general"

        return features, weighted_outcome, event_type

    def generate_dataset(
        self,
        n_samples: int = 1000,
        event_types: List[str] = None,
        balance_outcomes: bool = True
    ) -> Tuple[np.ndarray, np.ndarray, List[str], List[str]]:
        """
        Generate a synthetic training dataset.

        Args:
            n_samples: Number of samples to generate
            event_types: Event types to include (default: all)
            balance_outcomes: Whether to balance positive/negative outcomes

        Returns:
            (features, labels, event_types, rule_ids)
        """
        if event_types is None:
            event_types = ["marriage", "career", "wealth", "health", "spiritual"]

        features_list = []
        labels_list = []
        event_type_list = []
        rule_id_list = []

        # Group rules by event type and outcome
        rules_by_type = {}
        for event_type in event_types:
            positive_rules = [r for r in self.rules
                           if r.event_type == event_type and r.outcome_score >= 0.6]
            negative_rules = [r for r in self.rules
                           if r.event_type == event_type and r.outcome_score <= 0.4]
            mixed_rules = [r for r in self.rules
                         if r.event_type == event_type and 0.4 < r.outcome_score < 0.6]

            rules_by_type[event_type] = {
                "positive": positive_rules,
                "negative": negative_rules,
                "mixed": mixed_rules
            }

        samples_per_type = n_samples // len(event_types)

        for event_type in event_types:
            type_rules = rules_by_type[event_type]

            for i in range(samples_per_type):
                # Select rules to apply
                if balance_outcomes:
                    # Alternate between positive and negative
                    if i % 3 == 0 and type_rules["positive"]:
                        rules = random.sample(
                            type_rules["positive"],
                            min(2, len(type_rules["positive"]))
                        )
                    elif i % 3 == 1 and type_rules["negative"]:
                        rules = random.sample(
                            type_rules["negative"],
                            min(2, len(type_rules["negative"]))
                        )
                    else:
                        # Mixed or random
                        all_type_rules = (type_rules["positive"] +
                                        type_rules["negative"] +
                                        type_rules["mixed"])
                        if all_type_rules:
                            rules = random.sample(
                                all_type_rules,
                                min(2, len(all_type_rules))
                            )
                        else:
                            continue
                else:
                    # Random selection
                    all_type_rules = (type_rules["positive"] +
                                    type_rules["negative"] +
                                    type_rules["mixed"])
                    if not all_type_rules:
                        continue
                    rules = random.sample(
                        all_type_rules,
                        min(2, len(all_type_rules))
                    )

                # Generate chart
                features, outcome, _ = self.generate_chart_from_rules(rules)

                features_list.append(features)
                labels_list.append(outcome)
                event_type_list.append(event_type)
                rule_id_list.append(",".join([r.rule_id for r in rules]))

        logger.info(f"Generated {len(features_list)} synthetic samples")

        return (
            np.array(features_list),
            np.array(labels_list),
            event_type_list,
            rule_id_list
        )

    def validate_discovered_rules(
        self,
        discovered_rules: List[Dict],
        threshold: float = 0.6
    ) -> List[Dict]:
        """
        Validate ML-discovered rules against classical knowledge.

        Args:
            discovered_rules: Rules discovered by ML (from RuleValidator)
            threshold: Minimum similarity for validation

        Returns:
            List of validation results
        """
        validation_results = []

        for disc_rule in discovered_rules:
            disc_features = set()
            for cond in disc_rule.get("conditions", []):
                feat = cond.get("feature", "")
                disc_features.add(feat.lower())

            # Find matching classical rules
            matches = []
            for class_rule in self.rules:
                class_features = set()
                for cond in class_rule.conditions:
                    feat = cond.get("feature", "")
                    class_features.add(feat.lower())

                # Calculate Jaccard similarity
                if class_features:
                    intersection = disc_features & class_features
                    union = disc_features | class_features
                    similarity = len(intersection) / len(union) if union else 0

                    if similarity >= threshold:
                        matches.append({
                            "classical_rule": class_rule.rule_id,
                            "classical_name": class_rule.name,
                            "source": class_rule.source,
                            "similarity": similarity,
                            "classical_outcome": class_rule.outcome_score,
                            "discovered_hit_rate": disc_rule.get("hit_rate", 0)
                        })

            validation_results.append({
                "discovered_rule": disc_rule.get("rule_id") or disc_rule.get("name"),
                "hit_rate": disc_rule.get("hit_rate", 0),
                "sample_count": disc_rule.get("sample_count", 0),
                "classical_matches": matches,
                "validated": len(matches) > 0,
                "validation_confidence": max([m["similarity"] for m in matches]) if matches else 0
            })

        validated_count = sum(1 for r in validation_results if r["validated"])
        logger.info(f"Validated {validated_count}/{len(validation_results)} discovered rules against classical texts")

        return validation_results

    def get_rule_statistics(self) -> Dict[str, Any]:
        """Get statistics about the classical rules database."""
        by_type = {}
        by_outcome = {"positive": 0, "negative": 0, "mixed": 0}
        by_source = {}

        for rule in self.rules:
            # By event type
            if rule.event_type not in by_type:
                by_type[rule.event_type] = 0
            by_type[rule.event_type] += 1

            # By outcome
            if rule.outcome_score >= 0.6:
                by_outcome["positive"] += 1
            elif rule.outcome_score <= 0.4:
                by_outcome["negative"] += 1
            else:
                by_outcome["mixed"] += 1

            # By source
            if rule.source not in by_source:
                by_source[rule.source] = 0
            by_source[rule.source] += 1

        return {
            "total_rules": len(self.rules),
            "by_event_type": by_type,
            "by_outcome": by_outcome,
            "by_source": by_source,
            "avg_confidence": np.mean([r.classical_confidence for r in self.rules])
        }

    def export_rules(self, filepath: str):
        """Export classical rules to JSON."""
        rules_data = []
        for rule in self.rules:
            rules_data.append({
                "rule_id": rule.rule_id,
                "name": rule.name,
                "source": rule.source,
                "event_type": rule.event_type,
                "conditions": rule.conditions,
                "outcome": rule.outcome,
                "outcome_score": rule.outcome_score,
                "classical_confidence": rule.classical_confidence,
                "description": rule.description,
                "sanskrit_reference": rule.sanskrit_reference
            })

        with open(filepath, 'w') as f:
            json.dump({
                "rules": rules_data,
                "statistics": self.get_rule_statistics(),
                "exported_at": datetime.now().isoformat()
            }, f, indent=2)

        logger.info(f"Exported {len(rules_data)} rules to {filepath}")


def run_data_augmentation_pipeline(
    output_dir: str = None,
    n_synthetic_samples: int = 5000
) -> Dict[str, Any]:
    """
    Run the full data augmentation and validation pipeline.

    1. Generate synthetic data from classical rules
    2. Combine with VedAstro real data
    3. Train improved model
    4. Validate discovered rules
    5. Save results
    """
    logger.info("=" * 60)
    logger.info("DATA AUGMENTATION PIPELINE")
    logger.info("=" * 60)

    if output_dir is None:
        output_dir = Path(__file__).parent / "augmented_data"
    else:
        output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Generate synthetic data
    logger.info("\n[1/5] Generating synthetic data from classical rules...")
    generator = AstroDataGenerator()

    synth_features, synth_labels, synth_types, synth_rules = generator.generate_dataset(
        n_samples=n_synthetic_samples,
        event_types=["marriage", "career", "wealth", "health", "spiritual"],
        balance_outcomes=True
    )

    logger.info(f"Generated {len(synth_features)} synthetic samples")
    logger.info(f"Event types: {set(synth_types)}")
    logger.info(f"Label distribution: mean={np.mean(synth_labels):.3f}, std={np.std(synth_labels):.3f}")

    # Step 2: Load VedAstro real data
    logger.info("\n[2/5] Loading VedAstro real data...")
    try:
        from backend.deep_matrix.vedastro_dataset import VedAstroDataLoader
        from backend.deep_matrix.feature_extractor import DeepMatrixExtractor
        from backend.chart_service import compute_chart

        vedastro_loader = VedAstroDataLoader()
        training_pairs = vedastro_loader.create_training_pairs(
            min_credibility="medium",
            rodden_ratings=["AA", "A"],
            limit=5000
        )

        extractor = DeepMatrixExtractor()

        vedastro_features = []
        vedastro_labels = []

        for pair in training_pairs:
            try:
                chart_input = pair.person.to_chart_input()
                chart_data = compute_chart(
                    dob=chart_input["dob"],
                    tob=chart_input["tob"],
                    pob=chart_input["pob"],
                    ayanamsha="Lahiri"
                )

                feature_vec = extractor.extract(chart_data)
                if hasattr(feature_vec, 'full_vector'):
                    features = feature_vec.full_vector
                else:
                    features = np.array(feature_vec)

                vedastro_features.append(features)
                vedastro_labels.append(pair.event.outcome_score)

            except Exception:
                continue

        logger.info(f"Loaded {len(vedastro_features)} VedAstro samples")

    except Exception as e:
        logger.warning(f"Could not load VedAstro data: {e}")
        vedastro_features = []
        vedastro_labels = []

    # Step 3: Combine datasets
    logger.info("\n[3/5] Combining datasets...")

    if vedastro_features:
        # Ensure same feature dimension
        target_dim = synth_features.shape[1]
        vedastro_array = np.array(vedastro_features)

        if vedastro_array.shape[1] != target_dim:
            if vedastro_array.shape[1] < target_dim:
                padded = np.zeros((len(vedastro_array), target_dim))
                padded[:, :vedastro_array.shape[1]] = vedastro_array
                vedastro_array = padded
            else:
                vedastro_array = vedastro_array[:, :target_dim]

        combined_features = np.vstack([vedastro_array, synth_features])
        combined_labels = np.concatenate([np.array(vedastro_labels), synth_labels])

        # Create sample weights (real data gets higher weight)
        weights = np.ones(len(combined_labels))
        weights[:len(vedastro_labels)] = 2.0  # Real data 2x weight

    else:
        combined_features = synth_features
        combined_labels = synth_labels
        weights = np.ones(len(combined_labels))

    logger.info(f"Combined dataset: {len(combined_features)} samples")

    # Step 4: Train with improved trainer
    logger.info("\n[4/5] Training with improved trainer...")
    try:
        from backend.deep_matrix.improved_trainer import ImprovedTrainer, ImprovedConfig
        from backend.deep_matrix.feature_schema import FeatureSchema

        schema = FeatureSchema()
        feature_names = schema.feature_names if len(schema.feature_names) >= combined_features.shape[1] else \
                       [f"feature_{i}" for i in range(combined_features.shape[1])]

        config = ImprovedConfig(
            max_features=300,
            n_estimators=300,
            max_depth=4
        )

        trainer = ImprovedTrainer(config=config, output_dir=str(output_dir))
        result = trainer.train(
            combined_features,
            combined_labels,
            feature_names,
            sample_weights=weights
        )

        logger.info(f"Training complete. CV R²: {result.cv_r2_mean:.4f}")

    except Exception as e:
        logger.error(f"Training failed: {e}")
        result = None

    # Step 5: Validate discovered rules
    logger.info("\n[5/5] Validating discovered rules against classical texts...")
    try:
        from backend.deep_matrix.rule_validator import run_rule_discovery

        # Get feature importance from trained model
        feature_importance = {}
        if result:
            for name, imp, _ in result.top_features:
                feature_importance[name] = imp

        validator = run_rule_discovery(
            combined_features,
            combined_labels,
            feature_names,
            feature_importance=feature_importance,
            event_type="general",
            output_path=str(output_dir / "discovered_rules.json")
        )

        # Validate against classical rules
        discovered_rules = [
            {
                "rule_id": r.rule_id,
                "name": r.name,
                "conditions": r.conditions,
                "hit_rate": r.hit_rate,
                "sample_count": r.sample_count
            }
            for r in validator.discovered_rules
        ]

        validation_results = generator.validate_discovered_rules(discovered_rules)

        # Save validation results
        with open(output_dir / "validation_results.json", 'w') as f:
            json.dump(validation_results, f, indent=2)

        validated_count = sum(1 for r in validation_results if r["validated"])
        logger.info(f"Validated {validated_count}/{len(validation_results)} rules")

    except Exception as e:
        logger.error(f"Rule validation failed: {e}")
        validation_results = []

    # Export classical rules
    generator.export_rules(str(output_dir / "classical_rules.json"))

    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("PIPELINE COMPLETE")
    logger.info("=" * 60)

    rules_discovered = 0
    try:
        if 'validator' in dir() and validator is not None:
            rules_discovered = len(validator.discovered_rules)
    except:
        pass

    summary = {
        "synthetic_samples": len(synth_features),
        "vedastro_samples": len(vedastro_features) if vedastro_features else 0,
        "combined_samples": len(combined_features),
        "cv_r2": result.cv_r2_mean if result else None,
        "test_r2": result.test_r2 if result else None,
        "rules_discovered": rules_discovered,
        "rules_validated": sum(1 for r in validation_results if r.get("validated", False)),
        "output_dir": str(output_dir)
    }

    # Save summary
    with open(output_dir / "pipeline_summary.json", 'w') as f:
        json.dump(summary, f, indent=2)

    logger.info(f"Results saved to: {output_dir}")

    return summary


if __name__ == "__main__":
    # Run the full pipeline
    summary = run_data_augmentation_pipeline(n_synthetic_samples=3000)
    print(f"\nPipeline Summary:")
    print(json.dumps(summary, indent=2))
