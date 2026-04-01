"""
Dasha Life Mapper
=================

Maps life events to dasha periods across the entire lifetime.

Key Features:
1. Build complete 120-year dasha timeline from birth
2. get_dasha_at_age(age) - what dasha ran at specific age?
3. analyze_life_event_timing(event, natural_age_range) - was dasha favorable?
4. assess_favorability(dasha_period, event) - score 0-1 based on house lords, placement
5. find_next_favorable_period(event, after_age) - when does favorable window come?

This enables statements like:
"During your natural marriage age (26-32), you were in Saturn dasha which delays.
Next favorable: Jupiter-Venus period starting 2027"
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import date, datetime, timedelta
from enum import Enum
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# DASHA CONSTANTS (from chart_service.py)
# =============================================================================

DASHA_LORDS = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = [7, 20, 6, 10, 7, 18, 16, 19, 17]  # Total = 120 years

# Nakshatra → dasha lord index mapping (27 nakshatras → 9 lords, repeating)
NAKSHATRA_DASHA_LORD = [
    0, 1, 2, 3, 4, 5, 6, 7, 8,  # Ashwini(Ke) ... Ashlesha(Me)
    0, 1, 2, 3, 4, 5, 6, 7, 8,  # Magha(Ke) ... Jyeshtha(Me)
    0, 1, 2, 3, 4, 5, 6, 7, 8   # Mula(Ke) ... Revati(Me)
]

NAKSHATRA_NAMES = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishtha", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

SIGN_NAMES = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}

# Natural benefics and malefics
NATURAL_BENEFICS = {"Jupiter", "Venus", "Moon", "Mercury"}  # Mercury when unafflicted
NATURAL_MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

# House categories
KENDRA_HOUSES = {1, 4, 7, 10}  # Angular houses - strong
TRIKONA_HOUSES = {1, 5, 9}    # Trinal houses - very auspicious
DUSTHANA_HOUSES = {6, 8, 12}  # Difficult houses
UPACHAYA_HOUSES = {3, 6, 10, 11}  # Growth houses


# =============================================================================
# EVENT CONFIGURATIONS
# =============================================================================

@dataclass
class EventConfig:
    """Configuration for a life event type."""
    houses: List[int]           # Houses that signify this event
    karakas: List[str]          # Natural significators
    favorable_lords: List[str]  # Dasha lords generally favorable
    unfavorable_lords: List[str]  # Dasha lords that may delay/obstruct
    # BPHS clarification: modifying planets change event nature without blocking
    # Mars: brings intensity, quick timing, potential conflict
    # Rahu: brings unconventional paths, foreign connection, obsessive quality
    modifying_lords: List[str] = field(default_factory=list)


EVENT_CONFIGURATIONS: Dict[str, EventConfig] = {
    "marriage": EventConfig(
        houses=[7, 2, 11],  # 7th spouse, 2nd family, 11th gains
        karakas=["Venus", "Jupiter"],
        favorable_lords=["Venus", "Jupiter", "Moon", "Mercury"],
        unfavorable_lords=["Saturn", "Ketu"],
        # BPHS Ch.46: Rahu/Mars modify marriage nature, don't block it
        modifying_lords=["Rahu", "Mars"]
    ),
    "children": EventConfig(
        houses=[5, 9],  # 5th children, 9th fortune
        karakas=["Jupiter"],
        favorable_lords=["Jupiter", "Moon", "Venus", "Mercury"],
        unfavorable_lords=["Saturn", "Ketu"],
        # Mars can give children quickly but with complications
        modifying_lords=["Mars", "Rahu"]
    ),
    "career": EventConfig(
        houses=[10, 6, 2, 11],  # 10th karma, 6th service, 2nd income, 11th gains
        karakas=["Sun", "Saturn", "Mercury"],
        favorable_lords=["Sun", "Saturn", "Mercury", "Jupiter", "Mars"],
        unfavorable_lords=["Ketu"],
        # Rahu in career brings unconventional but not negative path
        modifying_lords=["Rahu"]
    ),
    "career_start": EventConfig(
        houses=[10, 6, 2],
        karakas=["Sun", "Saturn"],
        favorable_lords=["Sun", "Saturn", "Mercury", "Mars"],
        unfavorable_lords=["Ketu"],
        modifying_lords=["Rahu"]
    ),
    "wealth": EventConfig(
        houses=[2, 11, 5, 9],  # 2nd wealth, 11th gains, 5th speculation, 9th fortune
        karakas=["Jupiter", "Venus"],
        favorable_lords=["Jupiter", "Venus", "Mercury", "Moon"],
        unfavorable_lords=["Ketu"],
        # Saturn delays but eventually gives; Rahu can give sudden wealth
        modifying_lords=["Saturn", "Rahu"]
    ),
    "education": EventConfig(
        houses=[4, 5, 9],  # 4th basic, 5th intelligence, 9th higher
        karakas=["Mercury", "Jupiter"],
        favorable_lords=["Mercury", "Jupiter", "Venus", "Moon"],
        unfavorable_lords=["Saturn"],
        # Mars gives technical education; Rahu foreign/unconventional education
        modifying_lords=["Mars", "Rahu"]
    ),
    "property": EventConfig(
        houses=[4, 2, 11],  # 4th property, 2nd assets, 11th gains
        karakas=["Mars", "Saturn"],
        favorable_lords=["Mars", "Saturn", "Jupiter", "Venus"],
        unfavorable_lords=["Ketu"],
        # Rahu can give property abroad or through unconventional means
        modifying_lords=["Rahu"]
    ),
    "foreign": EventConfig(
        houses=[9, 12, 7],  # 9th long travel, 12th foreign, 7th abroad
        karakas=["Rahu", "Jupiter"],
        favorable_lords=["Rahu", "Jupiter", "Moon", "Venus"],
        unfavorable_lords=["Sun"],
        modifying_lords=[]  # Foreign is Rahu's natural domain
    ),
    "health": EventConfig(
        houses=[1, 6, 8],  # 1st body, 6th disease, 8th chronic
        karakas=["Sun", "Moon", "Mars"],
        favorable_lords=["Sun", "Jupiter", "Venus"],
        unfavorable_lords=["Saturn", "Ketu"],
        # Mars/Rahu can cause sudden health events but also recovery
        modifying_lords=["Mars", "Rahu"]
    ),
    "spiritual": EventConfig(
        houses=[9, 12, 5],  # 9th dharma, 12th moksha, 5th mantra
        karakas=["Jupiter", "Ketu"],
        favorable_lords=["Jupiter", "Ketu", "Saturn", "Moon"],
        unfavorable_lords=[],
        # Mars gives discipline; Rahu gives tantric/unconventional paths
        modifying_lords=["Mars", "Rahu"]
    ),
}


# =============================================================================
# DATA CLASSES
# =============================================================================

class EventTiming(Enum):
    """Prediction outcome for event timing."""
    ON_TIME = "on_time"                    # Event likely in natural age range
    EARLY = "early"                        # May occur before natural range
    DELAYED = "delayed"                    # Event pushed beyond natural range
    POSSIBLE_WITH_EFFORT = "possible_with_effort"  # Challenging but achievable
    UNLIKELY_CURRENT = "unlikely_current"  # Not favorable in current period


@dataclass
class DashaPeriod:
    """Represents a single dasha period at any level (MD/AD/PAD)."""
    lord: str                    # Planet name (e.g., "Saturn")
    level: str                   # "mahadasha", "antardasha", "pratyantardasha"
    start_date: date
    end_date: date
    start_age: float             # Age in years when period starts
    end_age: float               # Age in years when period ends
    years: float                 # Duration in years

    # Chart-specific properties (populated when chart data available)
    house_position: int = 0     # House where lord is placed (1-12)
    houses_ruled: List[int] = field(default_factory=list)  # Houses this planet rules
    dignity: str = ""           # "exalted", "own", "debilitated", etc.
    is_yogakaraka: bool = False
    is_natural_benefic: bool = False

    def to_dict(self) -> Dict:
        return {
            "lord": self.lord,
            "level": self.level,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "start_age": round(self.start_age, 1),
            "end_age": round(self.end_age, 1),
            "years": round(self.years, 2),
            "house_position": self.house_position,
            "houses_ruled": self.houses_ruled,
            "dignity": self.dignity,
        }


@dataclass
class FavorabilityScore:
    """Detailed favorability breakdown for a dasha period toward an event."""
    period: DashaPeriod
    event_type: str

    # Component scores (0.0 - 1.0)
    house_lord_score: float = 0.5    # Is dasha lord connected to event house?
    placement_score: float = 0.5     # Where is dasha lord placed?
    dignity_score: float = 0.5       # Exalted/own/debilitated?
    natural_benefic_score: float = 0.5  # Natural benefic/malefic?
    aspect_score: float = 0.5        # Aspects to event house?
    karaka_score: float = 0.5        # Is dasha lord karaka for event?

    # Final score
    total_score: float = 0.5         # Weighted combination

    @property
    def assessment(self) -> str:
        """Get qualitative assessment from score."""
        if self.total_score >= 0.75:
            return "highly_favorable"
        elif self.total_score >= 0.60:
            return "favorable"
        elif self.total_score >= 0.45:
            return "neutral"
        elif self.total_score >= 0.30:
            return "unfavorable"
        return "challenging"

    def to_dict(self) -> Dict:
        return {
            "event_type": self.event_type,
            "lord": self.period.lord,
            "total_score": round(self.total_score, 2),
            "assessment": self.assessment,
            "breakdown": {
                "house_lord": round(self.house_lord_score, 2),
                "placement": round(self.placement_score, 2),
                "dignity": round(self.dignity_score, 2),
                "natural_benefic": round(self.natural_benefic_score, 2),
                "karaka": round(self.karaka_score, 2),
            }
        }


@dataclass
class EventAnalysis:
    """Analysis result for a life event timing."""
    event_type: str
    natural_age_range: Tuple[int, int]

    # Dasha coverage during natural range
    periods_in_range: List[DashaPeriod] = field(default_factory=list)
    favorability_scores: List[FavorabilityScore] = field(default_factory=list)

    # Favorability assessment
    prediction: EventTiming = EventTiming.POSSIBLE_WITH_EFFORT
    overall_favorability: float = 0.5
    reasoning: List[str] = field(default_factory=list)

    # Suggested timing
    suggested_age_range: Optional[Tuple[int, int]] = None
    next_favorable_period: Optional[Dict] = None
    best_sub_period: Optional[str] = None

    def to_dict(self) -> Dict:
        return {
            "event_type": self.event_type,
            "natural_age_range": self.natural_age_range,
            "prediction": self.prediction.value,
            "overall_favorability": round(self.overall_favorability, 2),
            "reasoning": self.reasoning,
            "suggested_age_range": self.suggested_age_range,
            "next_favorable_period": self.next_favorable_period,
            "best_sub_period": self.best_sub_period,
            "periods_analyzed": [p.lord for p in self.periods_in_range],
        }


@dataclass
class DashaTimeline:
    """Complete dasha timeline from birth."""
    birth_date: date
    moon_longitude: float
    birth_nakshatra: str
    birth_dasha_lord: str
    mahadashas: List[DashaPeriod] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "birth_date": self.birth_date.isoformat() if self.birth_date else None,
            "birth_nakshatra": self.birth_nakshatra,
            "birth_dasha_lord": self.birth_dasha_lord,
            "total_periods": len(self.mahadashas),
            "mahadashas": [md.to_dict() for md in self.mahadashas],
        }


# =============================================================================
# DASHA LIFE MAPPER
# =============================================================================

class DashaLifeMapper:
    """
    Maps life events to dasha periods for timing analysis.

    Provides:
    - Complete dasha timeline building (birth to 120+ years)
    - Age-based dasha lookup
    - Event-to-dasha favorability analysis
    - Future favorable period discovery

    Usage:
        mapper = DashaLifeMapper(chart_data, birth_date)

        # Get dasha at specific age
        dasha = mapper.get_dasha_at_age(28)

        # Analyze marriage timing
        analysis = mapper.analyze_life_event_timing("marriage", (26, 32))

        # Find next favorable period
        next_period = mapper.find_next_favorable_period("marriage", 35)
    """

    def __init__(self, chart_data: Dict, birth_date: date):
        """
        Initialize with chart data and birth date.

        Args:
            chart_data: Full chart digest from compute_chart()
            birth_date: Native's birth date
        """
        self.chart = chart_data
        self.birth_date = birth_date
        self.planets = chart_data.get("planets", {})
        self.lagna = chart_data.get("lagna", "Aries")
        self.lagna_sign_num = self._get_lagna_sign_num()

        # Pre-compute house lords
        self.house_lords = self._compute_house_lords()

        # Identify yogakaraka planets for this lagna
        self.yogakarakas = self._identify_yogakarakas()

        # Build complete timeline
        self.timeline = self._build_complete_timeline()

        logger.info(f"DashaLifeMapper initialized for {self.lagna} lagna, "
                   f"birth dasha: {self.timeline.birth_dasha_lord}")

    def _get_lagna_sign_num(self) -> int:
        """Get lagna sign number (0-11)."""
        try:
            return SIGN_NAMES.index(self.lagna)
        except ValueError:
            return 0

    def _compute_house_lords(self) -> Dict[int, str]:
        """Compute lord of each house based on lagna."""
        house_lords = {}
        for house in range(1, 13):
            sign_idx = (self.lagna_sign_num + house - 1) % 12
            sign = SIGN_NAMES[sign_idx]
            house_lords[house] = SIGN_LORDS[sign]
        return house_lords

    def _identify_yogakarakas(self) -> List[str]:
        """
        Identify yogakaraka planets for this lagna.

        Yogakaraka = planet that rules both a kendra (1,4,7,10) and trikona (5,9)
        """
        yogakarakas = []

        # For each planet, find what houses it rules
        planet_houses = {}
        for house, lord in self.house_lords.items():
            if lord not in planet_houses:
                planet_houses[lord] = []
            planet_houses[lord].append(house)

        # Check if any planet rules both kendra and trikona
        for planet, houses in planet_houses.items():
            rules_kendra = any(h in KENDRA_HOUSES for h in houses)
            rules_trikona = any(h in TRIKONA_HOUSES for h in houses)
            if rules_kendra and rules_trikona:
                yogakarakas.append(planet)

        return yogakarakas

    def _get_houses_ruled_by(self, planet: str) -> List[int]:
        """Get list of houses ruled by a planet."""
        return [h for h, lord in self.house_lords.items() if lord == planet]

    def _get_planet_house(self, planet: str) -> int:
        """Get house where planet is placed."""
        planet_data = self.planets.get(planet, {})
        return planet_data.get("house", 1)

    def _get_planet_dignity(self, planet: str) -> str:
        """Get dignity status of planet."""
        planet_data = self.planets.get(planet, {})
        return planet_data.get("dignity", "")

    def _build_complete_timeline(self) -> DashaTimeline:
        """Build complete dasha timeline from birth to 130 years."""
        moon_data = self.planets.get("Moon", {})
        moon_longitude = moon_data.get("longitude", 0.0)

        # Calculate birth nakshatra and dasha lord
        nak_span = 360.0 / 27
        nak_idx = int(moon_longitude / nak_span) % 27
        dasha_lord_idx = NAKSHATRA_DASHA_LORD[nak_idx]
        birth_nakshatra = NAKSHATRA_NAMES[nak_idx]
        birth_dasha_lord = DASHA_LORDS[dasha_lord_idx]

        # Calculate remaining portion at birth
        pos_in_nak = (moon_longitude % nak_span) / nak_span
        remaining_at_birth = (1.0 - pos_in_nak) * DASHA_YEARS[dasha_lord_idx]

        mahadashas = []
        current_date = self.birth_date
        current_age = 0.0
        cur_idx = dasha_lord_idx
        seg_years = remaining_at_birth

        # Build periods until 130 years (covers full cycle plus buffer)
        while current_age < 130:
            lord = DASHA_LORDS[cur_idx]
            end_date = current_date + timedelta(days=seg_years * 365.25)

            # Create period with chart context
            period = DashaPeriod(
                lord=lord,
                level="mahadasha",
                start_date=current_date,
                end_date=end_date,
                start_age=current_age,
                end_age=current_age + seg_years,
                years=seg_years,
                house_position=self._get_planet_house(lord),
                houses_ruled=self._get_houses_ruled_by(lord),
                dignity=self._get_planet_dignity(lord),
                is_yogakaraka=lord in self.yogakarakas,
                is_natural_benefic=lord in NATURAL_BENEFICS
            )
            mahadashas.append(period)

            current_date = end_date
            current_age += seg_years
            cur_idx = (cur_idx + 1) % 9
            seg_years = DASHA_YEARS[cur_idx]

        return DashaTimeline(
            birth_date=self.birth_date,
            moon_longitude=moon_longitude,
            birth_nakshatra=birth_nakshatra,
            birth_dasha_lord=birth_dasha_lord,
            mahadashas=mahadashas
        )

    def get_dasha_at_age(self, age: float) -> Optional[Dict]:
        """
        Get the dasha running at a specific age.

        Args:
            age: Age in years (e.g., 28.5 for 28 years 6 months)

        Returns:
            Dict with 'mahadasha', 'antardasha', 'pratyantardasha' periods
        """
        # Find mahadasha
        mahadasha = None
        for md in self.timeline.mahadashas:
            if md.start_age <= age < md.end_age:
                mahadasha = md
                break

        if not mahadasha:
            return None

        # Calculate antardasha within mahadasha
        years_into_md = age - mahadasha.start_age
        antardasha = self._compute_antardasha_at_offset(mahadasha, years_into_md)

        # Calculate pratyantardasha within antardasha
        pratyantardasha = self._compute_pratyantardasha_at_offset(
            mahadasha, antardasha, years_into_md
        )

        return {
            "mahadasha": mahadasha,
            "antardasha": antardasha,
            "pratyantardasha": pratyantardasha,
            "full_period": f"{mahadasha.lord}-{antardasha.lord}-{pratyantardasha.lord}",
            "age": age,
        }

    def _compute_antardasha_at_offset(
        self,
        mahadasha: DashaPeriod,
        years_into_md: float
    ) -> DashaPeriod:
        """Compute the antardasha at a given offset into the mahadasha."""
        md_lord_idx = DASHA_LORDS.index(mahadasha.lord)
        md_years = mahadasha.years

        # Antardashas start with the mahadasha lord and cycle through
        accumulated = 0.0
        cur_idx = md_lord_idx

        for _ in range(9):
            ad_lord = DASHA_LORDS[cur_idx]
            ad_years = (md_years * DASHA_YEARS[cur_idx]) / 120.0

            if accumulated + ad_years > years_into_md:
                # Found the antardasha
                ad_start_age = mahadasha.start_age + accumulated
                ad_end_age = ad_start_age + ad_years
                ad_start_date = mahadasha.start_date + timedelta(days=accumulated * 365.25)
                ad_end_date = ad_start_date + timedelta(days=ad_years * 365.25)

                return DashaPeriod(
                    lord=ad_lord,
                    level="antardasha",
                    start_date=ad_start_date,
                    end_date=ad_end_date,
                    start_age=ad_start_age,
                    end_age=ad_end_age,
                    years=ad_years,
                    house_position=self._get_planet_house(ad_lord),
                    houses_ruled=self._get_houses_ruled_by(ad_lord),
                    dignity=self._get_planet_dignity(ad_lord),
                    is_yogakaraka=ad_lord in self.yogakarakas,
                    is_natural_benefic=ad_lord in NATURAL_BENEFICS
                )

            accumulated += ad_years
            cur_idx = (cur_idx + 1) % 9

        # Fallback: return last antardasha
        return DashaPeriod(
            lord=mahadasha.lord,
            level="antardasha",
            start_date=mahadasha.start_date,
            end_date=mahadasha.end_date,
            start_age=mahadasha.start_age,
            end_age=mahadasha.end_age,
            years=mahadasha.years / 9
        )

    def _compute_pratyantardasha_at_offset(
        self,
        mahadasha: DashaPeriod,
        antardasha: DashaPeriod,
        years_into_md: float
    ) -> DashaPeriod:
        """Compute pratyantardasha at given offset."""
        ad_lord_idx = DASHA_LORDS.index(antardasha.lord)
        ad_years = antardasha.years
        years_into_ad = years_into_md - (antardasha.start_age - mahadasha.start_age)

        # Pratyantardashas start with antardasha lord
        accumulated = 0.0
        cur_idx = ad_lord_idx

        for _ in range(9):
            pad_lord = DASHA_LORDS[cur_idx]
            pad_years = (ad_years * DASHA_YEARS[cur_idx]) / 120.0

            if accumulated + pad_years > years_into_ad:
                pad_start_age = antardasha.start_age + accumulated
                pad_end_age = pad_start_age + pad_years
                pad_start_date = antardasha.start_date + timedelta(days=accumulated * 365.25)
                pad_end_date = pad_start_date + timedelta(days=pad_years * 365.25)

                return DashaPeriod(
                    lord=pad_lord,
                    level="pratyantardasha",
                    start_date=pad_start_date,
                    end_date=pad_end_date,
                    start_age=pad_start_age,
                    end_age=pad_end_age,
                    years=pad_years,
                    house_position=self._get_planet_house(pad_lord),
                    houses_ruled=self._get_houses_ruled_by(pad_lord),
                )

            accumulated += pad_years
            cur_idx = (cur_idx + 1) % 9

        # Fallback
        return DashaPeriod(
            lord=antardasha.lord,
            level="pratyantardasha",
            start_date=antardasha.start_date,
            end_date=antardasha.end_date,
            start_age=antardasha.start_age,
            end_age=antardasha.end_age,
            years=antardasha.years / 9
        )

    def _get_all_antardashas_in_mahadasha(self, mahadasha: DashaPeriod) -> List[DashaPeriod]:
        """Get all 9 antardashas within a mahadasha."""
        md_lord_idx = DASHA_LORDS.index(mahadasha.lord)
        md_years = mahadasha.years

        antardashas = []
        accumulated = 0.0
        cur_idx = md_lord_idx

        for _ in range(9):
            ad_lord = DASHA_LORDS[cur_idx]
            ad_years = (md_years * DASHA_YEARS[cur_idx]) / 120.0

            ad_start_age = mahadasha.start_age + accumulated
            ad_end_age = ad_start_age + ad_years
            ad_start_date = mahadasha.start_date + timedelta(days=accumulated * 365.25)
            ad_end_date = ad_start_date + timedelta(days=ad_years * 365.25)

            antardashas.append(DashaPeriod(
                lord=ad_lord,
                level="antardasha",
                start_date=ad_start_date,
                end_date=ad_end_date,
                start_age=ad_start_age,
                end_age=ad_end_age,
                years=ad_years,
                house_position=self._get_planet_house(ad_lord),
                houses_ruled=self._get_houses_ruled_by(ad_lord),
                dignity=self._get_planet_dignity(ad_lord),
                is_yogakaraka=ad_lord in self.yogakarakas,
                is_natural_benefic=ad_lord in NATURAL_BENEFICS
            ))

            accumulated += ad_years
            cur_idx = (cur_idx + 1) % 9

        return antardashas

    def assess_favorability(
        self,
        period: DashaPeriod,
        event: str
    ) -> FavorabilityScore:
        """
        Score how favorable a dasha period is for an event.

        Scoring factors (weights):
        - House lordship (0.30): Is dasha lord the event house lord?
        - Placement (0.20): Where is dasha lord placed?
        - Dignity (0.15): Exalted/own/debilitated status
        - Natural benefic (0.10): Natural benefic vs malefic
        - Aspect (0.15): (simplified - based on house type)
        - Karaka status (0.10): Is lord the natural karaka for event?

        Args:
            period: DashaPeriod to evaluate
            event: Event type (marriage, career, children, etc.)

        Returns:
            FavorabilityScore with breakdown and total
        """
        event_config = EVENT_CONFIGURATIONS.get(event, EVENT_CONFIGURATIONS["career"])
        primary_house = event_config.houses[0]
        karakas = event_config.karakas
        favorable_lords = event_config.favorable_lords
        unfavorable_lords = event_config.unfavorable_lords
        modifying_lords = getattr(event_config, 'modifying_lords', [])

        lord = period.lord
        lord_house = period.house_position or self._get_planet_house(lord)
        houses_ruled = period.houses_ruled or self._get_houses_ruled_by(lord)

        # 1. House Lordship Score (0.30)
        event_house_lord = self.house_lords.get(primary_house)
        house_lord_score = 0.4  # Base

        if lord == event_house_lord:
            house_lord_score = 1.0  # Dasha of event house lord
        elif any(h in event_config.houses for h in houses_ruled):
            house_lord_score = 0.75  # Rules secondary event houses
        elif lord in favorable_lords:
            house_lord_score = 0.65
        elif lord in modifying_lords:
            # Modifying lords (Mars/Rahu) facilitate event with modifications
            # Score between favorable (0.65) and neutral (0.4)
            house_lord_score = 0.50
        elif lord in unfavorable_lords:
            house_lord_score = 0.25

        # 2. Placement Score (0.20)
        placement_score = 0.5  # Base
        if lord_house == primary_house:
            placement_score = 1.0  # Lord in event house
        elif lord_house in event_config.houses:
            placement_score = 0.8
        elif lord_house in KENDRA_HOUSES:
            placement_score = 0.7
        elif lord_house in TRIKONA_HOUSES:
            placement_score = 0.65
        elif lord_house in DUSTHANA_HOUSES:
            placement_score = 0.25

        # 3. Dignity Score (0.15)
        dignity = period.dignity or self._get_planet_dignity(lord)
        dignity_lower = dignity.lower() if dignity else ""

        if "exalt" in dignity_lower:
            dignity_score = 1.0
        elif "own" in dignity_lower or "moola" in dignity_lower:
            dignity_score = 0.85
        elif "friend" in dignity_lower:
            dignity_score = 0.7
        elif "neutral" in dignity_lower or dignity == "":
            dignity_score = 0.5
        elif "enemy" in dignity_lower:
            dignity_score = 0.35
        elif "debilit" in dignity_lower:
            dignity_score = 0.2
        else:
            dignity_score = 0.5

        # 4. Natural Benefic Score (0.10)
        if lord in NATURAL_BENEFICS:
            natural_benefic_score = 0.75
        else:
            natural_benefic_score = 0.4

        # 5. Aspect Score (0.15) - simplified based on house placement
        aspect_score = 0.5
        # If planet is in a good house, aspects to event house likely
        if lord_house in KENDRA_HOUSES or lord_house in TRIKONA_HOUSES:
            aspect_score = 0.7

        # 6. Karaka Score (0.10)
        karaka_score = 1.0 if lord in karakas else 0.4

        # Calculate weighted total
        total_score = (
            house_lord_score * 0.30 +
            placement_score * 0.20 +
            dignity_score * 0.15 +
            natural_benefic_score * 0.10 +
            aspect_score * 0.15 +
            karaka_score * 0.10
        )

        return FavorabilityScore(
            period=period,
            event_type=event,
            house_lord_score=house_lord_score,
            placement_score=placement_score,
            dignity_score=dignity_score,
            natural_benefic_score=natural_benefic_score,
            aspect_score=aspect_score,
            karaka_score=karaka_score,
            total_score=total_score
        )

    def analyze_life_event_timing(
        self,
        event: str,
        natural_age_range: Tuple[int, int]
    ) -> EventAnalysis:
        """
        Analyze timing for a life event within its natural age range.

        Args:
            event: Event type ("marriage", "children", "career_peak", etc.)
            natural_age_range: Typical age range (e.g., (26, 32) for marriage)

        Returns:
            EventAnalysis with prediction, reasoning, and suggestions
        """
        start_age, end_age = natural_age_range

        # Collect all dasha periods covering the range
        periods_in_range = []
        favorability_scores = []
        seen_periods = set()

        for age in range(start_age, end_age + 1):
            dasha_info = self.get_dasha_at_age(float(age))
            if not dasha_info:
                continue

            md = dasha_info["mahadasha"]
            ad = dasha_info["antardasha"]

            # Track unique MD-AD combinations
            period_key = f"{md.lord}-{ad.lord}"
            if period_key not in seen_periods:
                seen_periods.add(period_key)
                periods_in_range.append(md)

                # Score both MD and AD
                md_score = self.assess_favorability(md, event)
                ad_score = self.assess_favorability(ad, event)

                # Combined score (60% MD, 40% AD)
                combined_score = (md_score.total_score * 0.6) + (ad_score.total_score * 0.4)
                md_score.total_score = combined_score  # Store combined
                favorability_scores.append(md_score)

        # Calculate overall favorability
        if favorability_scores:
            avg_score = sum(s.total_score for s in favorability_scores) / len(favorability_scores)
        else:
            avg_score = 0.5

        # Build reasoning
        reasoning = []
        best_score = max(favorability_scores, key=lambda x: x.total_score) if favorability_scores else None
        worst_score = min(favorability_scores, key=lambda x: x.total_score) if favorability_scores else None

        # Determine prediction
        if avg_score >= 0.70:
            prediction = EventTiming.ON_TIME
            reasoning.append(
                f"During natural {event} age ({start_age}-{end_age}), dasha periods are favorable."
            )
            if best_score:
                reasoning.append(f"Best period: {best_score.period.lord} dasha ({best_score.assessment})")

        elif avg_score >= 0.50:
            prediction = EventTiming.POSSIBLE_WITH_EFFORT
            reasoning.append(
                f"Mixed dasha influences during ages {start_age}-{end_age}."
            )
            if worst_score and worst_score.period.lord in ["Saturn", "Rahu", "Ketu"]:
                reasoning.append(f"{worst_score.period.lord} period may create delays but not denial.")
            if best_score:
                reasoning.append(f"Focus efforts during {best_score.period.lord} sub-period.")

        else:
            prediction = EventTiming.DELAYED
            reasoning.append(
                f"Challenging dasha periods during natural {event} age range ({start_age}-{end_age})."
            )

            # Explain why
            if worst_score:
                lord = worst_score.period.lord
                if lord == "Saturn":
                    reasoning.append("Saturn dasha characteristically delays but gives lasting results.")
                elif lord == "Ketu":
                    reasoning.append("Ketu dasha creates detachment from worldly events.")
                elif lord == "Rahu":
                    reasoning.append("Rahu dasha may bring unconventional circumstances.")

            # Find next favorable
            next_fav = self.find_next_favorable_period(event, end_age)
            if next_fav:
                reasoning.append(
                    f"Next favorable: {next_fav['period_string']} starting age {next_fav['start_age']:.0f} ({next_fav['year']})"
                )

        # Suggest better timing if needed
        suggested_age = None
        best_sub_period = None
        next_favorable_dict = None

        if prediction != EventTiming.ON_TIME:
            next_favorable_dict = self.find_next_favorable_period(event, start_age)
            if next_favorable_dict:
                suggested_age = (
                    int(next_favorable_dict['start_age']),
                    int(min(next_favorable_dict['end_age'], next_favorable_dict['start_age'] + 5))
                )
                best_sub_period = next_favorable_dict['period_string']

        return EventAnalysis(
            event_type=event,
            natural_age_range=natural_age_range,
            periods_in_range=periods_in_range,
            favorability_scores=favorability_scores,
            prediction=prediction,
            overall_favorability=avg_score,
            reasoning=reasoning,
            suggested_age_range=suggested_age,
            next_favorable_period=next_favorable_dict,
            best_sub_period=best_sub_period
        )

    def find_next_favorable_period(
        self,
        event: str,
        after_age: float
    ) -> Optional[Dict]:
        """
        Find the next favorable dasha period for an event after a given age.

        Scans forward through mahadashas and antardashas to find
        a period with favorability >= 0.60.

        Args:
            event: Event type
            after_age: Age to start searching from

        Returns:
            Dict with period info and start date, or None if not found
        """
        favorability_threshold = 0.60
        max_search_years = 40  # Don't search beyond 40 years ahead

        # Find starting mahadasha
        start_md_idx = 0
        for i, md in enumerate(self.timeline.mahadashas):
            if md.end_age > after_age:
                start_md_idx = i
                break

        # Search through mahadashas
        for md in self.timeline.mahadashas[start_md_idx:]:
            if md.start_age > after_age + max_search_years:
                break

            # Get all antardashas in this mahadasha
            antardashas = self._get_all_antardashas_in_mahadasha(md)

            for ad in antardashas:
                # Skip if antardasha ends before target age
                if ad.end_age <= after_age:
                    continue

                # Score this combination
                md_score = self.assess_favorability(md, event)
                ad_score = self.assess_favorability(ad, event)
                combined = (md_score.total_score * 0.6) + (ad_score.total_score * 0.4)

                if combined >= favorability_threshold:
                    # Found favorable period
                    start_age = max(after_age, ad.start_age)
                    start_date = self.birth_date + timedelta(days=start_age * 365.25)

                    return {
                        "lord": md.lord,
                        "sub_lord": ad.lord,
                        "start_age": start_age,
                        "end_age": ad.end_age,
                        "year": start_date.year,
                        "favorability": combined,
                        "period_string": f"{md.lord}-{ad.lord}",
                        "start_date": start_date.isoformat(),
                        "assessment": "favorable" if combined >= 0.7 else "moderately_favorable"
                    }

        return None

    def get_full_dasha_table(self) -> Dict:
        """Export complete lifetime dasha table — all MD/AD periods with dates.
        Suitable for display, export, PDF, or sharing with other astrologers."""
        today = date.today()
        current_age = (today - self.birth_date).days / 365.25

        table = {
            "birth_date": self.birth_date.isoformat(),
            "lagna": self.lagna,
            "birth_nakshatra": self.timeline.birth_nakshatra if hasattr(self.timeline, 'birth_nakshatra') else "",
            "current_age": round(current_age, 1),
            "yogakarakas": list(self.yogakarakas),
            "mahadashas": [],
        }

        for md in self.timeline.mahadashas:
            md_entry = {
                "lord": md.lord,
                "start_date": md.start_date.isoformat(),
                "end_date": md.end_date.isoformat(),
                "start_age": round(md.start_age, 1),
                "end_age": round(md.end_age, 1),
                "years": round(md.years, 1),
                "houses_ruled": md.houses_ruled,
                "is_yogakaraka": md.is_yogakaraka,
                "dignity": md.dignity or "",
                "is_current": md.start_age <= current_age < md.end_age,
                "antardashas": [],
            }

            # Compute antardashas for this mahadasha
            try:
                antardashas = self._compute_antardashas_for(md)
                for ad in antardashas:
                    ad_entry = {
                        "lord": ad.lord,
                        "start_date": ad.start_date.isoformat(),
                        "end_date": ad.end_date.isoformat(),
                        "start_age": round(ad.start_age, 1),
                        "end_age": round(ad.end_age, 1),
                        "months": round(ad.years * 12, 1),
                        "is_current": ad.start_age <= current_age < ad.end_age,
                    }
                    md_entry["antardashas"].append(ad_entry)
            except Exception:
                pass  # Some MDs may not have AD computation

            table["mahadashas"].append(md_entry)

        return table

    def _compute_antardashas_for(self, mahadasha) -> list:
        """Compute all 9 antardashas within a mahadasha."""
        antardashas = []
        md_lord = mahadasha.lord
        md_years = mahadasha.years
        md_lord_idx = DASHA_LORDS.index(md_lord)

        accumulated = 0.0
        for i in range(9):
            ad_idx = (md_lord_idx + i) % 9
            ad_lord = DASHA_LORDS[ad_idx]
            ad_years = md_years * DASHA_YEARS[ad_idx] / 120.0

            ad_start_date = mahadasha.start_date + timedelta(days=accumulated * 365.25)
            ad_end_date = ad_start_date + timedelta(days=ad_years * 365.25)

            antardashas.append(DashaPeriod(
                lord=ad_lord,
                level="antardasha",
                start_date=ad_start_date,
                end_date=ad_end_date,
                start_age=mahadasha.start_age + accumulated,
                end_age=mahadasha.start_age + accumulated + ad_years,
                years=ad_years,
                house_position=self._get_planet_house(ad_lord),
                houses_ruled=self._get_houses_ruled_by(ad_lord),
                dignity=self._get_planet_dignity(ad_lord),
                is_yogakaraka=ad_lord in self.yogakarakas,
                is_natural_benefic=ad_lord in NATURAL_BENEFICS,
            ))
            accumulated += ad_years

        return antardashas

    def get_current_period_analysis(self) -> Dict:
        """Get analysis of current dasha period."""
        today = date.today()
        current_age = (today - self.birth_date).days / 365.25

        dasha_info = self.get_dasha_at_age(current_age)
        if not dasha_info:
            return {}

        md = dasha_info["mahadasha"]
        ad = dasha_info["antardasha"]
        pad = dasha_info["pratyantardasha"]

        return {
            "current_age": round(current_age, 1),
            "full_period": dasha_info["full_period"],
            "mahadasha": {
                "lord": md.lord,
                "started": md.start_date.isoformat(),
                "ends": md.end_date.isoformat(),
                "years_remaining": round(md.end_age - current_age, 1),
                "is_yogakaraka": md.is_yogakaraka,
                "houses_ruled": md.houses_ruled,
            },
            "antardasha": {
                "lord": ad.lord,
                "started": ad.start_date.isoformat(),
                "ends": ad.end_date.isoformat(),
                "months_remaining": round((ad.end_age - current_age) * 12, 0),
            },
            "pratyantardasha": {
                "lord": pad.lord,
                "started": pad.start_date.isoformat(),
                "ends": pad.end_date.isoformat(),
                "days_remaining": round((pad.end_age - current_age) * 365.25, 0),
            }
        }


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def get_dasha_life_mapper(chart_data: Dict, dob_str: str) -> DashaLifeMapper:
    """Create DashaLifeMapper from chart data and DOB string."""
    # Parse DOB
    try:
        dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
    except ValueError:
        try:
            dob = datetime.strptime(dob_str, "%d-%m-%Y").date()
        except ValueError:
            dob = date.today() - timedelta(days=35*365)  # Default 35 years ago

    return DashaLifeMapper(chart_data, dob)
