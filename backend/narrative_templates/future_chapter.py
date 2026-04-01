"""
Future Chapter Template
=======================

Template for generating "Timing Recommendation (Future)" sections in intelligent horoscope reports.

This template:
1. Shows upcoming favorable and challenging dasha periods
2. Identifies best timing windows with specific dates/ages
3. Provides transit-based timing recommendations
4. Connects future predictions to current preparations

Output format:
```
**Timing Recommendation (Future)**

**Marriage Favorability:** 61%
**Best Upcoming Period:** After Moon-Rahu ends (April 2026)
**Next Favorable Window:** Moon-Jupiter (5th and 9th lord)

Your optimal marriage timing window shows the following periods:

*Favorable Periods (Next 5 Years):*
- Moon-Jupiter (Apr 2026 - Aug 2027): Excellent - 85% favorable
  Jupiter as 5th and 9th lord strongly supports marriage
- Moon-Saturn (Aug 2027 - Mar 2029): Moderate - 55% favorable
  Saturn may delay but brings stability once manifested

*Challenging Periods to Avoid:*
- Moon-Rahu current (ends Apr 2026): Unconventional paths possible
- Moon-Mars (Mar 2029 - Oct 2029): Avoid hasty decisions

*Key Transits to Watch:*
- Jupiter enters your 7th house in January 2027 - prime timing
- Venus retrograde June 2026 - avoid commitments during this period

*Preparation Advice:*
Complete current Rahu period with patience. The Jupiter antardasha
beginning April 2026 opens a 16-month window ideal for relationship
progression and marriage.
```
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import date, datetime, timedelta
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# PROMPT TEMPLATES
# =============================================================================

FUTURE_PROMPT_TEMPLATE = """You are an expert Vedic astrologer writing the "Timing Recommendation (Future)" section of a personalized horoscope report.

**Your Task:** Generate timing recommendations for {topic} based on upcoming dasha periods, transits, and favorable windows.

**Native Context:**
- Name: {name}
- Current Age: {age}
- Gender: {gender}
- Life Stage: {life_stage}

**Natural Event Window for {topic}:** Ages {window_start} to {window_end}
- Years remaining in window: {years_remaining}
- Window status: {window_status}

**Current Period:**
{current_period}

**Upcoming Dasha Periods (Next 5 Years):**
{upcoming_periods}

**Favorability Analysis:**
- Overall {topic} favorability: {overall_favorability}%
- Best upcoming period: {best_period}
- Best timing window: {best_window}

**Favorable Lords for {topic}:**
{favorable_lords}

**Challenging Lords for {topic}:**
{challenging_lords}

**Upcoming Transits:**
{upcoming_transits}

**Transit Timing Windows:**
{transit_windows}

**Writing Guidelines:**
1. Address the native directly using "you" and "your"
2. Provide SPECIFIC timing recommendations (dates, ages, dasha periods)
3. Rank upcoming periods by favorability
4. Explain WHY certain periods are better (house lordships, karakas)
5. Warn about challenging periods to avoid or navigate carefully
6. Include transit timing when relevant
7. Give actionable preparation advice
8. Write 2-4 paragraphs of flowing narrative
9. End with clear recommendations about WHEN to act

**Output the narrative directly without any headers or formatting markers.**"""

PERIOD_ANALYSIS_TEMPLATE = """**{period_name}** ({start_date} - {end_date})
- Favorability: {favorability}%
- Duration: {duration}
- Lord's house: {lord_house}
- Effect: {effect}
- Recommendation: {recommendation}"""

TRANSIT_WINDOW_TEMPLATE = """**{planet} Transit:**
- Enters {sign} (house {house}): {start_date}
- Effect on {topic}: {effect}
- Timing recommendation: {recommendation}"""


# =============================================================================
# FUTURE CHAPTER DATA CLASSES
# =============================================================================

@dataclass
class FutureDashaPeriod:
    """An upcoming dasha period with timing analysis."""
    period_type: str  # "md", "ad", "pad"
    period_name: str  # e.g., "Moon-Jupiter"
    dasha_lord: str
    sub_lord: str = ""

    start_date: Optional[date] = None
    end_date: Optional[date] = None
    start_age: int = 0
    end_age: int = 0
    duration_months: int = 0

    lord_house: int = 0
    lord_sign: str = ""
    lord_dignity: str = ""

    favorability: float = 0.5
    effect: str = ""
    recommendation: str = ""

    is_best_period: bool = False
    is_avoid_period: bool = False

    def format(self) -> str:
        """Format period for display."""
        start_str = self.start_date.strftime('%b %Y') if self.start_date else f"age {self.start_age}"
        end_str = self.end_date.strftime('%b %Y') if self.end_date else f"age {self.end_age}"

        return PERIOD_ANALYSIS_TEMPLATE.format(
            period_name=self.period_name,
            start_date=start_str,
            end_date=end_str,
            favorability=f"{self.favorability * 100:.0f}",
            duration=f"{self.duration_months} months" if self.duration_months else "varies",
            lord_house=self.lord_house or "varies",
            effect=self.effect or "General influence",
            recommendation=self.recommendation or "Monitor and assess"
        )


@dataclass
class FutureTransit:
    """An upcoming transit with timing."""
    planet: str
    entering_sign: str
    entering_house: int
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    effect_on_topic: str = ""
    timing_recommendation: str = ""
    importance: str = "moderate"  # high, moderate, low

    def format(self, topic: str) -> str:
        """Format transit for display."""
        return TRANSIT_WINDOW_TEMPLATE.format(
            planet=self.planet,
            sign=self.entering_sign,
            house=self.entering_house,
            start_date=self.start_date.strftime('%b %Y') if self.start_date else "upcoming",
            topic=topic,
            effect=self.effect_on_topic or "Influences topic area",
            recommendation=self.timing_recommendation or "Watch this period"
        )


@dataclass
class TimingWindow:
    """A specific timing window recommendation."""
    window_name: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    start_age: int = 0
    end_age: int = 0
    favorability: float = 0.5
    reason: str = ""
    dasha_support: str = ""
    transit_support: str = ""
    action_recommended: str = ""


@dataclass
class FutureChapterData:
    """All data needed for future chapter generation."""
    topic: str
    native_name: str
    native_age: int
    native_gender: str
    life_stage: str

    # Event window
    window_start_age: int
    window_end_age: int
    years_remaining: int
    window_status: str  # approaching, active, passed

    # Current period context
    current_period: str
    current_period_end: Optional[date] = None

    # Upcoming periods
    upcoming_favorable: List[FutureDashaPeriod] = field(default_factory=list)
    upcoming_challenging: List[FutureDashaPeriod] = field(default_factory=list)
    all_upcoming_periods: List[FutureDashaPeriod] = field(default_factory=list)

    # Best timing
    best_period: Optional[FutureDashaPeriod] = None
    best_timing_windows: List[TimingWindow] = field(default_factory=list)

    # Lords analysis
    favorable_lords: List[str] = field(default_factory=list)
    challenging_lords: List[str] = field(default_factory=list)

    # Transits
    upcoming_transits: List[FutureTransit] = field(default_factory=list)
    transit_windows: List[TimingWindow] = field(default_factory=list)

    # Overall analysis
    overall_favorability: float = 0.5
    preparation_advice: str = ""


class FutureChapterTemplate:
    """
    Template for generating Future section narratives.

    Provides timing recommendations with specific dates,
    favorable/challenging periods, and actionable advice.

    Usage:
        template = FutureChapterTemplate()
        narrative = template.generate(data)
    """

    def __init__(self, use_llm: bool = True):
        """
        Initialize template.

        Args:
            use_llm: Whether to use LLM for narrative generation
        """
        self.use_llm = use_llm
        logger.info("FutureChapterTemplate initialized")

    def generate(self, data: FutureChapterData) -> str:
        """
        Generate the future section narrative.

        Args:
            data: FutureChapterData with all required information

        Returns:
            Formatted narrative string
        """
        if self.use_llm:
            return self._generate_with_llm(data)
        else:
            return self._generate_with_template(data)

    def _generate_with_llm(self, data: FutureChapterData) -> str:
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
                        "content": "You are an expert Vedic astrologer providing timing recommendations. Be specific about dates and periods. Focus on actionable timing advice."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=700,
                temperature=0.7
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.warning(f"LLM generation failed: {e}, using template")
            return self._generate_with_template(data)

    def _generate_with_template(self, data: FutureChapterData) -> str:
        """Generate narrative using template logic."""
        paragraphs = []

        # Paragraph 1: Overview and favorability
        para1 = (
            f"**{data.topic.title()} Favorability:** {data.overall_favorability * 100:.0f}%\n"
        )
        if data.best_period:
            para1 += f"**Best Upcoming Period:** {data.best_period.period_name}\n"
        if data.best_timing_windows:
            best_window = data.best_timing_windows[0]
            if best_window.start_date:
                para1 += f"**Optimal Window:** {best_window.start_date.strftime('%b %Y')} - {best_window.end_date.strftime('%b %Y') if best_window.end_date else 'ongoing'}"
            else:
                para1 += f"**Optimal Window:** Ages {best_window.start_age}-{best_window.end_age}"
        paragraphs.append(para1)

        # Paragraph 2: Window status and context
        if data.window_status == "active":
            para2 = (
                f"You have {data.years_remaining} years remaining in your natural {data.topic} "
                f"window (ages {data.window_start_age}-{data.window_end_age}). "
                f"This is an active period when {data.topic} developments are most supported "
                f"by your chart's natural timing."
            )
        elif data.window_status == "approaching":
            para2 = (
                f"Your natural {data.topic} window (ages {data.window_start_age}-{data.window_end_age}) "
                f"begins in {data.window_start_age - data.native_age} years. "
                f"Use the current period for preparation and building foundations."
            )
        else:
            para2 = (
                f"While your primary {data.topic} window has passed, favorable dasha periods "
                f"can still bring positive developments. Focus on upcoming benefic periods "
                f"and supportive transits."
            )
        paragraphs.append(para2)

        # Paragraph 3: Favorable periods
        if data.upcoming_favorable:
            fav_strs = []
            for period in data.upcoming_favorable[:3]:
                start = period.start_date.strftime('%b %Y') if period.start_date else f"age {period.start_age}"
                fav_strs.append(
                    f"- **{period.period_name}** ({start}): {period.favorability*100:.0f}% favorable"
                )
            para3 = f"*Favorable Periods (Next 5 Years):*\n" + "\n".join(fav_strs)
            paragraphs.append(para3)

        # Paragraph 4: Challenging periods
        if data.upcoming_challenging:
            chal_strs = []
            for period in data.upcoming_challenging[:2]:
                start = period.start_date.strftime('%b %Y') if period.start_date else f"age {period.start_age}"
                chal_strs.append(
                    f"- **{period.period_name}** ({start}): Exercise caution - {period.effect or 'May bring challenges'}"
                )
            para4 = f"*Challenging Periods to Navigate:*\n" + "\n".join(chal_strs)
            paragraphs.append(para4)

        # Paragraph 5: Transit windows
        if data.upcoming_transits:
            transit_strs = []
            for transit in data.upcoming_transits[:3]:
                start = transit.start_date.strftime('%b %Y') if transit.start_date else "upcoming"
                transit_strs.append(
                    f"- **{transit.planet}** enters {transit.entering_sign} ({start}): {transit.effect_on_topic or 'Watch this period'}"
                )
            para5 = f"*Key Transits to Watch:*\n" + "\n".join(transit_strs)
            paragraphs.append(para5)

        # Paragraph 6: Preparation advice
        if data.preparation_advice:
            para6 = f"*Preparation Advice:*\n{data.preparation_advice}"
        else:
            if data.upcoming_favorable and data.upcoming_favorable[0].start_date:
                next_good = data.upcoming_favorable[0]
                para6 = (
                    f"*Preparation Advice:*\n"
                    f"The {next_good.period_name} period starting {next_good.start_date.strftime('%b %Y')} "
                    f"offers excellent opportunities for {data.topic}. Use the current period "
                    f"to prepare by strengthening relevant house matters and addressing any obstacles."
                )
            else:
                para6 = (
                    f"*Preparation Advice:*\n"
                    f"Focus on strengthening the indicators of {data.topic} in your chart. "
                    f"Watch for upcoming benefic periods and supportive transits."
                )
        paragraphs.append(para6)

        return "\n\n".join(paragraphs)

    def _build_prompt(self, data: FutureChapterData) -> str:
        """Build the LLM prompt from data."""
        # Format upcoming periods
        periods_str = ""
        for period in data.all_upcoming_periods[:6]:
            periods_str += period.format() + "\n\n"

        # Format transits
        transits_str = ""
        for transit in data.upcoming_transits[:4]:
            transits_str += transit.format(data.topic) + "\n"

        # Format transit windows
        windows_str = ""
        for window in data.transit_windows[:3]:
            start = window.start_date.strftime('%b %Y') if window.start_date else f"age {window.start_age}"
            end = window.end_date.strftime('%b %Y') if window.end_date else f"age {window.end_age}"
            windows_str += (
                f"- {window.window_name}: {start} to {end}\n"
                f"  Reason: {window.reason}\n"
                f"  Action: {window.action_recommended}\n\n"
            )

        # Best period and window
        best_period_str = ""
        if data.best_period:
            best_period_str = data.best_period.period_name
        best_window_str = ""
        if data.best_timing_windows:
            w = data.best_timing_windows[0]
            if w.start_date:
                best_window_str = f"{w.start_date.strftime('%b %Y')} - {w.end_date.strftime('%b %Y') if w.end_date else 'ongoing'}"
            else:
                best_window_str = f"Ages {w.start_age}-{w.end_age}"

        return FUTURE_PROMPT_TEMPLATE.format(
            topic=data.topic,
            name=data.native_name,
            age=data.native_age,
            gender=data.native_gender,
            life_stage=data.life_stage,
            window_start=data.window_start_age,
            window_end=data.window_end_age,
            years_remaining=data.years_remaining,
            window_status=data.window_status,
            current_period=data.current_period,
            upcoming_periods=periods_str or "Period analysis not available",
            overall_favorability=f"{data.overall_favorability * 100:.0f}",
            best_period=best_period_str or "Analysis in progress",
            best_window=best_window_str or "To be determined",
            favorable_lords=", ".join(data.favorable_lords) if data.favorable_lords else "Standard benefics",
            challenging_lords=", ".join(data.challenging_lords) if data.challenging_lords else "Standard malefics",
            upcoming_transits=transits_str or "Transit analysis not available",
            transit_windows=windows_str or "Transit windows being analyzed"
        )

    def find_best_period(
        self,
        periods: List[FutureDashaPeriod],
        topic: str
    ) -> Optional[FutureDashaPeriod]:
        """Find the best upcoming period for a topic."""
        if not periods:
            return None

        # Filter to favorable periods only
        favorable = [p for p in periods if p.favorability >= 0.6]
        if not favorable:
            favorable = periods

        # Sort by favorability, then by timing (sooner is better)
        favorable.sort(key=lambda p: (-p.favorability, p.start_date or date.max))

        return favorable[0] if favorable else None

    def find_next_favorable_period(
        self,
        periods: List[FutureDashaPeriod],
        min_favorability: float = 0.6
    ) -> Optional[FutureDashaPeriod]:
        """Find the next period meeting minimum favorability."""
        for period in sorted(periods, key=lambda p: p.start_date or date.max):
            if period.favorability >= min_favorability:
                return period
        return None

    def calculate_timing_windows(
        self,
        periods: List[FutureDashaPeriod],
        transits: List[FutureTransit],
        topic: str
    ) -> List[TimingWindow]:
        """Calculate optimal timing windows combining periods and transits."""
        windows = []

        # Find periods with favorable transits
        for period in periods:
            if period.favorability < 0.6:
                continue

            supporting_transits = []
            for transit in transits:
                # Check if transit falls during period
                if period.start_date and period.end_date and transit.start_date:
                    if period.start_date <= transit.start_date <= period.end_date:
                        if transit.importance == "high":
                            supporting_transits.append(transit)

            if supporting_transits:
                windows.append(TimingWindow(
                    window_name=f"{period.period_name} + {supporting_transits[0].planet} transit",
                    start_date=max(period.start_date, supporting_transits[0].start_date) if period.start_date and supporting_transits[0].start_date else None,
                    end_date=period.end_date,
                    favorability=period.favorability + 0.1,
                    reason=f"Dasha and transit support combined",
                    dasha_support=period.period_name,
                    transit_support=f"{supporting_transits[0].planet} in {supporting_transits[0].entering_sign}",
                    action_recommended=f"Ideal window for {topic} initiatives"
                ))

        # Sort by favorability
        windows.sort(key=lambda w: -w.favorability)
        return windows[:3]

    def extract_key_points(self, data: FutureChapterData) -> List[str]:
        """Extract key points from future analysis for summary."""
        points = []

        # Overall favorability
        points.append(f"Overall favorability: {data.overall_favorability * 100:.0f}%")

        # Best period
        if data.best_period:
            start = data.best_period.start_date.strftime('%b %Y') if data.best_period.start_date else f"age {data.best_period.start_age}"
            points.append(f"Best period: {data.best_period.period_name} ({start})")

        # Window status
        if data.window_status == "active":
            points.append(f"{data.years_remaining} years remaining in window")
        elif data.window_status == "approaching":
            points.append(f"Window begins in {data.window_start_age - data.native_age} years")

        # Key transit
        if data.upcoming_transits:
            t = data.upcoming_transits[0]
            if t.start_date:
                points.append(f"Key transit: {t.planet} in {t.entering_sign} ({t.start_date.strftime('%b %Y')})")

        return points


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def generate_future_narrative(
    topic: str,
    life_context: Any,
    dasha_data: Dict,
    chart_data: Dict,
    upcoming_periods: List[Dict] = None,
    transits: List[Dict] = None,
    use_llm: bool = True
) -> str:
    """
    Generate future section narrative.

    Args:
        topic: Topic name (marriage, career, etc.)
        life_context: LifeContext object
        dasha_data: Current and upcoming dasha information
        chart_data: Full chart data
        upcoming_periods: Optional list of upcoming dasha periods
        transits: Optional upcoming transit data
        use_llm: Whether to use LLM for generation

    Returns:
        Narrative string
    """
    from backend.event_category_registry import get_age_window, get_dasha_lords_for_event
    from backend.life_context_engine import Gender

    # Determine gender
    gender = "female" if hasattr(life_context, 'gender') and life_context.gender == Gender.FEMALE else "male"

    # Get age window
    age_window = get_age_window(topic, gender)
    if age_window == (0, 100):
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
    if current_age < min_age:
        window_status = "approaching"
        years_remaining = max_age - current_age
    elif current_age > max_age:
        window_status = "passed"
        years_remaining = 0
    else:
        window_status = "active"
        years_remaining = max_age - current_age

    # Get favorable/challenging lords
    dasha_lords = get_dasha_lords_for_event(topic)
    favorable_lords = dasha_lords.get("favorable", [])
    challenging_lords = dasha_lords.get("unfavorable", [])

    # Build upcoming periods
    future_periods = []
    if upcoming_periods:
        for p in upcoming_periods:
            lord = p.get("lord", "Unknown")
            is_favorable = lord in favorable_lords
            is_challenging = lord in challenging_lords

            future_periods.append(FutureDashaPeriod(
                period_type=p.get("type", "ad"),
                period_name=p.get("name", lord),
                dasha_lord=lord,
                start_date=p.get("start_date"),
                end_date=p.get("end_date"),
                start_age=p.get("start_age", 0),
                end_age=p.get("end_age", 0),
                duration_months=p.get("duration_months", 0),
                favorability=0.75 if is_favorable else (0.35 if is_challenging else 0.5),
                effect=p.get("effect", ""),
                is_best_period=is_favorable,
                is_avoid_period=is_challenging
            ))

    # Separate favorable and challenging
    favorable_periods = [p for p in future_periods if p.favorability >= 0.6]
    challenging_periods = [p for p in future_periods if p.favorability < 0.4]

    # Build transits
    future_transits = []
    if transits:
        for t in transits:
            future_transits.append(FutureTransit(
                planet=t.get("planet", ""),
                entering_sign=t.get("sign", ""),
                entering_house=t.get("house", 0),
                start_date=t.get("start_date"),
                end_date=t.get("end_date"),
                effect_on_topic=t.get("effect", ""),
                importance=t.get("importance", "moderate")
            ))

    # Calculate overall favorability
    if favorable_periods:
        overall_fav = sum(p.favorability for p in favorable_periods) / len(favorable_periods)
    else:
        overall_fav = 0.5

    # Find best period
    best_period = None
    if favorable_periods:
        favorable_periods.sort(key=lambda p: -p.favorability)
        best_period = favorable_periods[0]

    # Build data object
    data = FutureChapterData(
        topic=topic,
        native_name=getattr(life_context, 'name', 'Native'),
        native_age=current_age,
        native_gender=gender,
        life_stage=life_context.life_stage.value if hasattr(life_context, 'life_stage') else "unknown",
        window_start_age=min_age,
        window_end_age=max_age,
        years_remaining=years_remaining,
        window_status=window_status,
        current_period=dasha_data.get("current_maha_dasha", "Unknown") + "-" + dasha_data.get("current_antar_dasha", ""),
        upcoming_favorable=favorable_periods,
        upcoming_challenging=challenging_periods,
        all_upcoming_periods=future_periods,
        best_period=best_period,
        favorable_lords=favorable_lords,
        challenging_lords=challenging_lords,
        upcoming_transits=future_transits,
        overall_favorability=overall_fav
    )

    # Generate
    template = FutureChapterTemplate(use_llm=use_llm)
    return template.generate(data)


def find_next_favorable_period(
    upcoming_periods: List[Dict],
    topic: str,
    min_favorability: float = 0.6
) -> Optional[Dict]:
    """
    Find the next favorable period for a topic.

    Args:
        upcoming_periods: List of upcoming period dictionaries
        topic: Topic name
        min_favorability: Minimum favorability threshold

    Returns:
        Dictionary with period details or None
    """
    from backend.event_category_registry import get_dasha_lords_for_event

    lords = get_dasha_lords_for_event(topic)
    favorable_lords = set(lords.get("favorable", []))

    for period in upcoming_periods:
        lord = period.get("lord", "")
        if lord in favorable_lords:
            return {
                "period_name": period.get("name", lord),
                "lord": lord,
                "start_date": period.get("start_date"),
                "end_date": period.get("end_date"),
                "favorability": 0.75,
                "reason": f"{lord} is favorable for {topic}"
            }

    return None
