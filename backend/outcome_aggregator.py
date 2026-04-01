"""
Outcome Aggregation System

Extracts and aggregates outcomes from similar chart matches.
Generates evidence statements for predictions based on:
- Pattern frequency across similar profiles
- Confidence based on sample size
- Statistical significance of outcomes

This module bridges the Nadi search results with prediction generation.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from collections import Counter
import math


@dataclass
class EvidenceStatement:
    """A piece of evidence supporting a prediction."""
    statement: str
    confidence: float  # 0-1
    sample_size: int
    supporting_profiles: List[str]
    pattern_type: str  # "career", "relationship", "health", etc.
    relevance_score: float


@dataclass
class AggregatedOutcome:
    """Aggregated outcome from multiple similar profiles."""
    outcome_type: str
    value: str
    frequency: float  # Percentage of profiles with this outcome
    count: int
    total_profiles: int
    confidence: float
    examples: List[str]


@dataclass
class PredictionEvidence:
    """Complete evidence for a prediction topic."""
    topic: str
    primary_outcomes: List[AggregatedOutcome]
    evidence_statements: List[EvidenceStatement]
    confidence_score: float
    sample_quality: str  # "excellent", "good", "moderate", "limited"
    warnings: List[str]


# Minimum sample sizes for confidence
SAMPLE_THRESHOLDS = {
    "excellent": 10,
    "good": 5,
    "moderate": 3,
    "limited": 1
}

# Confidence multipliers based on sample size
CONFIDENCE_MULTIPLIERS = {
    "excellent": 1.0,
    "good": 0.85,
    "moderate": 0.70,
    "limited": 0.50
}


class OutcomeAggregator:
    """
    Aggregates outcomes from similar profiles for prediction evidence.
    """

    def __init__(self, similarity_weight: float = 0.3):
        """
        Initialize aggregator.

        Args:
            similarity_weight: How much to weight similarity scores (0-1)
        """
        self.similarity_weight = similarity_weight

    def aggregate_outcomes(
        self,
        similar_profiles: List[Dict],
        topic: str
    ) -> PredictionEvidence:
        """
        Aggregate outcomes from similar profiles for a topic.

        Args:
            similar_profiles: List of SimilarProfile-like dicts
            topic: Prediction topic (career, marriage, health, etc.)

        Returns:
            PredictionEvidence with aggregated outcomes
        """
        if not similar_profiles:
            return self._empty_evidence(topic)

        # Extract relevant outcomes for topic
        relevant_outcomes = self._extract_relevant_outcomes(
            similar_profiles, topic
        )

        # Aggregate outcomes
        aggregated = self._aggregate_by_type(relevant_outcomes, len(similar_profiles))

        # Generate evidence statements
        statements = self._generate_evidence_statements(
            aggregated, similar_profiles, topic
        )

        # Calculate overall confidence
        confidence = self._calculate_confidence(
            len(similar_profiles),
            [p.get("combined_score", 0) for p in similar_profiles],
            aggregated
        )

        # Assess sample quality
        sample_quality = self._assess_sample_quality(len(similar_profiles))

        # Generate warnings
        warnings = self._generate_warnings(
            len(similar_profiles),
            [p.get("chart_similarity", 0) for p in similar_profiles],
            aggregated
        )

        return PredictionEvidence(
            topic=topic,
            primary_outcomes=aggregated,
            evidence_statements=statements,
            confidence_score=confidence,
            sample_quality=sample_quality,
            warnings=warnings
        )

    def _extract_relevant_outcomes(
        self,
        profiles: List[Dict],
        topic: str
    ) -> List[Dict]:
        """Extract outcomes relevant to the topic from profiles."""
        outcomes = []

        # Topic to outcome mapping
        topic_keys = {
            "career": ["career", "profession", "work"],
            "marriage": ["marriage", "relationships", "spouse"],
            "wealth": ["financial", "wealth", "money"],
            "health": ["health", "longevity"],
            "children": ["children", "family"],
            "education": ["education"],
            "travel": ["travel", "relocation"],
            "spiritual": ["spiritual", "religious"]
        }

        relevant_keys = topic_keys.get(topic, [topic])

        for profile in profiles:
            profile_outcomes = profile.get("outcomes", {})
            profile_id = profile.get("profile_id", "unknown")
            profile_name = profile.get("name", "Unknown")
            similarity = profile.get("combined_score", 0)

            for key in relevant_keys:
                if key in profile_outcomes:
                    value = profile_outcomes[key]
                    outcomes.append({
                        "profile_id": profile_id,
                        "profile_name": profile_name,
                        "key": key,
                        "value": value,
                        "similarity": similarity
                    })

        return outcomes

    def _aggregate_by_type(
        self,
        outcomes: List[Dict],
        total_profiles: int
    ) -> List[AggregatedOutcome]:
        """Aggregate outcomes by type and value."""
        aggregated = []

        # Group by outcome key
        by_key = {}
        for outcome in outcomes:
            key = outcome["key"]
            if key not in by_key:
                by_key[key] = []
            by_key[key].append(outcome)

        for key, key_outcomes in by_key.items():
            # Count value occurrences
            value_counts = Counter()
            examples_by_value = {}

            for outcome in key_outcomes:
                value = outcome["value"]

                # Flatten dict values to string
                if isinstance(value, dict):
                    # Extract key metrics
                    value_str = self._flatten_outcome_value(value)
                else:
                    value_str = str(value)

                value_counts[value_str] += 1

                if value_str not in examples_by_value:
                    examples_by_value[value_str] = []
                examples_by_value[value_str].append(outcome["profile_name"])

            # Create aggregated outcomes for top values
            for value_str, count in value_counts.most_common(3):
                frequency = count / total_profiles if total_profiles > 0 else 0

                # Confidence based on frequency and sample size
                confidence = self._calculate_outcome_confidence(count, frequency)

                aggregated.append(AggregatedOutcome(
                    outcome_type=key,
                    value=value_str,
                    frequency=round(frequency, 3),
                    count=count,
                    total_profiles=total_profiles,
                    confidence=round(confidence, 3),
                    examples=examples_by_value[value_str][:3]
                ))

        # Sort by confidence
        aggregated.sort(key=lambda x: x.confidence, reverse=True)

        return aggregated

    def _flatten_outcome_value(self, value: Dict) -> str:
        """Flatten a dict outcome to a readable string."""
        parts = []

        # Common fields to extract
        priority_fields = ["industry", "level", "status", "field", "legacy"]

        for field in priority_fields:
            if field in value:
                parts.append(f"{field}:{value[field]}")

        if not parts:
            # Fallback to first few key-value pairs
            for k, v in list(value.items())[:3]:
                parts.append(f"{k}:{v}")

        return "; ".join(parts)

    def _calculate_outcome_confidence(
        self,
        count: int,
        frequency: float
    ) -> float:
        """Calculate confidence for a specific outcome."""
        # Base confidence from frequency
        base = frequency

        # Bonus for higher counts (logarithmic)
        count_bonus = min(0.3, math.log(count + 1) / 10)

        # Penalty for very low counts
        if count < 2:
            count_penalty = 0.3
        elif count < 3:
            count_penalty = 0.15
        else:
            count_penalty = 0

        confidence = base + count_bonus - count_penalty
        return max(0.1, min(0.95, confidence))

    def _generate_evidence_statements(
        self,
        aggregated: List[AggregatedOutcome],
        profiles: List[Dict],
        topic: str
    ) -> List[EvidenceStatement]:
        """Generate human-readable evidence statements."""
        statements = []

        for outcome in aggregated[:5]:  # Top 5 outcomes
            # Generate statement text
            if outcome.frequency >= 0.6:
                strength = "strongly indicates"
            elif outcome.frequency >= 0.4:
                strength = "suggests"
            elif outcome.frequency >= 0.2:
                strength = "may indicate"
            else:
                strength = "occasionally shows"

            statement_text = (
                f"Similar charts {strength} {outcome.outcome_type} pattern: "
                f"{outcome.value} ({outcome.count} of {outcome.total_profiles} profiles, "
                f"{outcome.frequency*100:.0f}%)"
            )

            # Calculate relevance based on similarity scores
            avg_similarity = sum(
                p.get("combined_score", 0) for p in profiles
            ) / len(profiles) if profiles else 0

            relevance = avg_similarity * outcome.frequency

            statements.append(EvidenceStatement(
                statement=statement_text,
                confidence=outcome.confidence,
                sample_size=outcome.count,
                supporting_profiles=outcome.examples,
                pattern_type=outcome.outcome_type,
                relevance_score=round(relevance, 3)
            ))

        return statements

    def _calculate_confidence(
        self,
        sample_size: int,
        similarity_scores: List[float],
        outcomes: List[AggregatedOutcome]
    ) -> float:
        """Calculate overall confidence score."""
        if not outcomes:
            return 0.0

        # Sample quality factor
        quality = self._assess_sample_quality(sample_size)
        quality_factor = CONFIDENCE_MULTIPLIERS.get(quality, 0.5)

        # Average similarity
        avg_similarity = sum(similarity_scores) / len(similarity_scores) if similarity_scores else 0

        # Outcome agreement factor (how much outcomes agree)
        if outcomes:
            top_frequencies = [o.frequency for o in outcomes[:3]]
            agreement = sum(top_frequencies) / len(top_frequencies)
        else:
            agreement = 0

        # Combined confidence
        confidence = (
            quality_factor * 0.3 +
            avg_similarity * 0.4 +
            agreement * 0.3
        )

        return round(min(0.95, confidence), 3)

    def _assess_sample_quality(self, sample_size: int) -> str:
        """Assess quality based on sample size."""
        if sample_size >= SAMPLE_THRESHOLDS["excellent"]:
            return "excellent"
        elif sample_size >= SAMPLE_THRESHOLDS["good"]:
            return "good"
        elif sample_size >= SAMPLE_THRESHOLDS["moderate"]:
            return "moderate"
        else:
            return "limited"

    def _generate_warnings(
        self,
        sample_size: int,
        similarity_scores: List[float],
        outcomes: List[AggregatedOutcome]
    ) -> List[str]:
        """Generate warnings about evidence quality."""
        warnings = []

        if sample_size < 3:
            warnings.append(
                f"Limited sample size ({sample_size} profiles). "
                "Predictions based on few examples should be treated cautiously."
            )

        if similarity_scores:
            avg_sim = sum(similarity_scores) / len(similarity_scores)
            if avg_sim < 0.85:
                warnings.append(
                    f"Average similarity ({avg_sim:.2f}) is moderate. "
                    "Matches may have significant differences from query chart."
                )

        if outcomes:
            top_frequency = outcomes[0].frequency if outcomes else 0
            if top_frequency < 0.3:
                warnings.append(
                    "No strongly dominant pattern found. "
                    "Multiple possible outcomes exist for this chart type."
                )

        return warnings

    def _empty_evidence(self, topic: str) -> PredictionEvidence:
        """Return empty evidence when no profiles match."""
        return PredictionEvidence(
            topic=topic,
            primary_outcomes=[],
            evidence_statements=[],
            confidence_score=0.0,
            sample_quality="limited",
            warnings=["No similar profiles found for comparison."]
        )


def aggregate_search_results(
    search_result,  # SearchResult from nadi_search
    topic: str
) -> PredictionEvidence:
    """
    Aggregate outcomes from Nadi search results.

    Args:
        search_result: SearchResult from NadiSearchEngine
        topic: Prediction topic

    Returns:
        PredictionEvidence with aggregated outcomes
    """
    aggregator = OutcomeAggregator()

    # Convert SimilarProfile to dict
    profiles = []
    for sp in search_result.similar_profiles:
        profiles.append({
            "profile_id": sp.profile_id,
            "name": sp.name,
            "chart_similarity": sp.chart_similarity,
            "life_similarity": sp.life_similarity,
            "combined_score": sp.combined_score,
            "outcomes": sp.outcomes
        })

    return aggregator.aggregate_outcomes(profiles, topic)


def generate_prediction_context(
    evidence: PredictionEvidence
) -> Dict:
    """
    Generate context for prediction agent from evidence.

    Args:
        evidence: PredictionEvidence from aggregation

    Returns:
        Dict suitable for prediction prompt
    """
    context = {
        "topic": evidence.topic,
        "confidence": evidence.confidence_score,
        "sample_quality": evidence.sample_quality,
        "patterns": [],
        "warnings": evidence.warnings
    }

    for outcome in evidence.primary_outcomes[:3]:
        context["patterns"].append({
            "pattern": outcome.value,
            "frequency": f"{outcome.frequency*100:.0f}%",
            "examples": outcome.examples,
            "confidence": outcome.confidence
        })

    for statement in evidence.evidence_statements[:3]:
        context.setdefault("evidence", []).append({
            "statement": statement.statement,
            "confidence": statement.confidence
        })

    return context


def format_evidence_for_display(
    evidence: PredictionEvidence
) -> str:
    """
    Format evidence for user display.

    Args:
        evidence: PredictionEvidence

    Returns:
        Formatted string
    """
    lines = []

    lines.append(f"## Pattern Analysis: {evidence.topic.title()}")
    lines.append(f"Sample Quality: {evidence.sample_quality.title()}")
    lines.append(f"Confidence: {evidence.confidence_score*100:.0f}%")
    lines.append("")

    if evidence.primary_outcomes:
        lines.append("### Key Patterns")
        for outcome in evidence.primary_outcomes[:3]:
            lines.append(
                f"- {outcome.value}: {outcome.frequency*100:.0f}% of similar charts "
                f"(n={outcome.count})"
            )
        lines.append("")

    if evidence.evidence_statements:
        lines.append("### Evidence")
        for stmt in evidence.evidence_statements[:3]:
            lines.append(f"- {stmt.statement}")
        lines.append("")

    if evidence.warnings:
        lines.append("### Considerations")
        for warning in evidence.warnings:
            lines.append(f"- {warning}")

    return "\n".join(lines)
