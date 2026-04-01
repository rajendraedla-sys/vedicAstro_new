"""
Present Chapter Template
========================

Template for generating "Current Situation (Present)" sections in intelligent horoscope reports.

This template:
1. Shows current MD-AD-PAD dasha periods with exact dates
2. Describes active transits affecting the topic
3. Identifies immediate opportunities and challenges
4. Connects current life stage to topic relevance

Output format:
```
**Current Situation (Present)**

You're currently in Moon-Rahu-Mars period (March 2026).
- Mahadasha: Moon (10th lord) - 7.1 years remaining
- Antardasha: Rahu - 1 month remaining
- Pratyantardasha: Mars - 19 days remaining

Moon as 10th lord focuses energy on career and public standing. The Rahu
antardasha creates unconventional paths and sudden opportunities, while
Mars pratyantardasha adds drive and urgency to your actions.

**Current Relevance:** Marriage is 61% relevant at age 35 in the establishment
life stage. Your primary concerns now are career_growth, children, and wealth.

**Active Transits:**
- Jupiter transiting 5th house - supporting family expansion
- Saturn transiting 10th house - career consolidation period

**Immediate Opportunities:**
- Rahu period ends next month - new AD brings different focus
- Mars energy good for taking initiative in relationship matters
```
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import date, datetime
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# PROMPT TEMPLATES
# =============================================================================

PRESENT_PROMPT_TEMPLATE = """You are an expert Vedic astrologer writing the "Current Situation (Present)" section of a personalized horoscope report.

**Your Task:** Generate a narrative about the native's CURRENT situation regarding {topic}, based on the running dasha periods and active transits.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}
- Primary Concerns: {primary_concerns}
- Topic Relevance: {relevance}%

**Current Dasha Period:**
```
Mahadasha: {maha_dasha} ({maha_dasha_lord})
  - Start: {md_start_date}
  - End: {md_end_date}
  - Remaining: {md_years_remaining} years
  - Lord's house: {md_lord_house}
  - Lord's dignity: {md_lord_dignity}

Antardasha: {antar_dasha} ({antar_dasha_lord})
  - Start: {ad_start_date}
  - End: {ad_end_date}
  - Remaining: {ad_months_remaining} months
  - Combined effect: {md_ad_effect}

Pratyantardasha: {pratyantar_dasha} ({pratyantar_dasha_lord})
  - Start: {pad_start_date}
  - End: {pad_end_date}
  - Remaining: {pad_days_remaining} days
  - Immediate focus: {pad_focus}
```

**Active Transits:**
{active_transits}

**Current Planetary Positions (Relevant to {topic}):**
{current_positions}

**Active Aspects:**
{active_aspects}

**Life Stage Analysis:**
{life_stage_analysis}

**Writing Guidelines:**
1. Address the native directly using "you" and "your"
2. Start with the current MD-AD-PAD period clearly stated
3. Explain what each dasha lord means for {topic}
4. Connect the dasha period combination to real-life effects
5. Incorporate active transits and their influence
6. Assess immediate opportunities and challenges
7. Be specific about timing (how long current periods last)
8. Relate to the native's life stage and concerns
9. Write 2-4 paragraphs of flowing narrative

**Output the narrative directly without any headers or formatting markers.**"""

DASHA_PERIOD_DETAIL_TEMPLATE = """**Current Period:** {full_period}

**Mahadasha:** {maha_dasha}
- Lord: {md_lord} in house {md_lord_house} ({md_lord_sign})
- Time remaining: {md_remaining}
- Effect on {topic}: {md_effect}

**Antardasha:** {antar_dasha}
- Lord: {ad_lord} in house {ad_lord_house}
- Time remaining: {ad_remaining}
- Combined effect: {combined_effect}

**Pratyantardasha:** {pratyantar_dasha}
- Lord: {pad_lord}
- Time remaining: {pad_remaining}
- Immediate focus: {pad_focus}"""


# =============================================================================
# PRESENT CHAPTER DATA CLASSES
# =============================================================================

@dataclass
class CurrentDashaPeriod:
    """Detailed current dasha period information."""
    # Mahadasha
    maha_dasha: str
    maha_dasha_lord: str
    md_start_date: Optional[date] = None
    md_end_date: Optional[date] = None
    md_years_remaining: float = 0.0
    md_lord_house: int = 0
    md_lord_sign: str = ""
    md_lord_dignity: str = ""  # exalted, own, friendly, neutral, enemy, debilitated
    md_effect_on_topic: str = ""

    # Antardasha
    antar_dasha: str = ""
    antar_dasha_lord: str = ""
    ad_start_date: Optional[date] = None
    ad_end_date: Optional[date] = None
    ad_months_remaining: float = 0.0
    ad_lord_house: int = 0
    ad_combined_effect: str = ""

    # Pratyantardasha
    pratyantar_dasha: str = ""
    pratyantar_dasha_lord: str = ""
    pad_start_date: Optional[date] = None
    pad_end_date: Optional[date] = None
    pad_days_remaining: int = 0
    pad_immediate_focus: str = ""

    def format_full(self) -> str:
        """Format full MD-AD-PAD string."""
        parts = [self.maha_dasha]
        if self.antar_dasha:
            parts.append(self.antar_dasha)
        if self.pratyantar_dasha:
            parts.append(self.pratyantar_dasha)
        return "-".join(parts)

    def format_with_dates(self) -> str:
        """Format with date information."""
        lines = [f"Current Period: {self.format_full()}"]

        md_dates = ""
        if self.md_start_date and self.md_end_date:
            md_dates = f" ({self.md_start_date.strftime('%b %Y')} - {self.md_end_date.strftime('%b %Y')})"
        lines.append(f"- Mahadasha: {self.maha_dasha}{md_dates} - {self.md_years_remaining:.1f} years remaining")

        if self.antar_dasha:
            ad_dates = ""
            if self.ad_start_date and self.ad_end_date:
                ad_dates = f" ({self.ad_start_date.strftime('%b %Y')} - {self.ad_end_date.strftime('%b %Y')})"
            lines.append(f"- Antardasha: {self.antar_dasha}{ad_dates} - {self.ad_months_remaining:.1f} months remaining")

        if self.pratyantar_dasha:
            pad_dates = ""
            if self.pad_start_date and self.pad_end_date:
                pad_dates = f" ({self.pad_start_date.strftime('%b %d')} - {self.pad_end_date.strftime('%b %d')})"
            lines.append(f"- Pratyantardasha: {self.pratyantar_dasha}{pad_dates} - {self.pad_days_remaining} days remaining")

        return "\n".join(lines)


@dataclass
class ActiveTransit:
    """An active transit affecting the native."""
    planet: str
    transiting_house: int
    transiting_sign: str
    natal_house_affected: int
    aspect_type: str = ""  # conjunction, trine, square, opposition
    effect: str = ""
    duration: str = ""
    strength: float = 0.5

    def format(self) -> str:
        """Format transit for display."""
        return (
            f"- {self.planet} transiting {self.transiting_sign} (house {self.transiting_house}): "
            f"{self.effect}"
        )


@dataclass
class PresentChapterData:
    """All data needed for present chapter generation."""
    topic: str
    native_name: str
    native_age: int
    native_gender: str
    life_stage: str

    # Dasha information
    current_dasha: CurrentDashaPeriod

    # Life stage context
    primary_concerns: List[str] = field(default_factory=list)
    secondary_concerns: List[str] = field(default_factory=list)
    topic_relevance: float = 0.5

    # Transits
    active_transits: List[ActiveTransit] = field(default_factory=list)
    upcoming_transits: List[ActiveTransit] = field(default_factory=list)

    # Current positions
    current_house_lords: Dict[int, str] = field(default_factory=dict)
    current_aspects: List[str] = field(default_factory=list)

    # Opportunities and challenges
    immediate_opportunities: List[str] = field(default_factory=list)
    immediate_challenges: List[str] = field(default_factory=list)

    # Life stage analysis
    life_stage_description: str = ""


class PresentChapterTemplate:
    """
    Template for generating Present section narratives.

    Shows current dasha periods with dates, active transits,
    and immediate opportunities/challenges.

    Usage:
        template = PresentChapterTemplate()
        narrative = template.generate(data)
    """

    def __init__(self, use_llm: bool = True):
        """
        Initialize template.

        Args:
            use_llm: Whether to use LLM for narrative generation
        """
        self.use_llm = use_llm
        logger.info("PresentChapterTemplate initialized")

    def generate(self, data: PresentChapterData) -> str:
        """
        Generate the present section narrative.

        Args:
            data: PresentChapterData with all required information

        Returns:
            Formatted narrative string
        """
        if self.use_llm:
            return self._generate_with_llm(data)
        else:
            return self._generate_with_template(data)

    def _generate_with_llm(self, data: PresentChapterData) -> str:
        """Generate narrative using LLM."""
        try:
            from backend.openai_client import get_openai_client, DEFAULT_MODEL

            client = get_openai_client()
            prompt = self._build_prompt(data)

            response = client.chat.completions.create(
                model=DEFAULT_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert Vedic astrologer writing personalized horoscope reports. Focus on current conditions and immediate timing."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.7
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.warning(f"LLM generation failed: {e}, using template")
            return self._generate_with_template(data)

    def _generate_with_template(self, data: PresentChapterData) -> str:
        """Generate narrative using template logic."""
        paragraphs = []
        dasha = data.current_dasha

        # Paragraph 1: Current dasha period header
        para1 = (
            f"You're currently in {dasha.format_full()} period. "
            f"The {dasha.maha_dasha} Mahadasha (lord in house {dasha.md_lord_house}, {dasha.md_lord_sign}) "
            f"has {dasha.md_years_remaining:.1f} years remaining. "
        )
        if dasha.antar_dasha:
            para1 += (
                f"The {dasha.antar_dasha} Antardasha ends in {dasha.ad_months_remaining:.1f} months. "
            )
        if dasha.pratyantar_dasha:
            para1 += (
                f"Currently running {dasha.pratyantar_dasha} Pratyantardasha "
                f"({dasha.pad_days_remaining} days remaining)."
            )
        paragraphs.append(para1)

        # Paragraph 2: Effect interpretation
        para2 = ""
        if dasha.md_effect_on_topic:
            para2 += f"{dasha.md_effect_on_topic} "
        if dasha.ad_combined_effect:
            para2 += f"{dasha.ad_combined_effect} "
        if dasha.pad_immediate_focus:
            para2 += f"Immediate focus: {dasha.pad_immediate_focus}."

        if not para2:
            para2 = (
                f"The {dasha.maha_dasha} period as {dasha.md_lord_house}th lord "
                f"influences {data.topic} through house connections. "
                f"Combined with {dasha.antar_dasha} sub-period, this creates "
                f"specific conditions for {data.topic}-related developments."
            )
        paragraphs.append(para2)

        # Paragraph 3: Life stage and relevance
        relevance_pct = data.topic_relevance * 100
        para3 = (
            f"At age {data.native_age} in the {data.life_stage} life stage, "
            f"{data.topic} has {relevance_pct:.0f}% relevance. "
            f"Primary concerns at this stage: {', '.join(data.primary_concerns[:3])}. "
        )
        if data.life_stage_description:
            para3 += data.life_stage_description
        paragraphs.append(para3)

        # Paragraph 4: Transits (if available)
        if data.active_transits:
            transit_strs = [t.format() for t in data.active_transits[:3]]
            para4 = "Active transits:\n" + "\n".join(transit_strs)
            paragraphs.append(para4)

        # Paragraph 5: Opportunities and challenges
        if data.immediate_opportunities or data.immediate_challenges:
            para5 = ""
            if data.immediate_opportunities:
                para5 += f"**Opportunities:** {'; '.join(data.immediate_opportunities[:2])}. "
            if data.immediate_challenges:
                para5 += f"**Challenges:** {'; '.join(data.immediate_challenges[:2])}."
            if para5:
                paragraphs.append(para5)

        return "\n\n".join(paragraphs)

    def _build_prompt(self, data: PresentChapterData) -> str:
        """Build the LLM prompt from data."""
        dasha = data.current_dasha

        # Format transit information
        transit_str = ""
        for transit in data.active_transits:
            transit_str += transit.format() + "\n"

        # Format current positions
        positions_str = ""
        for house, lord in data.current_house_lords.items():
            positions_str += f"- House {house} lord: {lord}\n"

        # Format aspects
        aspects_str = "\n".join(f"- {asp}" for asp in data.current_aspects) if data.current_aspects else "No major aspects active"

        return PRESENT_PROMPT_TEMPLATE.format(
            topic=data.topic,
            name=data.native_name,
            age=data.native_age,
            gender=data.native_gender,
            life_stage=data.life_stage,
            primary_concerns=", ".join(data.primary_concerns),
            relevance=f"{data.topic_relevance * 100:.0f}",

            maha_dasha=dasha.maha_dasha,
            maha_dasha_lord=dasha.maha_dasha_lord,
            md_start_date=dasha.md_start_date.strftime('%b %Y') if dasha.md_start_date else "Unknown",
            md_end_date=dasha.md_end_date.strftime('%b %Y') if dasha.md_end_date else "Unknown",
            md_years_remaining=f"{dasha.md_years_remaining:.1f}",
            md_lord_house=dasha.md_lord_house,
            md_lord_dignity=dasha.md_lord_dignity or "Neutral",

            antar_dasha=dasha.antar_dasha or "None",
            antar_dasha_lord=dasha.antar_dasha_lord or "N/A",
            ad_start_date=dasha.ad_start_date.strftime('%b %Y') if dasha.ad_start_date else "Unknown",
            ad_end_date=dasha.ad_end_date.strftime('%b %Y') if dasha.ad_end_date else "Unknown",
            ad_months_remaining=f"{dasha.ad_months_remaining:.1f}",
            md_ad_effect=dasha.ad_combined_effect or "Combined influence on life matters",

            pratyantar_dasha=dasha.pratyantar_dasha or "None",
            pratyantar_dasha_lord=dasha.pratyantar_dasha_lord or "N/A",
            pad_start_date=dasha.pad_start_date.strftime('%b %d') if dasha.pad_start_date else "Unknown",
            pad_end_date=dasha.pad_end_date.strftime('%b %d') if dasha.pad_end_date else "Unknown",
            pad_days_remaining=dasha.pad_days_remaining,
            pad_focus=dasha.pad_immediate_focus or "General daily activities",

            active_transits=transit_str or "No significant transits tracked",
            current_positions=positions_str or "Standard natal positions apply",
            active_aspects=aspects_str,
            life_stage_analysis=data.life_stage_description or f"Standard {data.life_stage} stage priorities apply"
        )

    def extract_key_points(self, data: PresentChapterData) -> List[str]:
        """Extract key points from present analysis for summary."""
        points = []
        dasha = data.current_dasha

        # Current period
        points.append(f"Running: {dasha.format_full()}")

        # Remaining time
        if dasha.ad_months_remaining < 3:
            points.append(f"Antardasha change in {dasha.ad_months_remaining:.1f} months")

        # Relevance
        if data.topic_relevance >= 0.7:
            points.append(f"{data.topic.title()} highly relevant at this life stage")
        elif data.topic_relevance >= 0.5:
            points.append(f"{data.topic.title()} moderately relevant now")

        # Immediate opportunities
        if data.immediate_opportunities:
            points.append(f"Opportunity: {data.immediate_opportunities[0][:50]}")

        return points

    def get_dasha_header(self, data: PresentChapterData) -> str:
        """Get formatted dasha period header."""
        return data.current_dasha.format_with_dates()


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def generate_present_narrative(
    topic: str,
    life_context: Any,
    dasha_data: Dict,
    chart_data: Dict,
    transits: List[Dict] = None,
    use_llm: bool = True
) -> str:
    """
    Generate present section narrative.

    Args:
        topic: Topic name (marriage, career, etc.)
        life_context: LifeContext object
        dasha_data: Current dasha period information
        chart_data: Full chart data
        transits: Optional current transit data
        use_llm: Whether to use LLM for generation

    Returns:
        Narrative string
    """
    from backend.event_category_registry import get_event_config

    # Build current dasha period
    current_dasha = CurrentDashaPeriod(
        maha_dasha=dasha_data.get("current_maha_dasha", "Unknown"),
        maha_dasha_lord=dasha_data.get("current_maha_dasha", "Unknown"),
        md_years_remaining=dasha_data.get("md_years_remaining", 0),
        md_lord_house=dasha_data.get("md_lord_house", 0),
        md_lord_sign=dasha_data.get("md_lord_sign", ""),

        antar_dasha=dasha_data.get("current_antar_dasha", ""),
        antar_dasha_lord=dasha_data.get("current_antar_dasha", ""),
        ad_months_remaining=dasha_data.get("ad_months_remaining", 0),

        pratyantar_dasha=dasha_data.get("current_pratyantar_dasha", ""),
        pratyantar_dasha_lord=dasha_data.get("current_pratyantar_dasha", ""),
        pad_days_remaining=dasha_data.get("pad_days_remaining", 0),
    )

    # Build active transits
    active_transits = []
    if transits:
        for t in transits[:5]:
            active_transits.append(ActiveTransit(
                planet=t.get("planet", ""),
                transiting_house=t.get("house", 0),
                transiting_sign=t.get("sign", ""),
                natal_house_affected=t.get("natal_house", 0),
                effect=t.get("effect", ""),
                strength=t.get("strength", 0.5)
            ))

    # Get topic relevance
    topic_relevance = 0.5
    if hasattr(life_context, 'event_ages'):
        topic_relevance = life_context.event_ages.get_event_relevance(
            topic, life_context.current_age
        )

    # Get life stage concerns
    primary_concerns = []
    if hasattr(life_context, 'concerns'):
        primary_concerns = life_context.concerns.primary_concerns[:3]

    # Build data object
    data = PresentChapterData(
        topic=topic,
        native_name=getattr(life_context, 'name', 'Native'),
        native_age=life_context.current_age if hasattr(life_context, 'current_age') else 35,
        native_gender=life_context.gender.value if hasattr(life_context, 'gender') else "unknown",
        life_stage=life_context.life_stage.value if hasattr(life_context, 'life_stage') else "unknown",
        current_dasha=current_dasha,
        primary_concerns=primary_concerns,
        topic_relevance=topic_relevance,
        active_transits=active_transits,
        current_house_lords=chart_data.get("house_lords", {}),
        current_aspects=chart_data.get("aspects", []),
    )

    # Generate
    template = PresentChapterTemplate(use_llm=use_llm)
    return template.generate(data)


def format_current_dasha_display(dasha_data: Dict) -> str:
    """
    Format current dasha for display in UI.

    Args:
        dasha_data: Dasha period information

    Returns:
        Formatted string for display
    """
    current_dasha = CurrentDashaPeriod(
        maha_dasha=dasha_data.get("current_maha_dasha", "Unknown"),
        maha_dasha_lord=dasha_data.get("current_maha_dasha", "Unknown"),
        md_years_remaining=dasha_data.get("md_years_remaining", 0),
        antar_dasha=dasha_data.get("current_antar_dasha", ""),
        antar_dasha_lord=dasha_data.get("current_antar_dasha", ""),
        ad_months_remaining=dasha_data.get("ad_months_remaining", 0),
        pratyantar_dasha=dasha_data.get("current_pratyantar_dasha", ""),
        pratyantar_dasha_lord=dasha_data.get("current_pratyantar_dasha", ""),
        pad_days_remaining=dasha_data.get("pad_days_remaining", 0),
    )

    return current_dasha.format_with_dates()
