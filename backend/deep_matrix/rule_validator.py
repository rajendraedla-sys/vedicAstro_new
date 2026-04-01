"""
Rule Validator - Astrological Pattern Discovery Engine
=======================================================

Phase B: Build rule discovery engine that:
1. Discovers meaningful astrological patterns from data
2. Validates rules against the training set
3. Tracks hit rates and confidence scores
4. Provides interpretable findings (not black-box predictions)

Key Principles:
- Rules must be astrologically meaningful (not arbitrary feature combinations)
- Hit rates show how often a pattern leads to an outcome
- Rules are validated against held-out data
- Discovered patterns feed back into the knowledge base

Example Rule:
    "Venus in 7th house + Jupiter aspects 7th -> Marriage success"
    Hit rate: 78% (234 of 300 cases)
    Confidence: High (p < 0.01)
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any, Set
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from collections import defaultdict
import json
import logging
from scipy import stats

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class AstrologicalRule:
    """A validated astrological rule/pattern."""
    rule_id: str
    name: str
    description: str

    # Rule conditions (feature constraints)
    conditions: List[Dict[str, Any]]  # [{feature, operator, value, interpretation}]

    # Outcome
    event_type: str  # marriage, career, health, etc.
    predicted_outcome: str  # positive, negative, neutral

    # Validation metrics
    hit_rate: float  # % of cases where rule correctly predicted
    sample_count: int  # Total cases matching this rule
    positive_count: int  # Cases with positive outcome
    negative_count: int  # Cases with negative outcome

    # Statistical significance
    p_value: float  # Chi-square test p-value
    confidence_level: str  # high, medium, low
    effect_size: float  # Cohen's h or similar

    # Source
    source: str  # data_driven, classical_text, pvr_teaching
    classical_reference: Optional[str] = None

    # Timestamps
    discovered_at: datetime = field(default_factory=datetime.now)
    last_validated: datetime = field(default_factory=datetime.now)

    def to_natural_language(self) -> str:
        """Convert rule to readable text."""
        conditions_text = " AND ".join([
            c["interpretation"] for c in self.conditions
        ])
        return f"When {conditions_text}, there is a {self.hit_rate*100:.1f}% chance of {self.predicted_outcome} {self.event_type} outcome"


@dataclass
class RuleValidationResult:
    """Results from validating a rule against data."""
    rule: AstrologicalRule
    validation_set_size: int
    validation_hit_rate: float
    validation_p_value: float
    is_significant: bool
    notes: str = ""


class RuleCondition:
    """Represents a single condition in a rule."""

    def __init__(
        self,
        feature_idx: int,
        feature_name: str,
        operator: str,  # >, <, ==, >=, <=, between
        value: Any,
        interpretation: str = ""
    ):
        self.feature_idx = feature_idx
        self.feature_name = feature_name
        self.operator = operator
        self.value = value
        self.interpretation = interpretation or self._generate_interpretation()

    def matches(self, feature_value: float) -> bool:
        """Check if a feature value matches this condition."""
        if self.operator == ">":
            return feature_value > self.value
        elif self.operator == "<":
            return feature_value < self.value
        elif self.operator == ">=":
            return feature_value >= self.value
        elif self.operator == "<=":
            return feature_value <= self.value
        elif self.operator == "==":
            return abs(feature_value - self.value) < 0.01
        elif self.operator == "between":
            return self.value[0] <= feature_value <= self.value[1]
        return False

    def _generate_interpretation(self) -> str:
        """Generate interpretation from feature name."""
        name = self.feature_name.lower()

        # Planet presence/strength
        if "_is_" in name:
            planet = name.split("_")[0].title()
            condition = name.split("_is_")[1]
            if self.value > 0.5:
                return f"{planet} is {condition}"
            else:
                return f"{planet} is not {condition}"

        # House placements
        if "_house" in name:
            planet = name.split("_")[0].title()
            return f"{planet} in specific house"

        # Aspects
        if "aspect_" in name:
            parts = name.replace("aspect_", "").split("_to_")
            if len(parts) == 2:
                return f"{parts[0].title()} aspects {parts[1].title()}"

        # Conjunctions
        if "conjunction_" in name:
            planets = name.replace("conjunction_", "").replace("_exists", "").split("_")
            return f"{planets[0].title()} conjunct {planets[1].title()}"

        return f"{self.feature_name} condition"

    def to_dict(self) -> Dict:
        return {
            "feature": self.feature_name,
            "feature_idx": self.feature_idx,
            "operator": self.operator,
            "value": self.value if not isinstance(self.value, (list, tuple)) else list(self.value),
            "interpretation": self.interpretation
        }


class RuleValidator:
    """
    Discovers and validates astrological rules from training data.

    Workflow:
    1. Mine candidate rules from high-importance features
    2. Validate rules against held-out data
    3. Calculate statistical significance
    4. Rank rules by hit rate and confidence
    5. Store validated rules for inference
    """

    def __init__(
        self,
        feature_names: List[str],
        min_sample_size: int = 30,
        min_hit_rate: float = 0.55,  # Must be better than chance
        significance_level: float = 0.05
    ):
        self.feature_names = feature_names
        self.min_sample_size = min_sample_size
        self.min_hit_rate = min_hit_rate
        self.significance_level = significance_level

        self.discovered_rules: List[AstrologicalRule] = []
        self.rule_index: Dict[str, AstrologicalRule] = {}

        # Track feature importance for rule mining
        self.feature_importance: Dict[int, float] = {}

        # Cache for feature distributions
        self._feature_distributions: Dict[int, Dict[str, float]] = {}

    def set_feature_importance(self, importance: Dict[str, float]):
        """Set feature importance scores from ML model."""
        for name, score in importance.items():
            if name in self.feature_names:
                idx = self.feature_names.index(name)
                self.feature_importance[idx] = score

    def mine_rules(
        self,
        features: np.ndarray,
        labels: np.ndarray,
        event_type: str = "marriage",
        max_rules: int = 50,
        max_conditions: int = 3
    ) -> List[AstrologicalRule]:
        """
        Mine candidate rules from training data.

        Uses top features to form rule conditions.
        """
        logger.info(f"Mining rules for {event_type}...")

        # Analyze feature distributions
        self._analyze_distributions(features, labels)

        # Get top features by importance
        top_feature_indices = sorted(
            self.feature_importance.keys(),
            key=lambda x: self.feature_importance.get(x, 0),
            reverse=True
        )[:100]

        # If no importance set, use variance
        if not top_feature_indices:
            variances = np.var(features, axis=0)
            top_feature_indices = np.argsort(variances)[-100:].tolist()

        candidate_rules = []

        # Mine single-condition rules first
        for feat_idx in top_feature_indices:
            rules = self._mine_single_condition_rules(
                features, labels, feat_idx, event_type
            )
            candidate_rules.extend(rules)

        # Mine two-condition rules from best singles
        best_singles = [r for r in candidate_rules if r.hit_rate >= 0.6][:20]
        for i, rule1 in enumerate(best_singles):
            for rule2 in best_singles[i+1:]:
                combined = self._combine_rules(
                    rule1, rule2, features, labels, event_type
                )
                if combined:
                    candidate_rules.append(combined)

        # Filter and rank
        valid_rules = [
            r for r in candidate_rules
            if r.sample_count >= self.min_sample_size
            and r.hit_rate >= self.min_hit_rate
            and r.p_value < self.significance_level
        ]

        # Sort by hit rate * sample_count (prefer rules that are both accurate and common)
        valid_rules.sort(
            key=lambda r: r.hit_rate * np.log(r.sample_count + 1),
            reverse=True
        )

        self.discovered_rules = valid_rules[:max_rules]
        self._index_rules()

        logger.info(f"Discovered {len(self.discovered_rules)} valid rules")
        return self.discovered_rules

    def _analyze_distributions(self, features: np.ndarray, labels: np.ndarray):
        """Analyze feature distributions for rule mining."""
        positive_mask = labels >= 0.6
        negative_mask = labels <= 0.4

        for feat_idx in range(min(features.shape[1], 500)):
            feat_values = features[:, feat_idx]
            pos_values = feat_values[positive_mask]
            neg_values = feat_values[negative_mask]

            if len(pos_values) < 10 or len(neg_values) < 10:
                continue

            self._feature_distributions[feat_idx] = {
                "overall_mean": float(np.mean(feat_values)),
                "overall_std": float(np.std(feat_values)),
                "positive_mean": float(np.mean(pos_values)),
                "negative_mean": float(np.mean(neg_values)),
                "diff": float(np.mean(pos_values) - np.mean(neg_values))
            }

    def _mine_single_condition_rules(
        self,
        features: np.ndarray,
        labels: np.ndarray,
        feat_idx: int,
        event_type: str
    ) -> List[AstrologicalRule]:
        """Mine rules with a single condition."""
        rules = []
        feat_values = features[:, feat_idx]
        feature_name = self.feature_names[feat_idx] if feat_idx < len(self.feature_names) else f"feature_{feat_idx}"

        # Get distribution info
        dist = self._feature_distributions.get(feat_idx, {})
        if not dist:
            return rules

        # Binary features: check if feature=1 predicts positive outcome
        if np.all(np.isin(feat_values, [0, 1])):
            for value in [0, 1]:
                mask = feat_values == value
                if mask.sum() < self.min_sample_size:
                    continue

                outcomes = labels[mask]
                hit_rate = np.mean(outcomes >= 0.6)

                if hit_rate >= self.min_hit_rate:
                    condition = RuleCondition(
                        feat_idx, feature_name, "==", value,
                        self._interpret_binary_condition(feature_name, value)
                    )
                    rule = self._create_rule(
                        [condition], outcomes, event_type, "positive" if value == 1 else "negative"
                    )
                    rules.append(rule)

        # Continuous features: check thresholds
        else:
            # High values -> positive outcome?
            if dist.get("diff", 0) > 0.1:
                threshold = dist["positive_mean"] - dist.get("overall_std", 0.5) * 0.5
                mask = feat_values >= threshold
                if mask.sum() >= self.min_sample_size:
                    outcomes = labels[mask]
                    hit_rate = np.mean(outcomes >= 0.6)

                    if hit_rate >= self.min_hit_rate:
                        condition = RuleCondition(
                            feat_idx, feature_name, ">=", threshold,
                            f"High {feature_name.replace('_', ' ')}"
                        )
                        rule = self._create_rule([condition], outcomes, event_type, "positive")
                        rules.append(rule)

            # Low values -> positive outcome?
            if dist.get("diff", 0) < -0.1:
                threshold = dist["negative_mean"] + dist.get("overall_std", 0.5) * 0.5
                mask = feat_values <= threshold
                if mask.sum() >= self.min_sample_size:
                    outcomes = labels[mask]
                    hit_rate = np.mean(outcomes >= 0.6)

                    if hit_rate >= self.min_hit_rate:
                        condition = RuleCondition(
                            feat_idx, feature_name, "<=", threshold,
                            f"Low {feature_name.replace('_', ' ')}"
                        )
                        rule = self._create_rule([condition], outcomes, event_type, "positive")
                        rules.append(rule)

        return rules

    def _combine_rules(
        self,
        rule1: AstrologicalRule,
        rule2: AstrologicalRule,
        features: np.ndarray,
        labels: np.ndarray,
        event_type: str
    ) -> Optional[AstrologicalRule]:
        """Combine two rules into a more specific rule."""
        # Don't combine rules with same feature
        if rule1.conditions[0]["feature"] == rule2.conditions[0]["feature"]:
            return None

        # Create combined condition
        cond1 = RuleCondition(**{k: v for k, v in rule1.conditions[0].items() if k != 'feature_idx'})
        cond1.feature_idx = rule1.conditions[0].get("feature_idx", 0)

        cond2 = RuleCondition(**{k: v for k, v in rule2.conditions[0].items() if k != 'feature_idx'})
        cond2.feature_idx = rule2.conditions[0].get("feature_idx", 0)

        # Find samples matching both conditions
        mask1 = self._matches_condition(features, cond1)
        mask2 = self._matches_condition(features, cond2)
        combined_mask = mask1 & mask2

        if combined_mask.sum() < self.min_sample_size:
            return None

        outcomes = labels[combined_mask]
        hit_rate = np.mean(outcomes >= 0.6)

        # Combined rule should be better than either individual rule
        if hit_rate < max(rule1.hit_rate, rule2.hit_rate) + 0.05:
            return None

        combined_conditions = [cond1, cond2]
        return self._create_rule(
            combined_conditions, outcomes, event_type, "positive"
        )

    def _matches_condition(self, features: np.ndarray, condition: RuleCondition) -> np.ndarray:
        """Get mask of samples matching a condition."""
        feat_values = features[:, condition.feature_idx]
        return np.array([condition.matches(v) for v in feat_values])

    def _create_rule(
        self,
        conditions: List[RuleCondition],
        outcomes: np.ndarray,
        event_type: str,
        predicted_outcome: str
    ) -> AstrologicalRule:
        """Create a rule with validation metrics."""
        hit_rate = float(np.mean(outcomes >= 0.6))
        sample_count = len(outcomes)
        positive_count = int(np.sum(outcomes >= 0.6))
        negative_count = int(np.sum(outcomes <= 0.4))

        # Chi-square test against random baseline (50%)
        expected_positive = sample_count * 0.5
        observed = [positive_count, sample_count - positive_count]
        expected = [expected_positive, sample_count - expected_positive]

        try:
            chi2, p_value = stats.chisquare(observed, expected)
        except:
            p_value = 1.0

        # Effect size (Cohen's h)
        baseline_rate = 0.5
        effect_size = 2 * np.arcsin(np.sqrt(hit_rate)) - 2 * np.arcsin(np.sqrt(baseline_rate))

        # Confidence level
        if p_value < 0.01 and sample_count >= 50:
            confidence_level = "high"
        elif p_value < 0.05 and sample_count >= 30:
            confidence_level = "medium"
        else:
            confidence_level = "low"

        # Generate rule name
        condition_names = [c.interpretation for c in conditions]
        name = " + ".join(condition_names)

        rule_id = f"rule_{abs(hash(name)) % 100000:05d}"

        return AstrologicalRule(
            rule_id=rule_id,
            name=name,
            description=f"{name} -> {predicted_outcome} {event_type}",
            conditions=[c.to_dict() for c in conditions],
            event_type=event_type,
            predicted_outcome=predicted_outcome,
            hit_rate=hit_rate,
            sample_count=sample_count,
            positive_count=positive_count,
            negative_count=negative_count,
            p_value=float(p_value),
            confidence_level=confidence_level,
            effect_size=float(effect_size),
            source="data_driven"
        )

    def _interpret_binary_condition(self, feature_name: str, value: int) -> str:
        """Interpret a binary feature condition."""
        name = feature_name.lower()

        # Handle "_is_" features
        if "_is_" in name:
            parts = name.split("_is_")
            planet = parts[0].title()
            state = parts[1].replace("_", " ")
            return f"{planet} is {state}" if value == 1 else f"{planet} is not {state}"

        # Handle aspect features
        if "aspect_" in name and "_exists" in name:
            parts = name.replace("aspect_", "").replace("_exists", "").split("_to_")
            if len(parts) == 2:
                if value == 1:
                    return f"{parts[0].title()} aspects {parts[1].title()}"
                else:
                    return f"{parts[0].title()} does not aspect {parts[1].title()}"

        # Handle conjunction features
        if "conjunction_" in name and "_exists" in name:
            planets = name.replace("conjunction_", "").replace("_exists", "").split("_")
            if value == 1:
                return f"{planets[0].title()} conjunct {planets[1].title()}"
            else:
                return f"{planets[0].title()} not conjunct {planets[1].title()}"

        # Handle yoga features
        if "yoga_" in name:
            yoga_name = name.replace("yoga_", "").replace("_", " ").title()
            return f"{yoga_name} yoga present" if value == 1 else f"No {yoga_name} yoga"

        return f"{feature_name}={value}"

    def _index_rules(self):
        """Index rules for quick lookup."""
        self.rule_index = {r.rule_id: r for r in self.discovered_rules}

    def validate_rule(
        self,
        rule: AstrologicalRule,
        features: np.ndarray,
        labels: np.ndarray
    ) -> RuleValidationResult:
        """Validate a rule against held-out data."""
        # Find matching samples
        mask = np.ones(len(features), dtype=bool)

        for cond_dict in rule.conditions:
            feat_idx = cond_dict["feature_idx"]
            condition = RuleCondition(
                feat_idx,
                cond_dict["feature"],
                cond_dict["operator"],
                cond_dict["value"],
                cond_dict["interpretation"]
            )
            cond_mask = self._matches_condition(features, condition)
            mask &= cond_mask

        matching_count = mask.sum()
        if matching_count < 10:
            return RuleValidationResult(
                rule=rule,
                validation_set_size=matching_count,
                validation_hit_rate=0,
                validation_p_value=1.0,
                is_significant=False,
                notes="Insufficient validation samples"
            )

        outcomes = labels[mask]
        hit_rate = float(np.mean(outcomes >= 0.6))

        # Chi-square test
        positive_count = int(np.sum(outcomes >= 0.6))
        expected_positive = matching_count * 0.5
        observed = [positive_count, matching_count - positive_count]
        expected = [expected_positive, matching_count - expected_positive]

        try:
            _, p_value = stats.chisquare(observed, expected)
        except:
            p_value = 1.0

        is_significant = p_value < self.significance_level and hit_rate >= self.min_hit_rate

        return RuleValidationResult(
            rule=rule,
            validation_set_size=matching_count,
            validation_hit_rate=hit_rate,
            validation_p_value=float(p_value),
            is_significant=is_significant,
            notes=f"Hit rate dropped by {(rule.hit_rate - hit_rate)*100:.1f}%" if hit_rate < rule.hit_rate else ""
        )

    def apply_rules(
        self,
        features: np.ndarray,
        event_type: str = None
    ) -> List[Dict[str, Any]]:
        """
        Apply discovered rules to new data.

        Returns list of matching rules with confidence.
        """
        results = []

        relevant_rules = self.discovered_rules
        if event_type:
            relevant_rules = [r for r in relevant_rules if r.event_type == event_type]

        for rule in relevant_rules:
            # Check if all conditions match
            all_match = True
            for cond_dict in rule.conditions:
                feat_idx = cond_dict["feature_idx"]
                if feat_idx >= len(features):
                    all_match = False
                    break

                condition = RuleCondition(
                    feat_idx,
                    cond_dict["feature"],
                    cond_dict["operator"],
                    cond_dict["value"]
                )
                if not condition.matches(features[feat_idx]):
                    all_match = False
                    break

            if all_match:
                results.append({
                    "rule_id": rule.rule_id,
                    "rule_name": rule.name,
                    "description": rule.to_natural_language(),
                    "predicted_outcome": rule.predicted_outcome,
                    "hit_rate": rule.hit_rate,
                    "confidence": rule.confidence_level,
                    "sample_count": rule.sample_count
                })

        # Sort by hit rate
        results.sort(key=lambda x: x["hit_rate"], reverse=True)
        return results

    def get_rule_statistics(self) -> Dict[str, Any]:
        """Get summary statistics about discovered rules."""
        if not self.discovered_rules:
            return {"total_rules": 0}

        hit_rates = [r.hit_rate for r in self.discovered_rules]
        sample_counts = [r.sample_count for r in self.discovered_rules]

        # Group by event type
        by_event_type = defaultdict(list)
        for rule in self.discovered_rules:
            by_event_type[rule.event_type].append(rule)

        # Group by confidence
        by_confidence = defaultdict(list)
        for rule in self.discovered_rules:
            by_confidence[rule.confidence_level].append(rule)

        return {
            "total_rules": len(self.discovered_rules),
            "avg_hit_rate": float(np.mean(hit_rates)),
            "max_hit_rate": float(np.max(hit_rates)),
            "avg_sample_count": float(np.mean(sample_counts)),
            "by_event_type": {k: len(v) for k, v in by_event_type.items()},
            "by_confidence": {k: len(v) for k, v in by_confidence.items()},
            "top_rules": [
                {
                    "name": r.name,
                    "hit_rate": r.hit_rate,
                    "samples": r.sample_count,
                    "description": r.to_natural_language()
                }
                for r in self.discovered_rules[:5]
            ]
        }

    def save_rules(self, filepath: str):
        """Save discovered rules to JSON."""
        rules_data = []
        for rule in self.discovered_rules:
            rules_data.append({
                "rule_id": rule.rule_id,
                "name": rule.name,
                "description": rule.description,
                "conditions": rule.conditions,
                "event_type": rule.event_type,
                "predicted_outcome": rule.predicted_outcome,
                "hit_rate": rule.hit_rate,
                "sample_count": rule.sample_count,
                "positive_count": rule.positive_count,
                "negative_count": rule.negative_count,
                "p_value": rule.p_value,
                "confidence_level": rule.confidence_level,
                "effect_size": rule.effect_size,
                "source": rule.source,
                "classical_reference": rule.classical_reference,
                "discovered_at": rule.discovered_at.isoformat(),
                "natural_language": rule.to_natural_language()
            })

        with open(filepath, 'w') as f:
            json.dump({
                "rules": rules_data,
                "statistics": self.get_rule_statistics(),
                "generated_at": datetime.now().isoformat()
            }, f, indent=2)

        logger.info(f"Saved {len(rules_data)} rules to {filepath}")

    def load_rules(self, filepath: str):
        """Load rules from JSON."""
        with open(filepath, 'r') as f:
            data = json.load(f)

        self.discovered_rules = []
        for rule_data in data.get("rules", []):
            rule = AstrologicalRule(
                rule_id=rule_data["rule_id"],
                name=rule_data["name"],
                description=rule_data["description"],
                conditions=rule_data["conditions"],
                event_type=rule_data["event_type"],
                predicted_outcome=rule_data["predicted_outcome"],
                hit_rate=rule_data["hit_rate"],
                sample_count=rule_data["sample_count"],
                positive_count=rule_data["positive_count"],
                negative_count=rule_data["negative_count"],
                p_value=rule_data["p_value"],
                confidence_level=rule_data["confidence_level"],
                effect_size=rule_data["effect_size"],
                source=rule_data["source"],
                classical_reference=rule_data.get("classical_reference"),
                discovered_at=datetime.fromisoformat(rule_data["discovered_at"])
            )
            self.discovered_rules.append(rule)

        self._index_rules()
        logger.info(f"Loaded {len(self.discovered_rules)} rules from {filepath}")


def run_rule_discovery(
    features: np.ndarray,
    labels: np.ndarray,
    feature_names: List[str],
    feature_importance: Dict[str, float] = None,
    event_type: str = "marriage",
    output_path: str = None
) -> RuleValidator:
    """
    Run the full rule discovery pipeline.

    Args:
        features: Training feature matrix
        labels: Outcome labels (0-1)
        feature_names: List of feature names
        feature_importance: Feature importance from ML model
        event_type: Type of event to mine rules for
        output_path: Path to save discovered rules

    Returns:
        RuleValidator with discovered rules
    """
    logger.info("=" * 60)
    logger.info("RULE DISCOVERY ENGINE")
    logger.info("=" * 60)
    logger.info(f"Samples: {len(features)}, Features: {len(feature_names)}")

    # Split data for discovery and validation
    from sklearn.model_selection import train_test_split
    X_train, X_val, y_train, y_val = train_test_split(
        features, labels, test_size=0.3, random_state=42
    )

    logger.info(f"Discovery set: {len(X_train)}, Validation set: {len(X_val)}")

    # Initialize validator
    validator = RuleValidator(
        feature_names=feature_names,
        min_sample_size=30,
        min_hit_rate=0.55,
        significance_level=0.05
    )

    # Set feature importance if provided
    if feature_importance:
        validator.set_feature_importance(feature_importance)

    # Mine rules from discovery set
    rules = validator.mine_rules(
        X_train, y_train,
        event_type=event_type,
        max_rules=50
    )

    # Validate rules on held-out set
    logger.info("\nValidating rules on held-out data...")
    validated_count = 0
    for rule in rules:
        result = validator.validate_rule(rule, X_val, y_val)
        if result.is_significant:
            validated_count += 1
            rule.last_validated = datetime.now()

    logger.info(f"Validated {validated_count} of {len(rules)} rules")

    # Save rules
    if output_path:
        validator.save_rules(output_path)

    # Print statistics
    stats = validator.get_rule_statistics()
    logger.info("\nRule Statistics:")
    logger.info(f"  Total rules: {stats['total_rules']}")
    logger.info(f"  Avg hit rate: {stats['avg_hit_rate']:.2%}")
    logger.info(f"  Max hit rate: {stats['max_hit_rate']:.2%}")

    logger.info("\nTop 5 Rules:")
    for rule_info in stats.get("top_rules", []):
        logger.info(f"  - {rule_info['name']}")
        logger.info(f"    Hit rate: {rule_info['hit_rate']:.1%}, Samples: {rule_info['samples']}")

    logger.info("\n" + "=" * 60)

    return validator


if __name__ == "__main__":
    # Test with synthetic data
    np.random.seed(42)
    n_samples = 1000
    n_features = 100

    # Create synthetic features with some predictive ones
    features = np.random.randn(n_samples, n_features)

    # Make some features predictive of outcome
    labels = (
        0.3 * (features[:, 0] > 0.5).astype(float) +
        0.3 * (features[:, 1] > 0.3).astype(float) +
        0.2 * (features[:, 5] < -0.2).astype(float) +
        0.2 * np.random.randn(n_samples) * 0.3 +
        0.5
    )
    labels = np.clip(labels, 0, 1)

    feature_names = [f"feature_{i}" for i in range(n_features)]

    validator = run_rule_discovery(
        features, labels, feature_names,
        event_type="test",
        output_path="test_rules.json"
    )
