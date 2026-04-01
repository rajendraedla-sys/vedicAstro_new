"""
6-Layer Timing Engine

Combines multiple timing techniques for precision predictions:
1. Vimsottari Dasha (natal promise)
2. Gochara from Moon (current transits)
3. Ashtakavarga bindu gate
4. Tajaka annual chart (sub-year precision)
5. Degree-level precision
6. Shadbala minimum threshold
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass


# Topic to houses mapping
TOPIC_HOUSES = {
    "career": [10, 6, 2],      # 10th primary, 6th service, 2nd income
    "marriage": [7, 2, 11],    # 7th spouse, 2nd family, 11th gains
    "wealth": [2, 11, 5],      # 2nd wealth, 11th gains, 5th speculation
    "children": [5, 9],        # 5th children, 9th grandchildren
    "health": [6, 8, 12],      # 6th disease, 8th chronic, 12th hospitalization
    "travel": [9, 12, 3],      # 9th long, 12th foreign, 3rd short
    "education": [4, 5, 9],    # 4th basic, 5th higher, 9th wisdom
    "property": [4, 2, 11],    # 4th home, 2nd assets, 11th gains
    "spiritual": [9, 12, 5],   # 9th dharma, 12th moksha, 5th mantras
    "litigation": [6, 7, 12]   # 6th enemies, 7th court, 12th loss
}

# Planet significations for houses
PLANET_SIGNIFICATIONS = {
    "Sun": [1, 9, 10],     # Self, father, authority
    "Moon": [4, 2],        # Mother, mind, home
    "Mars": [3, 6],        # Siblings, courage, competition
    "Mercury": [5, 10],    # Intelligence, business
    "Jupiter": [2, 5, 9, 11],  # Wealth, children, fortune, gains
    "Venus": [4, 7, 12],   # Comforts, spouse, pleasures
    "Saturn": [6, 8, 10, 12],  # Service, obstacles, career, losses
    "Rahu": [10, 11],      # Ambition, desires
    "Ketu": [12, 8]        # Spirituality, transformation
}

# Shadbala minimum requirements (in rupas)
SHADBALA_MINIMUMS = {
    "Sun": 390,
    "Moon": 360,
    "Mars": 300,
    "Mercury": 420,
    "Jupiter": 390,
    "Venus": 330,
    "Saturn": 300
}

# Sign to number mapping
SIGN_TO_NUM = {
    "Aries": 1, "Taurus": 2, "Gemini": 3, "Cancer": 4,
    "Leo": 5, "Virgo": 6, "Libra": 7, "Scorpio": 8,
    "Sagittarius": 9, "Capricorn": 10, "Aquarius": 11, "Pisces": 12
}


@dataclass
class TimingWindow:
    """Represents a timing window for predictions."""
    period: str
    start_date: str
    end_date: str
    confidence: float
    layers_aligned: int
    primary_factor: str
    supporting_factors: List[str]
    description: str


class TimingEngine:
    """
    6-Layer Timing Precision Stack

    Combines all timing techniques to find optimal prediction windows.
    """

    def __init__(self, chart_digest: Dict):
        """
        Initialize timing engine with chart data.

        Args:
            chart_digest: Full chart digest with all computations
        """
        self.chart = chart_digest
        self.planets = chart_digest.get("planets", {})
        self.active_dasha = chart_digest.get("active_dasha", {})
        self.houses = chart_digest.get("houses", {})
        self.ashtakavarga = chart_digest.get("ashtakavarga", {})
        self.shadbala = chart_digest.get("shadbala", {})
        self.gochara = chart_digest.get("gochara", {})
        self.tajaka = chart_digest.get("varshaphala", {})

    def compute_timing_windows(
        self,
        topic: str,
        months_ahead: int = 24
    ) -> List[TimingWindow]:
        """
        Compute timing windows for a specific topic.

        Args:
            topic: Life area (career, marriage, etc.)
            months_ahead: How far to look ahead

        Returns:
            List of TimingWindows sorted by confidence
        """
        topic_houses = TOPIC_HOUSES.get(topic, [])
        if not topic_houses:
            return []

        # Layer 1: Analyze Dasha timing
        dasha_analysis = self._analyze_dasha(topic_houses)

        # Layer 2: Analyze Gochara
        gochara_analysis = self._analyze_gochara(topic_houses)

        # Layer 3: Ashtakavarga gate
        ashtakavarga_analysis = self._analyze_ashtakavarga(topic_houses)

        # Layer 4: Tajaka quarterly
        tajaka_analysis = self._analyze_tajaka(topic)

        # Layer 5: Degree precision
        degree_analysis = self._analyze_degree_precision(topic_houses)

        # Layer 6: Shadbala gate
        shadbala_analysis = self._analyze_shadbala(topic_houses)

        # Combine all layers
        windows = self._combine_layers(
            topic=topic,
            dasha=dasha_analysis,
            gochara=gochara_analysis,
            ashtakavarga=ashtakavarga_analysis,
            tajaka=tajaka_analysis,
            degrees=degree_analysis,
            shadbala=shadbala_analysis,
            months_ahead=months_ahead
        )

        return windows

    def _analyze_dasha(self, topic_houses: List[int]) -> Dict:
        """
        Layer 1: Analyze if current dasha lords signify topic houses.

        Returns dict with dasha alignment score and details.
        """
        maha_lord = self.active_dasha.get("maha_dasha", "")
        antar_lord = self.active_dasha.get("antar_dasha", "")

        maha_houses = PLANET_SIGNIFICATIONS.get(maha_lord, [])
        antar_houses = PLANET_SIGNIFICATIONS.get(antar_lord, [])

        # Check if dasha lords signify topic houses
        maha_signifies = any(h in maha_houses for h in topic_houses)
        antar_signifies = any(h in antar_houses for h in topic_houses)

        # Get actual house positions of dasha lords
        maha_position = self.planets.get(maha_lord, {}).get("house", 0)
        antar_position = self.planets.get(antar_lord, {}).get("house", 0)

        maha_in_topic_house = maha_position in topic_houses
        antar_in_topic_house = antar_position in topic_houses

        # Calculate alignment score
        alignment_score = 0
        if maha_signifies:
            alignment_score += 25
        if antar_signifies:
            alignment_score += 20
        if maha_in_topic_house:
            alignment_score += 15
        if antar_in_topic_house:
            alignment_score += 10

        alignment = "strong" if alignment_score >= 40 else "moderate" if alignment_score >= 20 else "weak"

        return {
            "maha_dasha": maha_lord,
            "antar_dasha": antar_lord,
            "maha_signifies_topic": maha_signifies,
            "antar_signifies_topic": antar_signifies,
            "maha_in_topic_house": maha_in_topic_house,
            "antar_in_topic_house": antar_in_topic_house,
            "alignment": alignment,
            "alignment_score": alignment_score,
            "period": f"{self.active_dasha.get('antar_start', '')} to {self.active_dasha.get('antar_end', '')}"
        }

    def _analyze_gochara(self, topic_houses: List[int]) -> Dict:
        """
        Layer 2: Analyze transit positions from Moon.

        Returns gochara analysis for major planets.
        """
        if not self.gochara:
            return {"available": False}

        current_gochara = self.gochara.get("current_gochara", {})
        analysis = {"available": True, "planets": {}}

        # Focus on slow-moving planets (Jupiter, Saturn, Rahu/Ketu)
        for planet in ["Jupiter", "Saturn", "Rahu", "Ketu"]:
            if planet in current_gochara:
                data = current_gochara[planet]
                house = data.get("house_from_moon", 0)

                analysis["planets"][planet] = {
                    "house_from_moon": house,
                    "in_topic_house": house in topic_houses,
                    "favorable": data.get("is_favorable", False),
                    "effect": data.get("effect", "")
                }

        # Check Sade-Sati
        sade_sati = self.gochara.get("sade_sati", {})
        analysis["sade_sati_active"] = sade_sati.get("is_active", False)
        analysis["sade_sati_phase"] = sade_sati.get("phase", "")

        return analysis

    def _analyze_ashtakavarga(self, topic_houses: List[int]) -> Dict:
        """
        Layer 3: Check Ashtakavarga bindu counts for topic houses.

        Houses with 4+ bindus are "open", <4 are "blocked".
        """
        if not self.ashtakavarga:
            return {"available": False}

        analysis = {"available": True, "houses": {}}

        for house in topic_houses:
            # Sum bindus from all planets for this house
            total_bindus = 0
            for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
                planet_av = self.ashtakavarga.get(planet, {})
                house_bindus = planet_av.get(f"house_{house}", 4)
                total_bindus += house_bindus

            # Sarva-ashtakavarga total (337 max)
            avg_bindus = total_bindus / 7 if total_bindus else 4

            gate = "open" if avg_bindus >= 4 else "blocked"
            analysis["houses"][house] = {
                "total_bindus": total_bindus,
                "average": round(avg_bindus, 1),
                "gate": gate
            }

        # Overall gate status
        open_houses = sum(1 for h in analysis["houses"].values() if h["gate"] == "open")
        analysis["overall_gate"] = "open" if open_houses >= len(topic_houses) / 2 else "partial"

        return analysis

    def _analyze_tajaka(self, topic: str) -> Dict:
        """
        Layer 4: Analyze Tajaka annual chart for quarterly timing.

        Returns quarterly windows with favorability.
        """
        if not self.tajaka:
            return {"available": False}

        analysis = {
            "available": True,
            "year_lord": self.tajaka.get("year_lord", {}).get("year_lord", ""),
            "muntha_house": self.tajaka.get("muntha", {}).get("muntha_house", 0),
            "overall": self.tajaka.get("summary", {}).get("overall_assessment", "mixed")
        }

        # Check if Muntha is in topic house
        topic_houses = TOPIC_HOUSES.get(topic, [])
        muntha_house = analysis["muntha_house"]
        analysis["muntha_supports_topic"] = muntha_house in topic_houses

        # Analyze sahams for topic
        sahams = self.tajaka.get("sahams", {})
        saham_mapping = {
            "career": "karma",
            "wealth": "punya",
            "marriage": "vivaha",
            "children": "santana",
            "health": "roga"
        }

        relevant_saham = saham_mapping.get(topic)
        if relevant_saham and relevant_saham in sahams:
            analysis["relevant_saham"] = sahams[relevant_saham]

        # Quarterly assessment (simplified)
        analysis["quarters"] = {
            "Q1": {"favorable": analysis["overall"] in ["favorable", "mixed"], "months": "Jan-Mar"},
            "Q2": {"favorable": analysis["muntha_supports_topic"], "months": "Apr-Jun"},
            "Q3": {"favorable": analysis["overall"] == "favorable", "months": "Jul-Sep"},
            "Q4": {"favorable": analysis["overall"] != "challenging", "months": "Oct-Dec"}
        }

        return analysis

    def _analyze_degree_precision(self, topic_houses: List[int]) -> Dict:
        """
        Layer 5: Analyze degree-level positions for precision.

        Checks for exact aspects, conjunctions, and sensitive degrees.
        """
        analysis = {"factors": []}

        # Get house cusps (simplified - use house sign start)
        lagna_num = self.planets.get("Lagna", {}).get("sign_num", 1)

        for house in topic_houses:
            house_sign_num = ((lagna_num - 1 + house - 1) % 12) + 1

            # Check for planets in house
            for planet, data in self.planets.items():
                if planet == "Lagna":
                    continue

                planet_sign = data.get("sign_num", 0)
                planet_degree = data.get("degree", 0)

                if planet_sign == house_sign_num:
                    # Planet in topic house
                    analysis["factors"].append({
                        "type": "planet_in_house",
                        "planet": planet,
                        "house": house,
                        "degree": planet_degree,
                        "strength": "strong" if 5 < planet_degree < 25 else "moderate"
                    })

        # Check for planetary war (within 1 degree)
        planet_positions = {
            p: (d.get("sign_num", 0) * 30 + d.get("degree", 0))
            for p, d in self.planets.items() if p != "Lagna"
        }

        for p1, pos1 in planet_positions.items():
            for p2, pos2 in planet_positions.items():
                if p1 < p2:  # Avoid duplicates
                    if abs(pos1 - pos2) < 1:
                        analysis["factors"].append({
                            "type": "planetary_war",
                            "planets": [p1, p2],
                            "effect": "intense_energy"
                        })

        return analysis

    def _analyze_shadbala(self, topic_houses: List[int]) -> Dict:
        """
        Layer 6: Apply Shadbala minimum thresholds.

        Planets below threshold have reduced predictive power.
        """
        if not self.shadbala:
            return {"available": False}

        analysis = {"available": True, "planets": {}}

        # Find planets relevant to topic houses
        relevant_planets = set()
        for house in topic_houses:
            for planet, houses in PLANET_SIGNIFICATIONS.items():
                if house in houses:
                    relevant_planets.add(planet)

        # Check Shadbala for relevant planets
        for planet in relevant_planets:
            if planet in self.shadbala:
                strength = self.shadbala[planet]
                # Normalize to rupas (simplified - actual shadbala is complex)
                rupas = strength if isinstance(strength, (int, float)) else 100

                minimum = SHADBALA_MINIMUMS.get(planet, 300)
                adequate = rupas >= minimum

                analysis["planets"][planet] = {
                    "rupas": rupas,
                    "minimum": minimum,
                    "adequate": adequate,
                    "modifier": 1.0 if adequate else 0.7
                }

        # Overall gate
        adequate_count = sum(1 for p in analysis["planets"].values() if p.get("adequate", True))
        analysis["overall_gate"] = "pass" if adequate_count >= len(analysis["planets"]) / 2 else "partial"

        return analysis

    def _combine_layers(
        self,
        topic: str,
        dasha: Dict,
        gochara: Dict,
        ashtakavarga: Dict,
        tajaka: Dict,
        degrees: Dict,
        shadbala: Dict,
        months_ahead: int
    ) -> List[TimingWindow]:
        """
        Combine all 6 layers to produce timing windows.
        """
        windows = []
        today = datetime.now()

        # Generate monthly windows
        for month_offset in range(months_ahead):
            window_date = today + timedelta(days=month_offset * 30)
            month_str = window_date.strftime("%Y-%m")

            # Count aligned layers
            layers_aligned = 0
            supporting_factors = []

            # Layer 1: Dasha
            if dasha.get("alignment") in ["strong", "moderate"]:
                layers_aligned += 1
                supporting_factors.append(f"Dasha: {dasha['maha_dasha']}-{dasha['antar_dasha']} period active")

            # Layer 2: Gochara
            if gochara.get("available"):
                jupiter_ok = gochara.get("planets", {}).get("Jupiter", {}).get("favorable", False)
                saturn_blocked = not gochara.get("planets", {}).get("Saturn", {}).get("favorable", True)

                if jupiter_ok:
                    layers_aligned += 1
                    supporting_factors.append("Jupiter transit favorable")

                if gochara.get("sade_sati_active") and gochara.get("sade_sati_phase") == "peak":
                    supporting_factors.append("Sade-Sati peak phase - challenges possible")

            # Layer 3: Ashtakavarga
            if ashtakavarga.get("available") and ashtakavarga.get("overall_gate") == "open":
                layers_aligned += 1
                supporting_factors.append("Ashtakavarga bindus supportive")

            # Layer 4: Tajaka
            if tajaka.get("available"):
                quarter = self._get_quarter(window_date.month)
                quarter_data = tajaka.get("quarters", {}).get(quarter, {})
                if quarter_data.get("favorable"):
                    layers_aligned += 1
                    supporting_factors.append(f"Tajaka {quarter} favorable")

            # Layer 5: Degrees
            if degrees.get("factors"):
                layers_aligned += 0.5
                supporting_factors.append("Degree factors active")

            # Layer 6: Shadbala
            if shadbala.get("available") and shadbala.get("overall_gate") == "pass":
                layers_aligned += 1
                supporting_factors.append("Shadbala adequate for key planets")

            # Calculate base confidence from layers aligned
            base_confidence = 40 + (layers_aligned * 10)

            # Apply Shadbala modifier to confidence
            shadbala_modifier = 1.0
            if shadbala.get("available"):
                # Average modifier from relevant planets
                planet_modifiers = [
                    p.get("modifier", 1.0)
                    for p in shadbala.get("planets", {}).values()
                ]
                if planet_modifiers:
                    shadbala_modifier = sum(planet_modifiers) / len(planet_modifiers)
                    if shadbala_modifier < 1.0:
                        supporting_factors.append(f"Shadbala reduces confidence by {int((1-shadbala_modifier)*100)}%")

            # Apply Ashtakavarga gate to confidence
            ashtakavarga_modifier = 1.0
            if ashtakavarga.get("available"):
                if ashtakavarga.get("overall_gate") == "blocked":
                    ashtakavarga_modifier = 0.75
                    supporting_factors.append("Ashtakavarga gate partially blocked")
                elif ashtakavarga.get("overall_gate") == "partial":
                    ashtakavarga_modifier = 0.9
                    supporting_factors.append("Ashtakavarga gate partially open")

            # Final confidence with modifiers
            confidence = min(95, base_confidence * shadbala_modifier * ashtakavarga_modifier)

            # Create window if confidence is reasonable
            if layers_aligned >= 2:
                windows.append(TimingWindow(
                    period=month_str,
                    start_date=window_date.strftime("%Y-%m-01"),
                    end_date=(window_date + timedelta(days=29)).strftime("%Y-%m-%d"),
                    confidence=round(confidence, 1),
                    layers_aligned=int(layers_aligned),
                    primary_factor=dasha.get("alignment", "moderate") + " dasha alignment",
                    supporting_factors=supporting_factors[:5],
                    description=self._generate_description(topic, layers_aligned, supporting_factors)
                ))

        # Sort by confidence
        windows.sort(key=lambda x: x.confidence, reverse=True)

        return windows[:10]  # Top 10 windows

    def _get_quarter(self, month: int) -> str:
        """Get quarter label for month."""
        if month <= 3:
            return "Q1"
        elif month <= 6:
            return "Q2"
        elif month <= 9:
            return "Q3"
        else:
            return "Q4"

    def _generate_description(self, topic: str, layers: float, factors: List[str]) -> str:
        """Generate human-readable description."""
        if layers >= 4:
            strength = "highly favorable"
        elif layers >= 3:
            strength = "favorable"
        elif layers >= 2:
            strength = "moderately favorable"
        else:
            strength = "somewhat favorable"

        return f"This period appears {strength} for {topic}. {len(factors)} supporting factors identified."

    def get_summary(self, topic: str) -> Dict:
        """
        Get a summary of timing analysis for a topic.

        Args:
            topic: Life area

        Returns:
            Summary dict with key findings
        """
        windows = self.compute_timing_windows(topic, months_ahead=12)

        if not windows:
            return {
                "topic": topic,
                "status": "no_windows",
                "message": "Unable to identify clear timing windows"
            }

        best_window = windows[0]

        return {
            "topic": topic,
            "status": "windows_found",
            "best_period": best_window.period,
            "best_confidence": best_window.confidence,
            "total_windows": len(windows),
            "high_confidence_windows": len([w for w in windows if w.confidence >= 70]),
            "dasha_period": f"{self.active_dasha.get('maha_dasha')}-{self.active_dasha.get('antar_dasha')}",
            "primary_factor": best_window.primary_factor
        }


def compute_timing_for_prediction(
    chart_digest: Dict,
    topic: str
) -> List[Dict]:
    """
    Convenience function to compute timing windows.

    Args:
        chart_digest: Full chart data
        topic: Prediction topic

    Returns:
        List of timing window dicts
    """
    engine = TimingEngine(chart_digest)
    windows = engine.compute_timing_windows(topic)

    return [
        {
            "period": w.period,
            "start_date": w.start_date,
            "end_date": w.end_date,
            "confidence": w.confidence,
            "layers_aligned": w.layers_aligned,
            "primary_factor": w.primary_factor,
            "supporting_factors": w.supporting_factors,
            "description": w.description
        }
        for w in windows
    ]
