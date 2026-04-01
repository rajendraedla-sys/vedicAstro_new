"""
Tattva Health Analyzer
======================

High-level analyzer for Ayurvedic health assessment based on chart.

Integrates:
- tattva_health_engine.py: Element/Dosha calculations and disease patterns
- Planetary positions and strengths
- Nakshatra health indicators
- Medical combination detection

Features:
1. Calculate element distribution (Fire/Water/Air/Earth/Ether)
2. Identify dosha imbalances (Vata/Pitta/Kapha)
3. Detect medical planetary combinations
4. Generate comprehensive health predictions
5. Provide Ayurvedic recommendations

Usage:
    analyzer = TattvaHealthAnalyzer(chart_data)
    report = analyzer.get_full_health_analysis()
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import logging

from backend.tattva_health_engine import (
    Tattva,
    Dosha,
    TATTVA_BODY_MAPPING,
    PLANET_TATTVA_MAPPING,
    NAKSHATRA_TATTVA_MAPPING,
    RASHI_TATTVA_MAPPING,
    ELEMENT_DISEASE_PATTERNS,
    MEDICAL_COMBINATIONS,
    ElementBalance,
    DoshaBalance,
    HealthPrediction,
    calculate_element_balance,
    calculate_dosha_balance,
    check_medical_combinations,
    get_health_predictions,
    get_element_from_nakshatra,
    get_dosha_from_planet,
    get_body_parts_from_rashi,
    get_tattva_report
)

logger = logging.getLogger(__name__)


# =============================================================================
# HEALTH TIMING INDICATORS
# =============================================================================

HEALTH_TIMING_INDICATORS = {
    "6th_lord_dasha": {
        "description": "6th lord dasha brings health challenges",
        "timing": "during_dasha",
        "severity": "moderate",
        "recommendation": "Focus on preventive health measures"
    },
    "8th_lord_dasha": {
        "description": "8th lord dasha may bring chronic or transformative health events",
        "timing": "during_dasha",
        "severity": "significant",
        "recommendation": "Regular health checkups recommended"
    },
    "saturn_transit_1st": {
        "description": "Saturn transiting 1st house affects vitality",
        "timing": "2.5_year_transit",
        "severity": "moderate",
        "recommendation": "Pay attention to bone/joint health, energy levels"
    },
    "rahu_ketu_transit_6_8_12": {
        "description": "Nodes transiting dusthana houses can trigger health issues",
        "timing": "1.5_year_transit",
        "severity": "varies",
        "recommendation": "Monitor for unusual symptoms"
    }
}


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class ElementAnalysis:
    """Detailed element analysis"""
    element: str
    score: float
    status: str  # balanced, excess, deficient
    body_parts: List[str] = field(default_factory=list)
    symptoms_if_imbalanced: List[str] = field(default_factory=list)
    diseases_risk: List[str] = field(default_factory=list)
    balancing_recommendations: List[str] = field(default_factory=list)


@dataclass
class DoshaAnalysis:
    """Detailed dosha analysis"""
    dosha: str
    score: float
    status: str  # balanced, excess
    characteristics: List[str] = field(default_factory=list)
    imbalance_symptoms: List[str] = field(default_factory=list)
    balancing_diet: List[str] = field(default_factory=list)
    lifestyle_recommendations: List[str] = field(default_factory=list)


@dataclass
class MedicalCombination:
    """Detected medical combination"""
    combination_id: str
    planets_involved: List[str]
    relationship: str
    disease_indicated: str
    mechanism: str
    severity: str
    houses_involved: List[int] = field(default_factory=list)
    is_active: bool = False
    activation_dasha: Optional[str] = None


@dataclass
class HealthTimingWindow:
    """Period of health vulnerability or strength"""
    start_age: float
    end_age: float
    dasha_period: str
    health_tendency: str  # vulnerable, protected, transformative
    body_areas_affected: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class ComprehensiveHealthReport:
    """Complete health analysis report"""
    # Element Analysis
    element_balance: ElementBalance

    # Dosha Analysis (must come before fields with defaults)
    dosha_balance: DoshaBalance

    # Fields with defaults
    element_details: Dict[str, ElementAnalysis] = field(default_factory=dict)
    dosha_details: Dict[str, DoshaAnalysis] = field(default_factory=dict)

    # Medical Combinations
    active_combinations: List[MedicalCombination] = field(default_factory=list)
    potential_combinations: List[MedicalCombination] = field(default_factory=list)

    # Body Part Analysis
    vulnerable_body_parts: List[str] = field(default_factory=list)
    protected_body_parts: List[str] = field(default_factory=list)

    # Disease Tendencies
    disease_tendencies: List[str] = field(default_factory=list)
    protective_factors: List[str] = field(default_factory=list)

    # Timing
    health_timing_windows: List[HealthTimingWindow] = field(default_factory=list)

    # Recommendations
    dietary_recommendations: List[str] = field(default_factory=list)
    lifestyle_recommendations: List[str] = field(default_factory=list)
    ayurvedic_treatments: List[str] = field(default_factory=list)

    # Overall
    overall_health_score: float = 0.0  # 0-100
    confidence: float = 0.0


# =============================================================================
# TATTVA HEALTH ANALYZER
# =============================================================================

class TattvaHealthAnalyzer:
    """
    Comprehensive Ayurvedic health analyzer based on Vedic chart.

    Analyzes:
    - Pancha Tattva (5 elements) balance
    - Tridosha (3 humors) constitution
    - Medical planetary combinations
    - Health timing based on dasha
    """

    def __init__(self, chart_data: Dict):
        """
        Initialize with chart data.

        Args:
            chart_data: Dict containing planets, lagna, houses, dashas
        """
        self.chart_data = chart_data
        self.planets = chart_data.get("planets", {})
        self.lagna = chart_data.get("lagna", "")
        self.moon_sign = chart_data.get("moon_sign", "")
        self.dasha_data = chart_data.get("vimsottari_dasha", {})

        # Pre-calculate balances
        self._element_balance = None
        self._dosha_balance = None

    def calculate_element_distribution(self) -> ElementBalance:
        """
        Calculate distribution of 5 elements in the chart.

        Returns:
            ElementBalance with scores for each element
        """
        if self._element_balance is None:
            self._element_balance = calculate_element_balance(self.chart_data)
        return self._element_balance

    def calculate_dosha_distribution(self) -> DoshaBalance:
        """
        Calculate Vata/Pitta/Kapha distribution.

        Returns:
            DoshaBalance with scores for each dosha
        """
        if self._dosha_balance is None:
            self._dosha_balance = calculate_dosha_balance(self.chart_data)
        return self._dosha_balance

    def get_element_details(self) -> Dict[str, ElementAnalysis]:
        """Get detailed analysis for each element."""
        element_balance = self.calculate_element_distribution()
        details = {}

        elements_scores = {
            "Fire": element_balance.fire,
            "Water": element_balance.water,
            "Air": element_balance.air,
            "Earth": element_balance.earth,
            "Ether": element_balance.ether
        }

        for element, score in elements_scores.items():
            # Determine status
            if score > 25:
                status = "excess"
                pattern_key = f"{element}_Excess"
            elif score < 15:
                status = "deficient"
                pattern_key = f"{element}_Deficiency"
            else:
                status = "balanced"
                pattern_key = None

            # Get body mapping
            body_info = TATTVA_BODY_MAPPING.get(element, {})

            # Get disease patterns
            symptoms = []
            diseases = []
            recommendations = []

            if pattern_key and pattern_key in ELEMENT_DISEASE_PATTERNS:
                pattern = ELEMENT_DISEASE_PATTERNS[pattern_key]
                symptoms = pattern.get("symptoms", [])
                diseases = pattern.get("diseases", [])
                recommendations = pattern.get("remedies", [])

            details[element] = ElementAnalysis(
                element=element,
                score=score,
                status=status,
                body_parts=body_info.get("body_parts", []),
                symptoms_if_imbalanced=symptoms,
                diseases_risk=diseases,
                balancing_recommendations=recommendations
            )

        return details

    def get_dosha_details(self) -> Dict[str, DoshaAnalysis]:
        """Get detailed analysis for each dosha."""
        dosha_balance = self.calculate_dosha_distribution()
        details = {}

        DOSHA_INFO = {
            "Vata": {
                "characteristics": ["creative", "quick-thinking", "adaptable", "light body", "dry skin"],
                "imbalance_symptoms": ["anxiety", "insomnia", "constipation", "joint pain", "dry skin"],
                "balancing_diet": ["warm foods", "cooked vegetables", "ghee", "sweet taste", "sour taste"],
                "lifestyle": ["regular routine", "warm oil massage", "grounding activities", "adequate rest"]
            },
            "Pitta": {
                "characteristics": ["intelligent", "determined", "warm body", "strong digestion", "leadership"],
                "imbalance_symptoms": ["anger", "inflammation", "acidity", "skin rashes", "excessive heat"],
                "balancing_diet": ["cooling foods", "sweet fruits", "bitter vegetables", "avoid spicy"],
                "lifestyle": ["moderate exercise", "cooling activities", "avoid midday sun", "relaxation"]
            },
            "Kapha": {
                "characteristics": ["calm", "steady", "strong build", "good memory", "compassionate"],
                "imbalance_symptoms": ["lethargy", "weight gain", "congestion", "attachment", "possessiveness"],
                "balancing_diet": ["light foods", "spicy taste", "bitter vegetables", "avoid dairy excess"],
                "lifestyle": ["active exercise", "stimulating activities", "early rising", "variety"]
            }
        }

        dosha_scores = {
            "Vata": dosha_balance.vata,
            "Pitta": dosha_balance.pitta,
            "Kapha": dosha_balance.kapha
        }

        for dosha, score in dosha_scores.items():
            status = "excess" if score > 40 else "balanced"
            info = DOSHA_INFO.get(dosha, {})

            details[dosha] = DoshaAnalysis(
                dosha=dosha,
                score=score,
                status=status,
                characteristics=info.get("characteristics", []),
                imbalance_symptoms=info.get("imbalance_symptoms", []) if status == "excess" else [],
                balancing_diet=info.get("balancing_diet", []) if status == "excess" else [],
                lifestyle_recommendations=info.get("lifestyle", [])
            )

        return details

    def detect_medical_combinations(self) -> Tuple[List[MedicalCombination], List[MedicalCombination]]:
        """
        Detect medical planetary combinations in the chart.

        Returns:
            Tuple of (active_combinations, potential_combinations)
        """
        raw_combinations = check_medical_combinations(self.chart_data)

        active = []
        potential = []

        for combo in raw_combinations:
            mc = MedicalCombination(
                combination_id=combo.get("id", ""),
                planets_involved=combo.get("planets_involved", []),
                relationship=combo.get("relationship", ""),
                disease_indicated=combo.get("disease", ""),
                mechanism=combo.get("mechanism", ""),
                severity=combo.get("severity", "moderate"),
                is_active=True  # Currently simplified
            )

            # Check if any involved planet is in current dasha
            current_md = self.dasha_data.get("current_maha_dasha", "")
            current_ad = self.dasha_data.get("current_antar_dasha", "")

            if current_md in mc.planets_involved or current_ad in mc.planets_involved:
                mc.activation_dasha = f"{current_md}-{current_ad}"
                active.append(mc)
            else:
                mc.is_active = False
                potential.append(mc)

        return active, potential

    def identify_vulnerable_body_parts(self) -> Tuple[List[str], List[str]]:
        """
        Identify vulnerable and protected body parts based on chart.

        Returns:
            Tuple of (vulnerable_parts, protected_parts)
        """
        vulnerable = []
        protected = []

        # 1. Lagna body part (most important)
        if self.lagna:
            lagna_body = get_body_parts_from_rashi(self.lagna)
            if lagna_body:
                # Check if lagna lord is afflicted
                lagna_lord = RASHI_TATTVA_MAPPING.get(self.lagna, {}).get("lord", "")
                lord_data = self.planets.get(lagna_lord, {})
                if isinstance(lord_data, dict):
                    lord_house = lord_data.get("house", 0)
                    if lord_house in [6, 8, 12]:
                        vulnerable.append(f"Lagna: {lagna_body} (lord in dusthana)")
                    else:
                        protected.append(f"Lagna: {lagna_body} (lord well-placed)")

        # 2. Planets in 6th house (diseases)
        for planet, data in self.planets.items():
            if isinstance(data, dict) and data.get("house") == 6:
                planet_info = PLANET_TATTVA_MAPPING.get(planet, {})
                body_parts = planet_info.get("body_parts", [])
                if body_parts:
                    vulnerable.append(f"{planet} in 6th: {', '.join(body_parts[:2])}")

        # 3. Planets in 8th house (chronic issues)
        for planet, data in self.planets.items():
            if isinstance(data, dict) and data.get("house") == 8:
                planet_info = PLANET_TATTVA_MAPPING.get(planet, {})
                body_parts = planet_info.get("body_parts", [])
                if body_parts:
                    vulnerable.append(f"{planet} in 8th: chronic {', '.join(body_parts[:2])}")

        # 4. Benefics in good houses = protection
        for planet in ["Jupiter", "Venus"]:
            if planet in self.planets:
                data = self.planets[planet]
                if isinstance(data, dict):
                    house = data.get("house", 0)
                    if house in [1, 4, 5, 9, 10]:
                        planet_info = PLANET_TATTVA_MAPPING.get(planet, {})
                        protected.append(f"{planet} in {house}th: general protection")

        return vulnerable, protected

    def get_health_timing_windows(self, current_age: float = 35) -> List[HealthTimingWindow]:
        """
        Identify health-relevant timing windows based on dasha.

        This is a simplified implementation - full version would analyze
        complete dasha timeline.
        """
        windows = []

        current_md = self.dasha_data.get("current_maha_dasha", "")

        # Check 6th lord dasha
        sixth_lord = self._get_house_lord(6)
        if sixth_lord == current_md:
            windows.append(HealthTimingWindow(
                start_age=current_age,
                end_age=current_age + 5,  # Simplified
                dasha_period=f"{current_md} Mahadasha",
                health_tendency="vulnerable",
                body_areas_affected=PLANET_TATTVA_MAPPING.get(current_md, {}).get("body_parts", [])[:3],
                recommendations=["Focus on preventive care", "Regular checkups", "Strengthen immunity"]
            ))

        # Check if Saturn/Mars in dasha
        if current_md in ["Saturn", "Mars"]:
            planet_info = PLANET_TATTVA_MAPPING.get(current_md, {})
            windows.append(HealthTimingWindow(
                start_age=current_age,
                end_age=current_age + 3,
                dasha_period=f"{current_md} period",
                health_tendency="transformative",
                body_areas_affected=planet_info.get("body_parts", [])[:3],
                recommendations=planet_info.get("diseases", [])[:3]
            ))

        return windows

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

    def get_full_health_analysis(self, current_age: float = 35) -> ComprehensiveHealthReport:
        """
        Generate complete health analysis report.

        Args:
            current_age: Native's current age for timing analysis

        Returns:
            ComprehensiveHealthReport with all health data
        """
        # Calculate balances
        element_balance = self.calculate_element_distribution()
        dosha_balance = self.calculate_dosha_distribution()

        # Get detailed analyses
        element_details = self.get_element_details()
        dosha_details = self.get_dosha_details()

        # Detect medical combinations
        active_combos, potential_combos = self.detect_medical_combinations()

        # Identify body parts
        vulnerable_parts, protected_parts = self.identify_vulnerable_body_parts()

        # Get health predictions
        health_pred = get_health_predictions(self.chart_data)

        # Get timing windows
        timing_windows = self.get_health_timing_windows(current_age)

        # Compile recommendations
        dietary_recs = []
        lifestyle_recs = []
        ayurvedic_recs = []

        # From dosha imbalance
        dominant_dosha = dosha_balance.dominant_dosha
        if dominant_dosha in dosha_details:
            dosha_info = dosha_details[dominant_dosha]
            dietary_recs.extend(dosha_info.balancing_diet)
            lifestyle_recs.extend(dosha_info.lifestyle_recommendations)

        # From element imbalance
        for element, detail in element_details.items():
            if detail.status != "balanced":
                dietary_recs.extend(detail.balancing_recommendations[:2])

        # General Ayurvedic recommendations
        ayurvedic_recs = health_pred.ayurvedic_recommendations

        # Calculate overall health score
        # Higher balance = better score
        balance_factor = element_balance.balance_score * 50  # 0-50 points
        dosha_balance_factor = 50 - (abs(dosha_balance.vata - 33.3) + abs(dosha_balance.pitta - 33.3) + abs(dosha_balance.kapha - 33.3)) / 3
        combination_penalty = len(active_combos) * 5

        overall_score = max(0, min(100, balance_factor + dosha_balance_factor - combination_penalty))

        return ComprehensiveHealthReport(
            element_balance=element_balance,
            element_details=element_details,
            dosha_balance=dosha_balance,
            dosha_details=dosha_details,
            active_combinations=active_combos,
            potential_combinations=potential_combos,
            vulnerable_body_parts=vulnerable_parts,
            protected_body_parts=protected_parts,
            disease_tendencies=health_pred.disease_tendencies,
            protective_factors=health_pred.protective_factors,
            health_timing_windows=timing_windows,
            dietary_recommendations=list(set(dietary_recs))[:8],
            lifestyle_recommendations=list(set(lifestyle_recs))[:6],
            ayurvedic_treatments=ayurvedic_recs[:5],
            overall_health_score=round(overall_score, 1),
            confidence=health_pred.confidence
        )

    def get_report_dict(self, report: ComprehensiveHealthReport) -> Dict:
        """Convert report to dictionary for JSON serialization."""
        return {
            "element_balance": {
                "fire": report.element_balance.fire,
                "water": report.element_balance.water,
                "air": report.element_balance.air,
                "earth": report.element_balance.earth,
                "ether": report.element_balance.ether,
                "dominant": report.element_balance.dominant_element,
                "deficient": report.element_balance.deficient_element,
                "balance_score": report.element_balance.balance_score
            },
            "dosha_balance": {
                "vata": report.dosha_balance.vata,
                "pitta": report.dosha_balance.pitta,
                "kapha": report.dosha_balance.kapha,
                "dominant": report.dosha_balance.dominant_dosha,
                "prakruti": report.dosha_balance.prakruti
            },
            "element_details": {
                name: {
                    "score": detail.score,
                    "status": detail.status,
                    "body_parts": detail.body_parts,
                    "symptoms": detail.symptoms_if_imbalanced,
                    "disease_risks": detail.diseases_risk,
                    "recommendations": detail.balancing_recommendations
                }
                for name, detail in report.element_details.items()
            },
            "dosha_details": {
                name: {
                    "score": detail.score,
                    "status": detail.status,
                    "characteristics": detail.characteristics,
                    "imbalance_symptoms": detail.imbalance_symptoms,
                    "balancing_diet": detail.balancing_diet,
                    "lifestyle": detail.lifestyle_recommendations
                }
                for name, detail in report.dosha_details.items()
            },
            "medical_combinations": {
                "active": [
                    {
                        "id": c.combination_id,
                        "planets": c.planets_involved,
                        "disease": c.disease_indicated,
                        "mechanism": c.mechanism,
                        "severity": c.severity,
                        "activation_dasha": c.activation_dasha
                    }
                    for c in report.active_combinations
                ],
                "potential": [
                    {
                        "id": c.combination_id,
                        "planets": c.planets_involved,
                        "disease": c.disease_indicated
                    }
                    for c in report.potential_combinations
                ]
            },
            "body_parts": {
                "vulnerable": report.vulnerable_body_parts,
                "protected": report.protected_body_parts
            },
            "disease_tendencies": report.disease_tendencies,
            "protective_factors": report.protective_factors,
            "timing_windows": [
                {
                    "start_age": w.start_age,
                    "end_age": w.end_age,
                    "dasha": w.dasha_period,
                    "tendency": w.health_tendency,
                    "body_areas": w.body_areas_affected,
                    "recommendations": w.recommendations
                }
                for w in report.health_timing_windows
            ],
            "recommendations": {
                "dietary": report.dietary_recommendations,
                "lifestyle": report.lifestyle_recommendations,
                "ayurvedic": report.ayurvedic_treatments
            },
            "overall_health_score": report.overall_health_score,
            "confidence": report.confidence
        }


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def analyze_health_for_chart(chart_data: Dict, current_age: float = 35) -> Dict:
    """
    Convenience function for quick health analysis.

    Args:
        chart_data: Chart data with planets, lagna, dasha info
        current_age: Native's current age

    Returns:
        Dictionary with health analysis results
    """
    analyzer = TattvaHealthAnalyzer(chart_data)
    report = analyzer.get_full_health_analysis(current_age)
    return analyzer.get_report_dict(report)


def get_quick_dosha_assessment(chart_data: Dict) -> Dict:
    """Get quick Vata/Pitta/Kapha assessment."""
    analyzer = TattvaHealthAnalyzer(chart_data)
    dosha = analyzer.calculate_dosha_distribution()

    return {
        "vata": dosha.vata,
        "pitta": dosha.pitta,
        "kapha": dosha.kapha,
        "dominant": dosha.dominant_dosha,
        "prakruti": dosha.prakruti
    }


def get_quick_element_assessment(chart_data: Dict) -> Dict:
    """Get quick element balance assessment."""
    analyzer = TattvaHealthAnalyzer(chart_data)
    elem = analyzer.calculate_element_distribution()

    return {
        "fire": elem.fire,
        "water": elem.water,
        "air": elem.air,
        "earth": elem.earth,
        "ether": elem.ether,
        "dominant": elem.dominant_element,
        "deficient": elem.deficient_element,
        "balance_score": elem.balance_score
    }
