"""
Timing Window Combination Module

Combines multiple timing layers to produce high-confidence prediction windows:
- Triple-alignment detection (Dasha + Transit + Annual)
- Confidence scoring with weighted factors
- 5-year probability distribution
- Primary/secondary window ranking

This module integrates all 6 timing layers for precise event timing.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import math


class WindowPriority(Enum):
    """Priority levels for timing windows."""
    PRIMARY = "primary"
    SECONDARY = "secondary"
    TERTIARY = "tertiary"
    BACKGROUND = "background"


@dataclass
class TimingLayer:
    """Represents analysis from a single timing layer."""
    name: str
    score: float  # 0-100
    weight: float  # Weight for this layer
    active: bool
    details: Dict = field(default_factory=dict)


@dataclass
class CombinedWindow:
    """A timing window with combined layer analysis."""
    period: str
    start_date: str
    end_date: str
    confidence: float  # 0-100
    priority: WindowPriority
    layers_aligned: int
    triple_aligned: bool
    layer_breakdown: Dict[str, float]
    primary_factor: str
    supporting_factors: List[str]
    quarterly_position: str
    probability: float  # For probability distribution
    description: str


# Layer weights for confidence calculation
LAYER_WEIGHTS = {
    "dasha": 0.30,         # Natal promise - most important
    "gochara": 0.20,       # Current transits
    "ashtakavarga": 0.15,  # Bindu gates
    "tajaka": 0.15,        # Annual chart
    "degree": 0.10,        # Precision factors
    "shadbala": 0.10       # Strength factors
}

# Triple alignment bonus
TRIPLE_ALIGNMENT_BONUS = 15


def compute_layer_score(layer_data: Dict, layer_type: str) -> TimingLayer:
    """
    Convert raw layer analysis to normalized score.

    Args:
        layer_data: Analysis from a timing layer
        layer_type: Type of layer (dasha, gochara, etc.)

    Returns:
        TimingLayer with normalized score
    """
    weight = LAYER_WEIGHTS.get(layer_type, 0.1)

    if layer_type == "dasha":
        alignment = layer_data.get("alignment", "weak")
        score_map = {"strong": 90, "moderate": 60, "weak": 30}
        score = score_map.get(alignment, 30)
        active = alignment in ["strong", "moderate"]

        return TimingLayer(
            name="dasha",
            score=score,
            weight=weight,
            active=active,
            details={
                "maha": layer_data.get("maha_dasha", ""),
                "antar": layer_data.get("antar_dasha", ""),
                "alignment": alignment
            }
        )

    elif layer_type == "gochara":
        if not layer_data.get("available", False):
            return TimingLayer("gochara", 50, weight, False, {"status": "unavailable"})

        planets = layer_data.get("planets", {})
        jupiter_ok = planets.get("Jupiter", {}).get("favorable", False)
        saturn_ok = not planets.get("Saturn", {}).get("in_topic_house", True)

        # Score based on major transits
        score = 50
        if jupiter_ok:
            score += 25
        if saturn_ok:
            score += 15
        if not layer_data.get("sade_sati_active", False):
            score += 10

        return TimingLayer(
            name="gochara",
            score=min(100, score),
            weight=weight,
            active=score >= 60,
            details={
                "jupiter_favorable": jupiter_ok,
                "saturn_clear": saturn_ok,
                "sade_sati": layer_data.get("sade_sati_active", False)
            }
        )

    elif layer_type == "ashtakavarga":
        if not layer_data.get("available", False):
            return TimingLayer("ashtakavarga", 50, weight, False, {"status": "unavailable"})

        gate = layer_data.get("overall_gate", "partial")
        score_map = {"open": 85, "partial": 50, "blocked": 25}
        score = score_map.get(gate, 50)

        return TimingLayer(
            name="ashtakavarga",
            score=score,
            weight=weight,
            active=gate == "open",
            details={"gate": gate}
        )

    elif layer_type == "tajaka":
        if not layer_data.get("available", False):
            return TimingLayer("tajaka", 50, weight, False, {"status": "unavailable"})

        overall = layer_data.get("overall", "mixed")
        muntha_ok = layer_data.get("muntha_supports_topic", False)

        score = 50
        if overall == "favorable":
            score += 30
        elif overall == "mixed":
            score += 10
        if muntha_ok:
            score += 15

        return TimingLayer(
            name="tajaka",
            score=min(100, score),
            weight=weight,
            active=score >= 60,
            details={
                "overall": overall,
                "muntha_support": muntha_ok
            }
        )

    elif layer_type == "degree":
        factors = layer_data.get("factors", [])
        modifier = layer_data.get("total_confidence_modifier", 0)

        # Convert modifier to score (centered around 60)
        score = 60 + modifier

        return TimingLayer(
            name="degree",
            score=max(0, min(100, score)),
            weight=weight,
            active=modifier > 0,
            details={
                "factor_count": len(factors),
                "modifier": modifier
            }
        )

    elif layer_type == "shadbala":
        if not layer_data.get("available", False):
            return TimingLayer("shadbala", 50, weight, False, {"status": "unavailable"})

        gate = layer_data.get("overall_gate", "partial")
        score_map = {"pass": 80, "partial": 50, "fail": 25}
        score = score_map.get(gate, 50)

        return TimingLayer(
            name="shadbala",
            score=score,
            weight=weight,
            active=gate == "pass",
            details={"gate": gate}
        )

    return TimingLayer(layer_type, 50, 0.1, False, {})


def detect_triple_alignment(layers: Dict[str, TimingLayer]) -> bool:
    """
    Detect triple alignment (Dasha + Gochara + Tajaka all active).

    Triple alignment significantly increases prediction confidence.
    """
    primary_layers = ["dasha", "gochara", "tajaka"]
    active_count = sum(1 for l in primary_layers if layers.get(l, TimingLayer("", 0, 0, False)).active)
    return active_count >= 3


def calculate_combined_confidence(
    layers: Dict[str, TimingLayer],
    triple_aligned: bool
) -> float:
    """
    Calculate combined confidence from all layers.

    Uses weighted average with triple alignment bonus.
    """
    weighted_sum = 0
    total_weight = 0

    for layer_name, layer in layers.items():
        weighted_sum += layer.score * layer.weight
        total_weight += layer.weight

    if total_weight == 0:
        base_confidence = 50
    else:
        base_confidence = weighted_sum / total_weight

    # Apply triple alignment bonus
    if triple_aligned:
        base_confidence += TRIPLE_ALIGNMENT_BONUS

    return min(98, base_confidence)


def determine_priority(
    confidence: float,
    triple_aligned: bool,
    layers_aligned: int
) -> WindowPriority:
    """Determine window priority based on confidence and alignment."""
    if confidence >= 80 or (triple_aligned and confidence >= 70):
        return WindowPriority.PRIMARY
    elif confidence >= 65 or layers_aligned >= 4:
        return WindowPriority.SECONDARY
    elif confidence >= 50:
        return WindowPriority.TERTIARY
    else:
        return WindowPriority.BACKGROUND


def get_quarterly_position(date: datetime) -> str:
    """Get quarter label for a date."""
    month = date.month
    if month <= 3:
        return "Q1"
    elif month <= 6:
        return "Q2"
    elif month <= 9:
        return "Q3"
    else:
        return "Q4"


def generate_window_description(
    topic: str,
    priority: WindowPriority,
    triple_aligned: bool,
    layers_aligned: int,
    primary_factor: str
) -> str:
    """Generate human-readable window description."""
    strength_map = {
        WindowPriority.PRIMARY: "highly favorable",
        WindowPriority.SECONDARY: "favorable",
        WindowPriority.TERTIARY: "moderately favorable",
        WindowPriority.BACKGROUND: "somewhat supportive"
    }

    strength = strength_map.get(priority, "mixed")
    triple_text = " with triple layer alignment" if triple_aligned else ""

    return (
        f"This period appears {strength} for {topic}{triple_text}. "
        f"{layers_aligned} timing layers are supportive. Primary factor: {primary_factor}."
    )


def combine_timing_windows(
    topic: str,
    dasha_analysis: Dict,
    gochara_analysis: Dict,
    ashtakavarga_analysis: Dict,
    tajaka_analysis: Dict,
    degree_analysis: Dict,
    shadbala_analysis: Dict,
    months_ahead: int = 24
) -> List[CombinedWindow]:
    """
    Combine all timing layers to produce ranked windows.

    Args:
        topic: Life area being analyzed
        *_analysis: Analysis from each timing layer
        months_ahead: How far to look (default 24 months)

    Returns:
        List of CombinedWindow sorted by confidence
    """
    windows = []
    today = datetime.now()

    # Process each layer once
    layers = {
        "dasha": compute_layer_score(dasha_analysis, "dasha"),
        "gochara": compute_layer_score(gochara_analysis, "gochara"),
        "ashtakavarga": compute_layer_score(ashtakavarga_analysis, "ashtakavarga"),
        "tajaka": compute_layer_score(tajaka_analysis, "tajaka"),
        "degree": compute_layer_score(degree_analysis, "degree"),
        "shadbala": compute_layer_score(shadbala_analysis, "shadbala")
    }

    # Check triple alignment
    triple_aligned = detect_triple_alignment(layers)

    # Count aligned layers
    layers_aligned = sum(1 for l in layers.values() if l.active)

    # Calculate base confidence
    base_confidence = calculate_combined_confidence(layers, triple_aligned)

    # Layer breakdown
    layer_breakdown = {name: round(layer.score, 1) for name, layer in layers.items()}

    # Determine primary factor
    primary_factor = max(layers.items(), key=lambda x: x[1].score * x[1].weight)[0]
    primary_factor_text = f"{primary_factor} ({layers[primary_factor].details})"

    # Supporting factors
    supporting = [
        name for name, layer in layers.items()
        if layer.active and name != primary_factor
    ]

    # Generate monthly windows
    for month_offset in range(months_ahead):
        window_date = today + timedelta(days=month_offset * 30)
        month_str = window_date.strftime("%Y-%m")
        quarter = get_quarterly_position(window_date)

        # Apply quarterly variation from Tajaka
        quarterly_modifier = 0
        if tajaka_analysis.get("available"):
            quarter_data = tajaka_analysis.get("quarters", {}).get(quarter, {})
            if quarter_data.get("favorable"):
                quarterly_modifier = 5
            elif not quarter_data.get("favorable", True):
                quarterly_modifier = -5

        period_confidence = min(98, base_confidence + quarterly_modifier)

        # Determine priority
        priority = determine_priority(period_confidence, triple_aligned, layers_aligned)

        # Calculate probability (for distribution)
        probability = period_confidence / 100

        windows.append(CombinedWindow(
            period=month_str,
            start_date=window_date.strftime("%Y-%m-01"),
            end_date=(window_date + timedelta(days=29)).strftime("%Y-%m-%d"),
            confidence=round(period_confidence, 1),
            priority=priority,
            layers_aligned=layers_aligned,
            triple_aligned=triple_aligned,
            layer_breakdown=layer_breakdown,
            primary_factor=primary_factor_text,
            supporting_factors=supporting,
            quarterly_position=quarter,
            probability=round(probability, 3),
            description=generate_window_description(
                topic, priority, triple_aligned, layers_aligned, primary_factor
            )
        ))

    # Sort by confidence descending
    windows.sort(key=lambda w: w.confidence, reverse=True)

    return windows


def compute_probability_distribution(
    windows: List[CombinedWindow],
    years: int = 5
) -> Dict:
    """
    Generate probability distribution over time.

    Useful for visualizing when events are most likely.
    """
    # Filter to requested years
    max_months = years * 12
    filtered = windows[:max_months]

    # Group by year
    yearly_dist = {}
    for window in filtered:
        year = window.period.split("-")[0]
        if year not in yearly_dist:
            yearly_dist[year] = {"windows": 0, "total_confidence": 0, "max_confidence": 0}

        yearly_dist[year]["windows"] += 1
        yearly_dist[year]["total_confidence"] += window.confidence
        yearly_dist[year]["max_confidence"] = max(
            yearly_dist[year]["max_confidence"],
            window.confidence
        )

    # Calculate yearly averages
    for year in yearly_dist:
        yearly_dist[year]["avg_confidence"] = round(
            yearly_dist[year]["total_confidence"] / yearly_dist[year]["windows"], 1
        )

    # Group by quarter
    quarterly_dist = {}
    for window in filtered:
        year_quarter = f"{window.period.split('-')[0]}-{window.quarterly_position}"
        if year_quarter not in quarterly_dist:
            quarterly_dist[year_quarter] = {"windows": 0, "avg_confidence": 0}

        quarterly_dist[year_quarter]["windows"] += 1
        quarterly_dist[year_quarter]["avg_confidence"] += window.confidence

    # Finalize quarterly averages
    for qtr in quarterly_dist:
        quarterly_dist[qtr]["avg_confidence"] = round(
            quarterly_dist[qtr]["avg_confidence"] / quarterly_dist[qtr]["windows"], 1
        )

    # Find best periods
    best_window = max(filtered, key=lambda w: w.confidence)
    best_year = max(yearly_dist.items(), key=lambda x: x[1]["avg_confidence"])

    return {
        "yearly_distribution": yearly_dist,
        "quarterly_distribution": quarterly_dist,
        "best_single_period": {
            "period": best_window.period,
            "confidence": best_window.confidence,
            "priority": best_window.priority.value
        },
        "best_year": {
            "year": best_year[0],
            "avg_confidence": best_year[1]["avg_confidence"],
            "peak_confidence": best_year[1]["max_confidence"]
        },
        "total_windows_analyzed": len(filtered),
        "primary_windows": len([w for w in filtered if w.priority == WindowPriority.PRIMARY]),
        "secondary_windows": len([w for w in filtered if w.priority == WindowPriority.SECONDARY])
    }


def rank_windows(
    windows: List[CombinedWindow],
    top_n: int = 10
) -> Dict:
    """
    Rank and categorize windows.

    Returns primary, secondary, and tertiary windows separately.
    """
    sorted_windows = sorted(windows, key=lambda w: w.confidence, reverse=True)

    primary = [w for w in sorted_windows if w.priority == WindowPriority.PRIMARY][:top_n]
    secondary = [w for w in sorted_windows if w.priority == WindowPriority.SECONDARY][:top_n]
    tertiary = [w for w in sorted_windows if w.priority == WindowPriority.TERTIARY][:5]

    return {
        "primary_windows": [
            {
                "period": w.period,
                "confidence": w.confidence,
                "triple_aligned": w.triple_aligned,
                "description": w.description
            }
            for w in primary
        ],
        "secondary_windows": [
            {
                "period": w.period,
                "confidence": w.confidence,
                "description": w.description
            }
            for w in secondary
        ],
        "tertiary_windows": [
            {
                "period": w.period,
                "confidence": w.confidence
            }
            for w in tertiary
        ],
        "summary": {
            "total_primary": len(primary),
            "total_secondary": len(secondary),
            "highest_confidence": primary[0].confidence if primary else 0,
            "triple_alignments": len([w for w in windows if w.triple_aligned])
        }
    }


def get_timing_recommendation(
    ranked_windows: Dict,
    topic: str
) -> str:
    """
    Generate timing recommendation text.

    Args:
        ranked_windows: From rank_windows()
        topic: Life area

    Returns:
        Human-readable recommendation
    """
    primary = ranked_windows.get("primary_windows", [])
    summary = ranked_windows.get("summary", {})

    if not primary:
        return (
            f"No strongly favorable timing windows identified for {topic} "
            f"in the analysis period. Consider consulting secondary windows "
            f"or waiting for more favorable planetary alignments."
        )

    best = primary[0]
    triple_count = summary.get("triple_alignments", 0)

    recommendation = (
        f"For {topic}, the most favorable period is {best['period']} "
        f"with {best['confidence']}% confidence. "
    )

    if best.get("triple_aligned"):
        recommendation += "This period shows triple layer alignment (Dasha-Transit-Annual), indicating strong cosmic support. "

    if len(primary) > 1:
        other_periods = ", ".join(w["period"] for w in primary[1:3])
        recommendation += f"Other primary windows: {other_periods}. "

    if triple_count > 1:
        recommendation += f"A total of {triple_count} periods show triple alignment in the forecast period."

    return recommendation
