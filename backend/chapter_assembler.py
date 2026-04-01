"""
Chapter Assembler
=================

Unified assembler for creating intelligent horoscope chapters.

This module:
1. Assembles chapters from narrative templates
2. Ensures consistent Past/Present/Future structure
3. Adds MD-AD-PAD dasha context to every chapter
4. Includes confidence scores and key rules
5. Integrates name analysis and Tattva health data

Output format:
```
## Marriage & Relationships

**Your Context:** 35-year-old male named Rahul (matches Pushya nakshatra)

**Current Period:** Moon-Rahu-Mars (March 2026)
- Mahadasha: Moon (10th lord) - 7.1 years remaining
- Antardasha: Rahu - 1 month remaining
- Pratyantardasha: Mars - 19 days remaining

### What Happened (Past)
[Past narrative...]

### Current Situation (Present)
[Present narrative...]

### Timing Recommendation (Future)
[Future narrative...]

**Name Analysis:** Rahul matches Pushya nakshatra syllables
**Confidence:** 61% | Based on dasha analysis + event timing + name correlation

---
*Key Rules Applied:*
- BPHS 24.6: Lord of 7th in 6th indicates struggles
- Phaladeepika 8.12: Venus in 5th supports romance
```
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import date
import logging

from backend.intelligent_narrative_generator import (
    IntelligentNarrativeGenerator,
    DashaContext,
    NarrativeSection,
    IntelligentChapter,
    NarrativeConfig,
)
from backend.narrative_templates.past_chapter import (
    PastChapterTemplate,
    PastChapterData,
    generate_past_narrative,
)
from backend.narrative_templates.present_chapter import (
    PresentChapterTemplate,
    PresentChapterData,
    generate_present_narrative,
)
from backend.narrative_templates.future_chapter import (
    FutureChapterTemplate,
    FutureChapterData,
    generate_future_narrative,
)
from backend.life_context_engine import LifeContext, LifeContextEngine, Gender
from backend.event_category_registry import get_event_config, get_age_window

logger = logging.getLogger(__name__)


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class ChapterContext:
    """Context required for assembling a chapter."""
    topic: str
    life_context: LifeContext
    dasha_data: Dict
    chart_data: Dict
    rules: List[Dict] = field(default_factory=list)
    name_analysis: Optional[Dict] = None
    tattva_analysis: Optional[Dict] = None
    retrospective_events: List[Dict] = field(default_factory=list)


@dataclass
class AssembledChapter:
    """A fully assembled chapter ready for display."""
    # Identification
    topic: str
    title: str
    chapter_number: int

    # Native context
    native_context_summary: str
    current_dasha_display: str

    # Temporal sections
    past_section: str
    past_header: str
    present_section: str
    present_header: str
    future_section: str
    future_header: str

    # Additional data
    name_analysis_display: Optional[str] = None
    tattva_display: Optional[str] = None

    # Confidence and metadata
    confidence_score: float = 0.7
    confidence_factors: List[str] = field(default_factory=list)

    # Key rules
    key_rules: List[str] = field(default_factory=list)
    classical_references: List[str] = field(default_factory=list)

    # Relevance
    relevance_score: float = 0.5
    life_stage: str = ""
    temporal_status: str = ""

    def to_markdown(self) -> str:
        """Convert to markdown display format."""
        lines = []

        # Header
        lines.append(f"## {self.title}")
        lines.append("")

        # Native context
        lines.append(f"**Your Context:** {self.native_context_summary}")
        lines.append("")

        # Dasha period
        lines.append(f"**{self.current_dasha_display}**")
        lines.append("")

        # Temporal sections
        lines.append(f"### {self.past_header}")
        lines.append(self.past_section)
        lines.append("")

        lines.append(f"### {self.present_header}")
        lines.append(self.present_section)
        lines.append("")

        lines.append(f"### {self.future_header}")
        lines.append(self.future_section)
        lines.append("")

        # Name analysis if present
        if self.name_analysis_display:
            lines.append(f"**Name Analysis:** {self.name_analysis_display}")
            lines.append("")

        # Tattva if present (for health)
        if self.tattva_display:
            lines.append(f"**Tattva Balance:** {self.tattva_display}")
            lines.append("")

        # Confidence
        confidence_pct = int(self.confidence_score * 100)
        factors_str = " + ".join(self.confidence_factors) if self.confidence_factors else "chart analysis"
        lines.append(f"**Confidence:** {confidence_pct}% | Based on {factors_str}")
        lines.append("")

        # Key rules
        if self.key_rules:
            lines.append("---")
            lines.append("*Key Rules Applied:*")
            for rule in self.key_rules[:5]:
                lines.append(f"- {rule}")
            lines.append("")

        return "\n".join(lines)

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "topic": self.topic,
            "title": self.title,
            "chapter_number": self.chapter_number,
            "native_context": self.native_context_summary,
            "current_dasha": self.current_dasha_display,
            "sections": {
                "past": {
                    "header": self.past_header,
                    "content": self.past_section,
                },
                "present": {
                    "header": self.present_header,
                    "content": self.present_section,
                },
                "future": {
                    "header": self.future_header,
                    "content": self.future_section,
                },
            },
            "name_analysis": self.name_analysis_display,
            "tattva_display": self.tattva_display,
            "confidence": {
                "score": self.confidence_score,
                "percentage": int(self.confidence_score * 100),
                "factors": self.confidence_factors,
            },
            "key_rules": self.key_rules,
            "classical_references": self.classical_references,
            "relevance_score": self.relevance_score,
            "life_stage": self.life_stage,
            "temporal_status": self.temporal_status,
        }


# =============================================================================
# CHAPTER ASSEMBLER
# =============================================================================

class ChapterAssembler:
    """
    Assembles intelligent horoscope chapters from components.

    This is the main orchestrator that:
    1. Coordinates narrative generators
    2. Ensures consistent structure
    3. Adds context and metadata
    4. Formats for display

    Usage:
        assembler = ChapterAssembler()
        chapter = assembler.assemble_intelligent_chapter(context)
    """

    # Topic to chapter number mapping
    CHAPTER_NUMBERS = {
        "personality": 1,
        "wealth": 2,
        "siblings": 3,
        "education": 4,
        "children": 5,
        "health": 6,
        "marriage": 7,
        "longevity": 8,
        "fortune": 9,
        "career": 10,
        "gains": 11,
        "spirituality": 12,
        "yogas": 13,
        "dasha": 14,
        "transit": 15,
    }

    # Topic titles
    TOPIC_TITLES = {
        "marriage": "Marriage & Relationships",
        "career": "Career & Profession",
        "children": "Children & Progeny",
        "health": "Health & Vitality",
        "wealth": "Wealth & Finances",
        "education": "Education & Learning",
        "property": "Property & Assets",
        "foreign": "Foreign Connections",
        "spiritual": "Spiritual Growth",
        "personality": "Personality & Self",
        "siblings": "Siblings & Courage",
        "fortune": "Fortune & Dharma",
        "longevity": "Longevity & Transformation",
        "gains": "Gains & Fulfillment",
    }

    def __init__(self, use_llm: bool = True, config: Optional[NarrativeConfig] = None):
        """
        Initialize assembler.

        Args:
            use_llm: Whether to use LLM for narrative generation
            config: Optional narrative configuration
        """
        self.use_llm = use_llm
        self.config = config or NarrativeConfig()
        self.narrative_generator = IntelligentNarrativeGenerator(config)
        self.life_engine = LifeContextEngine()
        logger.info("ChapterAssembler initialized")

    def assemble_intelligent_chapter(
        self,
        context: ChapterContext
    ) -> AssembledChapter:
        """
        Assemble a complete intelligent chapter.

        Args:
            context: ChapterContext with all required data

        Returns:
            AssembledChapter ready for display
        """
        logger.info(f"Assembling chapter for topic: {context.topic}")

        # Build dasha context
        dasha_context = self._build_dasha_context(context.dasha_data)

        # Generate intelligent chapter using narrative generator
        intelligent_chapter = self.narrative_generator.generate_chapter_narrative(
            topic=context.topic,
            life_context=context.life_context,
            dasha_context=dasha_context,
            chart_data=context.chart_data,
            rules=context.rules,
            name_analysis=context.name_analysis
        )

        # Build native context summary
        native_summary = self._build_native_context_summary(
            context.life_context,
            context.name_analysis
        )

        # Build dasha display
        dasha_display = self._build_dasha_display(dasha_context)

        # Format name analysis
        name_display = self._format_name_analysis(context.name_analysis)

        # Format tattva (for health topic)
        tattva_display = None
        if context.topic == "health" and context.tattva_analysis:
            tattva_display = self._format_tattva_analysis(context.tattva_analysis)

        # Extract key rules
        key_rules = self._extract_key_rules(context.rules)
        classical_refs = self._extract_classical_references(context.rules)

        # Calculate confidence
        confidence, factors = self._calculate_confidence(
            intelligent_chapter,
            context.rules,
            context.name_analysis,
            context.retrospective_events
        )

        # Determine temporal status
        temporal_status = intelligent_chapter.temporal_status

        # Create assembled chapter
        chapter = AssembledChapter(
            topic=context.topic,
            title=self.TOPIC_TITLES.get(context.topic, context.topic.title()),
            chapter_number=self.CHAPTER_NUMBERS.get(context.topic, 99),

            native_context_summary=native_summary,
            current_dasha_display=dasha_display,

            past_section=intelligent_chapter.past_section.content,
            past_header=intelligent_chapter.past_section.header,
            present_section=intelligent_chapter.present_section.content,
            present_header=intelligent_chapter.present_section.header,
            future_section=intelligent_chapter.future_section.content,
            future_header=intelligent_chapter.future_section.header,

            name_analysis_display=name_display,
            tattva_display=tattva_display,

            confidence_score=confidence,
            confidence_factors=factors,

            key_rules=key_rules,
            classical_references=classical_refs,

            relevance_score=intelligent_chapter.relevance_score,
            life_stage=context.life_context.life_stage.value,
            temporal_status=temporal_status,
        )

        logger.info(f"Assembled chapter for {context.topic} with confidence {confidence:.2f}")
        return chapter

    def merge_temporal_sections(
        self,
        past_content: str,
        present_content: str,
        future_content: str,
        topic: str
    ) -> str:
        """
        Merge temporal sections into a single narrative.

        Args:
            past_content: Past section content
            present_content: Present section content
            future_content: Future section content
            topic: Topic name

        Returns:
            Merged narrative string
        """
        sections = []

        if past_content:
            sections.append(f"### What Happened (Past)\n{past_content}")

        if present_content:
            sections.append(f"### Current Situation (Present)\n{present_content}")

        if future_content:
            sections.append(f"### Timing Recommendation (Future)\n{future_content}")

        return "\n\n".join(sections)

    def add_confidence_footer(
        self,
        content: str,
        confidence: float,
        factors: List[str],
        rules: List[str]
    ) -> str:
        """
        Add confidence footer to chapter content.

        Args:
            content: Chapter content
            confidence: Confidence score (0-1)
            factors: List of confidence factors
            rules: List of key rules

        Returns:
            Content with confidence footer
        """
        lines = [content, ""]

        # Confidence line
        pct = int(confidence * 100)
        factors_str = " + ".join(factors) if factors else "chart analysis"
        lines.append(f"**Confidence:** {pct}% | Based on {factors_str}")
        lines.append("")

        # Key rules
        if rules:
            lines.append("---")
            lines.append("*Key Rules Applied:*")
            for rule in rules[:5]:
                lines.append(f"- {rule}")

        return "\n".join(lines)

    def assemble_multiple_chapters(
        self,
        topics: List[str],
        life_context: LifeContext,
        dasha_data: Dict,
        chart_data: Dict,
        rules_by_topic: Dict[str, List[Dict]] = None,
        name_analysis: Dict = None,
        tattva_analysis: Dict = None
    ) -> List[AssembledChapter]:
        """
        Assemble multiple chapters in order.

        Args:
            topics: List of topic names
            life_context: Native's life context
            dasha_data: Dasha information
            chart_data: Chart data
            rules_by_topic: Rules organized by topic
            name_analysis: Optional name correlation
            tattva_analysis: Optional Tattva health data

        Returns:
            List of assembled chapters
        """
        chapters = []
        rules_by_topic = rules_by_topic or {}

        for topic in topics:
            context = ChapterContext(
                topic=topic,
                life_context=life_context,
                dasha_data=dasha_data,
                chart_data=chart_data,
                rules=rules_by_topic.get(topic, []),
                name_analysis=name_analysis,
                tattva_analysis=tattva_analysis if topic == "health" else None,
            )

            chapter = self.assemble_intelligent_chapter(context)
            chapters.append(chapter)

        # Sort by chapter number
        chapters.sort(key=lambda c: c.chapter_number)

        return chapters

    # =========================================================================
    # HELPER METHODS
    # =========================================================================

    def _build_dasha_context(self, dasha_data: Dict) -> DashaContext:
        """Build DashaContext from dictionary."""
        return DashaContext(
            maha_dasha=dasha_data.get("current_maha_dasha", "Unknown"),
            maha_dasha_lord=dasha_data.get("current_maha_dasha", "Unknown"),
            maha_dasha_years_remaining=dasha_data.get("md_years_remaining", 0),
            antar_dasha=dasha_data.get("current_antar_dasha", ""),
            antar_dasha_lord=dasha_data.get("current_antar_dasha", ""),
            antar_dasha_months_remaining=dasha_data.get("ad_months_remaining", 0),
            pratyantar_dasha=dasha_data.get("current_pratyantar_dasha", ""),
            pratyantar_dasha_lord=dasha_data.get("current_pratyantar_dasha", ""),
            pratyantar_dasha_days_remaining=dasha_data.get("pad_days_remaining", 0),
        )

    def _build_native_context_summary(
        self,
        life_context: LifeContext,
        name_analysis: Optional[Dict]
    ) -> str:
        """Build native context summary string."""
        parts = []

        # Age and gender
        age = life_context.current_age
        gender = life_context.gender.value if life_context.gender != Gender.UNKNOWN else ""

        parts.append(f"{age}-year-old")
        if gender:
            parts.append(gender)

        # Name match if available
        if name_analysis:
            name = name_analysis.get("name", "")
            match_status = name_analysis.get("match_status", "")
            nakshatra = name_analysis.get("moon_nakshatra", "")

            if name:
                parts.append(f"named {name}")
                if match_status == "match" and nakshatra:
                    parts.append(f"(matches {nakshatra} nakshatra)")
                elif match_status == "mismatch" and nakshatra:
                    parts.append(f"(differs from {nakshatra})")

        return " ".join(parts)

    def _build_dasha_display(self, dasha_context: DashaContext) -> str:
        """Build dasha period display string."""
        lines = [f"Current Period: {dasha_context.format_full()}"]

        lines.append(
            f"- Mahadasha: {dasha_context.maha_dasha} - "
            f"{dasha_context.maha_dasha_years_remaining:.1f} years remaining"
        )

        if dasha_context.antar_dasha:
            lines.append(
                f"- Antardasha: {dasha_context.antar_dasha} - "
                f"{dasha_context.antar_dasha_months_remaining:.1f} months remaining"
            )

        if dasha_context.pratyantar_dasha:
            lines.append(
                f"- Pratyantardasha: {dasha_context.pratyantar_dasha} - "
                f"{dasha_context.pratyantar_dasha_days_remaining} days remaining"
            )

        return "\n".join(lines)

    def _format_name_analysis(self, name_analysis: Optional[Dict]) -> Optional[str]:
        """Format name analysis for display."""
        if not name_analysis:
            return None

        name = name_analysis.get("name", "")
        match_status = name_analysis.get("match_status", "unknown")
        nakshatra = name_analysis.get("moon_nakshatra", "")
        syllables = name_analysis.get("expected_syllables", [])

        if match_status == "match":
            return f"{name} matches {nakshatra} nakshatra syllables ({', '.join(syllables[:2])}) ✓"
        elif match_status == "mismatch":
            return f"{name} differs from {nakshatra} expected syllables ({', '.join(syllables[:2])})"
        else:
            return f"Name analysis for {name}" if name else None

    def _format_tattva_analysis(self, tattva_analysis: Dict) -> str:
        """Format Tattva analysis for health display."""
        if not tattva_analysis:
            return None

        elements = tattva_analysis.get("elements", {})
        dominant = tattva_analysis.get("dominant_element", "balanced")
        deficient = tattva_analysis.get("deficient_element", "none")

        parts = [f"Dominant: {dominant}"]
        if deficient and deficient != "none":
            parts.append(f"Deficient: {deficient}")

        # Add dosha if available
        dosha = tattva_analysis.get("dominant_dosha", "")
        if dosha:
            parts.append(f"Dosha: {dosha}")

        return " | ".join(parts)

    def _extract_key_rules(self, rules: List[Dict]) -> List[str]:
        """Extract key rules for display."""
        key_rules = []
        for rule in rules[:5]:
            text = rule.get("rule_text", rule.get("content", ""))
            ref = rule.get("classical_reference", "")

            if text:
                display = text[:100]
                if ref:
                    display = f"{ref}: {display}"
                key_rules.append(display)

        return key_rules

    def _extract_classical_references(self, rules: List[Dict]) -> List[str]:
        """Extract unique classical references."""
        refs = set()
        for rule in rules:
            ref = rule.get("classical_reference", "")
            if ref:
                refs.add(ref)
        return list(refs)[:5]

    def _calculate_confidence(
        self,
        chapter: IntelligentChapter,
        rules: List[Dict],
        name_analysis: Optional[Dict],
        retrospective_events: List[Dict]
    ) -> Tuple[float, List[str]]:
        """Calculate confidence score and factors."""
        factors = []
        scores = []

        # Base from chapter
        scores.append(chapter.overall_confidence)
        factors.append("dasha analysis")

        # Rule coverage
        rule_count = len(rules)
        if rule_count >= 5:
            scores.append(0.8)
            factors.append("classical rules")
        elif rule_count >= 2:
            scores.append(0.6)
            factors.append("some rules")

        # Name analysis
        if name_analysis and name_analysis.get("match_status") == "match":
            scores.append(0.9)
            factors.append("name correlation")
        elif name_analysis:
            scores.append(0.7)

        # Retrospective validation
        if retrospective_events:
            validated = [e for e in retrospective_events if e.get("validation_status") == "validated"]
            if validated:
                scores.append(0.85)
                factors.append("event timing")
            else:
                scores.append(0.6)

        # Average
        confidence = sum(scores) / len(scores) if scores else 0.5

        return confidence, factors


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def create_chapter_assembler(use_llm: bool = True) -> ChapterAssembler:
    """Create a ChapterAssembler instance."""
    return ChapterAssembler(use_llm=use_llm)


def assemble_single_chapter(
    topic: str,
    chart_data: Dict,
    dob: date,
    name: str = None,
    dasha_data: Dict = None,
    rules: List[Dict] = None
) -> Dict:
    """
    Quick single chapter assembly.

    Args:
        topic: Topic name
        chart_data: Chart data
        dob: Date of birth
        name: Optional native name
        dasha_data: Optional dasha information
        rules: Optional matched rules

    Returns:
        Chapter as dictionary
    """
    assembler = ChapterAssembler()
    life_engine = LifeContextEngine()

    # Build life context
    life_context = life_engine.get_life_context(dob=dob, name=name)

    # Default dasha data
    if not dasha_data:
        dasha_data = {
            "current_maha_dasha": chart_data.get("dasha", {}).get("current_maha_dasha", "Unknown"),
            "current_antar_dasha": chart_data.get("dasha", {}).get("current_antar_dasha", ""),
            "md_years_remaining": 7.0,
            "ad_months_remaining": 12.0,
        }

    # Build context
    context = ChapterContext(
        topic=topic,
        life_context=life_context,
        dasha_data=dasha_data,
        chart_data=chart_data,
        rules=rules or [],
    )

    # Assemble
    chapter = assembler.assemble_intelligent_chapter(context)

    return chapter.to_dict()


def assemble_full_report(
    chart_data: Dict,
    dob: date,
    name: str = None,
    topics: List[str] = None,
    dasha_data: Dict = None,
    rules_by_topic: Dict[str, List[Dict]] = None,
    name_analysis: Dict = None,
    tattva_analysis: Dict = None
) -> Dict:
    """
    Assemble a full intelligent report with multiple chapters.

    Args:
        chart_data: Full chart data
        dob: Date of birth
        name: Optional native name
        topics: List of topics (default: common topics)
        dasha_data: Dasha information
        rules_by_topic: Rules organized by topic
        name_analysis: Name correlation analysis
        tattva_analysis: Tattva health analysis

    Returns:
        Dictionary with report structure
    """
    assembler = ChapterAssembler()
    life_engine = LifeContextEngine()

    # Build life context
    life_context = life_engine.get_life_context(dob=dob, name=name)

    # Default topics based on life stage
    if not topics:
        if life_context.current_age < 25:
            topics = ["education", "career", "personality"]
        elif life_context.current_age < 35:
            topics = ["marriage", "career", "wealth", "children"]
        elif life_context.current_age < 50:
            topics = ["career", "wealth", "children", "health"]
        else:
            topics = ["health", "spiritual", "wealth"]

    # Default dasha data
    if not dasha_data:
        dasha_data = chart_data.get("dasha", {})
        if not dasha_data.get("current_maha_dasha"):
            dasha_data = {
                "current_maha_dasha": "Moon",
                "current_antar_dasha": "Rahu",
                "md_years_remaining": 7.0,
                "ad_months_remaining": 12.0,
            }

    # Assemble chapters
    chapters = assembler.assemble_multiple_chapters(
        topics=topics,
        life_context=life_context,
        dasha_data=dasha_data,
        chart_data=chart_data,
        rules_by_topic=rules_by_topic or {},
        name_analysis=name_analysis,
        tattva_analysis=tattva_analysis,
    )

    # Build report structure
    return {
        "report_type": "intelligent_horoscope",
        "native_context": {
            "age": life_context.current_age,
            "gender": life_context.gender.value,
            "life_stage": life_context.life_stage.value,
            "primary_concerns": life_context.concerns.primary_concerns,
        },
        "current_dasha": dasha_data,
        "chapters": [c.to_dict() for c in chapters],
        "name_analysis": name_analysis,
        "tattva_analysis": tattva_analysis,
        "generated_at": date.today().isoformat(),
    }
