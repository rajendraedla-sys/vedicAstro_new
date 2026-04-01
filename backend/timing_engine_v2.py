"""
Enhanced 6-Layer Timing Engine v2

Integrates all Phase 3 timing modules:
- Full Ashtakavarga computation
- Complete Shadbala calculation
- Degree-level precision
- Timing window combination with triple-alignment

This module provides the complete timing analysis for predictions.
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass, asdict

# Import timing components
try:
    from .ashtakavarga import compute_full_ashtakavarga, analyze_transit_with_ashtakavarga
    from .shadbala import compute_full_shadbala, get_shadbala_for_timing
    from .degree_precision import compute_full_degree_analysis, get_degree_modifier_for_timing
    from .timing_window_combiner import (
        combine_timing_windows, compute_probability_distribution,
        rank_windows, get_timing_recommendation, CombinedWindow, WindowPriority
    )
except ImportError:
    from ashtakavarga import compute_full_ashtakavarga, analyze_transit_with_ashtakavarga
    from shadbala import compute_full_shadbala, get_shadbala_for_timing
    from degree_precision import compute_full_degree_analysis, get_degree_modifier_for_timing
    from timing_window_combiner import (
        combine_timing_windows, compute_probability_distribution,
        rank_windows, get_timing_recommendation, CombinedWindow, WindowPriority
    )


# Topic to houses mapping
TOPIC_HOUSES = {
    "career": [10, 6, 2],
    "marriage": [7, 2, 11],
    "wealth": [2, 11, 5],
    "children": [5, 9],
    "health": [6, 8, 12],
    "travel": [9, 12, 3],
    "education": [4, 5, 9],
    "property": [4, 2, 11],
    "spiritual": [9, 12, 5],
    "litigation": [6, 7, 12]
}

# Planet significations for houses
PLANET_SIGNIFICATIONS = {
    "Sun": [1, 9, 10],
    "Moon": [4, 2],
    "Mars": [3, 6],
    "Mercury": [5, 10],
    "Jupiter": [2, 5, 9, 11],
    "Venus": [4, 7, 12],
    "Saturn": [6, 8, 10, 12],
    "Rahu": [10, 11],
    "Ketu": [12, 8]
}

# Shadbala minimum requirements (in Virupas for threshold)
SHADBALA_THRESHOLDS = {
    "Sun": 390,
    "Moon": 360,
    "Mars": 300,
    "Mercury": 420,
    "Jupiter": 390,
    "Venus": 330,
    "Saturn": 300
}


@dataclass
class TimingAnalysis:
    """Complete timing analysis result."""
    topic: str
    windows: List[Dict]
    probability_distribution: Dict
    ranked_windows: Dict
    recommendation: str
    layer_analysis: Dict
    confidence_modifiers: Dict


class EnhancedTimingEngine:
    """
    Enhanced 6-Layer Timing Engine v2

    Provides complete timing analysis with all Phase 3 components.
    """

    def __init__(self, chart_digest: Dict):
        """
        Initialize with chart data.

        Args:
            chart_digest: Complete chart digest with all computations
        """
        self.chart = chart_digest
        self.planets = chart_digest.get("planets", {})
        self.lagna = chart_digest.get("lagna", "Aries")
        self.active_dasha = chart_digest.get("active_dasha", {})
        self.gochara = chart_digest.get("gochara", {})
        self.tajaka = chart_digest.get("varshaphala", {})

        # Compute full analysis components
        self._init_ashtakavarga()
        self._init_shadbala()
        self._init_degree_analysis()

    def _init_ashtakavarga(self):
        """Initialize full Ashtakavarga computation."""
        if self.chart.get("ashtakavarga"):
            self.ashtakavarga = self.chart["ashtakavarga"]
        else:
            self.ashtakavarga = compute_full_ashtakavarga(
                self.planets,
                self.lagna
            )

    def _init_shadbala(self):
        """Initialize full Shadbala computation."""
        if self.chart.get("shadbala") and isinstance(self.chart["shadbala"], dict):
            self.shadbala = self.chart["shadbala"]
        else:
            # Get birth time if available
            birth_datetime = None
            if self.chart.get("birth_datetime"):
                try:
                    birth_datetime = datetime.fromisoformat(self.chart["birth_datetime"])
                except (ValueError, TypeError):
                    pass

            is_day_birth = self.chart.get("is_day_birth", True)

            self.shadbala = compute_full_shadbala(
                self.planets,
                self.lagna,
                birth_datetime,
                is_day_birth
            )

    def _init_degree_analysis(self):
        """Initialize degree precision analysis."""
        self.degree_analysis = compute_full_degree_analysis(self.planets)

    def analyze_timing(
        self,
        topic: str,
        months_ahead: int = 24,
        years_distribution: int = 5
    ) -> TimingAnalysis:
        """
        Complete timing analysis for a topic.

        Args:
            topic: Life area (career, marriage, etc.)
            months_ahead: Forecast window in months
            years_distribution: Years for probability distribution

        Returns:
            TimingAnalysis with all components
        """
        topic_houses = TOPIC_HOUSES.get(topic, [10])

        # Layer 1: Dasha Analysis
        dasha_analysis = self._analyze_dasha(topic_houses)

        # Layer 2: Gochara Analysis
        gochara_analysis = self._analyze_gochara(topic_houses)

        # Layer 3: Ashtakavarga Analysis
        ashtakavarga_analysis = self._analyze_ashtakavarga_for_topic(topic_houses)

        # Layer 4: Tajaka Analysis
        tajaka_analysis = self._analyze_tajaka(topic)

        # Layer 5: Degree Precision
        degree_analysis = self._analyze_degrees_for_topic(topic_houses)

        # Layer 6: Shadbala Analysis
        shadbala_analysis = self._analyze_shadbala_for_topic(topic_houses)

        # Combine all layers
        windows = combine_timing_windows(
            topic=topic,
            dasha_analysis=dasha_analysis,
            gochara_analysis=gochara_analysis,
            ashtakavarga_analysis=ashtakavarga_analysis,
            tajaka_analysis=tajaka_analysis,
            degree_analysis=degree_analysis,
            shadbala_analysis=shadbala_analysis,
            months_ahead=months_ahead
        )

        # Convert to dict format
        windows_dict = [self._window_to_dict(w) for w in windows]

        # Probability distribution
        prob_dist = compute_probability_distribution(windows, years_distribution)

        # Rank windows
        ranked = rank_windows(windows)

        # Generate recommendation
        recommendation = get_timing_recommendation(ranked, topic)

        # Collect confidence modifiers
        confidence_modifiers = self._collect_confidence_modifiers(
            ashtakavarga_analysis,
            shadbala_analysis,
            degree_analysis
        )

        return TimingAnalysis(
            topic=topic,
            windows=windows_dict[:10],  # Top 10 windows
            probability_distribution=prob_dist,
            ranked_windows=ranked,
            recommendation=recommendation,
            layer_analysis={
                "dasha": dasha_analysis,
                "gochara": gochara_analysis,
                "ashtakavarga": ashtakavarga_analysis,
                "tajaka": tajaka_analysis,
                "degree": degree_analysis,
                "shadbala": shadbala_analysis
            },
            confidence_modifiers=confidence_modifiers
        )

    def _analyze_dasha(self, topic_houses: List[int]) -> Dict:
        """Analyze Dasha alignment for topic."""
        maha_lord = self.active_dasha.get("maha_dasha", "")
        antar_lord = self.active_dasha.get("antar_dasha", "")

        maha_houses = PLANET_SIGNIFICATIONS.get(maha_lord, [])
        antar_houses = PLANET_SIGNIFICATIONS.get(antar_lord, [])

        maha_signifies = any(h in maha_houses for h in topic_houses)
        antar_signifies = any(h in antar_houses for h in topic_houses)

        # Check house positions
        maha_position = self.planets.get(maha_lord, {}).get("house", 0)
        antar_position = self.planets.get(antar_lord, {}).get("house", 0)

        maha_in_house = maha_position in topic_houses
        antar_in_house = antar_position in topic_houses

        # Score
        score = 0
        if maha_signifies:
            score += 25
        if antar_signifies:
            score += 20
        if maha_in_house:
            score += 15
        if antar_in_house:
            score += 10

        alignment = "strong" if score >= 40 else "moderate" if score >= 20 else "weak"

        return {
            "maha_dasha": maha_lord,
            "antar_dasha": antar_lord,
            "maha_signifies_topic": maha_signifies,
            "antar_signifies_topic": antar_signifies,
            "maha_in_topic_house": maha_in_house,
            "antar_in_topic_house": antar_in_house,
            "alignment": alignment,
            "alignment_score": score,
            "period": f"{self.active_dasha.get('antar_start', '')} to {self.active_dasha.get('antar_end', '')}"
        }

    def _analyze_gochara(self, topic_houses: List[int]) -> Dict:
        """Analyze Gochara transits."""
        if not self.gochara:
            return {"available": False}

        current_gochara = self.gochara.get("current_gochara", {})
        analysis = {"available": True, "planets": {}}

        for planet in ["Jupiter", "Saturn", "Rahu", "Ketu"]:
            if planet in current_gochara:
                data = current_gochara[planet]
                house = data.get("house_from_moon", 0)

                analysis["planets"][planet] = {
                    "house_from_moon": house,
                    "in_topic_house": house in topic_houses,
                    "favorable": data.get("is_favorable", False)
                }

        # Sade-Sati
        sade_sati = self.gochara.get("sade_sati", {})
        analysis["sade_sati_active"] = sade_sati.get("is_active", False)
        analysis["sade_sati_phase"] = sade_sati.get("phase", "")

        return analysis

    def _analyze_ashtakavarga_for_topic(self, topic_houses: List[int]) -> Dict:
        """Analyze Ashtakavarga for topic houses."""
        if not self.ashtakavarga:
            return {"available": False}

        sav = self.ashtakavarga.get("sarvashtakavarga", {})

        analysis = {"available": True, "houses": {}}

        for house in topic_houses:
            bindus = sav.get(house, 28)  # Default to average
            gate = "open" if bindus >= 25 else "partial" if bindus >= 20 else "blocked"

            analysis["houses"][house] = {
                "bindus": bindus,
                "gate": gate
            }

        # Overall assessment
        open_count = sum(1 for h in analysis["houses"].values() if h["gate"] == "open")
        analysis["overall_gate"] = "open" if open_count >= len(topic_houses) / 2 else "partial"

        return analysis

    def _analyze_tajaka(self, topic: str) -> Dict:
        """Analyze Tajaka annual chart."""
        if not self.tajaka:
            return {"available": False}

        analysis = {
            "available": True,
            "year_lord": self.tajaka.get("year_lord", {}).get("year_lord", ""),
            "muntha_house": self.tajaka.get("muntha", {}).get("muntha_house", 0),
            "overall": self.tajaka.get("summary", {}).get("overall_assessment", "mixed")
        }

        topic_houses = TOPIC_HOUSES.get(topic, [])
        muntha_house = analysis["muntha_house"]
        analysis["muntha_supports_topic"] = muntha_house in topic_houses

        # Quarterly
        analysis["quarters"] = {
            "Q1": {"favorable": analysis["overall"] in ["favorable", "mixed"]},
            "Q2": {"favorable": analysis["muntha_supports_topic"]},
            "Q3": {"favorable": analysis["overall"] == "favorable"},
            "Q4": {"favorable": analysis["overall"] != "challenging"}
        }

        return analysis

    def _analyze_degrees_for_topic(self, topic_houses: List[int]) -> Dict:
        """Analyze degree precision factors."""
        # Get planets relevant to topic
        topic_planets = []
        for planet, houses in PLANET_SIGNIFICATIONS.items():
            if any(h in houses for h in topic_houses):
                topic_planets.append(planet)

        modifier = get_degree_modifier_for_timing(
            self.degree_analysis,
            topic_planets
        )

        # Get factors
        factors = []
        for planet in topic_planets:
            if planet in self.degree_analysis.get("planets", {}):
                data = self.degree_analysis["planets"][planet]
                if data.get("vargottama"):
                    factors.append({"type": "vargottama", "planet": planet})
                if data.get("pushkara_navamsa") or data.get("pushkara_degree"):
                    factors.append({"type": "pushkara", "planet": planet})
                if data.get("gandanta"):
                    factors.append({"type": "gandanta", "planet": planet})
                if data.get("combustion", {}).get("is_combust"):
                    factors.append({"type": "combustion", "planet": planet})

        return {
            "factors": factors,
            "total_confidence_modifier": modifier,
            "topic_planets": topic_planets
        }

    def _analyze_shadbala_for_topic(self, topic_houses: List[int]) -> Dict:
        """Analyze Shadbala for topic planets."""
        if not self.shadbala or "planets" not in self.shadbala:
            return {"available": False}

        result = get_shadbala_for_timing(
            self.shadbala,
            topic_houses,
            PLANET_SIGNIFICATIONS
        )

        # Determine gate
        adequate_count = sum(
            1 for p in result.get("planets", {}).values()
            if p.get("adequate", True)
        )
        total = len(result.get("planets", {}))

        result["available"] = True
        result["overall_gate"] = "pass" if total == 0 or adequate_count >= total / 2 else "partial"

        return result

    def _window_to_dict(self, window: CombinedWindow) -> Dict:
        """Convert CombinedWindow to dict."""
        return {
            "period": window.period,
            "start_date": window.start_date,
            "end_date": window.end_date,
            "confidence": window.confidence,
            "priority": window.priority.value,
            "layers_aligned": window.layers_aligned,
            "triple_aligned": window.triple_aligned,
            "layer_breakdown": window.layer_breakdown,
            "primary_factor": window.primary_factor,
            "supporting_factors": window.supporting_factors,
            "quarterly_position": window.quarterly_position,
            "probability": window.probability,
            "description": window.description
        }

    def _collect_confidence_modifiers(
        self,
        ashtakavarga: Dict,
        shadbala: Dict,
        degree: Dict
    ) -> Dict:
        """Collect all confidence modifiers."""
        modifiers = {}

        # Ashtakavarga gate modifier
        av_gate = ashtakavarga.get("overall_gate", "partial")
        modifiers["ashtakavarga_gate"] = {
            "open": 5,
            "partial": 0,
            "blocked": -5
        }.get(av_gate, 0)

        # Shadbala modifier
        sb_gate = shadbala.get("overall_gate", "partial")
        modifiers["shadbala_gate"] = {
            "pass": 5,
            "partial": 0,
            "fail": -5
        }.get(sb_gate, 0)

        # Degree modifier
        modifiers["degree_precision"] = degree.get("total_confidence_modifier", 0)

        # Total
        modifiers["total"] = sum(modifiers.values())

        return modifiers

    def get_timing_for_prediction(self, topic: str) -> Dict:
        """
        Get timing data formatted for Prediction Agent.

        Returns data in format expected by Agent 8 (Prediction).
        """
        analysis = self.analyze_timing(topic, months_ahead=12)

        # Format for prediction agent
        return {
            "topic": topic,
            "primary_windows": analysis.ranked_windows.get("primary_windows", [])[:3],
            "best_period": analysis.windows[0] if analysis.windows else None,
            "confidence_modifiers": analysis.confidence_modifiers,
            "recommendation": analysis.recommendation,
            "quarterly_outlook": self._get_quarterly_outlook(analysis),
            "timing_confidence_factor": self._calculate_timing_confidence_factor(analysis)
        }

    def _get_quarterly_outlook(self, analysis: TimingAnalysis) -> Dict:
        """Extract quarterly outlook from analysis."""
        qtr_dist = analysis.probability_distribution.get("quarterly_distribution", {})

        current_year = datetime.now(timezone.utc).year
        quarters = {}

        for qtr_key, data in qtr_dist.items():
            if str(current_year) in qtr_key:
                quarters[qtr_key.split("-")[-1]] = data.get("avg_confidence", 50)

        return quarters

    def _calculate_timing_confidence_factor(self, analysis: TimingAnalysis) -> float:
        """
        Calculate overall timing confidence factor (0.5 - 1.5).

        This factor modifies the prediction confidence based on timing.
        """
        if not analysis.windows:
            return 0.8

        best_confidence = analysis.windows[0].get("confidence", 50)
        modifiers_total = analysis.confidence_modifiers.get("total", 0)

        # Base factor from best window confidence
        base_factor = 0.7 + (best_confidence / 100) * 0.6

        # Adjust for modifiers
        modifier_adjustment = modifiers_total / 100

        factor = base_factor + modifier_adjustment

        return round(max(0.5, min(1.5, factor)), 2)


def compute_enhanced_timing(
    chart_digest: Dict,
    topic: str
) -> Dict:
    """
    Convenience function for computing enhanced timing.

    Args:
        chart_digest: Full chart data
        topic: Life area

    Returns:
        Complete timing analysis dict
    """
    engine = EnhancedTimingEngine(chart_digest)
    analysis = engine.analyze_timing(topic)

    return {
        "topic": analysis.topic,
        "windows": analysis.windows,
        "probability_distribution": analysis.probability_distribution,
        "ranked_windows": analysis.ranked_windows,
        "recommendation": analysis.recommendation,
        "confidence_modifiers": analysis.confidence_modifiers
    }


def get_timing_for_prediction_agent(
    chart_digest: Dict,
    topic: str
) -> Dict:
    """
    Get timing data formatted for Prediction Agent (Agent 8).

    This is the main interface for prediction integration.
    """
    engine = EnhancedTimingEngine(chart_digest)
    return engine.get_timing_for_prediction(topic)
