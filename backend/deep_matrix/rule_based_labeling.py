"""
Rule-Based Labeling for Multi-Event Training
=============================================

Instead of generating synthetic features (which don't match real distributions),
this module applies classical Vedic astrology rules to REAL VedAstro charts
to generate labels for career, wealth, health, and spiritual outcomes.

Approach:
1. Load real VedAstro charts (we have 15,807 with good features)
2. Apply classical rules to each chart
3. Generate outcome labels for multiple event types
4. Train multi-task model on realistic features with rule-derived labels

This is more robust than synthetic generation because:
- Features are from real charts (proper distributions)
- Labels are derived from classical principles (domain knowledge)
- We can validate against the marriage outcomes we have ground truth for
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class RulePrediction:
    """Prediction based on classical rules."""
    event_type: str
    score: float  # 0-1
    rules_applied: List[str]
    confidence: float
    explanation: str


class ClassicalRuleEvaluator:
    """
    Evaluates charts against classical Vedic astrology rules.

    Takes extracted features and applies rules to generate outcome predictions.
    """

    # Feature name mappings for common astrological conditions
    FEATURE_MAPPINGS = {
        # Planet houses (index in feature vector)
        "Sun_house": "Sun_house",
        "Moon_house": "Moon_house",
        "Mars_house": "Mars_house",
        "Mercury_house": "Mercury_house",
        "Jupiter_house": "Jupiter_house",
        "Venus_house": "Venus_house",
        "Saturn_house": "Saturn_house",
        "Rahu_house": "Rahu_house",
        "Ketu_house": "Ketu_house",

        # Dignities
        "Venus_exalted": "Venus_is_exalted",
        "Venus_debilitated": "Venus_is_enemy",
        "Jupiter_exalted": "Jupiter_is_exalted",
        "Saturn_exalted": "Saturn_is_exalted",
        "Sun_exalted": "Sun_is_exalted",
        "Mars_exalted": "Mars_is_exalted",

        # Combustion
        "Venus_combust": "Venus_is_combust",
        "Mercury_combust": "Mercury_is_combust",
        "Mars_combust": "Mars_is_combust",

        # Retrograde
        "Venus_retrograde": "Venus_is_retrograde",
        "Saturn_retrograde": "Saturn_is_retrograde",
        "Jupiter_retrograde": "Jupiter_is_retrograde",

        # House lord placements
        "7th_lord_house": "house_7_lord_house",
        "10th_lord_house": "house_10_lord_house",
        "2nd_lord_house": "house_2_lord_house",
        "11th_lord_house": "house_11_lord_house",
        "1st_lord_strength": "house_1_lord_strength",

        # Yogas
        "gajakesari": "yoga_gajakesari",
        "raja_yoga": "yoga_raja_1",
        "dhana_yoga": "yoga_dhana",
        "hamsa_yoga": "yoga_hamsa",
        "malavya_yoga": "yoga_malavya",
        "ruchaka_yoga": "yoga_ruchaka",
        "bhadra_yoga": "yoga_bhadra",
    }

    def __init__(self, feature_names: List[str]):
        """Initialize with feature name list."""
        self.feature_names = feature_names
        self.feature_index = {name.lower(): i for i, name in enumerate(feature_names)}

    def _get_feature_value(self, features: np.ndarray, feature_key: str) -> Optional[float]:
        """Get feature value by key."""
        # Try direct mapping
        mapped_name = self.FEATURE_MAPPINGS.get(feature_key, feature_key)

        # Try exact match
        if mapped_name.lower() in self.feature_index:
            return features[self.feature_index[mapped_name.lower()]]

        # Try partial match
        for name, idx in self.feature_index.items():
            if feature_key.lower() in name:
                return features[idx]

        return None

    def _is_in_house(self, features: np.ndarray, planet: str, house: int) -> bool:
        """Check if planet is in specific house."""
        val = self._get_feature_value(features, f"{planet}_house")
        if val is not None:
            # House values are typically 1-12 or normalized
            if val > 1:  # Raw house number
                return abs(val - house) < 0.5
            else:  # Normalized
                house_normalized = (house - 1) / 11
                return abs(val - house_normalized) < 0.1
        return False

    def _is_exalted(self, features: np.ndarray, planet: str) -> bool:
        """Check if planet is exalted."""
        val = self._get_feature_value(features, f"{planet}_exalted")
        if val is not None:
            return val > 0.5
        val = self._get_feature_value(features, f"{planet}_is_exalted")
        return val is not None and val > 0.5

    def _is_combust(self, features: np.ndarray, planet: str) -> bool:
        """Check if planet is combust."""
        val = self._get_feature_value(features, f"{planet}_combust")
        if val is not None:
            return val > 0.5
        val = self._get_feature_value(features, f"{planet}_is_combust")
        return val is not None and val > 0.5

    def _has_yoga(self, features: np.ndarray, yoga_name: str) -> bool:
        """Check if yoga is present."""
        val = self._get_feature_value(features, yoga_name)
        if val is not None:
            return val > 0.5
        val = self._get_feature_value(features, f"yoga_{yoga_name}")
        return val is not None and val > 0.5

    def _get_strength(self, features: np.ndarray, item: str) -> float:
        """Get strength value (normalized 0-1)."""
        val = self._get_feature_value(features, f"{item}_strength")
        if val is not None:
            return min(1.0, max(0.0, val))
        return 0.5  # Default neutral

    def evaluate_marriage(self, features: np.ndarray) -> RulePrediction:
        """Evaluate marriage outcome based on classical rules."""
        scores = []
        rules_applied = []
        explanations = []

        # Rule 1: Venus placement
        if self._is_exalted(features, "Venus"):
            scores.append(0.85)
            rules_applied.append("Venus exalted")
            explanations.append("Venus exalted - beautiful, devoted spouse")
        elif self._is_combust(features, "Venus"):
            scores.append(0.35)
            rules_applied.append("Venus combust")
            explanations.append("Venus combust - relationship difficulties")

        # Rule 2: Venus in 7th
        if self._is_in_house(features, "Venus", 7):
            scores.append(0.8)
            rules_applied.append("Venus in 7th")
            explanations.append("Venus in 7th house - emphasis on partnership")

        # Rule 3: Jupiter aspects/placement
        if self._is_in_house(features, "Jupiter", 7):
            scores.append(0.75)
            rules_applied.append("Jupiter in 7th")
            explanations.append("Jupiter blesses 7th house")

        # Rule 4: 7th lord strength
        strength_7 = self._get_strength(features, "house_7_lord")
        if strength_7 > 0.7:
            scores.append(0.8)
            rules_applied.append("Strong 7th lord")
            explanations.append("Strong 7th lord - stable marriage")
        elif strength_7 < 0.3:
            scores.append(0.35)
            rules_applied.append("Weak 7th lord")
            explanations.append("Weak 7th lord - marriage challenges")

        # Rule 5: Saturn in 7th (delays)
        if self._is_in_house(features, "Saturn", 7):
            scores.append(0.45)
            rules_applied.append("Saturn in 7th")
            explanations.append("Saturn in 7th - late or serious marriage")

        # Rule 6: Mars in 7th (Kuja dosha)
        if self._is_in_house(features, "Mars", 7):
            scores.append(0.4)
            rules_applied.append("Mars in 7th (Kuja dosha)")
            explanations.append("Mars in 7th - potential conflicts")

        # Rule 7: Malavya Yoga
        if self._has_yoga(features, "malavya"):
            scores.append(0.85)
            rules_applied.append("Malavya Yoga")
            explanations.append("Malavya Yoga - luxury and beauty in relationships")

        # Calculate final score
        if scores:
            final_score = np.mean(scores)
            confidence = len(scores) / 7  # Based on how many rules matched
        else:
            final_score = 0.5
            confidence = 0.3

        return RulePrediction(
            event_type="marriage",
            score=float(final_score),
            rules_applied=rules_applied,
            confidence=float(confidence),
            explanation="; ".join(explanations) if explanations else "No clear indicators"
        )

    def evaluate_career(self, features: np.ndarray) -> RulePrediction:
        """Evaluate career outcome based on classical rules."""
        scores = []
        rules_applied = []
        explanations = []

        # Rule 1: Sun in 10th (Digbala)
        if self._is_in_house(features, "Sun", 10):
            scores.append(0.85)
            rules_applied.append("Sun in 10th")
            explanations.append("Sun in 10th - leadership, authority positions")

        # Rule 2: Saturn in 10th
        if self._is_in_house(features, "Saturn", 10):
            scores.append(0.7)
            rules_applied.append("Saturn in 10th")
            explanations.append("Saturn in 10th - steady career through hard work")

        # Rule 3: 10th lord strength
        strength_10 = self._get_strength(features, "house_10_lord")
        if strength_10 > 0.7:
            scores.append(0.85)
            rules_applied.append("Strong 10th lord")
            explanations.append("Strong 10th lord - professional success")
        elif strength_10 < 0.3:
            scores.append(0.35)
            rules_applied.append("Weak 10th lord")
            explanations.append("Weak 10th lord - career obstacles")

        # Rule 4: Mercury strong (business/intellect)
        if self._is_exalted(features, "Mercury"):
            scores.append(0.8)
            rules_applied.append("Mercury exalted")
            explanations.append("Mercury exalted - business and intellectual success")

        # Rule 5: Bhadra Yoga
        if self._has_yoga(features, "bhadra"):
            scores.append(0.85)
            rules_applied.append("Bhadra Yoga")
            explanations.append("Bhadra Yoga - success in commerce and communication")

        # Rule 6: Ruchaka Yoga
        if self._has_yoga(features, "ruchaka"):
            scores.append(0.85)
            rules_applied.append("Ruchaka Yoga")
            explanations.append("Ruchaka Yoga - leadership and courage")

        # Rule 7: Jupiter in 10th
        if self._is_in_house(features, "Jupiter", 10):
            scores.append(0.8)
            rules_applied.append("Jupiter in 10th")
            explanations.append("Jupiter in 10th - respected profession, teaching")

        # Calculate final score
        if scores:
            final_score = np.mean(scores)
            confidence = len(scores) / 7
        else:
            final_score = 0.5
            confidence = 0.3

        return RulePrediction(
            event_type="career",
            score=float(final_score),
            rules_applied=rules_applied,
            confidence=float(confidence),
            explanation="; ".join(explanations) if explanations else "No clear indicators"
        )

    def evaluate_wealth(self, features: np.ndarray) -> RulePrediction:
        """Evaluate wealth outcome based on classical rules."""
        scores = []
        rules_applied = []
        explanations = []

        # Rule 1: Jupiter in 2nd or 11th
        if self._is_in_house(features, "Jupiter", 2):
            scores.append(0.85)
            rules_applied.append("Jupiter in 2nd")
            explanations.append("Jupiter in 2nd - wealth through righteous means")
        if self._is_in_house(features, "Jupiter", 11):
            scores.append(0.85)
            rules_applied.append("Jupiter in 11th")
            explanations.append("Jupiter in 11th - gains and fulfillment")

        # Rule 2: 2nd lord strength
        strength_2 = self._get_strength(features, "house_2_lord")
        if strength_2 > 0.7:
            scores.append(0.8)
            rules_applied.append("Strong 2nd lord")
            explanations.append("Strong 2nd lord - good wealth accumulation")
        elif strength_2 < 0.3:
            scores.append(0.35)
            rules_applied.append("Weak 2nd lord")
            explanations.append("Weak 2nd lord - financial challenges")

        # Rule 3: 11th lord strength
        strength_11 = self._get_strength(features, "house_11_lord")
        if strength_11 > 0.7:
            scores.append(0.8)
            rules_applied.append("Strong 11th lord")
            explanations.append("Strong 11th lord - steady gains")

        # Rule 4: Venus strong
        if self._is_exalted(features, "Venus"):
            scores.append(0.75)
            rules_applied.append("Venus exalted")
            explanations.append("Venus exalted - material comforts")

        # Rule 5: Dhana Yoga
        if self._has_yoga(features, "dhana"):
            scores.append(0.9)
            rules_applied.append("Dhana Yoga")
            explanations.append("Dhana Yoga - wealth combination present")

        # Rule 6: Saturn in 11th
        if self._is_in_house(features, "Saturn", 11):
            scores.append(0.7)
            rules_applied.append("Saturn in 11th")
            explanations.append("Saturn in 11th - gains through hard work")

        # Calculate final score
        if scores:
            final_score = np.mean(scores)
            confidence = len(scores) / 6
        else:
            final_score = 0.5
            confidence = 0.3

        return RulePrediction(
            event_type="wealth",
            score=float(final_score),
            rules_applied=rules_applied,
            confidence=float(confidence),
            explanation="; ".join(explanations) if explanations else "No clear indicators"
        )

    def evaluate_health(self, features: np.ndarray) -> RulePrediction:
        """Evaluate health outcome based on classical rules."""
        scores = []
        rules_applied = []
        explanations = []

        # Rule 1: Lagna lord strength
        strength_1 = self._get_strength(features, "house_1_lord")
        if strength_1 > 0.7:
            scores.append(0.85)
            rules_applied.append("Strong Lagna lord")
            explanations.append("Strong Lagna lord - good vitality")
        elif strength_1 < 0.3:
            scores.append(0.4)
            rules_applied.append("Weak Lagna lord")
            explanations.append("Weak Lagna lord - health concerns")

        # Rule 2: Sun strength (vitality)
        if self._is_exalted(features, "Sun"):
            scores.append(0.85)
            rules_applied.append("Sun exalted")
            explanations.append("Sun exalted - strong constitution")

        # Rule 3: Moon not afflicted
        if not self._is_combust(features, "Moon"):
            scores.append(0.7)
            rules_applied.append("Moon not combust")
            explanations.append("Unafflicted Moon - mental-emotional health")
        else:
            scores.append(0.4)
            rules_applied.append("Moon combust")
            explanations.append("Afflicted Moon - emotional sensitivity")

        # Rule 4: Mars placement (energy)
        if self._is_exalted(features, "Mars"):
            scores.append(0.8)
            rules_applied.append("Mars exalted")
            explanations.append("Mars exalted - physical strength and energy")

        # Calculate final score
        if scores:
            final_score = np.mean(scores)
            confidence = len(scores) / 4
        else:
            final_score = 0.5
            confidence = 0.3

        return RulePrediction(
            event_type="health",
            score=float(final_score),
            rules_applied=rules_applied,
            confidence=float(confidence),
            explanation="; ".join(explanations) if explanations else "No clear indicators"
        )

    def evaluate_spiritual(self, features: np.ndarray) -> RulePrediction:
        """Evaluate spiritual inclination based on classical rules."""
        scores = []
        rules_applied = []
        explanations = []

        # Rule 1: Jupiter in 9th
        if self._is_in_house(features, "Jupiter", 9):
            scores.append(0.9)
            rules_applied.append("Jupiter in 9th")
            explanations.append("Jupiter in 9th - deep religiosity and wisdom")

        # Rule 2: Ketu in 12th
        if self._is_in_house(features, "Ketu", 12):
            scores.append(0.85)
            rules_applied.append("Ketu in 12th")
            explanations.append("Ketu in 12th - moksha karaka placement")

        # Rule 3: 9th lord strength
        strength_9 = self._get_strength(features, "house_9_lord")
        if strength_9 > 0.7:
            scores.append(0.8)
            rules_applied.append("Strong 9th lord")
            explanations.append("Strong 9th lord - fortunate, dharmic")

        # Rule 4: Hamsa Yoga
        if self._has_yoga(features, "hamsa"):
            scores.append(0.9)
            rules_applied.append("Hamsa Yoga")
            explanations.append("Hamsa Yoga - spiritual purity")

        # Rule 5: Saturn in 12th
        if self._is_in_house(features, "Saturn", 12):
            scores.append(0.75)
            rules_applied.append("Saturn in 12th")
            explanations.append("Saturn in 12th - detachment, spiritual inclination")

        # Calculate final score
        if scores:
            final_score = np.mean(scores)
            confidence = len(scores) / 5
        else:
            final_score = 0.5
            confidence = 0.3

        return RulePrediction(
            event_type="spiritual",
            score=float(final_score),
            rules_applied=rules_applied,
            confidence=float(confidence),
            explanation="; ".join(explanations) if explanations else "No clear indicators"
        )

    def evaluate_all(self, features: np.ndarray) -> Dict[str, RulePrediction]:
        """Evaluate all event types for a chart."""
        return {
            "marriage": self.evaluate_marriage(features),
            "career": self.evaluate_career(features),
            "wealth": self.evaluate_wealth(features),
            "health": self.evaluate_health(features),
            "spiritual": self.evaluate_spiritual(features)
        }


def generate_multi_event_labels(
    features_list: List[np.ndarray],
    feature_names: List[str]
) -> Dict[str, np.ndarray]:
    """
    Generate labels for multiple event types from feature vectors.

    Args:
        features_list: List of feature vectors from real charts
        feature_names: Names of features

    Returns:
        Dictionary mapping event_type -> label array
    """
    evaluator = ClassicalRuleEvaluator(feature_names)

    labels = {
        "marriage": [],
        "career": [],
        "wealth": [],
        "health": [],
        "spiritual": []
    }

    for features in features_list:
        predictions = evaluator.evaluate_all(features)
        for event_type, pred in predictions.items():
            labels[event_type].append(pred.score)

    return {k: np.array(v) for k, v in labels.items()}


def run_multi_event_training(
    output_dir: str = None,
    vedastro_limit: int = 5000
) -> Dict[str, Any]:
    """
    Run training with real VedAstro features and rule-based labels.

    This approach:
    1. Uses real chart features (proper distributions)
    2. Applies classical rules to generate labels
    3. Trains multi-task model
    4. Validates marriage predictions against real outcomes
    """
    logger.info("=" * 60)
    logger.info("MULTI-EVENT RULE-BASED TRAINING")
    logger.info("=" * 60)

    if output_dir is None:
        output_dir = Path(__file__).parent / "rule_based_models"
    else:
        output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Load VedAstro data
    logger.info("\n[1/4] Loading VedAstro data...")
    try:
        from backend.deep_matrix.vedastro_dataset import VedAstroDataLoader
        from backend.deep_matrix.feature_extractor import DeepMatrixExtractor
        from backend.deep_matrix.feature_schema import FeatureSchema
        from backend.chart_service import compute_chart

        vedastro_loader = VedAstroDataLoader()
        training_pairs = vedastro_loader.create_training_pairs(
            min_credibility="medium",
            rodden_ratings=["AA", "A"],
            limit=vedastro_limit
        )

        extractor = DeepMatrixExtractor()
        schema = FeatureSchema()
        feature_names = schema.feature_names

        features_list = []
        real_marriage_labels = []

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

                features_list.append(features)
                real_marriage_labels.append(pair.event.outcome_score)

            except Exception:
                continue

        logger.info(f"Loaded {len(features_list)} charts from VedAstro")

    except Exception as e:
        logger.error(f"Could not load VedAstro data: {e}")
        return {"error": str(e)}

    features_array = np.array(features_list)
    real_marriage_labels = np.array(real_marriage_labels)

    # Step 2: Generate rule-based labels for all event types
    logger.info("\n[2/4] Generating rule-based labels...")

    rule_labels = generate_multi_event_labels(features_list, feature_names)

    for event_type, labels in rule_labels.items():
        logger.info(f"  {event_type}: mean={np.mean(labels):.3f}, std={np.std(labels):.3f}")

    # Validate rule-based marriage labels against real labels
    rule_marriage = rule_labels["marriage"]
    correlation = np.corrcoef(rule_marriage, real_marriage_labels)[0, 1]
    logger.info(f"\nRule-based vs real marriage correlation: {correlation:.4f}")

    # Step 3: Train model for each event type
    logger.info("\n[3/4] Training models...")

    from backend.deep_matrix.improved_trainer import ImprovedTrainer, ImprovedConfig

    results = {}

    for event_type, labels in rule_labels.items():
        logger.info(f"\n  Training {event_type} model...")

        # Use real labels for marriage, rule-based for others
        if event_type == "marriage":
            train_labels = real_marriage_labels
        else:
            train_labels = labels

        config = ImprovedConfig(
            max_features=200,
            n_estimators=200,
            max_depth=4
        )

        trainer = ImprovedTrainer(
            config=config,
            output_dir=str(output_dir / event_type)
        )

        try:
            result = trainer.train(
                features_array,
                train_labels,
                feature_names
            )

            results[event_type] = {
                "cv_r2": result.cv_r2_mean,
                "test_r2": result.test_r2,
                "top_features": [(f, imp) for f, imp, _ in result.top_features[:5]]
            }

            logger.info(f"    CV R²: {result.cv_r2_mean:.4f}, Test R²: {result.test_r2:.4f}")

        except Exception as e:
            logger.error(f"    Training failed: {e}")
            results[event_type] = {"error": str(e)}

    # Step 4: Save summary
    logger.info("\n[4/4] Saving results...")

    summary = {
        "total_charts": len(features_list),
        "rule_marriage_correlation": float(correlation),
        "models": results,
        "generated_at": datetime.now().isoformat()
    }

    with open(output_dir / "training_summary.json", 'w') as f:
        json.dump(summary, f, indent=2, default=str)

    logger.info("\n" + "=" * 60)
    logger.info("TRAINING COMPLETE")
    logger.info("=" * 60)

    return summary


if __name__ == "__main__":
    summary = run_multi_event_training(vedastro_limit=3000)
    print(json.dumps(summary, indent=2, default=str))
