"""
Rule Feedback Loop
==================

System for tracking rule performance and updating confidence scores.

This module:
1. Records outcomes of rule-based predictions
2. Tracks match/mismatch statistics per rule
3. Updates confidence scores based on real-world validation
4. Exports refined rules with updated confidence
5. Generates accuracy reports

The feedback loop enables the system to learn from actual outcomes,
improving prediction accuracy over time.

Usage:
    loop = RuleFeedbackLoop()
    loop.load_rules("backend/extracted_knowledge/refined_rules_llm.json")
    loop.record_outcome(rule_hash, predicted="marriage", actual="married_at_28", match=True)
    loop.export_refined_rules("backend/extracted_knowledge/refined_rules_v2.json")
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# CONFIGURATION
# =============================================================================

# Confidence adjustment factors
CONFIDENCE_CONFIG = {
    "strong_match_bonus": 0.05,      # +5% for strong validation
    "match_bonus": 0.03,             # +3% for moderate validation
    "weak_match_bonus": 0.01,        # +1% for weak validation
    "mismatch_penalty": -0.02,       # -2% for mismatch
    "strong_mismatch_penalty": -0.05, # -5% for strong contradiction

    "min_confidence": 0.10,          # Minimum confidence floor
    "max_confidence": 0.99,          # Maximum confidence ceiling

    "min_validations_for_adjustment": 3,  # Need 3+ validations before adjusting
    "decay_factor": 0.95,            # Old validations decay slightly
}


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class RuleOutcome:
    """Record of a single rule outcome"""
    outcome_id: str
    rule_hash: str
    timestamp: datetime

    # Prediction
    predicted_outcome: str
    predicted_probability: float

    # Actual
    actual_outcome: str
    actual_date: Optional[datetime] = None

    # Assessment
    is_match: bool = False
    match_strength: str = "weak"  # strong, moderate, weak, mismatch, contradiction

    # Context
    event_category: str = ""
    user_id: Optional[str] = None
    chart_id: Optional[str] = None
    notes: str = ""


@dataclass
class RuleStatistics:
    """Statistics for a single rule"""
    rule_hash: str
    rule_type: str
    domain: str

    # Counts
    total_predictions: int = 0
    total_validations: int = 0
    strong_matches: int = 0
    moderate_matches: int = 0
    weak_matches: int = 0
    mismatches: int = 0
    contradictions: int = 0

    # Rates
    accuracy_rate: float = 0.0
    match_rate: float = 0.0

    # Confidence
    initial_confidence: float = 0.7
    current_confidence: float = 0.7
    confidence_trend: str = "stable"  # increasing, decreasing, stable

    # History
    last_validation_date: Optional[datetime] = None
    validation_history: List[str] = field(default_factory=list)  # outcome_ids

    # Performance by category
    performance_by_category: Dict[str, float] = field(default_factory=dict)


@dataclass
class AccuracyReport:
    """Overall accuracy report"""
    generated_at: datetime
    total_rules: int
    total_validations: int

    # Overall stats
    overall_accuracy: float
    overall_match_rate: float

    # By category
    accuracy_by_category: Dict[str, float] = field(default_factory=dict)
    accuracy_by_rule_type: Dict[str, float] = field(default_factory=dict)

    # Top/Bottom performers
    top_performing_rules: List[Dict] = field(default_factory=list)
    worst_performing_rules: List[Dict] = field(default_factory=list)

    # Recommendations
    rules_needing_review: List[str] = field(default_factory=list)
    confident_rules: List[str] = field(default_factory=list)


# =============================================================================
# RULE FEEDBACK LOOP
# =============================================================================

class RuleFeedbackLoop:
    """
    Feedback loop for tracking and improving rule accuracy.

    Records outcomes, calculates accuracy, and updates confidence scores.
    """

    def __init__(self, rules_file: Optional[str] = None):
        """
        Initialize feedback loop.

        Args:
            rules_file: Optional path to rules JSON file
        """
        self.rules: Dict[str, Dict] = {}
        self.rule_stats: Dict[str, RuleStatistics] = {}
        self.outcomes: List[RuleOutcome] = []

        if rules_file:
            self.load_rules(rules_file)

    def load_rules(self, rules_file: str):
        """Load rules from JSON file."""
        try:
            with open(rules_file, 'r', encoding='utf-8') as f:
                rules_list = json.load(f)

            for rule in rules_list:
                rule_hash = rule.get("rule_hash", "")
                if rule_hash:
                    self.rules[rule_hash] = rule
                    self.rule_stats[rule_hash] = RuleStatistics(
                        rule_hash=rule_hash,
                        rule_type=rule.get("rule_type", ""),
                        domain=rule.get("domain", ""),
                        initial_confidence=rule.get("llm_confidence", 0.7),
                        current_confidence=rule.get("llm_confidence", 0.7)
                    )

            logger.info(f"Loaded {len(self.rules)} rules from {rules_file}")

        except FileNotFoundError:
            logger.warning(f"Rules file not found: {rules_file}")
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing rules file: {e}")

    def record_outcome(
        self,
        rule_hash: str,
        predicted_outcome: str,
        actual_outcome: str,
        is_match: bool,
        match_strength: str = "moderate",
        predicted_probability: float = 0.7,
        event_category: str = "",
        user_id: Optional[str] = None,
        chart_id: Optional[str] = None,
        notes: str = ""
    ) -> RuleOutcome:
        """
        Record the outcome of a rule prediction.

        Args:
            rule_hash: Hash of the rule
            predicted_outcome: What the rule predicted
            actual_outcome: What actually happened
            is_match: Whether prediction matched
            match_strength: How strong the match was
            predicted_probability: Confidence of prediction
            event_category: Category (marriage, career, etc.)
            user_id: User ID
            chart_id: Chart ID
            notes: Additional notes

        Returns:
            RuleOutcome record
        """
        outcome_id = f"{rule_hash}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"

        outcome = RuleOutcome(
            outcome_id=outcome_id,
            rule_hash=rule_hash,
            timestamp=datetime.now(),
            predicted_outcome=predicted_outcome,
            predicted_probability=predicted_probability,
            actual_outcome=actual_outcome,
            is_match=is_match,
            match_strength=match_strength,
            event_category=event_category,
            user_id=user_id,
            chart_id=chart_id,
            notes=notes
        )

        self.outcomes.append(outcome)
        self._update_statistics(outcome)

        return outcome

    def _update_statistics(self, outcome: RuleOutcome):
        """Update statistics for a rule after an outcome."""
        rule_hash = outcome.rule_hash

        if rule_hash not in self.rule_stats:
            # Create new stats if rule not loaded
            self.rule_stats[rule_hash] = RuleStatistics(
                rule_hash=rule_hash,
                rule_type="unknown",
                domain=outcome.event_category
            )

        stats = self.rule_stats[rule_hash]

        # Update counts
        stats.total_validations += 1
        stats.validation_history.append(outcome.outcome_id)
        stats.last_validation_date = outcome.timestamp

        if outcome.is_match:
            if outcome.match_strength == "strong":
                stats.strong_matches += 1
            elif outcome.match_strength == "moderate":
                stats.moderate_matches += 1
            else:
                stats.weak_matches += 1
        else:
            if outcome.match_strength == "contradiction":
                stats.contradictions += 1
            else:
                stats.mismatches += 1

        # Update rates
        total_matches = stats.strong_matches + stats.moderate_matches + stats.weak_matches
        stats.match_rate = total_matches / stats.total_validations
        stats.accuracy_rate = (stats.strong_matches + stats.moderate_matches) / stats.total_validations

        # Update category performance
        cat = outcome.event_category
        if cat:
            if cat not in stats.performance_by_category:
                stats.performance_by_category[cat] = 0.0
            # Rolling average
            current_perf = 1.0 if outcome.is_match else 0.0
            old_perf = stats.performance_by_category[cat]
            stats.performance_by_category[cat] = old_perf * 0.8 + current_perf * 0.2

        # Update confidence
        self._update_confidence(stats, outcome)

    def _update_confidence(self, stats: RuleStatistics, outcome: RuleOutcome):
        """Update rule confidence based on outcome."""
        config = CONFIDENCE_CONFIG

        # Only adjust after minimum validations
        if stats.total_validations < config["min_validations_for_adjustment"]:
            return

        # Calculate adjustment
        adjustment = 0.0
        if outcome.is_match:
            if outcome.match_strength == "strong":
                adjustment = config["strong_match_bonus"]
            elif outcome.match_strength == "moderate":
                adjustment = config["match_bonus"]
            else:
                adjustment = config["weak_match_bonus"]
        else:
            if outcome.match_strength == "contradiction":
                adjustment = config["strong_mismatch_penalty"]
            else:
                adjustment = config["mismatch_penalty"]

        # Apply adjustment
        new_confidence = stats.current_confidence + adjustment
        new_confidence = max(config["min_confidence"], min(config["max_confidence"], new_confidence))

        # Determine trend
        if new_confidence > stats.initial_confidence + 0.05:
            stats.confidence_trend = "increasing"
        elif new_confidence < stats.initial_confidence - 0.05:
            stats.confidence_trend = "decreasing"
        else:
            stats.confidence_trend = "stable"

        stats.current_confidence = round(new_confidence, 3)

    def calculate_rule_accuracy(self, rule_hash: str) -> Optional[Dict]:
        """
        Calculate accuracy metrics for a specific rule.

        Args:
            rule_hash: Hash of the rule

        Returns:
            Dict with accuracy metrics
        """
        if rule_hash not in self.rule_stats:
            return None

        stats = self.rule_stats[rule_hash]

        return {
            "rule_hash": rule_hash,
            "total_validations": stats.total_validations,
            "accuracy_rate": round(stats.accuracy_rate, 3),
            "match_rate": round(stats.match_rate, 3),
            "strong_matches": stats.strong_matches,
            "moderate_matches": stats.moderate_matches,
            "weak_matches": stats.weak_matches,
            "mismatches": stats.mismatches,
            "contradictions": stats.contradictions,
            "initial_confidence": stats.initial_confidence,
            "current_confidence": stats.current_confidence,
            "confidence_change": round(stats.current_confidence - stats.initial_confidence, 3),
            "confidence_trend": stats.confidence_trend,
            "performance_by_category": stats.performance_by_category
        }

    def get_all_accuracy(self) -> Dict[str, Dict]:
        """Get accuracy metrics for all rules."""
        return {
            rule_hash: self.calculate_rule_accuracy(rule_hash)
            for rule_hash in self.rule_stats
            if self.rule_stats[rule_hash].total_validations > 0
        }

    def generate_accuracy_report(self) -> AccuracyReport:
        """Generate comprehensive accuracy report."""
        validated_stats = [
            stats for stats in self.rule_stats.values()
            if stats.total_validations > 0
        ]

        if not validated_stats:
            return AccuracyReport(
                generated_at=datetime.now(),
                total_rules=len(self.rules),
                total_validations=0,
                overall_accuracy=0.0,
                overall_match_rate=0.0
            )

        # Calculate overall metrics
        total_validations = sum(s.total_validations for s in validated_stats)
        total_matches = sum(s.strong_matches + s.moderate_matches + s.weak_matches for s in validated_stats)
        total_strong_moderate = sum(s.strong_matches + s.moderate_matches for s in validated_stats)

        overall_match_rate = total_matches / total_validations if total_validations > 0 else 0
        overall_accuracy = total_strong_moderate / total_validations if total_validations > 0 else 0

        # By category
        category_stats: Dict[str, Dict] = {}
        for stats in validated_stats:
            for cat, perf in stats.performance_by_category.items():
                if cat not in category_stats:
                    category_stats[cat] = {"sum": 0, "count": 0}
                category_stats[cat]["sum"] += perf
                category_stats[cat]["count"] += 1

        accuracy_by_category = {
            cat: round(data["sum"] / data["count"], 3)
            for cat, data in category_stats.items() if data["count"] > 0
        }

        # By rule type
        type_stats: Dict[str, Dict] = {}
        for stats in validated_stats:
            rule_type = stats.rule_type
            if rule_type not in type_stats:
                type_stats[rule_type] = {"total": 0, "matches": 0}
            type_stats[rule_type]["total"] += stats.total_validations
            type_stats[rule_type]["matches"] += stats.strong_matches + stats.moderate_matches

        accuracy_by_type = {
            rt: round(data["matches"] / data["total"], 3)
            for rt, data in type_stats.items() if data["total"] > 0
        }

        # Top/bottom performers
        sorted_by_accuracy = sorted(
            validated_stats,
            key=lambda s: s.accuracy_rate,
            reverse=True
        )

        top_performing = [
            {
                "rule_hash": s.rule_hash,
                "accuracy": s.accuracy_rate,
                "validations": s.total_validations,
                "confidence": s.current_confidence
            }
            for s in sorted_by_accuracy[:5] if s.total_validations >= 3
        ]

        worst_performing = [
            {
                "rule_hash": s.rule_hash,
                "accuracy": s.accuracy_rate,
                "validations": s.total_validations,
                "confidence": s.current_confidence
            }
            for s in sorted_by_accuracy[-5:] if s.total_validations >= 3
        ]

        # Rules needing review (low accuracy, enough samples)
        needs_review = [
            s.rule_hash for s in validated_stats
            if s.total_validations >= 5 and s.accuracy_rate < 0.5
        ]

        # Confident rules (high accuracy, enough samples)
        confident = [
            s.rule_hash for s in validated_stats
            if s.total_validations >= 5 and s.accuracy_rate >= 0.8
        ]

        return AccuracyReport(
            generated_at=datetime.now(),
            total_rules=len(self.rules),
            total_validations=total_validations,
            overall_accuracy=round(overall_accuracy, 3),
            overall_match_rate=round(overall_match_rate, 3),
            accuracy_by_category=accuracy_by_category,
            accuracy_by_rule_type=accuracy_by_type,
            top_performing_rules=top_performing,
            worst_performing_rules=worst_performing,
            rules_needing_review=needs_review,
            confident_rules=confident
        )

    def export_refined_rules(self, output_file: str) -> int:
        """
        Export rules with updated confidence scores.

        Args:
            output_file: Path to save refined rules

        Returns:
            Number of rules exported
        """
        refined_rules = []

        for rule_hash, rule in self.rules.items():
            refined = rule.copy()

            if rule_hash in self.rule_stats:
                stats = self.rule_stats[rule_hash]

                # Update confidence
                refined["llm_confidence"] = stats.current_confidence

                # Add validation metadata
                refined["validation_metadata"] = {
                    "total_validations": stats.total_validations,
                    "accuracy_rate": stats.accuracy_rate,
                    "confidence_trend": stats.confidence_trend,
                    "last_validation": stats.last_validation_date.isoformat() if stats.last_validation_date else None
                }

            refined_rules.append(refined)

        # Sort by confidence
        refined_rules.sort(key=lambda r: r.get("llm_confidence", 0), reverse=True)

        # Save
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(refined_rules, f, ensure_ascii=False, indent=2)

        logger.info(f"Exported {len(refined_rules)} refined rules to {output_file}")
        return len(refined_rules)

    def export_outcomes(self, output_file: str) -> int:
        """Export all recorded outcomes."""
        outcomes_data = [
            {
                "outcome_id": o.outcome_id,
                "rule_hash": o.rule_hash,
                "timestamp": o.timestamp.isoformat(),
                "predicted": o.predicted_outcome,
                "actual": o.actual_outcome,
                "is_match": o.is_match,
                "match_strength": o.match_strength,
                "category": o.event_category,
                "user_id": o.user_id,
                "chart_id": o.chart_id
            }
            for o in self.outcomes
        ]

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(outcomes_data, f, ensure_ascii=False, indent=2)

        return len(outcomes_data)

    def get_summary(self) -> Dict:
        """Get summary of feedback loop state."""
        report = self.generate_accuracy_report()

        return {
            "total_rules": report.total_rules,
            "rules_with_validations": len([s for s in self.rule_stats.values() if s.total_validations > 0]),
            "total_outcomes": len(self.outcomes),
            "total_validations": report.total_validations,
            "overall_accuracy": report.overall_accuracy,
            "overall_match_rate": report.overall_match_rate,
            "rules_needing_review": len(report.rules_needing_review),
            "confident_rules": len(report.confident_rules)
        }


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def create_feedback_loop(rules_file: str = "backend/extracted_knowledge/refined_rules_llm.json") -> RuleFeedbackLoop:
    """Create a feedback loop with default rules."""
    return RuleFeedbackLoop(rules_file)


def record_prediction_outcome(
    rules_file: str,
    rule_hash: str,
    predicted: str,
    actual: str,
    is_match: bool,
    category: str = ""
) -> Dict:
    """
    Quick function to record a single outcome.

    Returns summary of the rule's updated stats.
    """
    loop = RuleFeedbackLoop(rules_file)
    loop.record_outcome(
        rule_hash=rule_hash,
        predicted_outcome=predicted,
        actual_outcome=actual,
        is_match=is_match,
        event_category=category
    )

    return loop.calculate_rule_accuracy(rule_hash) or {}
