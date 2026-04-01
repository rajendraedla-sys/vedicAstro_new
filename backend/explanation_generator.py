"""
Explanation Generator

Generates human-readable explanations for predictions:
- Layered explanations (summary, detailed, technical)
- Evidence citation formatting
- Chart factor highlighting
- Classical text references
- Confidence level explanations

Makes astrological predictions understandable and transparent.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from .prediction_engine import (
    PredictionResult,
    PredictionFactor,
    ConfidenceLevel,
    TimingWindow
)
from .topic_predictors import TopicAnalysis


class ExplanationLevel(Enum):
    """Level of explanation detail."""
    BRIEF = "brief"          # 2-3 sentences
    STANDARD = "standard"    # Paragraph with key points
    DETAILED = "detailed"    # Full analysis with factors
    TECHNICAL = "technical"  # Include astrological terminology


class ExplanationStyle(Enum):
    """Style of explanation."""
    NARRATIVE = "narrative"      # Story-like prose
    STRUCTURED = "structured"    # Bullet points and sections
    ACADEMIC = "academic"        # With citations and references


@dataclass
class Explanation:
    """A complete explanation."""
    summary: str
    main_body: str
    key_factors: List[str]
    evidence_citations: List[str]
    confidence_explanation: str
    caveats: List[str]
    level: ExplanationLevel
    style: ExplanationStyle


@dataclass
class FactorExplanation:
    """Explanation for a single factor."""
    factor_name: str
    plain_english: str
    significance: str
    classical_reference: Optional[str]


class ExplanationGenerator:
    """
    Generates explanations for astrological predictions.
    """

    def __init__(
        self,
        default_level: ExplanationLevel = ExplanationLevel.STANDARD,
        default_style: ExplanationStyle = ExplanationStyle.NARRATIVE
    ):
        """
        Initialize explanation generator.

        Args:
            default_level: Default explanation level
            default_style: Default explanation style
        """
        self.default_level = default_level
        self.default_style = default_style

        # Planet descriptions
        self.planet_descriptions = {
            "Sun": "represents your core self, authority, and life force",
            "Moon": "governs your emotions, mind, and inner needs",
            "Mars": "drives your energy, courage, and assertiveness",
            "Mercury": "rules your intellect, communication, and adaptability",
            "Jupiter": "brings expansion, wisdom, and good fortune",
            "Venus": "influences love, beauty, and material pleasures",
            "Saturn": "teaches discipline, responsibility, and life lessons",
            "Rahu": "signifies worldly desires and unconventional paths",
            "Ketu": "represents spiritual liberation and past karma"
        }

        # House descriptions
        self.house_descriptions = {
            1: "self, personality, and physical body",
            2: "wealth, family, and speech",
            3: "courage, siblings, and communication",
            4: "home, mother, and emotional security",
            5: "creativity, children, and intelligence",
            6: "health challenges, enemies, and service",
            7: "partnerships, marriage, and business",
            8: "transformation, hidden matters, and longevity",
            9: "fortune, higher learning, and spirituality",
            10: "career, public image, and achievements",
            11: "gains, aspirations, and social networks",
            12: "losses, spirituality, and foreign lands"
        }

    def generate_explanation(
        self,
        prediction: PredictionResult,
        level: Optional[ExplanationLevel] = None,
        style: Optional[ExplanationStyle] = None
    ) -> Explanation:
        """
        Generate explanation for a prediction result.

        Args:
            prediction: PredictionResult to explain
            level: Explanation level
            style: Explanation style

        Returns:
            Explanation object
        """
        level = level or self.default_level
        style = style or self.default_style

        # Generate summary
        summary = self._generate_summary(prediction, level)

        # Generate main body
        main_body = self._generate_main_body(prediction, level, style)

        # Extract key factors
        key_factors = self._extract_key_factors(prediction.factors)

        # Generate evidence citations
        evidence_citations = self._generate_citations(prediction.factors)

        # Explain confidence
        confidence_explanation = self._explain_confidence(
            prediction.confidence,
            prediction.confidence_level
        )

        # Generate caveats
        caveats = self._generate_caveats(prediction)

        return Explanation(
            summary=summary,
            main_body=main_body,
            key_factors=key_factors,
            evidence_citations=evidence_citations,
            confidence_explanation=confidence_explanation,
            caveats=caveats,
            level=level,
            style=style
        )

    def _generate_summary(
        self,
        prediction: PredictionResult,
        level: ExplanationLevel
    ) -> str:
        """Generate summary paragraph."""
        topic = prediction.topic.replace("_", " ")

        # Count positive vs negative factors
        positive = sum(1 for f in prediction.factors if f.influence == "positive")
        negative = sum(1 for f in prediction.factors if f.influence == "negative")

        if positive > negative * 2:
            outlook = "shows strong favorable indications"
        elif negative > positive * 2:
            outlook = "indicates some challenges ahead"
        elif positive > negative:
            outlook = "has moderately positive indicators"
        elif negative > positive:
            outlook = "requires attention in certain areas"
        else:
            outlook = "shows a balanced mix of influences"

        confidence_word = {
            ConfidenceLevel.VERY_HIGH: "highly confident",
            ConfidenceLevel.HIGH: "confident",
            ConfidenceLevel.MODERATE: "moderately confident",
            ConfidenceLevel.LOW: "preliminary",
            ConfidenceLevel.VERY_LOW: "tentative"
        }.get(prediction.confidence_level, "assessed")

        summary = f"Your {topic} outlook {outlook}. "

        if level != ExplanationLevel.BRIEF:
            summary += f"This {confidence_word} assessment is based on "
            summary += f"{len(prediction.factors)} astrological factors. "

        return summary

    def _generate_main_body(
        self,
        prediction: PredictionResult,
        level: ExplanationLevel,
        style: ExplanationStyle
    ) -> str:
        """Generate main explanation body."""
        if style == ExplanationStyle.STRUCTURED:
            return self._generate_structured_body(prediction, level)
        elif style == ExplanationStyle.ACADEMIC:
            return self._generate_academic_body(prediction, level)
        else:
            return self._generate_narrative_body(prediction, level)

    def _generate_narrative_body(
        self,
        prediction: PredictionResult,
        level: ExplanationLevel
    ) -> str:
        """Generate narrative-style explanation."""
        paragraphs = []

        # Group factors by influence
        positive_factors = [f for f in prediction.factors if f.influence == "positive"]
        negative_factors = [f for f in prediction.factors if f.influence == "negative"]
        neutral_factors = [f for f in prediction.factors if f.influence == "neutral"]

        # Positive factors paragraph
        if positive_factors:
            positive_text = "The chart shows several supportive elements. "

            top_positive = sorted(positive_factors, key=lambda x: x.strength, reverse=True)[:3]
            for factor in top_positive:
                plain = self._factor_to_plain_english(factor)
                positive_text += f"{plain} "

            paragraphs.append(positive_text.strip())

        # Negative factors paragraph
        if negative_factors and level in [ExplanationLevel.DETAILED, ExplanationLevel.TECHNICAL]:
            negative_text = "There are areas that may require attention. "

            top_negative = sorted(negative_factors, key=lambda x: x.strength, reverse=True)[:2]
            for factor in top_negative:
                plain = self._factor_to_plain_english(factor)
                negative_text += f"{plain} "

            paragraphs.append(negative_text.strip())

        # Timing paragraph if available
        if prediction.timing_windows and level != ExplanationLevel.BRIEF:
            timing_text = "Regarding timing, "
            for window in prediction.timing_windows[:2]:
                timing_text += f"{window.description}. "
            paragraphs.append(timing_text.strip())

        return "\n\n".join(paragraphs)

    def _generate_structured_body(
        self,
        prediction: PredictionResult,
        level: ExplanationLevel
    ) -> str:
        """Generate structured bullet-point explanation."""
        lines = []

        # Strengths section
        positive_factors = [f for f in prediction.factors if f.influence == "positive"]
        if positive_factors:
            lines.append("**Strengths:**")
            for factor in sorted(positive_factors, key=lambda x: x.strength, reverse=True)[:4]:
                lines.append(f"- {factor.name}: {self._simplify_description(factor.description)}")
            lines.append("")

        # Challenges section
        negative_factors = [f for f in prediction.factors if f.influence == "negative"]
        if negative_factors:
            lines.append("**Areas for Attention:**")
            for factor in sorted(negative_factors, key=lambda x: x.strength, reverse=True)[:3]:
                lines.append(f"- {factor.name}: {self._simplify_description(factor.description)}")
            lines.append("")

        # Suggestions
        if prediction.suggestions:
            lines.append("**Suggestions:**")
            for suggestion in prediction.suggestions[:3]:
                lines.append(f"- {suggestion}")

        return "\n".join(lines)

    def _generate_academic_body(
        self,
        prediction: PredictionResult,
        level: ExplanationLevel
    ) -> str:
        """Generate academic-style explanation with citations."""
        lines = []

        lines.append(f"## Analysis of {prediction.topic.title()}\n")

        # Methodology note
        lines.append("This assessment employs classical Jyotish methodology, ")
        lines.append("analyzing planetary positions, house lords, and yoga formations.\n")

        # Factors analysis
        lines.append("### Key Astrological Factors\n")

        for factor in sorted(prediction.factors, key=lambda x: x.strength, reverse=True)[:5]:
            lines.append(f"**{factor.name}** ({factor.category})")
            lines.append(f"- Influence: {factor.influence.title()}")
            lines.append(f"- Strength: {factor.strength:.0%}")
            lines.append(f"- {factor.description}")
            lines.append(f"- Source: {factor.source}")
            lines.append("")

        # Confidence assessment
        lines.append("### Confidence Assessment\n")
        lines.append(f"Overall confidence: {prediction.confidence:.0%} ")
        lines.append(f"({prediction.confidence_level.value.replace('_', ' ').title()})")

        return "\n".join(lines)

    def _factor_to_plain_english(self, factor: PredictionFactor) -> str:
        """Convert a factor to plain English explanation."""
        name = factor.name
        influence = factor.influence

        # Extract planet name if present
        for planet in self.planet_descriptions:
            if planet in name:
                planet_desc = self.planet_descriptions[planet]

                if influence == "positive":
                    return f"Your {planet}, which {planet_desc}, is well-positioned and supportive."
                elif influence == "negative":
                    return f"Your {planet}, which {planet_desc}, faces some challenges in the chart."
                else:
                    return f"Your {planet}, which {planet_desc}, has a neutral influence."

        # For yogas
        if "Yoga" in name:
            if influence == "positive":
                return f"The presence of {name} is a positive combination in your chart."
            else:
                return f"{name} is present but may need strengthening."

        # Default
        return f"{name} has a {influence} influence on this area of life."

    def _simplify_description(self, description: str) -> str:
        """Simplify technical description for general audience."""
        # Remove excessive technical terms
        simplified = description

        # Limit length
        if len(simplified) > 100:
            simplified = simplified[:97] + "..."

        return simplified

    def _extract_key_factors(self, factors: List[PredictionFactor]) -> List[str]:
        """Extract key factors as simple strings."""
        key = []

        # Get top 3 factors by strength
        sorted_factors = sorted(factors, key=lambda x: x.strength, reverse=True)

        for factor in sorted_factors[:5]:
            influence_symbol = "+" if factor.influence == "positive" else "-" if factor.influence == "negative" else "~"
            key.append(f"[{influence_symbol}] {factor.name} ({factor.strength:.0%})")

        return key

    def _generate_citations(self, factors: List[PredictionFactor]) -> List[str]:
        """Generate evidence citations."""
        citations = []
        sources = set()

        for factor in factors:
            if factor.source not in sources:
                sources.add(factor.source)
                citations.append(f"- {factor.source}")

        return citations

    def _explain_confidence(
        self,
        confidence: float,
        level: ConfidenceLevel
    ) -> str:
        """Explain the confidence level."""
        explanations = {
            ConfidenceLevel.VERY_HIGH: (
                f"This assessment has very high confidence ({confidence:.0%}). "
                "Multiple strong indicators agree, and classical principles strongly support this interpretation."
            ),
            ConfidenceLevel.HIGH: (
                f"This assessment has high confidence ({confidence:.0%}). "
                "The key indicators are clear and well-supported by traditional interpretations."
            ),
            ConfidenceLevel.MODERATE: (
                f"This assessment has moderate confidence ({confidence:.0%}). "
                "While the main trends are identifiable, some factors show mixed influences."
            ),
            ConfidenceLevel.LOW: (
                f"This assessment has lower confidence ({confidence:.0%}). "
                "The indicators show mixed patterns, and interpretation requires caution."
            ),
            ConfidenceLevel.VERY_LOW: (
                f"This is a preliminary assessment ({confidence:.0%}). "
                "Limited clear indicators are available, and this should be considered tentative."
            )
        }

        return explanations.get(level, f"Confidence level: {confidence:.0%}")

    def _generate_caveats(self, prediction: PredictionResult) -> List[str]:
        """Generate appropriate caveats."""
        caveats = []

        # Add warnings as caveats
        caveats.extend(prediction.warnings)

        # Add standard caveats based on confidence
        if prediction.confidence_level in [ConfidenceLevel.LOW, ConfidenceLevel.VERY_LOW]:
            caveats.append(
                "This assessment is based on limited astrological factors. "
                "Consider seeking additional analysis."
            )

        # Add general caveat
        caveats.append(
            "Astrological indications show tendencies, not certainties. "
            "Free will and current circumstances also shape outcomes."
        )

        return caveats

    def explain_factor(self, factor: PredictionFactor) -> FactorExplanation:
        """
        Generate detailed explanation for a single factor.

        Args:
            factor: The factor to explain

        Returns:
            FactorExplanation
        """
        plain = self._factor_to_plain_english(factor)

        significance = self._get_factor_significance(factor)

        classical_ref = self._get_classical_reference(factor)

        return FactorExplanation(
            factor_name=factor.name,
            plain_english=plain,
            significance=significance,
            classical_reference=classical_ref
        )

    def _get_factor_significance(self, factor: PredictionFactor) -> str:
        """Get significance description for factor."""
        if factor.strength >= 0.8:
            return "This is a highly significant factor in the analysis."
        elif factor.strength >= 0.6:
            return "This is a notable factor that influences the prediction."
        elif factor.strength >= 0.4:
            return "This is a moderate factor to consider."
        else:
            return "This is a minor factor with limited influence."

    def _get_classical_reference(self, factor: PredictionFactor) -> Optional[str]:
        """Get classical text reference for factor if available."""
        # Map common factors to classical references
        references = {
            "Raja Yoga": "BPHS, Raja Yoga Adhyaya",
            "Gaja-Kesari": "BPHS, Yoga Adhyaya",
            "Dhana Yoga": "BPHS, Dhana Yoga Adhyaya",
            "Malavya": "BPHS, Pancha Mahapurusha",
            "Hamsa": "BPHS, Pancha Mahapurusha",
        }

        for key, ref in references.items():
            if key.lower() in factor.name.lower():
                return ref

        return None

    def format_for_display(self, explanation: Explanation) -> str:
        """
        Format explanation for display.

        Args:
            explanation: Explanation to format

        Returns:
            Formatted string
        """
        parts = []

        parts.append(f"## Summary\n{explanation.summary}")
        parts.append(f"\n## Analysis\n{explanation.main_body}")

        if explanation.key_factors:
            parts.append("\n## Key Factors")
            for factor in explanation.key_factors:
                parts.append(f"- {factor}")

        parts.append(f"\n## Confidence\n{explanation.confidence_explanation}")

        if explanation.caveats:
            parts.append("\n## Important Notes")
            for caveat in explanation.caveats:
                parts.append(f"- {caveat}")

        return "\n".join(parts)


def create_explanation_generator(
    level: str = "standard",
    style: str = "narrative"
) -> ExplanationGenerator:
    """
    Create an explanation generator.

    Args:
        level: "brief", "standard", "detailed", or "technical"
        style: "narrative", "structured", or "academic"

    Returns:
        ExplanationGenerator instance
    """
    level_enum = ExplanationLevel(level)
    style_enum = ExplanationStyle(style)

    return ExplanationGenerator(level_enum, style_enum)


def explain_prediction(
    prediction: PredictionResult,
    level: str = "standard"
) -> str:
    """
    Convenience function to explain a prediction.

    Args:
        prediction: PredictionResult to explain
        level: Detail level

    Returns:
        Formatted explanation string
    """
    generator = ExplanationGenerator()
    level_enum = ExplanationLevel(level)

    explanation = generator.generate_explanation(prediction, level=level_enum)
    return generator.format_for_display(explanation)
