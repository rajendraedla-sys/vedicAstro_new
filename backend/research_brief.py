"""
Research Brief Generator

Generates structured research briefs for prediction agents:
- Compiles evidence from multiple sources
- Formats findings for LLM consumption
- Provides confidence assessments
- Includes citations and references

Bridges research phase with prediction generation.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import json

from .research_integration import ResearchContext, ChartComparison
from .outcome_aggregator import PredictionEvidence, EvidenceStatement


class BriefFormat(Enum):
    """Output format for research briefs."""
    MARKDOWN = "markdown"
    JSON = "json"
    PROMPT = "prompt"  # Optimized for LLM prompts


class BriefSection(Enum):
    """Sections in a research brief."""
    SUMMARY = "summary"
    CLASSICAL = "classical"
    PATTERNS = "patterns"
    FAMOUS_CHARTS = "famous_charts"
    WEB_SOURCES = "web_sources"
    EVIDENCE = "evidence"
    WARNINGS = "warnings"
    CITATIONS = "citations"


@dataclass
class ResearchBrief:
    """A complete research brief."""
    topic: str
    query_context: Dict
    generated_at: str
    sections: Dict[str, str]
    confidence_score: float
    source_count: int
    format: BriefFormat
    metadata: Dict = field(default_factory=dict)


class ResearchBriefGenerator:
    """
    Generates research briefs from gathered research context.

    Produces structured documents suitable for:
    - LLM prediction prompts
    - Human review
    - API responses
    """

    def __init__(self, include_citations: bool = True):
        """
        Initialize brief generator.

        Args:
            include_citations: Whether to include citation section
        """
        self.include_citations = include_citations

    def generate_brief(
        self,
        research: ResearchContext,
        chart_context: Optional[Dict] = None,
        format: BriefFormat = BriefFormat.MARKDOWN,
        sections: Optional[List[BriefSection]] = None
    ) -> ResearchBrief:
        """
        Generate a research brief from research context.

        Args:
            research: ResearchContext from research integration
            chart_context: Optional chart data for personalization
            format: Output format
            sections: Sections to include (None = all)

        Returns:
            ResearchBrief
        """
        if sections is None:
            sections = list(BriefSection)

        section_content = {}

        # Generate each section
        if BriefSection.SUMMARY in sections:
            section_content["summary"] = self._generate_summary(research)

        if BriefSection.CLASSICAL in sections:
            section_content["classical"] = self._generate_classical_section(
                research.classical_references
            )

        if BriefSection.PATTERNS in sections and research.pattern_evidence:
            section_content["patterns"] = self._generate_patterns_section(
                research.pattern_evidence
            )

        if BriefSection.FAMOUS_CHARTS in sections:
            section_content["famous_charts"] = self._generate_famous_charts_section(
                research.famous_chart_matches
            )

        if BriefSection.WEB_SOURCES in sections and research.web_references:
            section_content["web_sources"] = self._generate_web_section(
                research.web_references
            )

        if BriefSection.EVIDENCE in sections and research.pattern_evidence:
            section_content["evidence"] = self._generate_evidence_section(
                research.pattern_evidence
            )

        if BriefSection.WARNINGS in sections:
            section_content["warnings"] = self._generate_warnings_section(
                research
            )

        if BriefSection.CITATIONS in sections and self.include_citations:
            section_content["citations"] = self._generate_citations_section(
                research
            )

        # Format according to output type
        if format == BriefFormat.JSON:
            formatted_sections = section_content
        elif format == BriefFormat.PROMPT:
            formatted_sections = self._format_for_prompt(section_content)
        else:  # MARKDOWN
            formatted_sections = self._format_as_markdown(section_content)

        return ResearchBrief(
            topic=research.topic,
            query_context={"query": research.query},
            generated_at=datetime.now(timezone.utc).isoformat(),
            sections=formatted_sections,
            confidence_score=research.confidence,
            source_count=research.sources_count,
            format=format,
            metadata={
                "classical_count": len(research.classical_references),
                "famous_chart_count": len(research.famous_chart_matches),
                "web_count": len(research.web_references)
            }
        )

    def _generate_summary(self, research: ResearchContext) -> str:
        """Generate executive summary."""
        lines = []

        lines.append(f"Research Topic: {research.topic.title()}")
        lines.append(f"Confidence Level: {research.confidence*100:.0f}%")
        lines.append(f"Sources Consulted: {research.sources_count}")
        lines.append("")

        if research.synthesis:
            lines.append("Key Findings:")
            lines.append(research.synthesis)

        return "\n".join(lines)

    def _generate_classical_section(self, references: List[Dict]) -> str:
        """Generate classical references section."""
        if not references:
            return "No classical references found."

        lines = ["Classical Jyotish References:", ""]

        for i, ref in enumerate(references, 1):
            source = ref.get("source", "Unknown")
            content = ref.get("content", "")[:300]
            lines.append(f"{i}. {source}")
            lines.append(f"   {content}")
            lines.append("")

        return "\n".join(lines)

    def _generate_patterns_section(
        self,
        evidence: PredictionEvidence
    ) -> str:
        """Generate pattern analysis section."""
        lines = ["Pattern Analysis from Similar Charts:", ""]

        lines.append(f"Sample Quality: {evidence.sample_quality.title()}")
        lines.append(f"Confidence: {evidence.confidence_score*100:.0f}%")
        lines.append("")

        if evidence.primary_outcomes:
            lines.append("Primary Patterns:")
            for outcome in evidence.primary_outcomes[:5]:
                lines.append(
                    f"- {outcome.value}: {outcome.frequency*100:.0f}% "
                    f"({outcome.count}/{outcome.total_profiles} profiles)"
                )
            lines.append("")

        return "\n".join(lines)

    def _generate_famous_charts_section(
        self,
        matches: List[Dict]
    ) -> str:
        """Generate famous charts section."""
        if not matches:
            return "No relevant famous chart matches found."

        lines = ["Relevant Famous Charts:", ""]

        for match in matches[:5]:
            lines.append(f"**{match['name']}** ({match['category']})")
            lines.append(f"   Lagna: {match.get('lagna', 'Unknown')}")
            lines.append(f"   Relevance: {match['relevance_score']*100:.0f}%")

            if match.get("similarities"):
                lines.append(f"   Similarities: {', '.join(match['similarities'][:3])}")

            if match.get("relevant_outcomes"):
                lines.append(f"   Outcomes: {'; '.join(match['relevant_outcomes'][:3])}")

            if match.get("legacy"):
                lines.append(f"   Legacy: {match['legacy'][:100]}")

            lines.append("")

        return "\n".join(lines)

    def _generate_web_section(self, references: List[Dict]) -> str:
        """Generate web sources section."""
        if not references:
            return "No web sources available."

        lines = ["Contemporary Web Sources:", ""]

        for ref in references[:5]:
            title = ref.get("title", "Unknown")
            source_type = ref.get("source_type", "general")
            content = ref.get("content", "")[:200]

            lines.append(f"- {title} [{source_type}]")
            lines.append(f"  {content}...")
            lines.append("")

        return "\n".join(lines)

    def _generate_evidence_section(
        self,
        evidence: PredictionEvidence
    ) -> str:
        """Generate evidence statements section."""
        if not evidence.evidence_statements:
            return "No specific evidence statements available."

        lines = ["Evidence Statements:", ""]

        for stmt in evidence.evidence_statements[:5]:
            confidence_level = self._confidence_to_level(stmt.confidence)
            lines.append(f"- [{confidence_level}] {stmt.statement}")
            if stmt.supporting_profiles:
                lines.append(f"  Examples: {', '.join(stmt.supporting_profiles)}")
            lines.append("")

        return "\n".join(lines)

    def _generate_warnings_section(self, research: ResearchContext) -> str:
        """Generate warnings and caveats section."""
        warnings = []

        # Source-based warnings
        if research.sources_count < 3:
            warnings.append(
                "Limited sources available. Predictions should be treated as preliminary."
            )

        if research.confidence < 0.5:
            warnings.append(
                "Low confidence score. Multiple interpretations may be valid."
            )

        if not research.classical_references:
            warnings.append(
                "No classical text references found. Modern interpretations only."
            )

        if not research.famous_chart_matches:
            warnings.append(
                "No similar famous charts found for pattern validation."
            )

        # Pattern evidence warnings
        if research.pattern_evidence:
            warnings.extend(research.pattern_evidence.warnings)

        if not warnings:
            return "No significant warnings."

        lines = ["Important Considerations:", ""]
        for warning in warnings:
            lines.append(f"- {warning}")

        return "\n".join(lines)

    def _generate_citations_section(self, research: ResearchContext) -> str:
        """Generate citations section."""
        citations = []
        cite_num = 1

        # Classical citations
        for ref in research.classical_references:
            citations.append(f"[{cite_num}] {ref.get('source', 'Classical Text')}")
            cite_num += 1

        # Famous chart citations
        for match in research.famous_chart_matches[:5]:
            citations.append(f"[{cite_num}] {match['name']} - Historical Records")
            cite_num += 1

        # Web citations
        for ref in research.web_references[:5]:
            title = ref.get("title", "Web Source")
            url = ref.get("url", "")
            citations.append(f"[{cite_num}] {title}: {url}")
            cite_num += 1

        if not citations:
            return "No citations."

        lines = ["References:", ""]
        lines.extend(citations)

        return "\n".join(lines)

    def _confidence_to_level(self, confidence: float) -> str:
        """Convert confidence score to level string."""
        if confidence >= 0.8:
            return "HIGH"
        elif confidence >= 0.6:
            return "MODERATE"
        elif confidence >= 0.4:
            return "LOW"
        else:
            return "VERY LOW"

    def _format_as_markdown(self, sections: Dict[str, str]) -> Dict[str, str]:
        """Format sections as markdown."""
        formatted = {}

        section_headers = {
            "summary": "## Executive Summary",
            "classical": "## Classical References",
            "patterns": "## Pattern Analysis",
            "famous_charts": "## Historical Parallels",
            "web_sources": "## Contemporary Sources",
            "evidence": "## Supporting Evidence",
            "warnings": "## Considerations",
            "citations": "## References"
        }

        for key, content in sections.items():
            header = section_headers.get(key, f"## {key.title()}")
            formatted[key] = f"{header}\n\n{content}"

        return formatted

    def _format_for_prompt(self, sections: Dict[str, str]) -> Dict[str, str]:
        """Format sections optimized for LLM prompts."""
        formatted = {}

        # More compact format for prompts
        for key, content in sections.items():
            # Remove extra whitespace
            lines = [line.strip() for line in content.split("\n") if line.strip()]
            formatted[key] = "\n".join(lines)

        return formatted

    def generate_prediction_prompt(
        self,
        brief: ResearchBrief,
        prediction_type: str = "general"
    ) -> str:
        """
        Generate a prompt for prediction agent.

        Args:
            brief: Research brief
            prediction_type: Type of prediction (general, specific, timing)

        Returns:
            Formatted prompt string
        """
        prompt_parts = []

        prompt_parts.append(f"# Research Brief: {brief.topic.title()}")
        prompt_parts.append(f"Confidence: {brief.confidence_score*100:.0f}%")
        prompt_parts.append(f"Sources: {brief.source_count}")
        prompt_parts.append("")

        # Include relevant sections
        if "summary" in brief.sections:
            prompt_parts.append(brief.sections["summary"])
            prompt_parts.append("")

        if "patterns" in brief.sections:
            prompt_parts.append(brief.sections["patterns"])
            prompt_parts.append("")

        if "evidence" in brief.sections:
            prompt_parts.append(brief.sections["evidence"])
            prompt_parts.append("")

        if "warnings" in brief.sections:
            prompt_parts.append(brief.sections["warnings"])
            prompt_parts.append("")

        # Add prediction instructions
        prompt_parts.append("---")
        prompt_parts.append(f"Generate a {prediction_type} prediction based on the above research.")
        prompt_parts.append("Consider:")
        prompt_parts.append("1. Pattern frequencies and confidence levels")
        prompt_parts.append("2. Classical text interpretations")
        prompt_parts.append("3. Historical parallels from famous charts")
        prompt_parts.append("4. Any warnings or limitations")

        return "\n".join(prompt_parts)

    def to_json(self, brief: ResearchBrief) -> str:
        """Convert brief to JSON string."""
        return json.dumps({
            "topic": brief.topic,
            "query_context": brief.query_context,
            "generated_at": brief.generated_at,
            "sections": brief.sections,
            "confidence_score": brief.confidence_score,
            "source_count": brief.source_count,
            "format": brief.format.value,
            "metadata": brief.metadata
        }, indent=2)


class TopicBriefGenerator:
    """
    Generates topic-specific research briefs.

    Specializes briefs for:
    - Career predictions
    - Relationship predictions
    - Health assessments
    - Wealth analysis
    - Timing predictions
    """

    def __init__(self):
        """Initialize topic brief generator."""
        self.base_generator = ResearchBriefGenerator()

        # Topic-specific section priorities
        self.topic_sections = {
            "career": [
                BriefSection.SUMMARY,
                BriefSection.PATTERNS,
                BriefSection.FAMOUS_CHARTS,
                BriefSection.CLASSICAL,
                BriefSection.EVIDENCE,
                BriefSection.WARNINGS
            ],
            "marriage": [
                BriefSection.SUMMARY,
                BriefSection.CLASSICAL,
                BriefSection.PATTERNS,
                BriefSection.EVIDENCE,
                BriefSection.WARNINGS
            ],
            "health": [
                BriefSection.SUMMARY,
                BriefSection.CLASSICAL,
                BriefSection.PATTERNS,
                BriefSection.WARNINGS,
                BriefSection.EVIDENCE
            ],
            "wealth": [
                BriefSection.SUMMARY,
                BriefSection.PATTERNS,
                BriefSection.FAMOUS_CHARTS,
                BriefSection.CLASSICAL,
                BriefSection.EVIDENCE
            ],
            "timing": [
                BriefSection.SUMMARY,
                BriefSection.PATTERNS,
                BriefSection.CLASSICAL,
                BriefSection.EVIDENCE
            ]
        }

    def generate_career_brief(
        self,
        research: ResearchContext,
        chart_context: Optional[Dict] = None
    ) -> ResearchBrief:
        """Generate career-focused brief."""
        return self.base_generator.generate_brief(
            research,
            chart_context,
            format=BriefFormat.MARKDOWN,
            sections=self.topic_sections["career"]
        )

    def generate_relationship_brief(
        self,
        research: ResearchContext,
        chart_context: Optional[Dict] = None
    ) -> ResearchBrief:
        """Generate relationship-focused brief."""
        return self.base_generator.generate_brief(
            research,
            chart_context,
            format=BriefFormat.MARKDOWN,
            sections=self.topic_sections["marriage"]
        )

    def generate_health_brief(
        self,
        research: ResearchContext,
        chart_context: Optional[Dict] = None
    ) -> ResearchBrief:
        """Generate health-focused brief."""
        return self.base_generator.generate_brief(
            research,
            chart_context,
            format=BriefFormat.MARKDOWN,
            sections=self.topic_sections["health"]
        )

    def generate_wealth_brief(
        self,
        research: ResearchContext,
        chart_context: Optional[Dict] = None
    ) -> ResearchBrief:
        """Generate wealth-focused brief."""
        return self.base_generator.generate_brief(
            research,
            chart_context,
            format=BriefFormat.MARKDOWN,
            sections=self.topic_sections["wealth"]
        )

    def generate_timing_brief(
        self,
        research: ResearchContext,
        chart_context: Optional[Dict] = None
    ) -> ResearchBrief:
        """Generate timing-focused brief."""
        return self.base_generator.generate_brief(
            research,
            chart_context,
            format=BriefFormat.MARKDOWN,
            sections=self.topic_sections["timing"]
        )


def create_brief_generator(
    include_citations: bool = True
) -> ResearchBriefGenerator:
    """
    Create a research brief generator instance.

    Args:
        include_citations: Whether to include citations

    Returns:
        ResearchBriefGenerator instance
    """
    return ResearchBriefGenerator(include_citations)


def generate_quick_brief(
    research: ResearchContext,
    format: str = "markdown"
) -> str:
    """
    Generate a quick brief from research context.

    Args:
        research: ResearchContext
        format: "markdown", "json", or "prompt"

    Returns:
        Formatted brief string
    """
    generator = ResearchBriefGenerator()

    format_enum = {
        "markdown": BriefFormat.MARKDOWN,
        "json": BriefFormat.JSON,
        "prompt": BriefFormat.PROMPT
    }.get(format, BriefFormat.MARKDOWN)

    brief = generator.generate_brief(research, format=format_enum)

    if format == "json":
        return generator.to_json(brief)
    else:
        # Combine sections
        parts = []
        for section_name, content in brief.sections.items():
            parts.append(content)
        return "\n\n".join(parts)
