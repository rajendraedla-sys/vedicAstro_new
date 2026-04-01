"""
Past Chapter Template
=====================

Template for generating "What Has Happened (Past)" sections in intelligent horoscope reports.

This template:
1. References validated past events from retrospective analysis
2. Describes past dasha periods that were running during key life events
3. Connects events to planetary positions and classical rules
4. Validates predictions using known past outcomes

Output format:
```
**What Happened (Past)**

Your natural marriage window (ages 26-32) fell during Sun and Moon Mahadasha.
During Sun period (age 27), you experienced the Sun-Venus sub-period which
showed 68.5% favorability for marriage. The 7th lord Venus was transiting
its own sign, supporting relationship formation.

If marriage occurred during this period, it was supported by Venus as Dara
Karaka in the 5th house aspecting the 11th. If delays occurred, Saturn's
3rd aspect on the 7th house from Kumbha would have created obstacles requiring
patience and maturity.

*Dasha periods during your window:*
- Sun Mahadasha (age 25-31): Marriage prospects active
- Sun-Venus period (age 27): Peak favorability (68%)
- Sun-Saturn period (age 28-29): Temporary delays

*Classical references:* BPHS 24.6, Phaladeepika 8.12
```
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import date
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# PROMPT TEMPLATES
# =============================================================================

PAST_PROMPT_TEMPLATE = """You are an expert Vedic astrologer writing the "What Happened (Past)" section of a personalized horoscope report.

**Your Task:** Generate a narrative about what has already happened in the native's life regarding {topic}, based on their chart and the dasha periods they have lived through.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}

**Natural Event Window for {topic}:** Ages {window_start} to {window_end}
- Years since window started: {years_since_start}
- Years since window ended: {years_past_window}
- Window status: {window_status}

**Dasha Periods During This Window:**
{past_dasha_periods}

**Astrological Indicators:**
{astrological_indicators}

**Relevant Classical Rules:**
{matched_rules}

**Retrospective Events (if any):**
{retrospective_events}

**Validated Predictions:**
{validated_predictions}

**Writing Guidelines:**
1. Address the native directly using "you" and "your"
2. Describe what likely happened during the natural event window
3. Explain which dasha periods were most significant and why
4. If retrospective events are provided, validate them against the chart
5. Connect planetary positions to real-life outcomes
6. Include classical references where relevant (BPHS, Phaladeepika, etc.)
7. Balance positive and challenging indications honestly
8. Be specific about timing (ages, dasha periods)
9. If the event hasn't occurred yet despite passing the window, explain possible reasons
10. Write 2-4 paragraphs of flowing narrative, not bullet points

**Output the narrative directly without any headers or formatting markers.**"""

PAST_DASHA_FORMAT_TEMPLATE = """Mahadasha: {maha_dasha} (ages {md_start_age}-{md_end_age})
  - Sub-periods during window:
{sub_periods}
  - Key transits: {transits}
  - Favorability for {topic}: {favorability}%"""

PAST_RETROSPECTIVE_EVENT_TEMPLATE = """- Event: {event_type} at age {age}
  - Running period: {dasha_period}
  - Dasha match: {match_status} ({match_score}% alignment)
  - Classical support: {classical_support}"""


# =============================================================================
# PAST CHAPTER TEMPLATE CLASS
# =============================================================================

@dataclass
class PastDashaPeriod:
    """Represents a dasha period that occurred during the past event window."""
    maha_dasha: str
    maha_dasha_lord: str
    start_age: int
    end_age: int
    sub_periods: List[Dict] = field(default_factory=list)
    favorability: float = 0.5
    key_transits: List[str] = field(default_factory=list)
    events_during: List[str] = field(default_factory=list)

    def format(self, topic: str) -> str:
        """Format for prompt injection."""
        sub_period_str = ""
        for sp in self.sub_periods[:5]:
            sub_period_str += f"    * {sp.get('lord', '?')}: ages {sp.get('start_age', '?')}-{sp.get('end_age', '?')}\n"

        return PAST_DASHA_FORMAT_TEMPLATE.format(
            maha_dasha=self.maha_dasha,
            md_start_age=self.start_age,
            md_end_age=self.end_age,
            sub_periods=sub_period_str or "    * Details not available\n",
            transits=", ".join(self.key_transits) if self.key_transits else "Not tracked",
            topic=topic,
            favorability=f"{self.favorability * 100:.0f}"
        )


@dataclass
class RetrospectiveEvent:
    """A validated past event from retrospective analysis."""
    event_type: str
    event_category: str
    age_at_event: int
    event_date: Optional[date] = None
    dasha_md: str = ""
    dasha_ad: str = ""
    dasha_pad: str = ""
    validation_status: str = "unvalidated"  # validated, partial, mismatch
    match_score: float = 0.0
    classical_support: List[str] = field(default_factory=list)
    notes: str = ""

    def format(self) -> str:
        """Format for prompt injection."""
        dasha_period = f"{self.dasha_md}"
        if self.dasha_ad:
            dasha_period += f"-{self.dasha_ad}"
        if self.dasha_pad:
            dasha_period += f"-{self.dasha_pad}"

        match_status = {
            "validated": "Strong match",
            "partial": "Partial match",
            "mismatch": "Unexpected timing",
            "unvalidated": "Not yet validated"
        }.get(self.validation_status, "Unknown")

        return PAST_RETROSPECTIVE_EVENT_TEMPLATE.format(
            event_type=self.event_type,
            age=self.age_at_event,
            dasha_period=dasha_period,
            match_status=match_status,
            match_score=f"{self.match_score * 100:.0f}",
            classical_support=", ".join(self.classical_support) if self.classical_support else "General rules"
        )


@dataclass
class PastChapterData:
    """All data needed for past chapter generation."""
    topic: str
    native_name: str
    native_age: int
    native_gender: str
    life_stage: str

    # Event window
    window_start_age: int
    window_end_age: int
    years_since_start: int
    years_past_window: int
    window_status: str  # active, passed, approaching

    # Dasha information
    past_dasha_periods: List[PastDashaPeriod] = field(default_factory=list)

    # Astrological indicators
    house_lord_positions: List[str] = field(default_factory=list)
    karaka_positions: List[str] = field(default_factory=list)
    aspects: List[str] = field(default_factory=list)
    yogas: List[str] = field(default_factory=list)

    # Rules
    matched_rules: List[Dict] = field(default_factory=list)
    positive_rules: List[Dict] = field(default_factory=list)
    challenging_rules: List[Dict] = field(default_factory=list)

    # Retrospective validation
    retrospective_events: List[RetrospectiveEvent] = field(default_factory=list)
    validated_predictions: List[Dict] = field(default_factory=list)


class PastChapterTemplate:
    """
    Template for generating Past section narratives.

    Transforms rule data and retrospective events into flowing narratives
    about what has happened in the native's life.

    Usage:
        template = PastChapterTemplate()
        narrative = template.generate(data)
    """

    def __init__(self, use_llm: bool = True):
        """
        Initialize template.

        Args:
            use_llm: Whether to use LLM for narrative generation
        """
        self.use_llm = use_llm
        logger.info("PastChapterTemplate initialized")

    def generate(self, data: PastChapterData) -> str:
        """
        Generate the past section narrative.

        Args:
            data: PastChapterData with all required information

        Returns:
            Formatted narrative string
        """
        if self.use_llm:
            return self._generate_with_llm(data)
        else:
            return self._generate_with_template(data)

    def _generate_with_llm(self, data: PastChapterData) -> str:
        """Generate narrative using LLM."""
        try:
            from backend.openai_client import get_openai_client, DEFAULT_MODEL

            client = get_openai_client()

            # Build the prompt
            prompt = self._build_prompt(data)

            response = client.chat.completions.create(
                model=DEFAULT_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert Vedic astrologer writing personalized horoscope reports. Write clear, insightful narratives that connect astrological principles to real-life outcomes."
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

    def _generate_with_template(self, data: PastChapterData) -> str:
        """Generate narrative using template logic."""
        paragraphs = []

        # Paragraph 1: Event window context
        if data.window_status == "passed":
            para1 = (
                f"Your natural {data.topic} window (ages {data.window_start_age}-{data.window_end_age}) "
                f"occurred {data.years_past_window} years ago. This was a significant period "
                f"when {data.topic}-related events were most likely to manifest based on "
                f"your planetary positions and running dasha periods."
            )
        elif data.window_status == "active":
            para1 = (
                f"You entered your {data.topic} window {data.years_since_start} years ago "
                f"(ages {data.window_start_age}-{data.window_end_age}). This window remains active with "
                f"{data.window_end_age - data.native_age} years remaining. The dasha periods "
                f"running during this time continue to shape outcomes."
            )
        else:
            para1 = (
                f"Your {data.topic} window (ages {data.window_start_age}-{data.window_end_age}) "
                f"has not yet begun. You are {data.window_start_age - data.native_age} years away "
                f"from this life phase."
            )
        paragraphs.append(para1)

        # Paragraph 2: Dasha periods during window
        if data.past_dasha_periods:
            dasha_summary = []
            for period in data.past_dasha_periods[:3]:
                dasha_summary.append(
                    f"{period.maha_dasha} Mahadasha (ages {period.start_age}-{period.end_age}, "
                    f"{period.favorability*100:.0f}% favorable)"
                )

            para2 = (
                f"During your {data.topic} window, the following Mahadasha periods were running: "
                f"{'; '.join(dasha_summary)}. "
            )

            # Add interpretation based on favorability
            best_period = max(data.past_dasha_periods, key=lambda p: p.favorability)
            if best_period.favorability >= 0.7:
                para2 += (
                    f"The {best_period.maha_dasha} period was particularly favorable, "
                    f"providing strong support for {data.topic}-related developments."
                )
            else:
                para2 += (
                    f"The periods showed mixed support, with challenges that may have "
                    f"caused delays or required additional effort."
                )
            paragraphs.append(para2)

        # Paragraph 3: Astrological indicators
        if data.house_lord_positions or data.karaka_positions:
            indicators = data.house_lord_positions[:2] + data.karaka_positions[:2]
            para3 = f"Key astrological factors: {'; '.join(indicators)}. "

            # Add positive/challenging summary
            pos_count = len(data.positive_rules)
            chal_count = len(data.challenging_rules)
            if pos_count > chal_count:
                para3 += (
                    f"Overall, {pos_count} favorable indications suggest positive outcomes "
                    f"in this area, though {chal_count} challenging factors may have "
                    f"required navigation."
                )
            else:
                para3 += (
                    f"The chart shows {chal_count} challenging factors alongside "
                    f"{pos_count} supportive ones, indicating a mixed experience "
                    f"requiring patience and effort."
                )
            paragraphs.append(para3)

        # Paragraph 4: Retrospective events (if any)
        if data.retrospective_events:
            events_str = []
            for event in data.retrospective_events[:2]:
                events_str.append(
                    f"{event.event_type} at age {event.age_at_event} "
                    f"(during {event.dasha_md}-{event.dasha_ad})"
                )

            para4 = (
                f"Retrospective analysis confirms: {'; '.join(events_str)}. "
                f"These events align with the dasha periods and planetary positions, "
                f"validating the astrological indicators in your chart."
            )
            paragraphs.append(para4)

        # Add classical references if available
        if data.matched_rules:
            refs = []
            for rule in data.matched_rules[:3]:
                ref = rule.get("classical_reference", "")
                if ref and ref not in refs:
                    refs.append(ref)
            if refs:
                paragraphs.append(f"*Classical references: {', '.join(refs)}*")

        return "\n\n".join(paragraphs)

    def _build_prompt(self, data: PastChapterData) -> str:
        """Build the LLM prompt from data."""
        # Format dasha periods
        dasha_str = ""
        for period in data.past_dasha_periods:
            dasha_str += period.format(data.topic) + "\n\n"

        # Format astrological indicators
        indicators_str = ""
        if data.house_lord_positions:
            indicators_str += "House Lord Positions:\n"
            for pos in data.house_lord_positions:
                indicators_str += f"  - {pos}\n"
        if data.karaka_positions:
            indicators_str += "Karaka Positions:\n"
            for pos in data.karaka_positions:
                indicators_str += f"  - {pos}\n"
        if data.aspects:
            indicators_str += "Key Aspects:\n"
            for asp in data.aspects:
                indicators_str += f"  - {asp}\n"
        if data.yogas:
            indicators_str += "Relevant Yogas:\n"
            for yoga in data.yogas:
                indicators_str += f"  - {yoga}\n"

        # Format rules
        rules_str = ""
        for rule in data.positive_rules[:3]:
            rules_str += f"+ {rule.get('rule_text', rule.get('content', ''))[:200]}\n"
        for rule in data.challenging_rules[:3]:
            rules_str += f"- {rule.get('rule_text', rule.get('content', ''))[:200]}\n"

        # Format retrospective events
        retro_str = ""
        for event in data.retrospective_events:
            retro_str += event.format() + "\n"

        # Format validated predictions
        validated_str = ""
        for pred in data.validated_predictions[:3]:
            validated_str += f"- {pred.get('prediction', '')}: {pred.get('outcome', 'Unknown')}\n"

        return PAST_PROMPT_TEMPLATE.format(
            topic=data.topic,
            name=data.native_name,
            age=data.native_age,
            gender=data.native_gender,
            life_stage=data.life_stage,
            window_start=data.window_start_age,
            window_end=data.window_end_age,
            years_since_start=data.years_since_start,
            years_past_window=data.years_past_window,
            window_status=data.window_status,
            past_dasha_periods=dasha_str or "No dasha data available for this period.",
            astrological_indicators=indicators_str or "Standard house lord positions apply.",
            matched_rules=rules_str or "General classical rules apply.",
            retrospective_events=retro_str or "No retrospective events submitted.",
            validated_predictions=validated_str or "No predictions validated yet."
        )

    def extract_key_points(self, data: PastChapterData) -> List[str]:
        """Extract key points from past analysis for summary."""
        points = []

        # Window status
        if data.window_status == "passed":
            points.append(f"{data.topic.title()} window passed {data.years_past_window} years ago")
        elif data.window_status == "active":
            points.append(f"Currently in {data.topic} window (ages {data.window_start_age}-{data.window_end_age})")

        # Best dasha period
        if data.past_dasha_periods:
            best = max(data.past_dasha_periods, key=lambda p: p.favorability)
            points.append(f"Most favorable: {best.maha_dasha} period ({best.favorability*100:.0f}%)")

        # Retrospective validation
        if data.retrospective_events:
            validated = [e for e in data.retrospective_events if e.validation_status == "validated"]
            if validated:
                points.append(f"{len(validated)} events validated against chart")

        return points

    def get_confidence_score(self, data: PastChapterData) -> float:
        """Calculate confidence score for past section."""
        factors = []

        # Rule coverage
        rule_count = len(data.matched_rules)
        factors.append(min(1.0, rule_count / 10))

        # Dasha data availability
        if data.past_dasha_periods:
            factors.append(0.9)
        else:
            factors.append(0.4)

        # Retrospective validation
        if data.retrospective_events:
            validated_count = sum(1 for e in data.retrospective_events if e.validation_status == "validated")
            total = len(data.retrospective_events)
            if total > 0:
                factors.append(validated_count / total)

        return sum(factors) / len(factors) if factors else 0.5


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def generate_past_narrative(
    topic: str,
    life_context: Any,
    dasha_data: Dict,
    chart_data: Dict,
    rules: List[Dict],
    retrospective_events: List[Dict] = None,
    use_llm: bool = True
) -> str:
    """
    Generate past section narrative.

    Args:
        topic: Topic name (marriage, career, etc.)
        life_context: LifeContext object
        dasha_data: Dasha period information
        chart_data: Full chart data
        rules: Matched rules for topic
        retrospective_events: Optional past events for validation
        use_llm: Whether to use LLM for generation

    Returns:
        Narrative string
    """
    from backend.event_category_registry import get_age_window
    from backend.life_context_engine import Gender

    # Determine gender
    gender = "female" if hasattr(life_context, 'gender') and life_context.gender == Gender.FEMALE else "male"

    # Get age window
    age_window = get_age_window(topic, gender)
    if age_window == (0, 100):
        # Default windows by topic
        default_windows = {
            "marriage": (26, 32) if gender == "male" else (22, 28),
            "career": (22, 55),
            "children": (28, 36) if gender == "male" else (24, 32),
            "education": (18, 26),
        }
        age_window = default_windows.get(topic, (25, 50))

    min_age, max_age = age_window
    current_age = life_context.current_age if hasattr(life_context, 'current_age') else 35

    # Calculate window status
    years_since_start = max(0, current_age - min_age)
    years_past_window = max(0, current_age - max_age)

    if current_age < min_age:
        window_status = "approaching"
    elif current_age > max_age:
        window_status = "passed"
    else:
        window_status = "active"

    # Build past dasha periods from dasha_data
    past_periods = []
    if "periods" in dasha_data:
        for period in dasha_data["periods"]:
            start = period.get("start_age", 0)
            end = period.get("end_age", 0)
            # Include if overlaps with window
            if start <= max_age and end >= min_age:
                past_periods.append(PastDashaPeriod(
                    maha_dasha=period.get("lord", "Unknown"),
                    maha_dasha_lord=period.get("lord", "Unknown"),
                    start_age=start,
                    end_age=end,
                    favorability=period.get("favorability", 0.5),
                    sub_periods=period.get("sub_periods", [])
                ))

    # Convert retrospective events
    retro_events = []
    if retrospective_events:
        for event in retrospective_events:
            retro_events.append(RetrospectiveEvent(
                event_type=event.get("event_type", "Unknown"),
                event_category=event.get("category", topic),
                age_at_event=event.get("age", 0),
                dasha_md=event.get("dasha_md", ""),
                dasha_ad=event.get("dasha_ad", ""),
                validation_status=event.get("validation_status", "unvalidated"),
                match_score=event.get("match_score", 0.0)
            ))

    # Categorize rules
    positive_rules = []
    challenging_rules = []
    for rule in rules:
        result = rule.get("result", rule.get("prediction", "")).lower()
        if any(word in result for word in ["favorable", "good", "success", "gain"]):
            positive_rules.append(rule)
        else:
            challenging_rules.append(rule)

    # Build data object
    data = PastChapterData(
        topic=topic,
        native_name=getattr(life_context, 'name', 'Native'),
        native_age=current_age,
        native_gender=gender,
        life_stage=life_context.life_stage.value if hasattr(life_context, 'life_stage') else "unknown",
        window_start_age=min_age,
        window_end_age=max_age,
        years_since_start=years_since_start,
        years_past_window=years_past_window,
        window_status=window_status,
        past_dasha_periods=past_periods,
        house_lord_positions=chart_data.get("house_lord_positions", []),
        karaka_positions=chart_data.get("karaka_positions", []),
        aspects=chart_data.get("aspects", []),
        yogas=chart_data.get("yogas", []),
        matched_rules=rules,
        positive_rules=positive_rules,
        challenging_rules=challenging_rules,
        retrospective_events=retro_events
    )

    # Generate
    template = PastChapterTemplate(use_llm=use_llm)
    return template.generate(data)
