"""
Prediction Generator
====================

Phase 4: Prediction Generation

Generates multi-year forecasts using trained ML models.
Combines astrological timing (dasha/transit) with learned patterns.

Features:
- 10-year life forecasts
- Category-specific predictions
- Timing window identification
- Confidence calibration
- Interpretable explanations
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from .feature_extractor import DeepMatrixExtractor
from .pattern_discovery import PatternDiscoveryEngine, DiscoveredPattern
from .outcome_models import EventCategory


@dataclass
class PredictionWindow:
    """A time window with predicted outcomes."""
    start_date: date
    end_date: date
    duration_months: int

    # Predictions by category
    overall_score: float
    category_scores: Dict[str, float]

    # Confidence
    confidence: float
    data_quality: str  # high, medium, low

    # Astrological context
    mahadasha_lord: str
    antardasha_lord: str
    transit_summary: str

    # Top influences
    positive_factors: List[str]
    challenging_factors: List[str]

    # Matched patterns
    matched_patterns: List[str]


@dataclass
class LifeForecast:
    """Complete life forecast for a person."""
    chart_id: str
    generated_at: datetime
    forecast_years: int
    dob: date

    # Time windows
    windows: List[PredictionWindow]

    # Summary by category
    category_forecasts: Dict[str, Dict[str, Any]]

    # Key periods
    best_periods: List[PredictionWindow]
    challenging_periods: List[PredictionWindow]

    # Overall trajectory
    life_phase: str
    general_theme: str

    # Model metadata
    model_version: str
    feature_version: str
    confidence_level: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "chart_id": self.chart_id,
            "generated_at": self.generated_at.isoformat(),
            "forecast_years": self.forecast_years,
            "dob": self.dob.isoformat(),
            "windows": [
                {
                    "start_date": w.start_date.isoformat(),
                    "end_date": w.end_date.isoformat(),
                    "duration_months": w.duration_months,
                    "overall_score": round(w.overall_score, 3),
                    "category_scores": {k: round(v, 3) for k, v in w.category_scores.items()},
                    "confidence": round(w.confidence, 3),
                    "mahadasha_lord": w.mahadasha_lord,
                    "antardasha_lord": w.antardasha_lord,
                    "transit_summary": w.transit_summary,
                    "positive_factors": w.positive_factors,
                    "challenging_factors": w.challenging_factors,
                    "matched_patterns": w.matched_patterns
                }
                for w in self.windows
            ],
            "category_forecasts": self.category_forecasts,
            "best_periods": [
                {
                    "start_date": p.start_date.isoformat(),
                    "end_date": p.end_date.isoformat(),
                    "overall_score": round(p.overall_score, 3)
                }
                for p in self.best_periods
            ],
            "challenging_periods": [
                {
                    "start_date": p.start_date.isoformat(),
                    "end_date": p.end_date.isoformat(),
                    "overall_score": round(p.overall_score, 3)
                }
                for p in self.challenging_periods
            ],
            "life_phase": self.life_phase,
            "general_theme": self.general_theme,
            "model_version": self.model_version,
            "feature_version": self.feature_version,
            "confidence_level": self.confidence_level
        }


class PredictionGenerator:
    """
    Generates predictions using trained ML models and astrological timing.

    The generator:
    1. Extracts features for future time points
    2. Uses trained models to predict outcomes
    3. Identifies timing windows based on dasha/transits
    4. Matches patterns from training
    5. Generates interpretable forecasts
    """

    def __init__(
        self,
        model_dir: Optional[str] = None,
        extractor: Optional[DeepMatrixExtractor] = None
    ):
        """
        Initialize prediction generator.

        Args:
            model_dir: Directory containing trained models
            extractor: Feature extractor instance
        """
        self.extractor = extractor or DeepMatrixExtractor()
        self.engine = PatternDiscoveryEngine()

        if model_dir:
            try:
                self.engine.load_models(model_dir)
                self.models_loaded = True
            except Exception as e:
                print(f"Could not load models: {e}")
                self.models_loaded = False
        else:
            self.models_loaded = False

    def generate_forecast(
        self,
        chart_digest: Dict,
        dob: str,
        forecast_years: int = 10,
        window_months: int = 3,
        categories: Optional[List[EventCategory]] = None
    ) -> LifeForecast:
        """
        Generate a multi-year life forecast.

        Args:
            chart_digest: Birth chart data
            dob: Date of birth (YYYY-MM-DD)
            forecast_years: Number of years to forecast
            window_months: Size of each prediction window
            categories: Categories to include (default: all)

        Returns:
            Complete LifeForecast
        """
        birth_date = date.fromisoformat(dob)
        start_date = date.today()
        end_date = start_date + relativedelta(years=forecast_years)

        # Generate windows
        windows = self._generate_windows(
            chart_digest, dob, start_date, end_date, window_months
        )

        # Categorize windows
        best_periods = sorted(windows, key=lambda w: w.overall_score, reverse=True)[:5]
        challenging_periods = sorted(windows, key=lambda w: w.overall_score)[:5]

        # Calculate category forecasts
        category_forecasts = self._summarize_by_category(windows, categories)

        # Determine life phase
        age = (start_date - birth_date).days / 365.25
        life_phase = self._get_life_phase(age)

        # Generate theme
        general_theme = self._generate_theme(windows, chart_digest)

        # Confidence based on model quality
        if self.models_loaded:
            confidence_level = "high" if len(self.engine.training_results) > 0 else "medium"
        else:
            confidence_level = "low"

        forecast = LifeForecast(
            chart_id=chart_digest.get("id", "unknown"),
            generated_at=datetime.now(),
            forecast_years=forecast_years,
            dob=birth_date,
            windows=windows,
            category_forecasts=category_forecasts,
            best_periods=best_periods,
            challenging_periods=challenging_periods,
            life_phase=life_phase,
            general_theme=general_theme,
            model_version=self.engine.config.model_type if self.models_loaded else "rule_based",
            feature_version=self.extractor.VERSION,
            confidence_level=confidence_level
        )

        return forecast

    def _generate_windows(
        self,
        chart_digest: Dict,
        dob: str,
        start_date: date,
        end_date: date,
        window_months: int
    ) -> List[PredictionWindow]:
        """Generate prediction windows for the forecast period."""
        windows = []
        current = start_date

        while current < end_date:
            window_end = min(
                current + relativedelta(months=window_months),
                end_date
            )

            # Get midpoint for feature extraction
            midpoint = current + (window_end - current) / 2
            target_datetime = datetime.combine(midpoint, datetime.min.time())

            # Extract features
            features = self.extractor.extract(
                chart_digest,
                target_date=target_datetime,
                dob=dob,
                include_extended=True
            )

            # Get predictions
            if self.models_loaded:
                predictions = self._get_ml_predictions(features.full_vector)
            else:
                predictions = self._get_rule_based_predictions(chart_digest, target_datetime, dob)

            # Get dasha context
            from .dasha_features import compute_dasha_for_date
            moon_lon = chart_digest.get("planets", {}).get("Moon", {}).get("longitude", 0.0)
            dasha = compute_dasha_for_date(moon_lon, dob, target_datetime)

            # Get transit summary
            transit_summary = self._get_transit_summary(chart_digest, target_datetime)

            # Get factors
            positive, challenging = self._get_influence_factors(features, chart_digest, target_datetime, dob)

            # Match patterns
            matched_patterns = self._match_patterns(features.full_vector)

            window = PredictionWindow(
                start_date=current,
                end_date=window_end,
                duration_months=window_months,
                overall_score=predictions["overall"],
                category_scores=predictions.get("categories", {}),
                confidence=predictions.get("confidence", 0.5),
                data_quality="high" if self.models_loaded else "low",
                mahadasha_lord=dasha["mahadasha"]["lord"],
                antardasha_lord=dasha["antardasha"]["lord"],
                transit_summary=transit_summary,
                positive_factors=positive,
                challenging_factors=challenging,
                matched_patterns=matched_patterns
            )

            windows.append(window)
            current = window_end

        return windows

    def _get_ml_predictions(self, features: np.ndarray) -> Dict[str, Any]:
        """Get predictions from trained ML models."""
        predictions = {"categories": {}}

        # Overall prediction
        if "overall" in self.engine.models:
            overall_pred = self.engine.predict(features, "overall")
            predictions["overall"] = float(overall_pred[0])
        else:
            predictions["overall"] = 0.5

        # Category predictions
        for category in EventCategory:
            task_name = f"{category.value}_outcome"
            if task_name in self.engine.models:
                pred = self.engine.predict(features, task_name)
                predictions["categories"][category.value] = float(pred[0])

        # Confidence from validation metrics
        if "overall" in self.engine.training_results:
            result = self.engine.training_results["overall"]
            # Higher R2 = higher confidence
            predictions["confidence"] = max(0.3, min(0.9, 0.5 + result.val_r2 * 0.4))
        else:
            predictions["confidence"] = 0.5

        return predictions

    def _get_rule_based_predictions(
        self,
        chart_digest: Dict,
        target_date: datetime,
        dob: str
    ) -> Dict[str, Any]:
        """Get predictions using astrological rules (fallback when no ML model)."""
        from .timing_features import compute_event_windows, compute_age_progression
        from .extended_transit_features import get_extended_transit_summary

        # Get timing windows
        windows = compute_event_windows(chart_digest, target_date, dob)
        age_info = compute_age_progression(dob, target_date)

        # Base score starts neutral
        overall = 0.5

        # Adjust based on timing indicators
        if windows["career_window"] > 0.5:
            overall += 0.1
        if windows["marriage_window"] > 0.5:
            overall += 0.05
        if windows["health_concern"] > 0.5:
            overall -= 0.15

        # Saturn return periods
        if age_info["saturn_return_1"] > 0 or age_info["saturn_return_2"] > 0:
            overall -= 0.1  # Challenging but transformative

        # Jupiter return
        if age_info["jupiter_return_1"] > 0 or age_info["jupiter_return_2"] > 0:
            overall += 0.1

        # Get transit effects
        transit_summary = get_extended_transit_summary(chart_digest)
        overall += transit_summary.get("timing_score", 0) * 0.2

        # Clamp to valid range
        overall = max(0.1, min(0.9, overall))

        return {
            "overall": overall,
            "categories": {
                "career": min(0.9, windows["career_window"] + 0.3),
                "relationship": min(0.9, windows["marriage_window"] + 0.3),
                "health": max(0.1, 0.7 - windows["health_concern"]),
                "finance": 0.5 + transit_summary.get("timing_score", 0) * 0.2
            },
            "confidence": 0.4  # Lower confidence for rule-based
        }

    def _get_transit_summary(self, chart_digest: Dict, target_date: datetime) -> str:
        """Generate transit summary text."""
        from .extended_transit_features import get_extended_transit_summary

        summary = get_extended_transit_summary(chart_digest)

        parts = []

        # Double transits
        if summary.get("double_transits"):
            for house, info in list(summary["double_transits"].items())[:2]:
                parts.append(f"Jupiter-Saturn double transit to {house}th house")

        # Timing score
        score = summary.get("timing_score", 0)
        if score > 0.6:
            parts.append("Favorable transit period")
        elif score < 0.3:
            parts.append("Challenging transits")

        return "; ".join(parts) if parts else "Mixed transit influences"

    def _get_influence_factors(
        self,
        features,
        chart_digest: Dict,
        target_date: datetime,
        dob: str
    ) -> Tuple[List[str], List[str]]:
        """Identify positive and challenging factors."""
        positive = []
        challenging = []

        # Check dasha lords
        from .dasha_features import compute_dasha_for_date, get_dasha_lord_relationship
        moon_lon = chart_digest.get("planets", {}).get("Moon", {}).get("longitude", 0.0)
        dasha = compute_dasha_for_date(moon_lon, dob, target_date)

        md_lord = dasha["mahadasha"]["lord"]
        ad_lord = dasha["antardasha"]["lord"]

        # Dasha lord quality
        harmony = get_dasha_lord_relationship(md_lord, ad_lord)

        if harmony > 0.6:
            positive.append(f"Harmonious {md_lord}-{ad_lord} dasha period")
        elif harmony < 0.3:
            challenging.append(f"Tense {md_lord}-{ad_lord} dasha combination")

        # Check for benefic/malefic dashas
        benefic_lords = ["Jupiter", "Venus", "Mercury", "Moon"]
        if md_lord in benefic_lords:
            positive.append(f"Benefic {md_lord} Mahadasha")

        malefic_lords = ["Saturn", "Mars", "Rahu", "Ketu"]
        if md_lord in malefic_lords:
            challenging.append(f"{md_lord} Mahadasha requires patience")

        # Check timing features
        from .timing_features import compute_age_progression
        age_info = compute_age_progression(dob, target_date)

        # Matured planets
        matured = [p for p, v in age_info["matured_planets"].items() if v >= 1.0]
        if matured:
            positive.append(f"Planets matured: {', '.join(matured[:3])}")

        return positive[:5], challenging[:5]

    def _match_patterns(self, features: np.ndarray) -> List[str]:
        """Find patterns that match the current features."""
        if not self.engine.discovered_patterns:
            return []

        matched = []
        for pattern in self.engine.discovered_patterns:
            if pattern.cluster_center is not None:
                # Calculate distance to cluster center
                if len(features) >= len(pattern.cluster_center):
                    center_features = features[:len(pattern.cluster_center)]
                    distance = np.linalg.norm(center_features - pattern.cluster_center)

                    # Match if close to center
                    if distance < 5.0:  # Threshold
                        matched.append(pattern.name)

        return matched[:3]

    def _summarize_by_category(
        self,
        windows: List[PredictionWindow],
        categories: Optional[List[EventCategory]] = None
    ) -> Dict[str, Dict[str, Any]]:
        """Summarize predictions by category."""
        if categories is None:
            categories = list(EventCategory)

        summaries = {}

        for category in categories:
            cat_name = category.value

            # Get scores for this category across all windows
            scores = [
                w.category_scores.get(cat_name, w.overall_score)
                for w in windows
            ]

            if not scores:
                continue

            # Calculate statistics
            avg_score = np.mean(scores)
            peak_score = max(scores)
            low_score = min(scores)

            # Find best window
            best_idx = np.argmax(scores)
            best_window = windows[best_idx]

            summaries[cat_name] = {
                "average_outlook": round(avg_score, 3),
                "peak_period": {
                    "score": round(peak_score, 3),
                    "start": best_window.start_date.isoformat(),
                    "end": best_window.end_date.isoformat()
                },
                "trend": "improving" if scores[-1] > scores[0] else "challenging",
                "key_dasha": best_window.mahadasha_lord
            }

        return summaries

    def _get_life_phase(self, age: float) -> str:
        """Determine current life phase based on age."""
        if age < 18:
            return "Youth & Education"
        elif age < 28:
            return "Early Career & Identity"
        elif age < 35:
            return "Establishment & Growth"
        elif age < 42:
            return "Achievement & Responsibility"
        elif age < 50:
            return "Mastery & Mentorship"
        elif age < 60:
            return "Wisdom & Transition"
        else:
            return "Legacy & Reflection"

    def _generate_theme(self, windows: List[PredictionWindow], chart_digest: Dict) -> str:
        """Generate overall theme for the forecast period."""
        if not windows:
            return "Insufficient data for theme generation"

        avg_score = np.mean([w.overall_score for w in windows])

        # Get dominant dasha
        dasha_counts = {}
        for w in windows:
            md = w.mahadasha_lord
            dasha_counts[md] = dasha_counts.get(md, 0) + 1

        dominant_dasha = max(dasha_counts.items(), key=lambda x: x[1])[0]

        # Theme based on dasha and score
        dasha_themes = {
            "Sun": "self-expression and authority",
            "Moon": "emotional growth and nurturing",
            "Mars": "action and initiative",
            "Mercury": "communication and learning",
            "Jupiter": "expansion and wisdom",
            "Venus": "relationships and creativity",
            "Saturn": "discipline and structure",
            "Rahu": "ambition and unconventional paths",
            "Ketu": "spiritual growth and letting go"
        }

        base_theme = dasha_themes.get(dominant_dasha, "growth")

        if avg_score > 0.65:
            return f"A period of {base_theme} with favorable opportunities"
        elif avg_score > 0.45:
            return f"A balanced period focused on {base_theme}"
        else:
            return f"A transformative period requiring patience in {base_theme}"


# ============================================
# API Integration
# ============================================

async def generate_forecast_api(
    chart_id: str,
    chart_digest: Dict,
    dob: str,
    years: int = 10,
    model_dir: Optional[str] = None
) -> Dict[str, Any]:
    """
    API endpoint for generating forecasts.

    Returns JSON-serializable forecast data.
    """
    generator = PredictionGenerator(model_dir=model_dir)
    forecast = generator.generate_forecast(
        chart_digest=chart_digest,
        dob=dob,
        forecast_years=years
    )
    return forecast.to_dict()
