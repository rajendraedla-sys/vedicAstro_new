"""
Retrospective Validation Engine
===============================

Validates past life events against chart and dasha periods.

This engine:
1. Takes user-reported past events (marriage at 28, job at 22, etc.)
2. Looks up what dasha was running at that age
3. Checks if the dasha aligns with classical rules for that event
4. Updates confidence scores based on matches/mismatches
5. Tracks rule accuracy over time

Usage:
    engine = RetrospectiveValidationEngine(chart_data, dasha_timeline)
    result = engine.validate_event("marriage", event_date, "Got married")
    summary = engine.get_validation_summary()
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import date, datetime, timedelta
import json
import logging

from backend.retrospective_scoring import (
    EventCategory,
    ValidationStrength,
    EVENT_VALIDATION_WEIGHTS,
    DASHA_MATCH_SCORES,
    CONFIDENCE_ADJUSTMENTS,
    EventValidation,
    ValidationSummary,
    calculate_dasha_match_score,
    calculate_confidence_adjustment,
    validate_event_against_chart,
    get_validation_summary,
    get_event_weight,
    get_event_houses,
    get_event_karakas
)

logger = logging.getLogger(__name__)


# =============================================================================
# DASHA TIMELINE HELPERS
# =============================================================================

DASHA_LORDS = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = [7, 20, 6, 10, 7, 18, 16, 19, 17]  # Total = 120 years

SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class DashaPeriod:
    """A specific dasha period"""
    mahadasha: str
    antardasha: str
    pratyantardasha: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    start_age: float = 0.0
    end_age: float = 0.0


@dataclass
class ValidatedEvent:
    """An event that has been validated"""
    event_id: str
    event_category: str
    event_date: date
    age_at_event: float
    description: str

    # Dasha context
    dasha_period: DashaPeriod

    # Validation results
    validation: EventValidation

    # Rule impacts
    rules_validated: List[str] = field(default_factory=list)
    rules_contradicted: List[str] = field(default_factory=list)

    # Created
    validated_at: datetime = field(default_factory=datetime.now)


@dataclass
class RuleAccuracyUpdate:
    """Update to a rule's accuracy based on validation"""
    rule_hash: str
    rule_type: str
    event_category: str

    # Before/after
    pre_confidence: float
    post_confidence: float
    confidence_delta: float

    # Match details
    was_match: bool
    match_strength: str

    # Supporting data
    event_id: str
    validation_details: str


# =============================================================================
# RETROSPECTIVE VALIDATION ENGINE
# =============================================================================

class RetrospectiveValidationEngine:
    """
    Engine for validating past life events against astrological chart.

    Validates user-reported events, tracks rule accuracy, and updates
    confidence scores based on how well predictions match actual events.
    """

    def __init__(
        self,
        chart_data: Dict,
        dob: date,
        rules_data: Optional[List[Dict]] = None
    ):
        """
        Initialize with chart data and birth date.

        Args:
            chart_data: Dict containing planets, lagna, houses
            dob: Date of birth for age calculations
            rules_data: Optional list of rules to track (from refined_rules_llm.json)
        """
        self.chart_data = chart_data
        self.dob = dob
        self.rules_data = rules_data or []

        self.planets = chart_data.get("planets", {})
        self.lagna = chart_data.get("lagna", "")

        # Get Moon nakshatra for dasha calculation
        moon_data = self.planets.get("Moon", {})
        self.moon_nakshatra = moon_data.get("nakshatra", "") if isinstance(moon_data, dict) else ""

        # Build dasha timeline
        self.dasha_timeline = self._build_dasha_timeline()

        # Track validations
        self.validated_events: List[ValidatedEvent] = []
        self.rule_accuracy_updates: Dict[str, RuleAccuracyUpdate] = {}

        # House lords
        self.house_lords = self._calculate_house_lords()

    def _calculate_house_lords(self) -> Dict[int, str]:
        """Calculate lords for each house based on lagna."""
        SIGN_ORDER = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                      "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

        house_lords = {}
        if self.lagna in SIGN_ORDER:
            lagna_index = SIGN_ORDER.index(self.lagna)
            for house in range(1, 13):
                sign_index = (lagna_index + house - 1) % 12
                sign = SIGN_ORDER[sign_index]
                house_lords[house] = SIGN_LORDS.get(sign, "")

        return house_lords

    def _build_dasha_timeline(self) -> List[DashaPeriod]:
        """
        Build simplified Mahadasha timeline from birth.

        In production, this would use DashaLifeMapper for full MD-AD-PAD timeline.
        """
        timeline = []

        # Get starting dasha lord from Moon nakshatra
        nakshatra_to_lord = {
            "Ashwini": "Ketu", "Magha": "Ketu", "Mula": "Ketu",
            "Bharani": "Venus", "Purva Phalguni": "Venus", "Purva Ashadha": "Venus",
            "Krittika": "Sun", "Uttara Phalguni": "Sun", "Uttara Ashadha": "Sun",
            "Rohini": "Moon", "Hasta": "Moon", "Shravana": "Moon",
            "Mrigashira": "Mars", "Chitra": "Mars", "Dhanishta": "Mars",
            "Ardra": "Rahu", "Swati": "Rahu", "Shatabhisha": "Rahu",
            "Punarvasu": "Jupiter", "Vishakha": "Jupiter", "Purva Bhadrapada": "Jupiter",
            "Pushya": "Saturn", "Anuradha": "Saturn", "Uttara Bhadrapada": "Saturn",
            "Ashlesha": "Mercury", "Jyeshtha": "Mercury", "Revati": "Mercury"
        }

        starting_lord = nakshatra_to_lord.get(self.moon_nakshatra, "Ketu")
        start_index = DASHA_LORDS.index(starting_lord)

        current_age = 0.0

        # Build 120 years of dashas (will cover full life)
        for cycle in range(2):  # Two complete cycles = 240 years
            for i in range(9):
                lord_index = (start_index + i) % 9
                lord = DASHA_LORDS[lord_index]
                years = DASHA_YEARS[lord_index]

                period = DashaPeriod(
                    mahadasha=lord,
                    antardasha="",  # Simplified - full version would include AD
                    start_age=current_age,
                    end_age=current_age + years
                )
                timeline.append(period)
                current_age += years

                if current_age > 120:  # Stop at 120 years
                    break

        return timeline

    def get_dasha_at_age(self, age: float) -> DashaPeriod:
        """
        Get the dasha period running at a specific age.

        Args:
            age: Age in years (can be decimal)

        Returns:
            DashaPeriod active at that age
        """
        for period in self.dasha_timeline:
            if period.start_age <= age < period.end_age:
                # For AD, we'll use a simplified calculation
                # Full version would use DashaLifeMapper
                md_lord = period.mahadasha
                md_years = DASHA_YEARS[DASHA_LORDS.index(md_lord)]
                age_into_md = age - period.start_age

                # Calculate which AD we're in
                ad_index = 0
                ad_cumulative = 0.0
                md_index = DASHA_LORDS.index(md_lord)

                for i in range(9):
                    ad_lord_index = (md_index + i) % 9
                    ad_lord = DASHA_LORDS[ad_lord_index]
                    ad_years = (DASHA_YEARS[ad_lord_index] * md_years) / 120

                    if ad_cumulative + ad_years > age_into_md:
                        return DashaPeriod(
                            mahadasha=md_lord,
                            antardasha=ad_lord,
                            start_age=period.start_age + ad_cumulative,
                            end_age=period.start_age + ad_cumulative + ad_years
                        )
                    ad_cumulative += ad_years
                    ad_index += 1

                # Fallback
                return DashaPeriod(
                    mahadasha=md_lord,
                    antardasha=md_lord,
                    start_age=period.start_age,
                    end_age=period.end_age
                )

        # Default if not found
        return DashaPeriod(mahadasha="Unknown", antardasha="Unknown")

    def validate_event(
        self,
        event_category: str,
        event_date: Optional[date] = None,
        event_year: Optional[int] = None,
        age_at_event: Optional[float] = None,
        description: str = ""
    ) -> ValidatedEvent:
        """
        Validate a past life event against chart and dasha.

        Must provide either event_date, event_year, or age_at_event.

        Args:
            event_category: Type of event (marriage, career_start, etc.)
            event_date: Exact date of event
            event_year: Year of event (if exact date unknown)
            age_at_event: Age when event occurred
            description: Description of the event

        Returns:
            ValidatedEvent with full validation results
        """
        # Calculate age at event
        if age_at_event is None:
            if event_date:
                age_at_event = (event_date - self.dob).days / 365.25
            elif event_year:
                age_at_event = event_year - self.dob.year + 0.5  # Approximate mid-year
            else:
                raise ValueError("Must provide event_date, event_year, or age_at_event")

        if event_date is None:
            if event_year:
                event_date = date(event_year, 6, 15)  # Approximate mid-year
            else:
                event_date = self.dob + timedelta(days=int(age_at_event * 365.25))

        # Get dasha at event time
        dasha_period = self.get_dasha_at_age(age_at_event)

        # Get event configuration
        event_config = EVENT_VALIDATION_WEIGHTS.get(event_category, {
            "base_weight": 0.5,
            "validation_houses": [],
            "primary_karakas": [],
            "dasha_match_bonus": 0.10,
            "dasha_mismatch_penalty": -0.05
        })

        # Calculate match score
        score, strength, details = self._calculate_match(
            event_category,
            dasha_period,
            event_config
        )

        # Determine confidence adjustment
        if strength in [ValidationStrength.PERFECT, ValidationStrength.STRONG]:
            conf_adj = event_config.get("dasha_match_bonus", 0.10)
        elif strength == ValidationStrength.MISMATCH:
            conf_adj = event_config.get("dasha_mismatch_penalty", -0.05)
        else:
            conf_adj = 0.0

        # Create validation result
        validation = EventValidation(
            event_category=event_category,
            event_date=event_date,
            age_at_event=round(age_at_event, 1),
            event_description=description,
            mahadasha=dasha_period.mahadasha,
            antardasha=dasha_period.antardasha,
            pratyantardasha=dasha_period.pratyantardasha,
            match_strength=strength,
            match_score=round(score, 3),
            confidence_adjustment=round(conf_adj, 3),
            validated_rules=[],
            contradicted_rules=[],
            match_details=details,
            house_activations=event_config.get("validation_houses", []),
            karaka_involvement=[k for k in event_config.get("primary_karakas", [])
                              if k in [dasha_period.mahadasha, dasha_period.antardasha]]
        )

        # Find validated/contradicted rules
        rules_validated, rules_contradicted = self._find_affected_rules(
            event_category, dasha_period, strength
        )
        validation.validated_rules = rules_validated
        validation.contradicted_rules = rules_contradicted

        # Create validated event
        event_id = f"{event_category}_{int(age_at_event)}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        validated_event = ValidatedEvent(
            event_id=event_id,
            event_category=event_category,
            event_date=event_date,
            age_at_event=round(age_at_event, 1),
            description=description,
            dasha_period=dasha_period,
            validation=validation,
            rules_validated=rules_validated,
            rules_contradicted=rules_contradicted
        )

        # Track this validation
        self.validated_events.append(validated_event)

        # Update rule accuracy
        self._update_rule_accuracy(validated_event)

        return validated_event

    def _calculate_match(
        self,
        event_category: str,
        dasha_period: DashaPeriod,
        event_config: Dict
    ) -> Tuple[float, ValidationStrength, str]:
        """Calculate how well the dasha matches the event."""
        md = dasha_period.mahadasha
        ad = dasha_period.antardasha

        validation_houses = event_config.get("validation_houses", [])
        primary_karakas = event_config.get("primary_karakas", [])

        score = 0.0
        details = []

        # Check if MD is a karaka
        if md in primary_karakas:
            score += DASHA_MATCH_SCORES.get("karaka_md_match", 0.75)
            details.append(f"MD {md} is primary karaka for {event_category}")

        # Check if AD is a karaka
        if ad in primary_karakas:
            score += DASHA_MATCH_SCORES.get("karaka_ad_match", 0.50)
            details.append(f"AD {ad} is karaka")

        # Check if MD is house lord
        for house in validation_houses:
            lord = self.house_lords.get(house, "")
            if md == lord:
                score += DASHA_MATCH_SCORES.get("house_lord_md_match", 0.70)
                details.append(f"MD {md} is {house}th lord")
            if ad == lord:
                score += DASHA_MATCH_SCORES.get("house_lord_ad_match", 0.45)
                details.append(f"AD {ad} is {house}th lord")

        # Normalize score
        score = min(1.0, max(-0.5, score))

        # Determine strength
        if score >= 0.9:
            strength = ValidationStrength.PERFECT
        elif score >= 0.7:
            strength = ValidationStrength.STRONG
        elif score >= 0.4:
            strength = ValidationStrength.MODERATE
        elif score >= 0.2:
            strength = ValidationStrength.WEAK
        elif score < 0:
            strength = ValidationStrength.MISMATCH
        else:
            strength = ValidationStrength.WEAK

        return score, strength, "; ".join(details) if details else "No specific match found"

    def _find_affected_rules(
        self,
        event_category: str,
        dasha_period: DashaPeriod,
        strength: ValidationStrength
    ) -> Tuple[List[str], List[str]]:
        """Find rules that are validated or contradicted by this event."""
        validated = []
        contradicted = []

        if not self.rules_data:
            return validated, contradicted

        md = dasha_period.mahadasha
        ad = dasha_period.antardasha

        for rule in self.rules_data:
            rule_hash = rule.get("rule_hash", "")
            rule_domain = rule.get("domain", "")
            rule_planets = rule.get("condition", {}).get("planets", [])

            # Check if rule is relevant to this event category
            if rule_domain != event_category and rule_domain != "general":
                continue

            # Check if dasha planets are in rule
            if md in rule_planets or ad in rule_planets:
                if strength in [ValidationStrength.PERFECT, ValidationStrength.STRONG]:
                    validated.append(rule_hash)
                elif strength == ValidationStrength.MISMATCH:
                    contradicted.append(rule_hash)

        return validated[:5], contradicted[:5]  # Limit to top 5 each

    def _update_rule_accuracy(self, validated_event: ValidatedEvent):
        """Update accuracy tracking for affected rules."""
        for rule_hash in validated_event.rules_validated:
            if rule_hash not in self.rule_accuracy_updates:
                self.rule_accuracy_updates[rule_hash] = RuleAccuracyUpdate(
                    rule_hash=rule_hash,
                    rule_type="",
                    event_category=validated_event.event_category,
                    pre_confidence=0.7,  # Base
                    post_confidence=0.7,
                    confidence_delta=0.0,
                    was_match=True,
                    match_strength=validated_event.validation.match_strength.value,
                    event_id=validated_event.event_id,
                    validation_details=""
                )

            update = self.rule_accuracy_updates[rule_hash]
            bonus = validated_event.validation.confidence_adjustment
            update.confidence_delta += bonus
            update.post_confidence = min(0.99, update.pre_confidence + update.confidence_delta)

        for rule_hash in validated_event.rules_contradicted:
            if rule_hash not in self.rule_accuracy_updates:
                self.rule_accuracy_updates[rule_hash] = RuleAccuracyUpdate(
                    rule_hash=rule_hash,
                    rule_type="",
                    event_category=validated_event.event_category,
                    pre_confidence=0.7,
                    post_confidence=0.7,
                    confidence_delta=0.0,
                    was_match=False,
                    match_strength=validated_event.validation.match_strength.value,
                    event_id=validated_event.event_id,
                    validation_details=""
                )

            update = self.rule_accuracy_updates[rule_hash]
            penalty = -abs(validated_event.validation.confidence_adjustment)
            update.confidence_delta += penalty
            update.post_confidence = max(0.1, update.pre_confidence + update.confidence_delta)

    def get_validation_summary(self) -> Dict:
        """Get summary of all validations."""
        if not self.validated_events:
            return {
                "total_events": 0,
                "validated": 0,
                "contradicted": 0,
                "inconclusive": 0,
                "average_score": 0.0,
                "confidence_adjustment": 0.0
            }

        validated = sum(1 for e in self.validated_events
                       if e.validation.match_strength in [ValidationStrength.PERFECT, ValidationStrength.STRONG])
        contradicted = sum(1 for e in self.validated_events
                          if e.validation.match_strength == ValidationStrength.MISMATCH)
        inconclusive = len(self.validated_events) - validated - contradicted

        avg_score = sum(e.validation.match_score for e in self.validated_events) / len(self.validated_events)
        total_conf_adj = sum(e.validation.confidence_adjustment for e in self.validated_events)

        return {
            "total_events": len(self.validated_events),
            "validated": validated,
            "contradicted": contradicted,
            "inconclusive": inconclusive,
            "average_score": round(avg_score, 3),
            "confidence_adjustment": round(total_conf_adj, 3),
            "events": [
                {
                    "category": e.event_category,
                    "age": e.age_at_event,
                    "dasha": f"{e.dasha_period.mahadasha}-{e.dasha_period.antardasha}",
                    "strength": e.validation.match_strength.value,
                    "score": e.validation.match_score,
                    "details": e.validation.match_details
                }
                for e in self.validated_events
            ],
            "rule_updates": {
                rule_hash: {
                    "confidence_delta": update.confidence_delta,
                    "new_confidence": update.post_confidence,
                    "was_match": update.was_match
                }
                for rule_hash, update in self.rule_accuracy_updates.items()
            }
        }

    def validate_multiple_events(self, events: List[Dict]) -> List[ValidatedEvent]:
        """
        Validate multiple events at once.

        Args:
            events: List of dicts with keys: category, event_date/event_year/age, description

        Returns:
            List of ValidatedEvent results
        """
        results = []
        for event in events:
            try:
                result = self.validate_event(
                    event_category=event.get("category", ""),
                    event_date=event.get("event_date"),
                    event_year=event.get("event_year"),
                    age_at_event=event.get("age"),
                    description=event.get("description", "")
                )
                results.append(result)
            except Exception as e:
                logger.error(f"Error validating event {event}: {e}")

        return results

    def export_validated_events(self) -> List[Dict]:
        """Export validated events as list of dicts for database storage."""
        return [
            {
                "event_id": e.event_id,
                "event_category": e.event_category,
                "event_date": e.event_date.isoformat() if e.event_date else None,
                "age_at_event": e.age_at_event,
                "description": e.description,
                "dasha_mahadasha": e.dasha_period.mahadasha,
                "dasha_antardasha": e.dasha_period.antardasha,
                "dasha_pratyantardasha": e.dasha_period.pratyantardasha,
                "validation_status": "validated" if e.validation.match_strength in
                                   [ValidationStrength.PERFECT, ValidationStrength.STRONG] else
                                   "contradicted" if e.validation.match_strength == ValidationStrength.MISMATCH else
                                   "inconclusive",
                "match_strength": e.validation.match_strength.value,
                "match_score": e.validation.match_score,
                "confidence_adjustment": e.validation.confidence_adjustment,
                "houses_activated": e.validation.house_activations,
                "planets_involved": [e.dasha_period.mahadasha, e.dasha_period.antardasha],
                "validated_rules": e.rules_validated,
                "contradicted_rules": e.rules_contradicted,
                "validated_at": e.validated_at.isoformat()
            }
            for e in self.validated_events
        ]


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def validate_event_for_chart(
    chart_data: Dict,
    dob: date,
    event_category: str,
    age_at_event: float,
    description: str = ""
) -> Dict:
    """
    Quick validation of a single event.

    Args:
        chart_data: Chart data
        dob: Date of birth
        event_category: Type of event
        age_at_event: Age when event occurred
        description: Event description

    Returns:
        Dict with validation results
    """
    engine = RetrospectiveValidationEngine(chart_data, dob)
    result = engine.validate_event(
        event_category=event_category,
        age_at_event=age_at_event,
        description=description
    )

    return {
        "event_category": result.event_category,
        "age": result.age_at_event,
        "dasha": f"{result.dasha_period.mahadasha}-{result.dasha_period.antardasha}",
        "match_strength": result.validation.match_strength.value,
        "match_score": result.validation.match_score,
        "confidence_adjustment": result.validation.confidence_adjustment,
        "details": result.validation.match_details
    }


def get_dasha_at_age_for_chart(
    chart_data: Dict,
    dob: date,
    age: float
) -> Dict:
    """
    Get dasha running at a specific age.

    Args:
        chart_data: Chart data
        dob: Date of birth
        age: Age to check

    Returns:
        Dict with dasha info
    """
    engine = RetrospectiveValidationEngine(chart_data, dob)
    period = engine.get_dasha_at_age(age)

    return {
        "mahadasha": period.mahadasha,
        "antardasha": period.antardasha,
        "start_age": period.start_age,
        "end_age": period.end_age
    }
