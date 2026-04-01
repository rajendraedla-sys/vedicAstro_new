"""
Name Correlation Engine
=======================

High-level engine for analyzing name-chart correlations.

Integrates:
- vedic_name_rules.py: Rashi-Nakshatra-Syllable mapping
- nadi_name_rules.py: Name destiny predictions

Features:
1. Analyze native's name against Moon nakshatra
2. Analyze family names against relevant house nakshatras
3. Generate comprehensive name correlation reports
4. Calculate confidence adjustments based on matches

Usage:
    engine = NameCorrelationEngine(chart_data)
    result = engine.analyze_complete(
        native_name="Rahul",
        father_name="Suresh",
        mother_name="Lakshmi"
    )
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import logging

from backend.vedic_name_rules import (
    RASHI_NAKSHATRA_MAPPING,
    NAKSHATRA_PADA_SYLLABLES,
    validate_name_rashi_alignment,
    validate_name_nakshatra_alignment,
    analyze_name_complete as vedic_analyze_name,
    analyze_family_name_correlation as vedic_family_analysis
)

from backend.nadi_name_rules import (
    NAKSHATRA_DESTINY_INDICATORS,
    NAME_MISMATCH_EFFECTS,
    FAMILY_NAME_RULES,
    SYLLABLE_DESTINY_PREDICTIONS,
    check_name_destiny_alignment,
    analyze_family_names,
    get_name_prediction_summary,
    get_syllable_from_name,
    find_nakshatra_for_syllable,
    get_element_for_syllable
)

logger = logging.getLogger(__name__)


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class NativeNameAnalysis:
    """Complete analysis of native's name"""
    name: str
    first_syllable: str

    # Chart context
    moon_nakshatra: str
    moon_rashi: str
    moon_pada: int

    # Match status
    matches_nakshatra: bool
    matches_rashi: bool
    match_type: str  # perfect_match, partial_match, no_match, enemy_lord
    match_pada: Optional[int] = None

    # Name element
    syllable_element: str = ""
    syllable_nakshatra: Optional[str] = None

    # Destiny indicators
    destiny_themes: List[str] = field(default_factory=list)
    positive_traits: List[str] = field(default_factory=list)
    challenges: List[str] = field(default_factory=list)
    career_indications: List[str] = field(default_factory=list)
    life_events: List[str] = field(default_factory=list)

    # Relationship & health
    relationship_style: str = ""
    health_focus: str = ""
    spiritual_path: str = ""

    # Mismatch effects
    mismatch_effects: List[str] = field(default_factory=list)
    remedial_measures: List[str] = field(default_factory=list)

    # Scores
    alignment_score: float = 0.0
    confidence_adjustment: float = 0.0


@dataclass
class FamilyMemberAnalysis:
    """Analysis of a family member's name correlation"""
    relation: str
    name: str
    first_syllable: str

    # Expected correlation
    relevant_house: int
    house_nakshatra: Optional[str] = None
    house_nakshatra_syllables: List[str] = field(default_factory=list)

    # Match
    matches: bool = False
    match_effects: List[str] = field(default_factory=list)

    # Impact
    analysis_weight: float = 0.0


@dataclass
class NameCorrelationReport:
    """Complete name correlation report"""
    # Native analysis
    native_analysis: Optional[NativeNameAnalysis] = None

    # Family analysis
    family_analysis: Dict[str, FamilyMemberAnalysis] = field(default_factory=dict)

    # Overall scores
    native_alignment_score: float = 0.0
    family_alignment_score: float = 0.0
    overall_alignment_score: float = 0.0
    total_confidence_adjustment: float = 0.0

    # Summary
    key_findings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


# =============================================================================
# NAME CORRELATION ENGINE
# =============================================================================

class NameCorrelationEngine:
    """
    Engine for comprehensive name-chart correlation analysis.

    Combines Vedic syllable rules with Nadi destiny predictions.
    """

    def __init__(self, chart_data: Dict):
        """
        Initialize with chart data.

        Args:
            chart_data: Dict containing planets, lagna, moon_sign, moon_nakshatra
        """
        self.chart_data = chart_data
        self.planets = chart_data.get("planets", {})
        self.lagna = chart_data.get("lagna", "")

        # Extract Moon data
        moon_data = self.planets.get("Moon", {})
        if isinstance(moon_data, dict):
            self.moon_sign = moon_data.get("sign", chart_data.get("moon_sign", ""))
            self.moon_nakshatra = moon_data.get("nakshatra", chart_data.get("moon_nakshatra", ""))
            self.moon_house = moon_data.get("house", 0)
        else:
            self.moon_sign = chart_data.get("moon_sign", "")
            self.moon_nakshatra = chart_data.get("moon_nakshatra", "")
            self.moon_house = 0

        # Calculate Moon pada (would need degree for exact)
        self.moon_pada = self._estimate_moon_pada()

    def _estimate_moon_pada(self) -> int:
        """Estimate Moon pada from available data."""
        # Default to pada 1 if we can't calculate
        # In real implementation, would use Moon's degree
        return 1

    def _get_nakshatra_at_house(self, house: int) -> Optional[str]:
        """Get the nakshatra of the planet in a specific house."""
        for planet, data in self.planets.items():
            if isinstance(data, dict) and data.get("house") == house:
                return data.get("nakshatra")

        # If no planet in house, check house lord's nakshatra
        house_lord = self._get_house_lord(house)
        if house_lord and house_lord in self.planets:
            lord_data = self.planets[house_lord]
            if isinstance(lord_data, dict):
                return lord_data.get("nakshatra")

        return None

    def _get_house_lord(self, house: int) -> Optional[str]:
        """Get the lord of a house based on lagna."""
        SIGN_LORDS = {
            "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
            "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
            "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
        }
        SIGN_ORDER = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                      "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

        if self.lagna not in SIGN_ORDER:
            return None

        lagna_index = SIGN_ORDER.index(self.lagna)
        house_sign_index = (lagna_index + house - 1) % 12
        house_sign = SIGN_ORDER[house_sign_index]
        return SIGN_LORDS.get(house_sign)

    def analyze_native_name(self, name: str) -> NativeNameAnalysis:
        """
        Analyze native's name against Moon nakshatra.

        Args:
            name: Native's name

        Returns:
            NativeNameAnalysis with complete correlation data
        """
        if not name:
            return NativeNameAnalysis(
                name="",
                first_syllable="",
                moon_nakshatra=self.moon_nakshatra,
                moon_rashi=self.moon_sign,
                moon_pada=self.moon_pada,
                matches_nakshatra=False,
                matches_rashi=False,
                match_type="no_match"
            )

        syllable = get_syllable_from_name(name)
        syllable_info = find_nakshatra_for_syllable(syllable)
        syllable_element = get_element_for_syllable(syllable)

        # Check nakshatra match
        matches_nakshatra = False
        matches_rashi = False
        match_type = "no_match"
        match_pada = None
        syllable_nakshatra = None

        if syllable_info:
            syllable_nakshatra, syllable_pada = syllable_info

            # Check for nakshatra match
            if syllable_nakshatra.lower() == self.moon_nakshatra.lower():
                matches_nakshatra = True
                match_pada = syllable_pada
                match_type = "perfect_match"
            else:
                # Check if same rashi at least
                matches_rashi = self._check_same_rashi(syllable_nakshatra)
                if matches_rashi:
                    match_type = "partial_match"

        # Get nakshatra destiny info
        nakshatra_info = NAKSHATRA_DESTINY_INDICATORS.get(self.moon_nakshatra, {})

        # Get mismatch effects
        mismatch_data = NAME_MISMATCH_EFFECTS.get(match_type, {})

        # Get element-based predictions
        element_predictions = None
        for group, data in SYLLABLE_DESTINY_PREDICTIONS.items():
            if data["element"] == syllable_element:
                element_predictions = data
                break

        # Build destiny themes
        destiny_themes = []
        if nakshatra_info.get("destiny_theme"):
            destiny_themes.append(nakshatra_info["destiny_theme"])
        if element_predictions:
            destiny_themes.append(element_predictions.get("general_destiny", ""))

        # Career indications
        career_indications = nakshatra_info.get("career_indications", [])
        if element_predictions:
            career_indications.extend(element_predictions.get("career_themes", []))

        # Calculate alignment score
        if match_type == "perfect_match":
            alignment_score = 0.95
        elif match_type == "partial_match":
            alignment_score = 0.75
        elif match_type == "enemy_lord":
            alignment_score = 0.45
        else:
            alignment_score = 0.55

        return NativeNameAnalysis(
            name=name,
            first_syllable=syllable,
            moon_nakshatra=self.moon_nakshatra,
            moon_rashi=self.moon_sign,
            moon_pada=self.moon_pada,
            matches_nakshatra=matches_nakshatra,
            matches_rashi=matches_rashi,
            match_type=match_type,
            match_pada=match_pada,
            syllable_element=syllable_element,
            syllable_nakshatra=syllable_nakshatra,
            destiny_themes=list(set(destiny_themes)),
            positive_traits=nakshatra_info.get("positive_traits", []),
            challenges=nakshatra_info.get("challenges", []),
            career_indications=list(set(career_indications))[:8],
            life_events=nakshatra_info.get("life_events", []),
            relationship_style=element_predictions.get("relationship_style", "") if element_predictions else "",
            health_focus=element_predictions.get("health_focus", "") if element_predictions else "",
            spiritual_path=element_predictions.get("spiritual_path", "") if element_predictions else "",
            mismatch_effects=mismatch_data.get("effects", []),
            remedial_measures=mismatch_data.get("remedial_measures", []),
            alignment_score=alignment_score,
            confidence_adjustment=mismatch_data.get("confidence_impact", 0.0)
        )

    def _check_same_rashi(self, nakshatra: str) -> bool:
        """Check if a nakshatra falls in the same rashi as Moon."""
        for rashi, data in RASHI_NAKSHATRA_MAPPING.items():
            if rashi.lower() == self.moon_sign.lower():
                for nak, padas in data["nakshatras"]:
                    if nak.lower() == nakshatra.lower():
                        return True
        return False

    def analyze_family_name(
        self,
        relation: str,
        name: str
    ) -> FamilyMemberAnalysis:
        """
        Analyze a family member's name against relevant house nakshatra.

        Args:
            relation: father, mother, spouse, children, siblings
            name: Family member's name

        Returns:
            FamilyMemberAnalysis with correlation data
        """
        if relation not in FAMILY_NAME_RULES or not name:
            return FamilyMemberAnalysis(
                relation=relation,
                name=name,
                first_syllable="",
                relevant_house=0,
                matches=False
            )

        rule = FAMILY_NAME_RULES[relation]
        house = rule["house"]
        house_nakshatra = self._get_nakshatra_at_house(house)

        syllable = get_syllable_from_name(name)

        # Get expected syllables for house nakshatra
        expected_syllables = []
        if house_nakshatra and house_nakshatra in NAKSHATRA_DESTINY_INDICATORS:
            expected_syllables = NAKSHATRA_DESTINY_INDICATORS[house_nakshatra].get("syllables", [])

        # Check match
        matches = any(
            syl.upper() == syllable.upper() or syl.upper().startswith(syllable.upper())
            for syl in expected_syllables
        )

        # Get effects
        match_effects = rule["match_effects"]["positive" if matches else "mismatch"]

        return FamilyMemberAnalysis(
            relation=relation,
            name=name,
            first_syllable=syllable,
            relevant_house=house,
            house_nakshatra=house_nakshatra,
            house_nakshatra_syllables=expected_syllables,
            matches=matches,
            match_effects=match_effects,
            analysis_weight=rule["analysis_weight"]
        )

    def analyze_family_names(
        self,
        family_names: Dict[str, str]
    ) -> Dict[str, FamilyMemberAnalysis]:
        """
        Analyze multiple family members' names.

        Args:
            family_names: Dict with keys like 'father', 'mother', 'spouse'

        Returns:
            Dict of analysis results per relation
        """
        results = {}
        for relation, name in family_names.items():
            if name:
                results[relation] = self.analyze_family_name(relation, name)
        return results

    def analyze_complete(
        self,
        native_name: str,
        father_name: Optional[str] = None,
        mother_name: Optional[str] = None,
        spouse_name: Optional[str] = None,
        children_names: Optional[List[str]] = None
    ) -> NameCorrelationReport:
        """
        Complete name correlation analysis.

        Args:
            native_name: Native's name
            father_name: Father's name
            mother_name: Mother's name
            spouse_name: Spouse's name
            children_names: List of children's names

        Returns:
            NameCorrelationReport with all analyses
        """
        # Analyze native
        native_analysis = self.analyze_native_name(native_name)

        # Build family names dict
        family_names = {}
        if father_name:
            family_names["father"] = father_name
        if mother_name:
            family_names["mother"] = mother_name
        if spouse_name:
            family_names["spouse"] = spouse_name
        if children_names:
            # Analyze first child only for now
            family_names["children"] = children_names[0] if children_names else None

        # Analyze family
        family_analysis = self.analyze_family_names(family_names)

        # Calculate family alignment score
        family_matches = sum(1 for f in family_analysis.values() if f.matches)
        family_total = len(family_analysis)
        family_alignment = family_matches / family_total if family_total > 0 else 0.0

        # Calculate total confidence adjustment
        total_conf_adj = native_analysis.confidence_adjustment
        for fa in family_analysis.values():
            if fa.matches:
                total_conf_adj += fa.analysis_weight * 0.1  # Small bonus per match

        # Overall alignment
        overall_alignment = (native_analysis.alignment_score * 0.6 +
                          family_alignment * 0.4)

        # Key findings
        key_findings = []
        if native_analysis.matches_nakshatra:
            key_findings.append(f"Name '{native_name}' perfectly matches Moon nakshatra {native_analysis.moon_nakshatra}")
        elif native_analysis.matches_rashi:
            key_findings.append(f"Name '{native_name}' matches Moon rashi {native_analysis.moon_rashi}")
        else:
            key_findings.append(f"Name '{native_name}' does not match Moon nakshatra (element: {native_analysis.syllable_element})")

        for relation, fa in family_analysis.items():
            if fa.matches:
                key_findings.append(f"{relation.title()}'s name matches {fa.relevant_house}th house nakshatra")
            else:
                key_findings.append(f"{relation.title()}'s name differs from {fa.relevant_house}th house nakshatra")

        # Recommendations
        recommendations = native_analysis.remedial_measures.copy()
        if not native_analysis.matches_nakshatra:
            recommendations.append(f"Consider using a nickname starting with nakshatra syllables: {NAKSHATRA_DESTINY_INDICATORS.get(native_analysis.moon_nakshatra, {}).get('syllables', [])}")

        return NameCorrelationReport(
            native_analysis=native_analysis,
            family_analysis=family_analysis,
            native_alignment_score=native_analysis.alignment_score,
            family_alignment_score=family_alignment,
            overall_alignment_score=round(overall_alignment, 2),
            total_confidence_adjustment=round(total_conf_adj, 3),
            key_findings=key_findings,
            recommendations=recommendations[:5]
        )

    def get_report_dict(self, report: NameCorrelationReport) -> Dict:
        """Convert report to dictionary for JSON serialization."""
        result = {
            "native_analysis": None,
            "family_analysis": {},
            "native_alignment_score": report.native_alignment_score,
            "family_alignment_score": report.family_alignment_score,
            "overall_alignment_score": report.overall_alignment_score,
            "total_confidence_adjustment": report.total_confidence_adjustment,
            "key_findings": report.key_findings,
            "recommendations": report.recommendations
        }

        if report.native_analysis:
            na = report.native_analysis
            result["native_analysis"] = {
                "name": na.name,
                "first_syllable": na.first_syllable,
                "moon_nakshatra": na.moon_nakshatra,
                "moon_rashi": na.moon_rashi,
                "moon_pada": na.moon_pada,
                "matches_nakshatra": na.matches_nakshatra,
                "matches_rashi": na.matches_rashi,
                "match_type": na.match_type,
                "syllable_element": na.syllable_element,
                "destiny_themes": na.destiny_themes,
                "positive_traits": na.positive_traits,
                "challenges": na.challenges,
                "career_indications": na.career_indications,
                "relationship_style": na.relationship_style,
                "health_focus": na.health_focus,
                "spiritual_path": na.spiritual_path,
                "mismatch_effects": na.mismatch_effects,
                "remedial_measures": na.remedial_measures,
                "alignment_score": na.alignment_score,
                "confidence_adjustment": na.confidence_adjustment
            }

        for relation, fa in report.family_analysis.items():
            result["family_analysis"][relation] = {
                "name": fa.name,
                "first_syllable": fa.first_syllable,
                "relevant_house": fa.relevant_house,
                "house_nakshatra": fa.house_nakshatra,
                "expected_syllables": fa.house_nakshatra_syllables,
                "matches": fa.matches,
                "match_effects": fa.match_effects
            }

        return result


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def analyze_name_for_chart(
    chart_data: Dict,
    native_name: str,
    father_name: Optional[str] = None,
    mother_name: Optional[str] = None,
    spouse_name: Optional[str] = None
) -> Dict:
    """
    Convenience function for quick name analysis.

    Args:
        chart_data: Chart data with planets, lagna, moon info
        native_name: Native's name
        father_name: Father's name (optional)
        mother_name: Mother's name (optional)
        spouse_name: Spouse's name (optional)

    Returns:
        Dictionary with analysis results
    """
    engine = NameCorrelationEngine(chart_data)
    report = engine.analyze_complete(
        native_name=native_name,
        father_name=father_name,
        mother_name=mother_name,
        spouse_name=spouse_name
    )
    return engine.get_report_dict(report)


def get_expected_name_syllables(moon_nakshatra: str) -> List[str]:
    """Get the expected name syllables for a Moon nakshatra."""
    if moon_nakshatra in NAKSHATRA_DESTINY_INDICATORS:
        return NAKSHATRA_DESTINY_INDICATORS[moon_nakshatra].get("syllables", [])
    return []


def check_name_match(name: str, moon_nakshatra: str) -> Tuple[bool, str]:
    """
    Quick check if a name matches a nakshatra.

    Returns:
        Tuple of (matches, match_type)
    """
    syllable = get_syllable_from_name(name)
    expected = get_expected_name_syllables(moon_nakshatra)

    for syl in expected:
        if syl.upper() == syllable.upper() or syl.upper().startswith(syllable.upper()):
            return True, "perfect_match"

    # Check partial match (same rashi - would need more logic)
    syllable_info = find_nakshatra_for_syllable(syllable)
    if syllable_info:
        return False, "partial_match"

    return False, "no_match"
