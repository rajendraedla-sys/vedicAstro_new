"""
Deep Matrix Feature Extractor
=============================

Main orchestrator that extracts 2,500+ astrological features from a birth chart.

This module provides:
- FeatureVector: Complete feature vector dataclass
- DeepMatrixExtractor: Main extraction orchestrator

Feature Groups (2,583 total):
- Planet features: 63
- Dignity features: 54
- Combustion features: 32
- Retrograde features: 21
- Aspect features: 405
- Conjunction features: 180
- Dispositor features: 45
- House lord features: 96
- Karaka features: 50
- Nakshatra features: 90
- Yoga features: 200
- Divisional features: 150
- Shadbala features: 63
- Ashtakavarga features: 84
- Dasha features: 100
- Transit features: 200
- Extended Yoga features: 100
- Extended Divisional features: 150
- House Composite features: 100
- Strength Composite features: 70
- Extended Transit features: 100
- Timing features: 50
- Relationship features: 80 (VedAstro-inspired marriage/partnership analysis)

Usage:
    from backend.deep_matrix import DeepMatrixExtractor

    extractor = DeepMatrixExtractor()
    features = extractor.extract(chart_digest, target_date=event_date, dob=dob)

    # Get full numpy array
    vector = features.full_vector  # 2503 dimensional

    # Get as dictionary for storage
    data = features.to_dict()
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import numpy as np

from .constants import PLANETS, SIGNS, NAKSHATRAS
from .feature_schema import get_schema

# Import all feature extractors - Core (1833 features)
from .planet_features import extract_planet_features
from .dignity_features import extract_dignity_features
from .combustion_features import extract_combustion_features
from .retrograde_features import extract_retrograde_features
from .aspect_features import extract_aspect_features
from .conjunction_features import extract_conjunction_features
from .dispositor_features import extract_dispositor_features
from .house_lord_features import extract_house_lord_features
from .karaka_features import extract_karaka_features
from .nakshatra_features import extract_nakshatra_features
from .yoga_features import extract_yoga_features
from .divisional_features import extract_divisional_features
from .shadbala_features import extract_shadbala_features
from .ashtakavarga_features import extract_ashtakavarga_features
from .dasha_features import extract_dasha_features
from .transit_features import extract_transit_features

# Import extended feature extractors (+670 features)
from .extended_yoga_features import extract_extended_yoga_features
from .extended_divisional_features import extract_extended_divisional_features
from .house_composite_features import extract_house_composite_features
from .strength_composite_features import extract_strength_composite_features
from .extended_transit_features import extract_extended_transit_features
from .timing_features import extract_timing_features

# Import specialized feature extractors (+80 features)
from .relationship_features import extract_relationship_features


@dataclass
class FeatureVector:
    """
    Complete feature vector for a chart at a point in time.

    Contains all extracted features organized by category,
    plus metadata for tracking and reproducibility.
    """

    # Metadata
    chart_id: str
    extraction_time: datetime
    target_date: datetime
    extractor_version: str = "2.1.0"

    # Core Feature groups (1833 features)
    planet_features: np.ndarray = field(default_factory=lambda: np.array([]))       # 63
    dignity_features: np.ndarray = field(default_factory=lambda: np.array([]))      # 54
    combustion_features: np.ndarray = field(default_factory=lambda: np.array([]))   # 32
    retrograde_features: np.ndarray = field(default_factory=lambda: np.array([]))   # 21
    aspect_features: np.ndarray = field(default_factory=lambda: np.array([]))       # 405
    conjunction_features: np.ndarray = field(default_factory=lambda: np.array([]))  # 180
    dispositor_features: np.ndarray = field(default_factory=lambda: np.array([]))   # 45
    house_lord_features: np.ndarray = field(default_factory=lambda: np.array([]))   # 96
    karaka_features: np.ndarray = field(default_factory=lambda: np.array([]))       # 50
    nakshatra_features: np.ndarray = field(default_factory=lambda: np.array([]))    # 90
    yoga_features: np.ndarray = field(default_factory=lambda: np.array([]))         # 200
    divisional_features: np.ndarray = field(default_factory=lambda: np.array([]))   # 150
    shadbala_features: np.ndarray = field(default_factory=lambda: np.array([]))     # 63
    ashtakavarga_features: np.ndarray = field(default_factory=lambda: np.array([])) # 84
    dasha_features: np.ndarray = field(default_factory=lambda: np.array([]))        # 100
    transit_features: np.ndarray = field(default_factory=lambda: np.array([]))      # 200

    # Extended Feature groups (+670 features)
    extended_yoga_features: np.ndarray = field(default_factory=lambda: np.array([]))       # 100
    extended_divisional_features: np.ndarray = field(default_factory=lambda: np.array([])) # 150
    house_composite_features: np.ndarray = field(default_factory=lambda: np.array([]))     # 100
    strength_composite_features: np.ndarray = field(default_factory=lambda: np.array([]))  # 70
    extended_transit_features: np.ndarray = field(default_factory=lambda: np.array([]))    # 100
    timing_features: np.ndarray = field(default_factory=lambda: np.array([]))              # 50

    # Specialized Feature groups (+80 features)
    relationship_features: np.ndarray = field(default_factory=lambda: np.array([]))        # 80

    @property
    def full_vector(self) -> np.ndarray:
        """
        Concatenate all features into single vector.

        Returns:
            numpy array with 2583 features
        """
        arrays = [
            # Core features (1833)
            self.planet_features,
            self.dignity_features,
            self.combustion_features,
            self.retrograde_features,
            self.aspect_features,
            self.conjunction_features,
            self.dispositor_features,
            self.house_lord_features,
            self.karaka_features,
            self.nakshatra_features,
            self.yoga_features,
            self.divisional_features,
            self.shadbala_features,
            self.ashtakavarga_features,
            self.dasha_features,
            self.transit_features,
            # Extended features (+670)
            self.extended_yoga_features,
            self.extended_divisional_features,
            self.house_composite_features,
            self.strength_composite_features,
            self.extended_transit_features,
            self.timing_features,
            # Specialized features (+80)
            self.relationship_features
        ]

        # Filter out empty arrays
        non_empty = [arr for arr in arrays if arr.size > 0]

        if not non_empty:
            return np.array([], dtype=np.float32)

        return np.concatenate(non_empty)

    @property
    def dimension(self) -> int:
        """Get total number of features."""
        return len(self.full_vector)

    @property
    def feature_counts(self) -> Dict[str, int]:
        """Get feature counts by group."""
        return {
            # Core features
            "planet": len(self.planet_features),
            "dignity": len(self.dignity_features),
            "combustion": len(self.combustion_features),
            "retrograde": len(self.retrograde_features),
            "aspect": len(self.aspect_features),
            "conjunction": len(self.conjunction_features),
            "dispositor": len(self.dispositor_features),
            "house_lord": len(self.house_lord_features),
            "karaka": len(self.karaka_features),
            "nakshatra": len(self.nakshatra_features),
            "yoga": len(self.yoga_features),
            "divisional": len(self.divisional_features),
            "shadbala": len(self.shadbala_features),
            "ashtakavarga": len(self.ashtakavarga_features),
            "dasha": len(self.dasha_features),
            "transit": len(self.transit_features),
            # Extended features
            "extended_yoga": len(self.extended_yoga_features),
            "extended_divisional": len(self.extended_divisional_features),
            "house_composite": len(self.house_composite_features),
            "strength_composite": len(self.strength_composite_features),
            "extended_transit": len(self.extended_transit_features),
            "timing": len(self.timing_features),
            # Specialized features
            "relationship": len(self.relationship_features),
            # Totals
            "core_total": sum([
                len(self.planet_features), len(self.dignity_features),
                len(self.combustion_features), len(self.retrograde_features),
                len(self.aspect_features), len(self.conjunction_features),
                len(self.dispositor_features), len(self.house_lord_features),
                len(self.karaka_features), len(self.nakshatra_features),
                len(self.yoga_features), len(self.divisional_features),
                len(self.shadbala_features), len(self.ashtakavarga_features),
                len(self.dasha_features), len(self.transit_features)
            ]),
            "extended_total": sum([
                len(self.extended_yoga_features), len(self.extended_divisional_features),
                len(self.house_composite_features), len(self.strength_composite_features),
                len(self.extended_transit_features), len(self.timing_features)
            ]),
            "specialized_total": len(self.relationship_features),
            "total": self.dimension
        }

    def to_dict(self) -> Dict:
        """
        Convert to dictionary for JSON storage.

        Returns:
            Dict with all features and metadata
        """
        return {
            "chart_id": self.chart_id,
            "extraction_time": self.extraction_time.isoformat(),
            "target_date": self.target_date.isoformat(),
            "extractor_version": self.extractor_version,
            "dimension": self.dimension,
            "feature_counts": self.feature_counts,
            "features": {
                # Core
                "planet": self.planet_features.tolist(),
                "dignity": self.dignity_features.tolist(),
                "combustion": self.combustion_features.tolist(),
                "retrograde": self.retrograde_features.tolist(),
                "aspect": self.aspect_features.tolist(),
                "conjunction": self.conjunction_features.tolist(),
                "dispositor": self.dispositor_features.tolist(),
                "house_lord": self.house_lord_features.tolist(),
                "karaka": self.karaka_features.tolist(),
                "nakshatra": self.nakshatra_features.tolist(),
                "yoga": self.yoga_features.tolist(),
                "divisional": self.divisional_features.tolist(),
                "shadbala": self.shadbala_features.tolist(),
                "ashtakavarga": self.ashtakavarga_features.tolist(),
                "dasha": self.dasha_features.tolist(),
                "transit": self.transit_features.tolist(),
                # Extended
                "extended_yoga": self.extended_yoga_features.tolist(),
                "extended_divisional": self.extended_divisional_features.tolist(),
                "house_composite": self.house_composite_features.tolist(),
                "strength_composite": self.strength_composite_features.tolist(),
                "extended_transit": self.extended_transit_features.tolist(),
                "timing": self.timing_features.tolist(),
                # Specialized
                "relationship": self.relationship_features.tolist()
            },
            "full_vector": self.full_vector.tolist()
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "FeatureVector":
        """
        Reconstruct FeatureVector from dictionary.

        Args:
            data: Dictionary from to_dict()

        Returns:
            FeatureVector instance
        """
        features = data.get("features", {})

        return cls(
            chart_id=data.get("chart_id", "unknown"),
            extraction_time=datetime.fromisoformat(data.get("extraction_time", datetime.now().isoformat())),
            target_date=datetime.fromisoformat(data.get("target_date", datetime.now().isoformat())),
            extractor_version=data.get("extractor_version", "2.0.0"),
            # Core
            planet_features=np.array(features.get("planet", []), dtype=np.float32),
            dignity_features=np.array(features.get("dignity", []), dtype=np.float32),
            combustion_features=np.array(features.get("combustion", []), dtype=np.float32),
            retrograde_features=np.array(features.get("retrograde", []), dtype=np.float32),
            aspect_features=np.array(features.get("aspect", []), dtype=np.float32),
            conjunction_features=np.array(features.get("conjunction", []), dtype=np.float32),
            dispositor_features=np.array(features.get("dispositor", []), dtype=np.float32),
            house_lord_features=np.array(features.get("house_lord", []), dtype=np.float32),
            karaka_features=np.array(features.get("karaka", []), dtype=np.float32),
            nakshatra_features=np.array(features.get("nakshatra", []), dtype=np.float32),
            yoga_features=np.array(features.get("yoga", []), dtype=np.float32),
            divisional_features=np.array(features.get("divisional", []), dtype=np.float32),
            shadbala_features=np.array(features.get("shadbala", []), dtype=np.float32),
            ashtakavarga_features=np.array(features.get("ashtakavarga", []), dtype=np.float32),
            dasha_features=np.array(features.get("dasha", []), dtype=np.float32),
            transit_features=np.array(features.get("transit", []), dtype=np.float32),
            # Extended
            extended_yoga_features=np.array(features.get("extended_yoga", []), dtype=np.float32),
            extended_divisional_features=np.array(features.get("extended_divisional", []), dtype=np.float32),
            house_composite_features=np.array(features.get("house_composite", []), dtype=np.float32),
            strength_composite_features=np.array(features.get("strength_composite", []), dtype=np.float32),
            extended_transit_features=np.array(features.get("extended_transit", []), dtype=np.float32),
            timing_features=np.array(features.get("timing", []), dtype=np.float32),
            # Specialized
            relationship_features=np.array(features.get("relationship", []), dtype=np.float32)
        )


class DeepMatrixExtractor:
    """
    Main feature extraction orchestrator.

    Extracts 2,500+ astrological features from any birth chart.
    Features are organized by category and can be used for:
    - ML model training
    - Pattern discovery
    - Event prediction
    - Similarity search

    Usage:
        extractor = DeepMatrixExtractor()

        # Extract for current date
        features = extractor.extract(chart_digest)

        # Extract for specific date (e.g., past event)
        features = extractor.extract_for_event(chart_digest, event_date, dob)

        # Get numpy array
        X = features.full_vector
    """

    VERSION = "2.1.0"

    def __init__(self):
        """Initialize the extractor."""
        self._schema = get_schema()

    @property
    def feature_names(self) -> List[str]:
        """Get list of all feature names for explainability."""
        return self._schema.feature_names

    @property
    def expected_dimension(self) -> int:
        """Get expected feature vector dimension."""
        return self._schema.feature_count

    def extract(
        self,
        chart_digest: Dict,
        target_date: datetime = None,
        dob: str = None,
        include_transit: bool = True,
        include_extended: bool = True
    ) -> FeatureVector:
        """
        Extract all features from a chart.

        Args:
            chart_digest: Full chart data from chart_service.compute_chart()
            target_date: Date for transit computation (defaults to now)
            dob: Date of birth string for dasha calculation
            include_transit: Whether to include transit features
            include_extended: Whether to include extended features (adds ~670)

        Returns:
            FeatureVector with 2,500+ features
        """
        if target_date is None:
            target_date = datetime.now()

        if dob is None:
            dob = chart_digest.get("dob", "1990-01-01")

        chart_id = chart_digest.get("chart_id", f"chart_{datetime.now().timestamp()}")

        # Extract core feature groups (1833 features)
        fv_kwargs = {
            "chart_id": chart_id,
            "extraction_time": datetime.now(),
            "target_date": target_date,
            "extractor_version": self.VERSION,

            # Core features
            "planet_features": extract_planet_features(chart_digest),
            "dignity_features": extract_dignity_features(chart_digest),
            "combustion_features": extract_combustion_features(chart_digest),
            "retrograde_features": extract_retrograde_features(chart_digest),
            "aspect_features": extract_aspect_features(chart_digest),
            "conjunction_features": extract_conjunction_features(chart_digest),
            "dispositor_features": extract_dispositor_features(chart_digest),
            "house_lord_features": extract_house_lord_features(chart_digest),
            "karaka_features": extract_karaka_features(chart_digest),
            "nakshatra_features": extract_nakshatra_features(chart_digest),
            "yoga_features": extract_yoga_features(chart_digest),
            "divisional_features": extract_divisional_features(chart_digest),
            "shadbala_features": extract_shadbala_features(chart_digest),
            "ashtakavarga_features": extract_ashtakavarga_features(chart_digest),
            "dasha_features": extract_dasha_features(chart_digest, target_date, dob),
            "transit_features": extract_transit_features(chart_digest, target_date) if include_transit else np.array([])
        }

        # Extract extended features (+670 features)
        if include_extended:
            fv_kwargs.update({
                "extended_yoga_features": extract_extended_yoga_features(chart_digest),
                "extended_divisional_features": extract_extended_divisional_features(chart_digest),
                "house_composite_features": extract_house_composite_features(chart_digest),
                "strength_composite_features": extract_strength_composite_features(chart_digest),
                "extended_transit_features": extract_extended_transit_features(chart_digest) if include_transit else np.array([]),
                "timing_features": extract_timing_features(chart_digest, target_date, dob),
                # Specialized features - always included when extended is enabled
                "relationship_features": extract_relationship_features(chart_digest)
            })
        else:
            fv_kwargs.update({
                "extended_yoga_features": np.array([]),
                "extended_divisional_features": np.array([]),
                "house_composite_features": np.array([]),
                "strength_composite_features": np.array([]),
                "extended_transit_features": np.array([]),
                "timing_features": np.array([]),
                "relationship_features": np.array([])
            })

        return FeatureVector(**fv_kwargs)

    def extract_for_event(
        self,
        chart_digest: Dict,
        event_date: datetime,
        dob: str
    ) -> FeatureVector:
        """
        Extract features specifically for an event date.

        Used for building training data from historical events.
        Captures the astrological state at the time of the event.

        Args:
            chart_digest: Birth chart data
            event_date: Date when the event occurred
            dob: Date of birth

        Returns:
            FeatureVector with features computed for event_date
        """
        return self.extract(
            chart_digest,
            target_date=event_date,
            dob=dob,
            include_transit=True,
            include_extended=True
        )

    def extract_core_only(
        self,
        chart_digest: Dict,
        target_date: datetime = None,
        dob: str = None
    ) -> FeatureVector:
        """
        Extract only core features (1833) without extended features.

        Useful for faster extraction when extended features not needed.
        """
        return self.extract(
            chart_digest,
            target_date=target_date,
            dob=dob,
            include_transit=True,
            include_extended=False
        )

    def extract_batch(
        self,
        charts: List[Dict],
        target_date: datetime = None
    ) -> List[FeatureVector]:
        """
        Extract features for multiple charts.

        Args:
            charts: List of chart digests
            target_date: Target date for all extractions

        Returns:
            List of FeatureVector objects
        """
        return [
            self.extract(chart, target_date=target_date)
            for chart in charts
        ]

    def get_feature_name(self, index: int) -> str:
        """
        Get human-readable name for feature at index.

        Args:
            index: Feature index in full_vector

        Returns:
            Feature name string
        """
        return self._schema.get_feature_by_index(index)

    def get_feature_description(self, name: str) -> str:
        """
        Get description for a feature.

        Args:
            name: Feature name

        Returns:
            Feature description
        """
        return self._schema.get_feature_description(name)

    def get_feature_group(self, group: str) -> List[str]:
        """
        Get all features in a group.

        Args:
            group: Group name (planet, dignity, aspect, etc.)

        Returns:
            List of feature names in the group
        """
        return self._schema.get_group_features(group)

    def summary(self) -> Dict:
        """
        Get extractor summary.

        Returns:
            Dict with version and schema info
        """
        return {
            "version": self.VERSION,
            "schema": self._schema.summary(),
            "feature_groups": {
                "core": [
                    "planet", "dignity", "combustion", "retrograde",
                    "aspect", "conjunction", "dispositor", "house_lord",
                    "karaka", "nakshatra", "yoga", "divisional",
                    "shadbala", "ashtakavarga", "dasha", "transit"
                ],
                "extended": [
                    "extended_yoga", "extended_divisional", "house_composite",
                    "strength_composite", "extended_transit", "timing"
                ],
                "specialized": [
                    "relationship"
                ]
            }
        }


# Convenience function
def extract_features(
    chart_digest: Dict,
    target_date: datetime = None,
    dob: str = None,
    include_extended: bool = True
) -> FeatureVector:
    """
    Convenience function to extract features.

    Args:
        chart_digest: Chart data
        target_date: Target date (optional)
        dob: Date of birth (optional)
        include_extended: Include extended features (default: True)

    Returns:
        FeatureVector
    """
    extractor = DeepMatrixExtractor()
    return extractor.extract(chart_digest, target_date, dob, include_extended=include_extended)


# Example usage and testing
if __name__ == "__main__":
    # Create a sample chart digest for testing
    sample_chart = {
        "chart_id": "test_chart_001",
        "dob": "1985-03-15",
        "planets": {
            "Sun": {"sign": "Pisces", "house": 10, "degree": 0.5, "longitude": 330.5},
            "Moon": {"sign": "Cancer", "house": 2, "degree": 15.3, "longitude": 105.3},
            "Mars": {"sign": "Aries", "house": 11, "degree": 22.1, "longitude": 22.1, "retrograde": False},
            "Mercury": {"sign": "Pisces", "house": 10, "degree": 28.4, "longitude": 358.4},
            "Jupiter": {"sign": "Capricorn", "house": 8, "degree": 18.2, "longitude": 288.2},
            "Venus": {"sign": "Aquarius", "house": 9, "degree": 5.7, "longitude": 305.7},
            "Saturn": {"sign": "Scorpio", "house": 6, "degree": 12.9, "longitude": 222.9, "retrograde": True},
            "Rahu": {"sign": "Taurus", "house": 12, "degree": 8.4, "longitude": 38.4},
            "Ketu": {"sign": "Scorpio", "house": 6, "degree": 8.4, "longitude": 218.4},
            "Lagna": {"sign": "Gemini", "house": 1, "degree": 20.0, "longitude": 80.0}
        }
    }

    # Extract features
    extractor = DeepMatrixExtractor()
    features = extractor.extract(sample_chart)

    print(f"Extracted {features.dimension} features")
    print(f"\nFeature counts:")
    for group, count in features.feature_counts.items():
        if count > 0 and "total" not in group:
            print(f"  {group:25s}: {count:4d} features")
    print(f"\n  {'CORE TOTAL':25s}: {features.feature_counts['core_total']:4d} features")
    print(f"  {'EXTENDED TOTAL':25s}: {features.feature_counts['extended_total']:4d} features")
    print(f"  {'SPECIALIZED TOTAL':25s}: {features.feature_counts['specialized_total']:4d} features")
    print(f"  {'GRAND TOTAL':25s}: {features.dimension:4d} features")
