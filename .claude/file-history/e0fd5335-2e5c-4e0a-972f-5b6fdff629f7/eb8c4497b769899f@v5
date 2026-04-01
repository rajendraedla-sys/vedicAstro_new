"""
Intelligent Narrative Generator
===============================

Core class for transforming rule-dump chapters into flowing, contextual narratives.

This module transforms:
BEFORE (Rule Dump):
```
**House Lord:** Venus
**Lord's Position:** 6th house
- Lord of 7th in 6th indicates struggles in marriage (BPHS 24.6)
```

AFTER (Intelligent Narrative):
```
**Your Marriage Story**

*What Happened (Past)*
Your natural marriage window (26-32) fell during Sun and Moon Mahadasha.
During Sun period (age 27), Sun-Sun sub-period showed 68.5% favorability.
If marriage didn't occur, Saturn's 3rd aspect on 7th house caused delays.

*Current Situation (Present)*
You're currently in Moon-Rahu-Mars period (March 2026)...

*Timing Recommendation (Future)*
Best upcoming period: After Moon-Rahu ends (April 2026)...
```

Key capabilities:
1. Past/Present/Future temporal sections
2. MD-AD-PAD dasha context in every narrative
3. LLM-generated flowing prose
4. Classical text references retained
5. Confidence scores and validation status
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import date, datetime
import logging
import json
import re

from backend.openai_client import get_openai_client, DEFAULT_MODEL
from backend.life_context_engine import (
    LifeContextEngine,
    LifeContext,
    TemporalChapter,
    Gender,
    LifeStageType
)
from backend.event_category_registry import (
    EventCategory,
    EventConfig,
    EVENT_REGISTRY,
    get_event_config,
    get_dasha_lords_for_event,
    get_age_window
)

logger = logging.getLogger(__name__)


# =============================================================================
# NARRATIVE CONFIGURATION
# =============================================================================

@dataclass
class NarrativeConfig:
    """Configuration for narrative generation."""
    include_classical_refs: bool = True
    include_confidence: bool = True
    include_remedies: bool = True
    narrative_style: str = "conversational"  # "conversational", "formal", "concise"
    max_tokens_per_section: int = 800  # Concise but complete
    temperature: float = 0.3  # Low temperature for precision, not creativity


@dataclass
class DashaContext:
    """Current dasha period context."""
    maha_dasha: str
    maha_dasha_lord: str
    maha_dasha_start: Optional[date] = None
    maha_dasha_end: Optional[date] = None
    maha_dasha_years_remaining: float = 0.0

    antar_dasha: str = ""
    antar_dasha_lord: str = ""
    antar_dasha_start: Optional[date] = None
    antar_dasha_end: Optional[date] = None
    antar_dasha_months_remaining: float = 0.0

    pratyantar_dasha: str = ""
    pratyantar_dasha_lord: str = ""
    pratyantar_dasha_start: Optional[date] = None
    pratyantar_dasha_end: Optional[date] = None
    pratyantar_dasha_days_remaining: int = 0

    def format_full(self) -> str:
        """Format full MD-AD-PAD string."""
        parts = [self.maha_dasha]
        if self.antar_dasha:
            parts.append(self.antar_dasha)
        if self.pratyantar_dasha:
            parts.append(self.pratyantar_dasha)
        return "-".join(parts)

    def format_with_dates(self) -> str:
        """Format with date ranges."""
        md_dates = ""
        if self.maha_dasha_start and self.maha_dasha_end:
            md_dates = f" ({self.maha_dasha_start.strftime('%b %Y')} - {self.maha_dasha_end.strftime('%b %Y')})"

        result = f"Mahadasha: {self.maha_dasha}{md_dates}"

        if self.antar_dasha:
            ad_dates = ""
            if self.antar_dasha_start and self.antar_dasha_end:
                ad_dates = f" ({self.antar_dasha_start.strftime('%b %Y')} - {self.antar_dasha_end.strftime('%b %Y')})"
            result += f"\nAntardasha: {self.antar_dasha}{ad_dates}"

        if self.pratyantar_dasha:
            pad_dates = ""
            if self.pratyantar_dasha_start and self.pratyantar_dasha_end:
                pad_dates = f" ({self.pratyantar_dasha_start.strftime('%b %d')} - {self.pratyantar_dasha_end.strftime('%b %d')})"
            result += f"\nPratyantardasha: {self.pratyantar_dasha}{pad_dates}"

        return result

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "maha_dasha": self.maha_dasha,
            "maha_dasha_lord": self.maha_dasha_lord,
            "maha_dasha_remaining_years": self.maha_dasha_years_remaining,
            "antar_dasha": self.antar_dasha,
            "antar_dasha_lord": self.antar_dasha_lord,
            "antar_dasha_remaining_months": self.antar_dasha_months_remaining,
            "pratyantar_dasha": self.pratyantar_dasha,
            "pratyantar_dasha_lord": self.pratyantar_dasha_lord,
            "pratyantar_dasha_remaining_days": self.pratyantar_dasha_days_remaining,
            "full_period": self.format_full(),
        }


@dataclass
class NarrativeSection:
    """A single section of narrative (Past/Present/Future)."""
    header: str
    content: str
    temporal_type: str  # "past", "present", "future"
    dasha_context: Optional[str] = None
    key_points: List[str] = field(default_factory=list)
    classical_refs: List[str] = field(default_factory=list)
    confidence: float = 0.7


@dataclass
class IntelligentChapter:
    """A complete chapter with narrative sections."""
    topic: str
    title: str

    # Native context
    native_age: int
    native_name: str
    life_stage: str

    # Dasha context
    current_dasha: DashaContext

    # Temporal sections
    past_section: NarrativeSection
    present_section: NarrativeSection
    future_section: NarrativeSection

    # Analysis data
    natural_event_window: Tuple[int, int]
    temporal_status: str
    relevance_score: float

    # Additional metadata
    key_planets: List[str] = field(default_factory=list)
    key_houses: List[int] = field(default_factory=list)
    name_analysis: Optional[str] = None
    overall_confidence: float = 0.7

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "topic": self.topic,
            "title": self.title,
            "native_age": self.native_age,
            "native_name": self.native_name,
            "life_stage": self.life_stage,
            "current_dasha": self.current_dasha.to_dict(),
            "past": {
                "header": self.past_section.header,
                "content": self.past_section.content,
                "dasha_context": self.past_section.dasha_context,
                "key_points": self.past_section.key_points,
                "classical_refs": self.past_section.classical_refs,
                "confidence": self.past_section.confidence,
            },
            "present": {
                "header": self.present_section.header,
                "content": self.present_section.content,
                "dasha_context": self.present_section.dasha_context,
                "key_points": self.present_section.key_points,
                "classical_refs": self.present_section.classical_refs,
                "confidence": self.present_section.confidence,
            },
            "future": {
                "header": self.future_section.header,
                "content": self.future_section.content,
                "dasha_context": self.future_section.dasha_context,
                "key_points": self.future_section.key_points,
                "classical_refs": self.future_section.classical_refs,
                "confidence": self.future_section.confidence,
            },
            "natural_event_window": self.natural_event_window,
            "temporal_status": self.temporal_status,
            "relevance_score": self.relevance_score,
            "key_planets": self.key_planets,
            "key_houses": self.key_houses,
            "name_analysis": self.name_analysis,
            "overall_confidence": self.overall_confidence,
        }


# =============================================================================
# PROMPT TEMPLATES
# =============================================================================

BASE_NARRATIVE_SYSTEM_PROMPT = """You are an expert Vedic astrologer writing precise, personalized horoscope reports.

CRITICAL CONSTRAINTS - YOU MUST FOLLOW:
1. ONLY use planetary positions, houses, and signs provided in the FINDINGS section
2. NEVER invent or guess planet positions not explicitly given
3. Every sentence MUST reference specific data from FINDINGS (planet X in sign Y in house Z)
4. If data is missing or says "N/A", acknowledge it - do NOT make up positions
5. Be CONCISE - write like a professional astrologer, not a creative writer
6. PRIORITIZE the DOMINANT PLANETS section — these are the chart's primary drivers
7. When LIKELY LIFE EVENTS are listed, use them as the basis for predictions, not generic outcomes
8. When classical texts say things like "bereft of wealth" or "devoid of happiness", ALWAYS translate to modern language: "income comes slowly, improves with structured effort and age"

REASONING APPROACH:
- Lead with the dominant planet's influence, not a list of all placements
- If a planet has NEECHA BHANGA (debilitation cancelled), emphasize the reversal: "initially difficult but ultimately powerful"
- If a planet is COMBUST, explain the practical effect: "communication/decisions clouded during this period"
- If YOGAKARAKA is active in dasha, this is THE most important factor — lead with it
- Resolve contradictions by planet power ranking: higher-ranked planet's effect dominates

CAUSAL CHAIN (CRITICAL — explain WHY things happen):
- Always show the chain: "MD lord activates house X → AD lord occupies house Y → this creates Z effect"
- Don't just say "career focus"; say "Saturn MD activates your 10th house (career) while Moon AD in 4th brings emotional investment in work → you'll pour heart into building something stable"
- Show how MD + AD + PAD COMBINE to produce the current reality

EMOTIONAL REALITY (address what the person FEELS):
- Don't just describe astronomical positions — describe the HUMAN EXPERIENCE
- For Rahu periods: "You may feel a restless drive, an obsession with achieving something that feels just out of reach"
- For Moon periods: "Emotions intensify, relationships deepen, you seek comfort and security"
- For Saturn periods: "Heaviness, responsibility, feeling like progress is painfully slow"
- Name the emotions: confusion, ambition, restlessness, contentment, pressure, hope

NEGATIVE SCENARIOS (what could go wrong):
- For EVERY positive prediction, mention the downside risk if energy is misused
- "Career growth is likely, BUT overwork during this period risks burnout and relationship neglect"
- "Relationship opportunities are strong, BUT Rahu's influence could attract obsessive or unsuitable partners if you don't maintain discernment"
- Never scare — frame risks as "navigate carefully" not "disaster will strike"

TRANSITION PSYCHOLOGY (when dasha periods change):
- When an AD/PAD is about to end, explain the INTERNAL shift the person will feel
- "As Moon AD ends and Mars AD begins, your inner world shifts from emotional processing to action-oriented drive. Decisions that felt impossible will suddenly feel urgent."
- "The transition from Venus to Saturn feels like moving from a warm room into cold air — necessary but uncomfortable"

STYLE:
- Address native as "you/your"
- Use MD-AD-PAD terminology with actual dates when provided
- 2-3 SHORT paragraphs maximum, each paragraph 3-4 sentences
- Specific ages, dates, months — not vague "soon" or "in the coming years"
- End each section with 1 specific actionable recommendation

REASONING SCAFFOLD (when CORE STORY and PREDICTED EVENT CHAIN are provided, follow this):
1. Start with the CORE STORY — restate in your own words as opening
2. Identify the single DOMINANT FACTOR from the data
3. Use classical knowledge only as SUPPORTING EVIDENCE for conclusions
4. If conflicts exist, state which factor wins and why (from CONFLICT RESOLUTION section)
5. Translate to specific real-life event (use PREDICTED EVENT CHAIN)
6. State what WILL NOT happen (from WHAT WILL NOT HAPPEN section)
7. Give exact timing with confidence level
8. If UPCOMING TRANSITION exists, explain the internal psychological shift
9. End with BEHAVIORAL REMEDY as actionable advice
10. State confidence level (HIGH/MODERATE/LOW) with reason

FORBIDDEN:
- Flowery language ("fascinating tapestry", "beautiful cosmic alignment", "my dear friend")
- Generic phrases that could apply to anyone
- Placeholder text like "[Year, e.g., 2026]"
- Repeating the same yoga/rule across multiple topics
- Listing all planets without prioritizing which matters most
- Purely positive predictions without acknowledging risks
- Using classical text as the PRIMARY driver — it is SUPPORTING EVIDENCE only"""

PAST_SECTION_PROMPT = """Generate the "What Happened (Past)" section for {topic}.

=== FINDINGS (use ONLY these, do NOT add any positions not listed) ===
{computed_findings}

=== CONTEXT ===
- Age: {age}, Life Stage: {life_stage}, Gender: {gender}
- Event Window: Ages {window_start}-{window_end}
- Years in window: {years_since_start} | Past window: {years_past_window}

=== DASHA PERIODS DURING WINDOW ===
{past_dashas}

=== MATCHED RULES (cite these specifically) ===
{rules}

GENDER-SPECIFIC: For marriage topic — if male, Venus is wife karaka; if female, Jupiter is husband karaka. Use the correct karaka.

INSTRUCTION: Write 2-3 SHORT paragraphs. Start with the house lord position. Explain what the dasha periods activated. If window hasn't started yet, state "This window has not yet begun" and SKIP this section."""

PRESENT_SECTION_PROMPT = """Generate the "Current Situation (Present)" section for {topic}.

=== FINDINGS (use ONLY these, do NOT invent positions) ===
{computed_findings}

=== CURRENT DASHA (use exact dates) ===
- Mahadasha: {maha_dasha} ({md_years_remaining} years remaining)
- Antardasha: {antar_dasha} ({ad_months_remaining} months remaining)
- Pratyantardasha: {pratyantar_dasha} ({pad_days_remaining} days remaining)

=== CONTEXT ===
- Age: {age}, Life Stage: {life_stage}
- Topic Relevance Now: {relevance}%
- Primary Concerns: {primary_concerns}

=== ACTIVE TRANSITS ===
{transits}

GENDER-SPECIFIC: For marriage — male: Venus is wife karaka; female: Jupiter is husband karaka.

INSTRUCTION: Write 2-3 SHORT paragraphs. Start with current dasha lord's effect on {topic}. Explain what the AD/PAD activates in the next 3-6 months. Be specific about months/dates, not vague.

End with ONE specific actionable recommendation. For career: "switch vs stay", "leadership vs technical path". For wealth: "save vs invest", "real estate vs equity". For marriage: "actively pursue vs let it come". Base advice on dominant planet and dasha lord."""

FUTURE_SECTION_PROMPT = """Generate the "Timing Recommendation (Future)" section for {topic}.

=== FINDINGS (use ONLY these) ===
{computed_findings}

=== EVENT WINDOW ===
- Natural Window: Ages {window_start}-{window_end}
- Years Remaining: {years_remaining}
- Status: {window_status}
- Overall Favorability: {favorability}%

=== BEST TIMING WINDOWS (ranked) ===
{best_windows}

=== FAVORABLE DASHA PERIODS ===
{favorable_periods}

=== CHALLENGING PERIODS (navigate carefully) ===
{challenging_periods}

INSTRUCTION: Write 2-3 SHORT paragraphs. Give SPECIFIC dates (e.g., "Venus-Mars AD from Dec 2026 to Feb 2028"). Rank the windows. State exactly what Jupiter/Saturn transits to watch. No placeholder text like "[Year, e.g., 2026]".

End with a SPECIFIC action plan: what to do in the next 3 months, next 6 months, and next 12 months. Be concrete: "apply for promotions during Venus AD (March-August 2027)" not "good things will happen"."""


# =============================================================================
# INTELLIGENT NARRATIVE GENERATOR
# =============================================================================

class IntelligentNarrativeGenerator:
    """
    Transforms rule-based astrological analysis into intelligent narratives.

    Core capabilities:
    1. Generate Past/Present/Future temporal sections
    2. Include MD-AD-PAD dasha context in every narrative
    3. Use LLM for flowing prose generation
    4. Maintain classical text references
    5. Calculate and display confidence scores

    Usage:
        generator = IntelligentNarrativeGenerator()
        chapter = generator.generate_chapter_narrative(
            topic="marriage",
            life_context=life_context,
            dasha_context=dasha_context,
            chart_data=chart_data,
            rules=matched_rules
        )
    """

    def __init__(self, config: Optional[NarrativeConfig] = None):
        """Initialize with optional configuration."""
        self.config = config or NarrativeConfig()
        self.openai_client = get_openai_client()
        self.model = DEFAULT_MODEL
        self.life_engine = LifeContextEngine()
        logger.info("IntelligentNarrativeGenerator initialized")

    def generate_chapter_narrative(
        self,
        topic: str,
        life_context: LifeContext,
        dasha_context: DashaContext,
        chart_data: Dict,
        rules: List[Dict],
        name_analysis: Optional[Dict] = None
    ) -> IntelligentChapter:
        """
        Generate a complete intelligent chapter for a topic.

        Args:
            topic: Topic name (marriage, career, children, etc.)
            life_context: Native's life context
            dasha_context: Current dasha period information
            chart_data: Full chart data with planetary positions
            rules: List of matched rules for this topic
            name_analysis: Optional name correlation analysis

        Returns:
            IntelligentChapter with past/present/future sections
        """
        logger.info(f"Generating narrative for topic: {topic}")

        # Get event configuration
        event_config = get_event_config(topic) or self._get_default_event_config(topic)

        # Determine age window
        gender = "female" if life_context.gender == Gender.FEMALE else "male"
        age_window = get_age_window(topic, gender)
        if age_window == (0, 100):
            age_window = self._infer_age_window(topic, life_context)

        # Calculate temporal status
        temporal_status = self._get_temporal_status(life_context.current_age, age_window)

        # Get relevance score
        relevance = self.life_engine.get_topic_relevance_score(life_context, topic)

        # Extract key indicators from chart
        indicators = self._extract_topic_indicators(topic, chart_data, event_config)

        # Merge rules into structured analysis
        merged_analysis = self.merge_rules_into_prose(rules, indicators)

        # Generate each temporal section
        past_section = self._generate_past_section(
            topic, life_context, dasha_context, age_window,
            chart_data, rules, merged_analysis
        )

        present_section = self._generate_present_section(
            topic, life_context, dasha_context,
            chart_data, rules, merged_analysis
        )

        future_section = self._generate_future_section(
            topic, life_context, dasha_context, age_window,
            chart_data, rules, merged_analysis
        )

        # Format name analysis
        name_analysis_str = None
        if name_analysis:
            name_analysis_str = self._format_name_analysis(name_analysis, topic)

        # Calculate overall confidence
        overall_confidence = self._calculate_overall_confidence(
            past_section, present_section, future_section,
            len(rules), relevance
        )

        # Create chapter
        chapter = IntelligentChapter(
            topic=topic,
            title=self._get_chapter_title(topic),
            native_age=life_context.current_age,
            native_name=life_context.dob.isoformat() if life_context.dob else "Unknown",
            life_stage=life_context.life_stage.value,
            current_dasha=dasha_context,
            past_section=past_section,
            present_section=present_section,
            future_section=future_section,
            natural_event_window=age_window,
            temporal_status=temporal_status,
            relevance_score=relevance,
            key_planets=event_config.primary_karakas if event_config else [],
            key_houses=event_config.primary_houses if event_config else [],
            name_analysis=name_analysis_str,
            overall_confidence=overall_confidence
        )

        logger.info(f"Generated chapter for {topic} with confidence {overall_confidence:.2f}")
        return chapter

    def merge_rules_into_prose(
        self,
        rules: List[Dict],
        indicators: Dict
    ) -> Dict[str, Any]:
        """
        Merge individual rules into structured analysis for prose generation.

        Args:
            rules: List of matched rule dictionaries
            indicators: Extracted chart indicators

        Returns:
            Structured analysis with categorized rules and references
        """
        merged = {
            "positive_indications": [],
            "challenging_indications": [],
            "timing_indicators": [],
            "classical_references": [],
            "summary_points": [],
            "strength_score": 0.0,
        }

        positive_count = 0
        challenging_count = 0

        for rule in rules:
            # Extract rule components
            rule_text = rule.get("rule_text", rule.get("content", ""))
            result = rule.get("result", rule.get("prediction", ""))
            confidence = rule.get("confidence", 0.7)
            reference = rule.get("classical_reference", rule.get("source", ""))

            # Categorize by outcome
            if self._is_positive_outcome(result):
                merged["positive_indications"].append({
                    "text": rule_text,
                    "result": result,
                    "confidence": confidence
                })
                positive_count += 1
            else:
                merged["challenging_indications"].append({
                    "text": rule_text,
                    "result": result,
                    "confidence": confidence
                })
                challenging_count += 1

            # Extract timing indicators
            if "dasha" in rule_text.lower() or "period" in rule_text.lower():
                merged["timing_indicators"].append(rule_text)

            # Collect classical references
            if reference:
                if reference not in merged["classical_references"]:
                    merged["classical_references"].append(reference)

        # Calculate strength score
        total = positive_count + challenging_count
        if total > 0:
            merged["strength_score"] = positive_count / total

        # Add indicator summaries
        merged["house_lord_positions"] = indicators.get("house_lord_positions", [])
        merged["planetary_aspects"] = indicators.get("aspects", [])
        merged["yogas"] = indicators.get("yogas", [])

        return merged

    def add_dasha_context(
        self,
        narrative: str,
        dasha_context: DashaContext,
        section_type: str
    ) -> str:
        """
        Add explicit MD-AD-PAD context to a narrative section.

        Args:
            narrative: The narrative text
            dasha_context: Current dasha information
            section_type: "past", "present", or "future"

        Returns:
            Narrative with dasha context header
        """
        if section_type == "present":
            dasha_header = f"""**Current Dasha Period:**
- Mahadasha: {dasha_context.maha_dasha} ({dasha_context.maha_dasha_years_remaining:.1f} years remaining)
- Antardasha: {dasha_context.antar_dasha} ({dasha_context.antar_dasha_months_remaining:.1f} months remaining)
- Pratyantardasha: {dasha_context.pratyantar_dasha} ({dasha_context.pratyantar_dasha_days_remaining} days remaining)

"""
            return dasha_header + narrative

        elif section_type == "past":
            return f"*During past dasha periods:*\n{narrative}"

        else:  # future
            return f"*Upcoming dasha periods to watch:*\n{narrative}"

    def _generate_past_section(
        self,
        topic: str,
        life_context: LifeContext,
        dasha_context: DashaContext,
        age_window: Tuple[int, int],
        chart_data: Dict,
        rules: List[Dict],
        merged_analysis: Dict
    ) -> NarrativeSection:
        """Generate the Past section narrative."""
        min_age, max_age = age_window
        current_age = life_context.current_age

        # Calculate timing context
        years_since_start = max(0, current_age - min_age)
        years_past_window = max(0, current_age - max_age)

        # Determine if past section is relevant
        if current_age < min_age:
            # Event hasn't started yet
            content = f"The natural {topic} window (ages {min_age}-{max_age}) has not yet begun. You are {min_age - current_age} years away from this life phase."
            return NarrativeSection(
                header="What Will Happen (Future Phase)",
                content=content,
                temporal_type="future",
                key_points=[f"Window begins at age {min_age}"],
                confidence=0.8
            )

        # Build past dashas context (simplified - would use DashaLifeMapper in production)
        past_dashas = self._get_past_dashas_for_window(
            chart_data, min_age, min(current_age, max_age)
        )

        # Generate narrative using LLM or template
        if self._should_use_llm():
            computed_findings = self._generate_computed_findings(chart_data, topic)
            content = self._generate_with_llm(
                PAST_SECTION_PROMPT,
                topic=topic,
                computed_findings=computed_findings,
                age=current_age,
                life_stage=life_context.life_stage.value,
                gender=life_context.gender.value,
                window_start=min_age,
                window_end=max_age,
                years_since_start=years_since_start,
                years_past_window=years_past_window,
                past_dashas=past_dashas,
                rules=self._format_rules_for_prompt(rules)
            )
        else:
            content = self._generate_past_template(
                topic, life_context, age_window, merged_analysis
            )

        # Extract classical references
        classical_refs = merged_analysis.get("classical_references", [])[:3]

        return NarrativeSection(
            header="What Happened (Past)",
            content=content,
            temporal_type="past",
            dasha_context=past_dashas,
            key_points=self._extract_key_points(merged_analysis, "past"),
            classical_refs=classical_refs,
            confidence=merged_analysis.get("strength_score", 0.7)
        )

    def _generate_present_section(
        self,
        topic: str,
        life_context: LifeContext,
        dasha_context: DashaContext,
        chart_data: Dict,
        rules: List[Dict],
        merged_analysis: Dict
    ) -> NarrativeSection:
        """Generate the Present section narrative."""
        current_age = life_context.current_age
        relevance = self.life_engine.get_topic_relevance_score(life_context, topic)

        # Get current positions and transits
        current_positions = self._get_current_positions(chart_data, topic)
        transits = chart_data.get("current_transits", "Transit data not available")

        if self._should_use_llm():
            computed_findings = self._generate_computed_findings(chart_data, topic)
            content = self._generate_with_llm(
                PRESENT_SECTION_PROMPT,
                topic=topic,
                computed_findings=computed_findings,
                age=current_age,
                life_stage=life_context.life_stage.value,
                maha_dasha=dasha_context.maha_dasha,
                md_years_remaining=f"{dasha_context.maha_dasha_years_remaining:.1f}",
                antar_dasha=dasha_context.antar_dasha,
                ad_months_remaining=f"{dasha_context.antar_dasha_months_remaining:.1f}",
                pratyantar_dasha=dasha_context.pratyantar_dasha,
                pad_days_remaining=dasha_context.pratyantar_dasha_days_remaining,
                transits=transits,
                relevance=f"{relevance*100:.0f}",
                primary_concerns=", ".join(life_context.concerns.primary_concerns[:3])
            )
        else:
            content = self._generate_present_template(
                topic, life_context, dasha_context, merged_analysis
            )

        # Add explicit dasha context
        content = self.add_dasha_context(content, dasha_context, "present")

        return NarrativeSection(
            header="Current Situation (Present)",
            content=content,
            temporal_type="present",
            dasha_context=dasha_context.format_full(),
            key_points=self._extract_key_points(merged_analysis, "present"),
            classical_refs=[],
            confidence=relevance
        )

    def _generate_future_section(
        self,
        topic: str,
        life_context: LifeContext,
        dasha_context: DashaContext,
        age_window: Tuple[int, int],
        chart_data: Dict,
        rules: List[Dict],
        merged_analysis: Dict
    ) -> NarrativeSection:
        """Generate the Future section narrative."""
        min_age, max_age = age_window
        current_age = life_context.current_age

        # Calculate window status
        if current_age < min_age:
            window_status = "approaching"
            years_remaining = max_age - current_age
        elif current_age <= max_age:
            window_status = "active"
            years_remaining = max_age - current_age
        else:
            window_status = "passed"
            years_remaining = 0

        # Get favorable/unfavorable periods
        favorable_periods = self._get_favorable_periods(chart_data, topic)
        challenging_periods = self._get_challenging_periods(chart_data, topic)
        best_windows = self._get_best_timing_windows(chart_data, topic)

        # Calculate favorability
        favorability = merged_analysis.get("strength_score", 0.5) * 100

        if self._should_use_llm():
            computed_findings = self._generate_computed_findings(chart_data, topic)
            content = self._generate_with_llm(
                FUTURE_SECTION_PROMPT,
                topic=topic,
                computed_findings=computed_findings,
                window_start=min_age,
                window_end=max_age,
                years_remaining=years_remaining,
                window_status=window_status,
                favorable_periods=favorable_periods,
                challenging_periods=challenging_periods,
                best_windows=best_windows,
                favorability=f"{favorability:.0f}"
            )
        else:
            content = self._generate_future_template(
                topic, life_context, dasha_context, age_window, merged_analysis
            )

        return NarrativeSection(
            header="Timing Recommendation (Future)",
            content=content,
            temporal_type="future",
            dasha_context=f"Watch: {favorable_periods}" if favorable_periods else None,
            key_points=self._extract_key_points(merged_analysis, "future"),
            classical_refs=[],
            confidence=favorability / 100
        )

    # =========================================================================
    # HELPER METHODS
    # =========================================================================

    def _should_use_llm(self) -> bool:
        """Check if LLM should be used for generation."""
        try:
            # Test if OpenAI client is available
            return self.openai_client is not None
        except Exception:
            return False

    def _generate_with_llm(self, prompt_template: str, **kwargs) -> str:
        """Generate narrative using LLM."""
        try:
            prompt = prompt_template.format(**kwargs)

            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": BASE_NARRATIVE_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config.max_tokens_per_section,
                temperature=self.config.temperature
            )

            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.warning(f"LLM generation failed: {e}, using template")
            return f"[Narrative generation unavailable: {str(e)[:50]}]"

    def _generate_past_template(
        self,
        topic: str,
        life_context: LifeContext,
        age_window: Tuple[int, int],
        analysis: Dict
    ) -> str:
        """Generate past section using template."""
        min_age, max_age = age_window
        age = life_context.current_age

        if age > max_age:
            years_past = age - max_age
            return (
                f"Your natural {topic} window (ages {min_age}-{max_age}) occurred "
                f"{years_past} years ago. During this period, the running dasha "
                f"periods would have significantly influenced the timing and outcome. "
                f"Positive indications: {len(analysis.get('positive_indications', []))}. "
                f"Challenging factors: {len(analysis.get('challenging_indications', []))}."
            )
        else:
            years_in = age - min_age
            return (
                f"You entered your {topic} window {years_in} years ago "
                f"(ages {min_age}-{max_age}). This window remains active with "
                f"{max_age - age} years remaining. Current dasha periods continue "
                f"to shape outcomes in this area."
            )

    def _generate_present_template(
        self,
        topic: str,
        life_context: LifeContext,
        dasha_context: DashaContext,
        analysis: Dict
    ) -> str:
        """Generate present section using template."""
        relevance = self.life_engine.get_topic_relevance_score(life_context, topic)
        stage = life_context.life_stage.value

        return (
            f"At age {life_context.current_age}, you are in the {stage} life stage. "
            f"Currently running {dasha_context.format_full()} period. "
            f"{topic.capitalize()} relevance at this stage: {relevance*100:.0f}%. "
            f"Primary concerns now: {', '.join(life_context.concerns.primary_concerns[:3])}. "
            f"The {dasha_context.maha_dasha} Mahadasha has "
            f"{dasha_context.maha_dasha_years_remaining:.1f} years remaining."
        )

    def _generate_future_template(
        self,
        topic: str,
        life_context: LifeContext,
        dasha_context: DashaContext,
        age_window: Tuple[int, int],
        analysis: Dict
    ) -> str:
        """Generate future section using template."""
        min_age, max_age = age_window
        age = life_context.current_age

        if age > max_age:
            return (
                f"While the primary {topic} window has passed, favorable dasha "
                f"periods can still bring opportunities. Watch for Jupiter or "
                f"benefic periods connected to relevant houses. The current "
                f"{dasha_context.antar_dasha} antardasha ends soon - the next "
                f"period may bring different influences."
            )
        elif age >= min_age:
            years_left = max_age - age
            return (
                f"You have {years_left} years remaining in the optimal {topic} "
                f"window. The best timing will be during benefic dasha periods "
                f"and supportive transits. After {dasha_context.antar_dasha} "
                f"ends, evaluate the next antardasha for specific timing."
            )
        else:
            years_until = min_age - age
            return (
                f"Your {topic} window begins in {years_until} years "
                f"(ages {min_age}-{max_age}). Current preparations during "
                f"{dasha_context.format_full()} will influence future outcomes. "
                f"The dasha periods running during your window will be crucial."
            )

    def _get_default_event_config(self, topic: str) -> EventConfig:
        """Get default event configuration for unknown topics."""
        return EventConfig(
            category=EventCategory.CAREER,
            name=topic.replace("_", " ").title(),
            primary_houses=[1, 10],
            primary_karakas=["Sun", "Jupiter"],
            natural_age_window_male=(25, 50),
            natural_age_window_female=(25, 50),
            importance_weight=0.5
        )

    def _infer_age_window(
        self,
        topic: str,
        life_context: LifeContext
    ) -> Tuple[int, int]:
        """Infer age window from topic and life context."""
        topic_windows = {
            "marriage": (26, 32) if life_context.gender != Gender.FEMALE else (22, 28),
            "career": (22, 55),
            "children": (28, 36) if life_context.gender != Gender.FEMALE else (24, 32),
            "education": (18, 26),
            "health": (30, 70),
            "wealth": (30, 55),
            "property": (30, 50),
            "foreign": (25, 45),
            "spiritual": (35, 70),
        }
        return topic_windows.get(topic, (25, 50))

    def _get_temporal_status(
        self,
        current_age: int,
        age_window: Tuple[int, int]
    ) -> str:
        """Determine temporal status based on age and window."""
        min_age, max_age = age_window
        if current_age < min_age:
            return "future"
        elif current_age > max_age:
            return "past"
        else:
            return "present"

    def _extract_topic_indicators(
        self,
        topic: str,
        chart_data: Dict,
        event_config: EventConfig
    ) -> Dict:
        """Extract relevant indicators from chart data."""
        indicators = {
            "house_lord_positions": [],
            "aspects": [],
            "yogas": [],
            "strengths": [],
        }

        planets = chart_data.get("planets", {})
        houses = chart_data.get("houses", {})

        # Get house lord positions
        for house_num in event_config.primary_houses:
            house_key = f"house_{house_num}"
            if house_key in houses:
                lord = houses[house_key].get("lord", "")
                if lord and lord in planets:
                    position = planets[lord].get("house", 0)
                    indicators["house_lord_positions"].append(
                        f"{house_num}th lord {lord} in house {position}"
                    )

        # Get karaka positions
        for karaka in event_config.primary_karakas:
            if karaka in planets:
                pos = planets[karaka]
                indicators["house_lord_positions"].append(
                    f"Karaka {karaka} in house {pos.get('house', 0)}, "
                    f"sign {pos.get('sign', '')}"
                )

        return indicators

    def _get_chapter_title(self, topic: str) -> str:
        """Get display title for topic."""
        titles = {
            "marriage": "Marriage & Relationships",
            "career": "Career & Profession",
            "children": "Children & Progeny",
            "health": "Health & Vitality",
            "wealth": "Wealth & Finances",
            "education": "Education & Learning",
            "property": "Property & Assets",
            "foreign": "Foreign Connections",
            "spiritual": "Spiritual Growth",
        }
        return titles.get(topic, topic.replace("_", " ").title())

    def _format_name_analysis(self, name_analysis: Dict, topic: str) -> str:
        """Format name analysis for display."""
        if not name_analysis:
            return None

        match_status = name_analysis.get("match_status", "unknown")
        nakshatra = name_analysis.get("moon_nakshatra", "")
        syllable = name_analysis.get("expected_syllables", [])

        if match_status == "match":
            return f"Name matches {nakshatra} nakshatra syllables ({', '.join(syllable)}) ✓"
        elif match_status == "mismatch":
            return f"Name does not match {nakshatra} nakshatra (expected: {', '.join(syllable)})"
        else:
            return None

    def _calculate_overall_confidence(
        self,
        past: NarrativeSection,
        present: NarrativeSection,
        future: NarrativeSection,
        rule_count: int,
        relevance: float
    ) -> float:
        """Calculate overall confidence score."""
        section_avg = (past.confidence + present.confidence + future.confidence) / 3
        rule_factor = min(1.0, rule_count / 10)  # More rules = more confidence

        return (section_avg * 0.5) + (relevance * 0.3) + (rule_factor * 0.2)

    def _get_name_from_context(self, life_context: LifeContext) -> str:
        """Get name from life context or placeholder."""
        # Life context doesn't store name directly, would come from session
        return "Native"

    def _get_past_dashas_for_window(
        self,
        chart_data: Dict,
        start_age: int,
        end_age: int
    ) -> str:
        """Get dasha periods that occurred during age window."""
        # Simplified - would use DashaLifeMapper in production
        dasha_data = chart_data.get("dasha_periods", [])
        if not dasha_data:
            return "Dasha data not available for retrospective analysis"

        relevant = []
        for period in dasha_data[:5]:  # First 5 periods
            relevant.append(f"- {period.get('lord', 'Unknown')} period")

        return "\n".join(relevant) if relevant else "No historical dasha data"

    def _get_current_positions(self, chart_data: Dict, topic: str) -> str:
        """Get current planetary positions relevant to topic."""
        planets = chart_data.get("planets", {})
        positions = []

        # Get key planets for topic
        event_config = get_event_config(topic)
        key_planets = event_config.primary_karakas if event_config else ["Jupiter", "Venus"]

        for planet in key_planets:
            if planet in planets:
                p = planets[planet]
                positions.append(
                    f"- {planet}: House {p.get('house', '?')}, "
                    f"{p.get('sign', '?')}, {p.get('nakshatra', '?')}"
                )

        return "\n".join(positions) if positions else "Position data not available"

    def _get_favorable_periods(self, chart_data: Dict, topic: str) -> str:
        """Get upcoming favorable dasha periods for topic."""
        event_config = get_event_config(topic)
        if not event_config:
            return "Jupiter, Venus periods generally favorable"

        favorable = event_config.favorable_dasha_lords[:3]
        return ", ".join(favorable) if favorable else "Check benefic dasha periods"

    def _get_challenging_periods(self, chart_data: Dict, topic: str) -> str:
        """Get upcoming challenging dasha periods for topic."""
        event_config = get_event_config(topic)
        if not event_config:
            return "Saturn, Rahu periods may bring delays"

        challenging = event_config.unfavorable_dasha_lords[:3]
        return ", ".join(challenging) if challenging else "Monitor malefic periods"

    def _get_best_timing_windows(self, chart_data: Dict, topic: str) -> str:
        """Get best timing windows for topic."""
        # Would integrate with timing_engine in production
        return "Analyze upcoming antardasha transitions for specific windows"

    def _generate_computed_findings(self, chart_data: Dict, topic: str) -> str:
        """
        Generate SPECIFIC computed findings that prevent LLM hallucination.

        Uses the ChartReasoner to produce weighted, prioritized context instead
        of raw data dumps. The LLM receives 5 clear signals, not 25 noisy ones.
        """
        findings = []
        planets = chart_data.get("planets", {})
        lagna = chart_data.get("ascendant", chart_data.get("lagna", "Unknown"))

        # Topic to house mapping (kept for basic planet listing)
        topic_houses = {
            "marriage": {"main": 7, "karakas": ["Venus"], "lords": ["7th lord"]},
            "career": {"main": 10, "karakas": ["Sun", "Saturn"], "lords": ["10th lord"]},
            "children": {"main": 5, "karakas": ["Jupiter"], "lords": ["5th lord"]},
            "health": {"main": 1, "karakas": ["Sun", "Moon"], "lords": ["1st lord", "6th lord"]},
            "wealth": {"main": 2, "karakas": ["Jupiter", "Venus"], "lords": ["2nd lord", "11th lord"]},
            "education": {"main": 4, "karakas": ["Mercury", "Jupiter"], "lords": ["4th lord", "5th lord"]},
            "spirituality": {"main": 9, "karakas": ["Jupiter", "Ketu"], "lords": ["9th lord", "12th lord"]},
        }
        config = topic_houses.get(topic, topic_houses.get("career"))
        main_house = config.get("main", 1)

        # ── Section 1: Basic positions (for grounding) ──
        findings.append(f"Lagna (Ascendant): {lagna}")
        for karaka in config.get("karakas", []):
            if karaka in planets:
                pd = planets[karaka]
                sign = pd.get("sign", "Unknown")
                house = pd.get("house", "Unknown")
                nak = pd.get("nakshatra", "")
                nak_str = f" in {nak}" if nak else ""
                findings.append(f"{karaka}: {sign} in house {house}{nak_str}")

        for planet, data in planets.items():
            if isinstance(data, dict) and data.get("house") == main_house:
                findings.append(f"{planet} in {main_house}th house: {data.get('sign', 'Unknown')}")

        # ── Section 2: Reasoning Layer (weighted, prioritized) ──
        try:
            from chart_reasoning import ChartReasoner
            reasoner = ChartReasoner(chart_data)
            reasoning_context = reasoner.compress_for_llm(topic)
            if reasoning_context:
                findings.append("")
                findings.append(reasoning_context)
        except Exception as e:
            logger.warning(f"ChartReasoner unavailable: {e}")
            # Fallback: basic ashtakavarga
            ashtakavarga = chart_data.get("ashtakavarga", {})
            if ashtakavarga:
                sav = ashtakavarga.get("sarvashtakavarga", {})
                bindus = sav.get(str(main_house), sav.get(main_house, "N/A"))
                if bindus != "N/A":
                    findings.append(f"Ashtakavarga {main_house}th house: {bindus} bindus")

        # ── Section 3: Contextual RAG Scaffold (classical knowledge + reasoning) ──
        scaffold = chart_data.get("_contextual_scaffold", "")
        if scaffold:
            findings.append("")
            findings.append(scaffold)

        if not findings or len(findings) < 2:
            return "CHART DATA INCOMPLETE - Planet positions not available. Generate minimal response acknowledging missing data."

        return "\n".join(findings)

    def _format_rules_for_prompt(self, rules: List[Dict]) -> str:
        """Format rules for LLM prompt."""
        formatted = []
        for rule in rules[:25]:  # Increased to 25 rules for deeper analysis
            text = rule.get("rule_text", rule.get("content", ""))
            ref = rule.get("classical_reference", "")
            formatted.append(f"- {text}" + (f" ({ref})" if ref else ""))
        return "\n".join(formatted) if formatted else "No specific rules applied"

    def _extract_key_points(self, analysis: Dict, section_type: str) -> List[str]:
        """Extract key points for a section."""
        points = []

        if section_type == "past":
            for ind in analysis.get("positive_indications", [])[:2]:
                points.append(ind.get("result", "")[:100])
        elif section_type == "present":
            points = [
                f"Positive factors: {len(analysis.get('positive_indications', []))}",
                f"Challenging factors: {len(analysis.get('challenging_indications', []))}",
            ]
        else:  # future
            for timing in analysis.get("timing_indicators", [])[:2]:
                points.append(timing[:100])

        return points

    def _is_positive_outcome(self, result: str) -> bool:
        """Determine if a rule result is positive."""
        positive_words = [
            "favorable", "good", "excellent", "success", "gain",
            "prosperity", "happiness", "fortune", "benefit", "auspicious",
            "promotion", "wealth", "marriage", "children"
        ]
        negative_words = [
            "delay", "obstacle", "struggle", "loss", "difficulty",
            "challenge", "malefic", "inauspicious", "separation", "illness"
        ]

        result_lower = result.lower()
        pos_count = sum(1 for word in positive_words if word in result_lower)
        neg_count = sum(1 for word in negative_words if word in result_lower)

        return pos_count > neg_count


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def create_narrative_generator(config: Optional[NarrativeConfig] = None) -> IntelligentNarrativeGenerator:
    """Create a narrative generator instance."""
    return IntelligentNarrativeGenerator(config)


def generate_quick_narrative(
    topic: str,
    chart_data: Dict,
    dob: date,
    name: str = None,
    rules: List[Dict] = None
) -> Dict:
    """
    Quick narrative generation for a single topic.

    Args:
        topic: Topic name
        chart_data: Chart data dictionary
        dob: Date of birth
        name: Optional name for gender inference
        rules: Optional list of matched rules

    Returns:
        Dictionary with narrative sections
    """
    generator = IntelligentNarrativeGenerator()
    life_engine = LifeContextEngine()

    # Build life context
    life_context = life_engine.get_life_context(dob=dob, name=name)

    # Build simple dasha context
    dasha_data = chart_data.get("dasha", {})
    dasha_context = DashaContext(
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

    # Generate chapter
    chapter = generator.generate_chapter_narrative(
        topic=topic,
        life_context=life_context,
        dasha_context=dasha_context,
        chart_data=chart_data,
        rules=rules or []
    )

    return chapter.to_dict()
