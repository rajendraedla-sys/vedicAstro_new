# Deep Matrix Implementation Plan
## VedicAstro AI Research Platform

**Version:** 1.0
**Date:** 2026-03-24
**Status:** Planning Phase

---

## Executive Summary

This document outlines the implementation plan for transforming VedicAstro from a rule-based prediction system to an AI-driven research platform that:

1. Extracts 2,500+ features from each birth chart
2. Collects labeled life event outcomes from users
3. Uses ML to discover patterns and validate classical rules
4. Generates predictions with confidence intervals
5. Continuously learns and improves from feedback

---

## Table of Contents

1. [Current State Assessment](#1-current-state-assessment)
2. [Target Architecture](#2-target-architecture)
3. [Gap Analysis](#3-gap-analysis)
4. [Phase 1: Deep Feature Engineering](#4-phase-1-deep-feature-engineering)
5. [Phase 2: Outcome Data Collection](#5-phase-2-outcome-data-collection)
6. [Phase 3: Pattern Discovery Engine](#6-phase-3-pattern-discovery-engine)
7. [Phase 4: Prediction Generation](#7-phase-4-prediction-generation)
8. [Phase 5: Continuous Learning](#8-phase-5-continuous-learning)
9. [Database Schema](#9-database-schema)
10. [API Endpoints](#10-api-endpoints)
11. [Frontend Components](#11-frontend-components)
12. [Timeline & Milestones](#12-timeline--milestones)

---

## 1. Current State Assessment

### 1.1 Existing Components

```
D:\vedicastro\
├── backend/
│   ├── chart_service.py          ✅ Swiss Ephemeris chart computation
│   ├── chart_rule_engine.py      ✅ 18,444 rules indexed, basic scanning
│   ├── knowledge_base.py         ✅ Rasi, Nakshatra, House data
│   ├── knowledge_enhanced.py     ✅ Dasha validation, event correlation
│   ├── divisional_charts.py      ✅ D9 Navamsa computation
│   ├── special_lagnas.py         ✅ Arudha, Upapada lagnas
│   ├── jaimini_karakas.py        ✅ Chara karaka computation
│   ├── gochara.py                ✅ Transit computation
│   ├── timing_engine.py          ✅ Basic timing analysis
│   ├── nadi_search.py            ⚠️ Dual-vector similarity (partial)
│   └── extracted_knowledge/      ✅ 186 PDFs → 18,444 rules
│
├── api/routes/
│   ├── nadi_session.py           ✅ Session flow, KB validation
│   ├── predictions.py            ⚠️ Basic prediction endpoints
│   └── chart.py                  ✅ Chart computation API
│
├── frontend/src/
│   ├── screens/NadiSession.jsx   ✅ Event capture UI
│   ├── components/NadiTrustMeter ✅ Trust scoring display
│   └── components/ChartDisplay   ✅ South Indian chart SVG
│
└── database/
    └── PostgreSQL                ✅ Users, events, birth_data tables
```

### 1.2 What's Working

| Component | Status | Details |
|-----------|--------|---------|
| Chart Computation | ✅ Complete | Swiss Ephemeris, accurate positions |
| Knowledge Base | ✅ Complete | 18,444 rules extracted and indexed |
| Basic Validation | ✅ Complete | 3-layer KB validation for events |
| Session Flow | ✅ Complete | Lagna verify → Events → Gate unlock |
| Dasha Calculation | ✅ Complete | Year-specific dasha computation |
| Frontend UI | ⚠️ Partial | Event capture works, predictions view missing |

### 1.3 What's Missing for Deep Matrix

| Component | Status | Gap |
|-----------|--------|-----|
| Deep Feature Extraction | ❌ Missing | Need 2,500+ features, not just basic positions |
| Aspect Strength Matrix | ❌ Missing | Full/3-4/half/quarter aspects not computed |
| Combustion Analysis | ❌ Missing | Degree-based combustion not tracked |
| Shadbala Computation | ❌ Missing | Only placeholder values |
| Ashtakavarga | ❌ Missing | Only placeholder values |
| Pratyantardasha | ❌ Missing | Only MD-AD computed, not PD |
| Feature Storage | ❌ Missing | No vector storage for ML |
| Outcome Labeling | ❌ Missing | Events captured but not labeled for ML |
| ML Pipeline | ❌ Missing | No model training infrastructure |
| Prediction Tracking | ❌ Missing | Predictions not stored for validation |
| Feedback Loop | ❌ Missing | No outcome correlation engine |

---

## 2. Target Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DEEP MATRIX ARCHITECTURE                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐    ┌───────────────────┐    ┌──────────────────┐         │
│  │   BIRTH      │    │  DEEP FEATURE     │    │  FEATURE         │         │
│  │   CHART      │───▶│  EXTRACTOR        │───▶│  STORE           │         │
│  │   INPUT      │    │  (2,500+ dims)    │    │  (PostgreSQL +   │         │
│  └──────────────┘    └───────────────────┘    │   Qdrant)        │         │
│                                                └────────┬─────────┘         │
│                                                         │                    │
│  ┌──────────────┐    ┌───────────────────┐             │                    │
│  │  KNOWLEDGE   │    │  RULE MATCHER     │             │                    │
│  │  BASE        │───▶│  + CONFIDENCE     │─────────────┤                    │
│  │  (18,444)    │    │  SCORER           │             │                    │
│  └──────────────┘    └───────────────────┘             │                    │
│                                                         │                    │
│                      ┌───────────────────┐             │                    │
│                      │   ML ENSEMBLE     │◀────────────┘                    │
│                      │   - XGBoost       │                                  │
│                      │   - Random Forest │                                  │
│                      │   - Neural Net    │                                  │
│                      └────────┬──────────┘                                  │
│                               │                                              │
│                               ▼                                              │
│                      ┌───────────────────┐                                  │
│                      │   PREDICTION      │                                  │
│                      │   ENGINE          │                                  │
│                      │   - 10-15 years   │                                  │
│                      │   - Monthly       │                                  │
│                      │   - Confidence %  │                                  │
│                      └────────┬──────────┘                                  │
│                               │                                              │
│              ┌────────────────┼────────────────┐                            │
│              │                │                │                            │
│              ▼                ▼                ▼                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                      │
│  │  USER        │  │  PREDICTION  │  │  RESEARCH    │                      │
│  │  DASHBOARD   │  │  TRACKER     │  │  REPORTS     │                      │
│  └──────────────┘  └──────┬───────┘  └──────────────┘                      │
│                           │                                                  │
│                           ▼                                                  │
│                  ┌──────────────────┐                                       │
│                  │  FEEDBACK LOOP   │                                       │
│                  │  - Outcome match │                                       │
│                  │  - Rule update   │                                       │
│                  │  - Model retrain │                                       │
│                  └──────────────────┘                                       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Gap Analysis

### 3.1 Feature Extraction Gaps

| Feature Category | Current | Target | Gap |
|-----------------|---------|--------|-----|
| Planet Positions | 9×5=45 | 9×7=63 | +18 (nakshatra lord, pada) |
| Dignity Matrix | 9×2=18 | 9×6=54 | +36 (friend/enemy/moolatrikona) |
| Combustion | 0 | 8×4=32 | +32 |
| Retrograde | 0 | 7×3=21 | +21 |
| Aspect Matrix | 0 | 9×9×5=405 | +405 |
| Conjunction Matrix | 0 | 36×5=180 | +180 |
| Dispositor Chain | 0 | 9×5=45 | +45 |
| House Lord Matrix | 12×2=24 | 12×8=96 | +72 |
| Karaka Matrix | 7 | 50 | +43 |
| Nakshatra Deep | 1 (Moon) | 9×10=90 | +89 |
| Yoga Detection | 5 | 100 | +95 |
| Divisional Charts | D9 only | D9,D10,D7,D60 | +150 |
| Shadbala | 0 | 9×7=63 | +63 |
| Ashtakavarga | 0 | 7×12=84 | +84 |
| Dasha Features | MD-AD | MD-AD-PD | +50 |
| **TOTAL** | ~100 | ~2,500+ | **+2,400** |

### 3.2 Data Collection Gaps

| Data Type | Current | Target |
|-----------|---------|--------|
| Event Types | 8 basic | 25+ detailed |
| Event Attributes | date, type | date, type, 10+ attributes |
| Prediction Storage | None | Full tracking |
| Outcome Matching | None | Automated correlation |
| Feature Snapshots | None | At every event time |

### 3.3 ML Infrastructure Gaps

| Component | Current | Target |
|-----------|---------|--------|
| Training Data | 0 labeled | 10,000+ events |
| Model Types | None | XGBoost, RF, NN ensemble |
| Confidence Scoring | Static | ML-calibrated |
| A/B Testing | None | Full framework |
| Model Versioning | None | MLflow integration |

---

## 4. Phase 1: Deep Feature Engineering

### 4.1 Objective
Build complete feature extraction pipeline that generates 2,500+ features from any birth chart.

### 4.2 New Files to Create

```
backend/
├── deep_matrix/
│   ├── __init__.py
│   ├── feature_extractor.py      # Main orchestrator
│   ├── planet_features.py        # Planet position tensor
│   ├── dignity_features.py       # Dignity matrix
│   ├── combustion_features.py    # Combustion analysis
│   ├── retrograde_features.py    # Retrograde status
│   ├── aspect_features.py        # Planet-planet aspects
│   ├── conjunction_features.py   # Conjunction analysis
│   ├── dispositor_features.py    # Dispositor chains
│   ├── house_lord_features.py    # House lord matrix
│   ├── karaka_features.py        # Natural + Chara karakas
│   ├── nakshatra_features.py     # Deep nakshatra analysis
│   ├── yoga_features.py          # 100+ yoga detection
│   ├── divisional_features.py    # D9, D10, D7 analysis
│   ├── shadbala_features.py      # 6-fold strength
│   ├── ashtakavarga_features.py  # Bindus computation
│   ├── dasha_features.py         # MD-AD-PD features
│   ├── transit_features.py       # Transit overlay
│   └── feature_schema.py         # Feature definitions
```

### 4.3 Feature Extractor Implementation

```python
# backend/deep_matrix/feature_extractor.py

"""
Deep Matrix Feature Extractor
Extracts 2,500+ astrological features from a birth chart.
"""

from typing import Dict, List, Tuple
import numpy as np
from dataclasses import dataclass
from datetime import datetime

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


@dataclass
class FeatureVector:
    """Complete feature vector for a chart at a point in time."""

    # Metadata
    chart_id: str
    extraction_time: datetime
    target_date: datetime  # Date for which features are computed

    # Feature groups
    planet_features: np.ndarray        # 63 features
    dignity_features: np.ndarray       # 54 features
    combustion_features: np.ndarray    # 32 features
    retrograde_features: np.ndarray    # 21 features
    aspect_features: np.ndarray        # 405 features
    conjunction_features: np.ndarray   # 180 features
    dispositor_features: np.ndarray    # 45 features
    house_lord_features: np.ndarray    # 96 features
    karaka_features: np.ndarray        # 50 features
    nakshatra_features: np.ndarray     # 90 features
    yoga_features: np.ndarray          # 200 features
    divisional_features: np.ndarray    # 150 features
    shadbala_features: np.ndarray      # 63 features
    ashtakavarga_features: np.ndarray  # 84 features
    dasha_features: np.ndarray         # 100 features
    transit_features: np.ndarray       # 200 features (if target_date provided)

    # Combined
    @property
    def full_vector(self) -> np.ndarray:
        """Concatenate all features into single vector."""
        return np.concatenate([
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
            self.transit_features
        ])

    @property
    def dimension(self) -> int:
        return len(self.full_vector)

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON storage."""
        return {
            "chart_id": self.chart_id,
            "extraction_time": self.extraction_time.isoformat(),
            "target_date": self.target_date.isoformat(),
            "dimension": self.dimension,
            "features": {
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
                "transit": self.transit_features.tolist()
            }
        }


class DeepMatrixExtractor:
    """
    Main feature extraction orchestrator.

    Usage:
        extractor = DeepMatrixExtractor()
        features = extractor.extract(chart_digest, target_date=event_date)
        vector = features.full_vector  # 2500+ dimensional numpy array
    """

    def __init__(self):
        self.feature_names = self._build_feature_names()

    def extract(
        self,
        chart_digest: Dict,
        target_date: datetime = None,
        dob: str = None
    ) -> FeatureVector:
        """
        Extract all features from a chart.

        Args:
            chart_digest: Full chart data from chart_service.compute_chart()
            target_date: Date for transit computation (defaults to now)
            dob: Date of birth string for dasha calculation

        Returns:
            FeatureVector with 2500+ features
        """
        if target_date is None:
            target_date = datetime.now()

        chart_id = chart_digest.get("chart_id", "unknown")

        return FeatureVector(
            chart_id=chart_id,
            extraction_time=datetime.now(),
            target_date=target_date,

            planet_features=extract_planet_features(chart_digest),
            dignity_features=extract_dignity_features(chart_digest),
            combustion_features=extract_combustion_features(chart_digest),
            retrograde_features=extract_retrograde_features(chart_digest),
            aspect_features=extract_aspect_features(chart_digest),
            conjunction_features=extract_conjunction_features(chart_digest),
            dispositor_features=extract_dispositor_features(chart_digest),
            house_lord_features=extract_house_lord_features(chart_digest),
            karaka_features=extract_karaka_features(chart_digest),
            nakshatra_features=extract_nakshatra_features(chart_digest),
            yoga_features=extract_yoga_features(chart_digest),
            divisional_features=extract_divisional_features(chart_digest),
            shadbala_features=extract_shadbala_features(chart_digest),
            ashtakavarga_features=extract_ashtakavarga_features(chart_digest),
            dasha_features=extract_dasha_features(chart_digest, target_date, dob),
            transit_features=extract_transit_features(chart_digest, target_date)
        )

    def extract_for_event(
        self,
        chart_digest: Dict,
        event_date: datetime,
        dob: str
    ) -> FeatureVector:
        """
        Extract features specifically for an event date.
        Used for building training data from historical events.
        """
        return self.extract(chart_digest, target_date=event_date, dob=dob)

    def _build_feature_names(self) -> List[str]:
        """Build list of all feature names for explainability."""
        names = []

        # Planet features (63)
        for planet in PLANETS:
            names.extend([
                f"{planet}_longitude",
                f"{planet}_sign",
                f"{planet}_house",
                f"{planet}_degree",
                f"{planet}_nakshatra",
                f"{planet}_pada",
                f"{planet}_nakshatra_lord"
            ])

        # ... (continue for all feature types)

        return names

    def get_feature_name(self, index: int) -> str:
        """Get human-readable name for feature at index."""
        if index < len(self.feature_names):
            return self.feature_names[index]
        return f"feature_{index}"


# Constants
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]
```

### 4.4 Individual Feature Extractors

#### 4.4.1 Aspect Features (Key Example)

```python
# backend/deep_matrix/aspect_features.py

"""
Planet-Planet Aspect Matrix Extraction
Computes full aspect strength for all planet pairs.
"""

import numpy as np
from typing import Dict, List, Tuple

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

# Special aspects with strengths
MARS_ASPECTS = {4: 0.75, 7: 1.0, 8: 1.0}
JUPITER_ASPECTS = {5: 1.0, 7: 1.0, 9: 1.0}
SATURN_ASPECTS = {3: 0.75, 7: 1.0, 10: 1.0}
RAHU_ASPECTS = {5: 1.0, 7: 1.0, 9: 1.0}  # Like Jupiter
KETU_ASPECTS = {5: 1.0, 7: 1.0, 9: 1.0}  # Like Jupiter

# All planets have 7th aspect
DEFAULT_ASPECTS = {7: 1.0}


def get_aspect_houses(planet: str) -> Dict[int, float]:
    """Get aspect houses and strengths for a planet."""
    if planet == "Mars":
        return MARS_ASPECTS
    elif planet == "Jupiter":
        return JUPITER_ASPECTS
    elif planet == "Saturn":
        return SATURN_ASPECTS
    elif planet == "Rahu":
        return RAHU_ASPECTS
    elif planet == "Ketu":
        return KETU_ASPECTS
    else:
        return DEFAULT_ASPECTS


def calculate_aspect_strength(
    aspecting_planet: str,
    aspecting_house: int,
    aspected_house: int
) -> float:
    """
    Calculate aspect strength between two houses.

    Returns:
        0.0 if no aspect
        0.25, 0.5, 0.75, or 1.0 based on aspect type
    """
    house_diff = (aspected_house - aspecting_house) % 12
    if house_diff == 0:
        house_diff = 12

    aspect_houses = get_aspect_houses(aspecting_planet)
    return aspect_houses.get(house_diff, 0.0)


def extract_aspect_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract full aspect matrix.

    For each planet pair (A, B), computes:
    - aspect_exists: bool (1/0)
    - aspect_strength: 0.0, 0.25, 0.5, 0.75, 1.0
    - aspect_applying: bool (A approaching exact aspect to B)
    - orb_degrees: how tight the aspect is
    - mutual_aspect: bool (both aspect each other)

    Total: 9 × 9 × 5 = 405 features
    """
    planets = chart_digest.get("planets", {})
    features = []

    for p1 in PLANETS:
        for p2 in PLANETS:
            if p1 == p2:
                # Self - no aspect, but include for matrix completeness
                features.extend([0, 0, 0, 0, 0])
                continue

            p1_data = planets.get(p1, {})
            p2_data = planets.get(p2, {})

            p1_house = p1_data.get("house", 1)
            p2_house = p2_data.get("house", 1)
            p1_lon = p1_data.get("longitude", 0)
            p2_lon = p2_data.get("longitude", 0)

            # Calculate aspect from p1 to p2
            strength = calculate_aspect_strength(p1, p1_house, p2_house)
            exists = 1 if strength > 0 else 0

            # Orb calculation (how exact the aspect is)
            if exists:
                # Calculate exact aspect degree
                house_diff = (p2_house - p1_house) % 12
                expected_lon_diff = house_diff * 30
                actual_lon_diff = (p2_lon - p1_lon) % 360
                orb = abs(actual_lon_diff - expected_lon_diff)
                if orb > 180:
                    orb = 360 - orb
                orb_normalized = min(orb / 15.0, 1.0)  # Normalize to 0-1
            else:
                orb_normalized = 1.0

            # Applying aspect (planet moving towards exactness)
            # Simplified: check if p1 is behind p2 in zodiac
            applying = 1 if (p2_lon - p1_lon) % 360 < 180 else 0

            # Mutual aspect check
            reverse_strength = calculate_aspect_strength(p2, p2_house, p1_house)
            mutual = 1 if reverse_strength > 0 else 0

            features.extend([
                exists,
                strength,
                applying,
                orb_normalized,
                mutual
            ])

    return np.array(features, dtype=np.float32)


def get_aspects_to_house(chart_digest: Dict, house: int) -> List[Tuple[str, float]]:
    """
    Get all planets aspecting a specific house.
    Useful for event prediction (e.g., aspects to 7th for marriage).

    Returns:
        List of (planet_name, aspect_strength) tuples
    """
    planets = chart_digest.get("planets", {})
    aspects = []

    for planet in PLANETS:
        p_data = planets.get(planet, {})
        p_house = p_data.get("house", 1)

        strength = calculate_aspect_strength(planet, p_house, house)
        if strength > 0:
            aspects.append((planet, strength))

    return aspects


def get_planet_aspect_summary(chart_digest: Dict, planet: str) -> Dict:
    """
    Get summary of all aspects involving a specific planet.
    """
    planets = chart_digest.get("planets", {})
    p_data = planets.get(planet, {})
    p_house = p_data.get("house", 1)

    aspects_from = []  # Planets this planet aspects
    aspects_to = []    # Planets aspecting this planet

    for other in PLANETS:
        if other == planet:
            continue

        other_data = planets.get(other, {})
        other_house = other_data.get("house", 1)

        # This planet aspecting other
        strength_from = calculate_aspect_strength(planet, p_house, other_house)
        if strength_from > 0:
            aspects_from.append({"planet": other, "strength": strength_from})

        # Other aspecting this planet
        strength_to = calculate_aspect_strength(other, other_house, p_house)
        if strength_to > 0:
            aspects_to.append({"planet": other, "strength": strength_to})

    return {
        "planet": planet,
        "house": p_house,
        "aspects_from_planet": aspects_from,
        "aspects_to_planet": aspects_to,
        "total_aspecting": len(aspects_from),
        "total_aspected_by": len(aspects_to)
    }
```

#### 4.4.2 Combustion Features

```python
# backend/deep_matrix/combustion_features.py

"""
Combustion Analysis
Planets too close to Sun lose their power (combust).
"""

import numpy as np
from typing import Dict

# Combustion orbs (degrees from Sun)
COMBUSTION_ORBS = {
    "Moon": 12,     # Moon combust within 12°
    "Mars": 17,     # Mars within 17°
    "Mercury": 14,  # Mercury within 14° (but often combust, less harmful)
    "Jupiter": 11,  # Jupiter within 11°
    "Venus": 10,    # Venus within 10°
    "Saturn": 15,   # Saturn within 15°
    "Rahu": 0,      # Nodes don't combust
    "Ketu": 0
}

# Cazimi (in the heart of the Sun) - within 17 arcminutes (0.28°)
CAZIMI_ORB = 0.28


def extract_combustion_features(chart_digest: Dict) -> np.ndarray:
    """
    Extract combustion features for all planets.

    For each planet (except Sun):
    - is_combust: bool
    - combustion_degree: distance from Sun (0-17)
    - combustion_strength: 0-1 (1 = fully combust)
    - is_cazimi: bool (extremely close = powerful, not weak)

    Total: 8 × 4 = 32 features
    """
    planets = chart_digest.get("planets", {})
    sun_lon = planets.get("Sun", {}).get("longitude", 0)

    features = []

    for planet in ["Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
        p_data = planets.get(planet, {})
        p_lon = p_data.get("longitude", 0)

        # Calculate distance from Sun
        distance = abs(p_lon - sun_lon)
        if distance > 180:
            distance = 360 - distance

        # Get combustion orb for this planet
        orb = COMBUSTION_ORBS.get(planet, 15)

        # Determine combustion status
        is_combust = 1 if distance < orb and orb > 0 else 0
        is_cazimi = 1 if distance < CAZIMI_ORB else 0

        # Combustion strength (1 = fully combust, 0 = not combust)
        if orb > 0 and distance < orb:
            combustion_strength = 1 - (distance / orb)
        else:
            combustion_strength = 0

        # Cazimi overrides combustion (makes planet very strong)
        if is_cazimi:
            combustion_strength = 0  # Not combust, actually strengthened

        features.extend([
            is_combust,
            distance / 17.0,  # Normalize to 0-1 range
            combustion_strength,
            is_cazimi
        ])

    return np.array(features, dtype=np.float32)
```

### 4.5 Database Schema for Features

```sql
-- Feature storage table
CREATE TABLE chart_features (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chart_id UUID REFERENCES birth_data(id),
    target_date DATE NOT NULL,
    extraction_time TIMESTAMP DEFAULT NOW(),

    -- Feature dimensions
    dimension INTEGER NOT NULL,

    -- Compressed feature vector (JSONB for flexibility, or BYTEA for efficiency)
    feature_vector JSONB NOT NULL,

    -- Metadata
    extractor_version VARCHAR(20) DEFAULT '1.0',

    -- Index for fast lookup
    UNIQUE(chart_id, target_date)
);

-- Index for similarity search
CREATE INDEX idx_chart_features_chart_id ON chart_features(chart_id);
CREATE INDEX idx_chart_features_target_date ON chart_features(target_date);
```

### 4.6 Phase 1 Deliverables Checklist

- [ ] `deep_matrix/feature_extractor.py` - Main orchestrator
- [ ] `deep_matrix/planet_features.py` - 63 features
- [ ] `deep_matrix/dignity_features.py` - 54 features
- [ ] `deep_matrix/combustion_features.py` - 32 features
- [ ] `deep_matrix/retrograde_features.py` - 21 features
- [ ] `deep_matrix/aspect_features.py` - 405 features
- [ ] `deep_matrix/conjunction_features.py` - 180 features
- [ ] `deep_matrix/dispositor_features.py` - 45 features
- [ ] `deep_matrix/house_lord_features.py` - 96 features
- [ ] `deep_matrix/karaka_features.py` - 50 features
- [ ] `deep_matrix/nakshatra_features.py` - 90 features
- [ ] `deep_matrix/yoga_features.py` - 200 features
- [ ] `deep_matrix/divisional_features.py` - 150 features
- [ ] `deep_matrix/shadbala_features.py` - 63 features
- [ ] `deep_matrix/ashtakavarga_features.py` - 84 features
- [ ] `deep_matrix/dasha_features.py` - 100 features
- [ ] `deep_matrix/transit_features.py` - 200 features
- [ ] Database migration for `chart_features` table
- [ ] Unit tests for each extractor
- [ ] Integration test: extract features for 100 test charts

---

## 5. Phase 2: Outcome Data Collection

### 5.1 Objective
Build infrastructure to collect detailed, labeled life events that can train ML models.

### 5.2 Enhanced Event Schema

```python
# backend/deep_matrix/event_schema.py

"""
Detailed Event Schema for ML Training
"""

from enum import Enum
from typing import Optional, List, Dict
from pydantic import BaseModel, Field
from datetime import date, datetime


class EventCategory(str, Enum):
    MARRIAGE = "marriage"
    CAREER = "career"
    CHILDREN = "children"
    EDUCATION = "education"
    HEALTH = "health"
    PROPERTY = "property"
    TRAVEL = "travel"
    RELATIONSHIP = "relationship"
    FINANCIAL = "financial"
    SPIRITUAL = "spiritual"
    FAMILY = "family"
    LEGAL = "legal"


class MarriageEventDetails(BaseModel):
    """Detailed attributes for marriage events."""
    spouse_met_where: Optional[str] = None  # work, family_intro, online, etc.
    spouse_age_difference: Optional[int] = None
    spouse_profession: Optional[str] = None
    arranged_or_love: Optional[str] = None
    inter_caste: Optional[bool] = None
    foreign_spouse: Optional[bool] = None
    marriage_type: Optional[str] = None  # first, second, etc.


class CareerEventDetails(BaseModel):
    """Detailed attributes for career events."""
    event_subtype: str  # job_start, promotion, job_change, business_start, retirement
    industry: Optional[str] = None
    role_type: Optional[str] = None  # manager, individual_contributor, entrepreneur
    salary_change_percent: Optional[float] = None
    relocation_required: Optional[bool] = None
    voluntary: Optional[bool] = None  # Was it voluntary change?


class ChildrenEventDetails(BaseModel):
    """Detailed attributes for children events."""
    child_number: int = 1  # 1st, 2nd, 3rd child
    gender: Optional[str] = None
    birth_type: Optional[str] = None  # natural, c-section, ivf, adoption
    complications: Optional[bool] = None
    child_nakshatra: Optional[str] = None  # If known


class HealthEventDetails(BaseModel):
    """Detailed attributes for health events."""
    event_subtype: str  # illness, surgery, accident, recovery
    body_part: Optional[str] = None
    chronic: Optional[bool] = None
    hospitalization: Optional[bool] = None
    duration_days: Optional[int] = None


class EducationEventDetails(BaseModel):
    """Detailed attributes for education events."""
    event_subtype: str  # admission, graduation, certification, failure
    level: Optional[str] = None  # school, bachelors, masters, phd
    field: Optional[str] = None
    institution_type: Optional[str] = None  # public, private, foreign


class PropertyEventDetails(BaseModel):
    """Detailed attributes for property events."""
    event_subtype: str  # purchase, sale, construction, inheritance
    property_type: Optional[str] = None  # house, land, commercial
    location_change: Optional[bool] = None  # Did you move?


class FinancialEventDetails(BaseModel):
    """Detailed attributes for financial events."""
    event_subtype: str  # gain, loss, investment, inheritance, lottery
    magnitude: Optional[str] = None  # small, medium, large, life_changing
    source: Optional[str] = None


class DetailedLifeEvent(BaseModel):
    """
    Complete life event record for ML training.
    """
    # Identification
    id: Optional[str] = None
    user_id: str
    chart_id: str

    # Event basics
    category: EventCategory
    event_date: date
    event_time: Optional[str] = None  # If known precisely
    date_precision: str = "exact"  # exact, month, quarter, year

    # Category-specific details
    marriage_details: Optional[MarriageEventDetails] = None
    career_details: Optional[CareerEventDetails] = None
    children_details: Optional[ChildrenEventDetails] = None
    health_details: Optional[HealthEventDetails] = None
    education_details: Optional[EducationEventDetails] = None
    property_details: Optional[PropertyEventDetails] = None
    financial_details: Optional[FinancialEventDetails] = None

    # Free text
    description: Optional[str] = None

    # Astrological context (computed at save time)
    mahadasha: Optional[str] = None
    antardasha: Optional[str] = None
    pratyantardasha: Optional[str] = None

    # For prediction validation
    was_predicted: Optional[bool] = None
    prediction_id: Optional[str] = None
    prediction_accuracy: Optional[float] = None  # 0-1

    # Feature snapshot (computed at event date)
    feature_vector_id: Optional[str] = None

    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    verified: bool = False
    source: str = "user_input"  # user_input, imported, inferred


class EventOutcomeLabel(BaseModel):
    """
    Labels for ML training derived from events.
    """
    chart_id: str
    event_id: str

    # Target labels (what we want to predict)
    event_category: str
    event_happened: bool = True

    # Timing labels
    event_year: int
    event_month: int
    age_at_event: float

    # Dasha context
    mahadasha: str
    antardasha: str
    pratyantardasha: Optional[str] = None

    # Derived attributes (for richer prediction)
    married_from_work: Optional[bool] = None
    first_child_male: Optional[bool] = None
    promotion_with_relocation: Optional[bool] = None
    # ... more derived labels

    # Feature vector reference
    feature_vector_id: str
```

### 5.3 Database Tables

```sql
-- Enhanced events table
CREATE TABLE detailed_life_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    chart_id UUID REFERENCES birth_data(id),

    -- Event basics
    category VARCHAR(50) NOT NULL,
    event_date DATE NOT NULL,
    event_time TIME,
    date_precision VARCHAR(20) DEFAULT 'exact',

    -- Category-specific details (JSONB for flexibility)
    event_details JSONB,
    description TEXT,

    -- Astrological context
    mahadasha VARCHAR(20),
    antardasha VARCHAR(20),
    pratyantardasha VARCHAR(20),

    -- Feature snapshot reference
    feature_vector_id UUID REFERENCES chart_features(id),

    -- Prediction validation
    was_predicted BOOLEAN,
    prediction_id UUID,
    prediction_accuracy FLOAT,

    -- Metadata
    created_at TIMESTAMP DEFAULT NOW(),
    verified BOOLEAN DEFAULT FALSE,
    source VARCHAR(50) DEFAULT 'user_input',

    -- Indexes
    CONSTRAINT unique_user_event UNIQUE(user_id, category, event_date)
);

CREATE INDEX idx_events_category ON detailed_life_events(category);
CREATE INDEX idx_events_mahadasha ON detailed_life_events(mahadasha);
CREATE INDEX idx_events_date ON detailed_life_events(event_date);


-- ML training labels (derived from events)
CREATE TABLE ml_training_labels (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id UUID REFERENCES detailed_life_events(id),
    chart_id UUID REFERENCES birth_data(id),
    feature_vector_id UUID REFERENCES chart_features(id),

    -- Target labels
    event_category VARCHAR(50) NOT NULL,
    event_happened BOOLEAN DEFAULT TRUE,

    -- Timing
    event_year INTEGER,
    event_month INTEGER,
    age_at_event FLOAT,

    -- Dasha context
    mahadasha VARCHAR(20),
    antardasha VARCHAR(20),
    pratyantardasha VARCHAR(20),

    -- Derived binary labels (for classification)
    married_from_work BOOLEAN,
    first_child_male BOOLEAN,
    career_change_voluntary BOOLEAN,
    health_chronic BOOLEAN,
    property_with_relocation BOOLEAN,

    -- Metadata
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_ml_labels_category ON ml_training_labels(event_category);
CREATE INDEX idx_ml_labels_mahadasha ON ml_training_labels(mahadasha);
```

### 5.4 Event Capture API

```python
# api/routes/event_capture.py

"""
Enhanced Event Capture API
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
from datetime import datetime

from backend.deep_matrix.event_schema import (
    DetailedLifeEvent, EventCategory, EventOutcomeLabel
)
from backend.deep_matrix.feature_extractor import DeepMatrixExtractor
from backend.chart_service import get_dasha_at_year

router = APIRouter(prefix="/events", tags=["Event Capture"])
extractor = DeepMatrixExtractor()


@router.post("/detailed")
async def add_detailed_event(event: DetailedLifeEvent):
    """
    Add a detailed life event with full attributes.

    1. Validates event data
    2. Computes dasha at event time
    3. Extracts feature vector at event date
    4. Stores event with feature reference
    5. Creates ML training label
    """
    # Get user's chart
    chart = await get_user_chart(event.user_id)
    if not chart:
        raise HTTPException(404, "Chart not found")

    # Compute dasha at event time
    dasha = get_dasha_at_year(
        moon_longitude=chart["planets"]["Moon"]["longitude"],
        dob=chart["dob"],
        target_year=event.event_date.year
    )
    event.mahadasha = dasha["maha_dasha"]
    event.antardasha = dasha["antar_dasha"]

    # Extract features at event date
    feature_vector = extractor.extract_for_event(
        chart_digest=chart,
        event_date=datetime.combine(event.event_date, datetime.min.time()),
        dob=chart["dob"]
    )

    # Store feature vector
    feature_id = await store_feature_vector(event.chart_id, feature_vector)
    event.feature_vector_id = feature_id

    # Store event
    event_id = await store_detailed_event(event)

    # Create ML training label
    label = create_training_label(event, chart)
    await store_training_label(label)

    return {
        "success": True,
        "event_id": event_id,
        "feature_vector_id": feature_id,
        "dasha": f"{event.mahadasha}-{event.antardasha}",
        "features_extracted": feature_vector.dimension
    }


@router.get("/form-schema/{category}")
async def get_event_form_schema(category: EventCategory):
    """
    Get dynamic form schema for event category.
    Used by frontend to render appropriate form fields.
    """
    schemas = {
        EventCategory.MARRIAGE: {
            "fields": [
                {"name": "spouse_met_where", "type": "select", "options": ["work", "family", "online", "friends", "other"]},
                {"name": "arranged_or_love", "type": "select", "options": ["arranged", "love", "semi-arranged"]},
                {"name": "spouse_profession", "type": "text"},
                {"name": "inter_caste", "type": "boolean"},
                {"name": "foreign_spouse", "type": "boolean"}
            ]
        },
        EventCategory.CAREER: {
            "fields": [
                {"name": "event_subtype", "type": "select", "options": ["job_start", "promotion", "job_change", "business_start", "retirement", "fired"], "required": True},
                {"name": "industry", "type": "text"},
                {"name": "relocation_required", "type": "boolean"},
                {"name": "voluntary", "type": "boolean"}
            ]
        },
        EventCategory.CHILDREN: {
            "fields": [
                {"name": "child_number", "type": "number", "min": 1, "max": 10},
                {"name": "gender", "type": "select", "options": ["male", "female"]},
                {"name": "birth_type", "type": "select", "options": ["natural", "c-section", "ivf", "adoption"]},
                {"name": "complications", "type": "boolean"}
            ]
        },
        # ... more categories
    }

    return schemas.get(category, {"fields": []})


@router.get("/user/{user_id}/timeline")
async def get_user_event_timeline(user_id: str):
    """
    Get all events for a user as a timeline.
    Shows events correlated with dasha periods.
    """
    events = await fetch_user_events(user_id)
    chart = await get_user_chart(user_id)
    dasha_periods = compute_dasha_timeline(chart)

    timeline = []
    for period in dasha_periods:
        period_events = [e for e in events if event_in_period(e, period)]
        timeline.append({
            "period": period,
            "events": period_events,
            "event_count": len(period_events)
        })

    return {"timeline": timeline}
```

### 5.5 Frontend Event Capture Components

```jsx
// frontend/src/components/DetailedEventForm.jsx

import { useState, useEffect } from 'react'
import { Calendar, User, Briefcase, Heart, Baby, Home, GraduationCap } from 'lucide-react'

const EVENT_ICONS = {
  marriage: Heart,
  career: Briefcase,
  children: Baby,
  education: GraduationCap,
  property: Home,
}

export default function DetailedEventForm({ category, onSubmit, onCancel }) {
  const [formSchema, setFormSchema] = useState(null)
  const [formData, setFormData] = useState({
    event_date: '',
    date_precision: 'exact',
    description: ''
  })

  useEffect(() => {
    // Fetch dynamic form schema
    fetch(`/api/events/form-schema/${category}`)
      .then(r => r.json())
      .then(setFormSchema)
  }, [category])

  const handleSubmit = async (e) => {
    e.preventDefault()
    await onSubmit({
      category,
      ...formData
    })
  }

  const Icon = EVENT_ICONS[category] || Calendar

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="flex items-center gap-2 mb-4">
        <Icon className="w-6 h-6 text-cosmic-400" />
        <h3 className="text-lg font-semibold capitalize">{category} Event</h3>
      </div>

      {/* Date with precision */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm text-slate-400 mb-1">Event Date</label>
          <input
            type="date"
            value={formData.event_date}
            onChange={e => setFormData({...formData, event_date: e.target.value})}
            className="w-full bg-slate-800 rounded-lg px-3 py-2"
            required
          />
        </div>
        <div>
          <label className="block text-sm text-slate-400 mb-1">Date Precision</label>
          <select
            value={formData.date_precision}
            onChange={e => setFormData({...formData, date_precision: e.target.value})}
            className="w-full bg-slate-800 rounded-lg px-3 py-2"
          >
            <option value="exact">Exact date</option>
            <option value="month">Month only</option>
            <option value="quarter">Quarter</option>
            <option value="year">Year only</option>
          </select>
        </div>
      </div>

      {/* Dynamic fields from schema */}
      {formSchema?.fields?.map(field => (
        <DynamicField
          key={field.name}
          field={field}
          value={formData[field.name]}
          onChange={val => setFormData({...formData, [field.name]: val})}
        />
      ))}

      {/* Description */}
      <div>
        <label className="block text-sm text-slate-400 mb-1">Description (optional)</label>
        <textarea
          value={formData.description}
          onChange={e => setFormData({...formData, description: e.target.value})}
          className="w-full bg-slate-800 rounded-lg px-3 py-2 h-24"
          placeholder="Any additional details..."
        />
      </div>

      {/* Was this predicted? */}
      <div className="flex items-center gap-4 p-4 bg-slate-800/50 rounded-lg">
        <span className="text-sm text-slate-400">Was this event predicted by our system?</span>
        <select
          value={formData.was_predicted ?? ''}
          onChange={e => setFormData({...formData, was_predicted: e.target.value === 'true'})}
          className="bg-slate-700 rounded px-2 py-1"
        >
          <option value="">Not sure</option>
          <option value="true">Yes</option>
          <option value="false">No</option>
        </select>
      </div>

      <div className="flex gap-2 pt-4">
        <button
          type="button"
          onClick={onCancel}
          className="flex-1 px-4 py-2 bg-slate-700 rounded-lg"
        >
          Cancel
        </button>
        <button
          type="submit"
          className="flex-1 px-4 py-2 bg-cosmic-500 rounded-lg font-semibold"
        >
          Save Event
        </button>
      </div>
    </form>
  )
}
```

### 5.6 Phase 2 Deliverables Checklist

- [ ] `deep_matrix/event_schema.py` - Pydantic models for all event types
- [ ] Database migration for `detailed_life_events` table
- [ ] Database migration for `ml_training_labels` table
- [ ] `api/routes/event_capture.py` - Enhanced event API
- [ ] Frontend `DetailedEventForm.jsx` component
- [ ] Frontend `EventTimeline.jsx` component
- [ ] Feature vector storage on event creation
- [ ] Automatic dasha computation for events
- [ ] ML label generation from events
- [ ] Import tool for existing events to new schema

---

## 6. Phase 3: Pattern Discovery Engine

### 6.1 Objective
Build ML infrastructure to discover patterns in astrological data.

### 6.2 Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      PATTERN DISCOVERY ENGINE                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐    │
│  │  TRAINING DATA   │     │  FEATURE         │     │  MODEL           │    │
│  │  PIPELINE        │────▶│  ENGINEERING     │────▶│  TRAINING        │    │
│  │                  │     │                  │     │                  │    │
│  │  - Load events   │     │  - Normalize     │     │  - XGBoost       │    │
│  │  - Load features │     │  - Select        │     │  - Random Forest │    │
│  │  - Split train/  │     │  - Transform     │     │  - Neural Net    │    │
│  │    test          │     │                  │     │  - Ensemble      │    │
│  └──────────────────┘     └──────────────────┘     └────────┬─────────┘    │
│                                                              │               │
│                                                              ▼               │
│  ┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐    │
│  │  RULE            │     │  PATTERN         │     │  MODEL           │    │
│  │  VALIDATION      │◀────│  DISCOVERY       │◀────│  ANALYSIS        │    │
│  │                  │     │                  │     │                  │    │
│  │  - Test 18K rules│     │  - Find new      │     │  - Feature imp.  │    │
│  │  - Update conf.  │     │    patterns      │     │  - SHAP values   │    │
│  │  - Flag invalid  │     │  - Interaction   │     │  - Partial dep.  │    │
│  │                  │     │    effects       │     │                  │    │
│  └──────────────────┘     └──────────────────┘     └──────────────────┘    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 6.3 ML Pipeline Implementation

```python
# backend/deep_matrix/ml_pipeline.py

"""
ML Pipeline for Astrological Pattern Discovery
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, roc_auc_score
from xgboost import XGBClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
import shap

from .feature_extractor import DeepMatrixExtractor, PLANETS


@dataclass
class ModelMetrics:
    """Metrics for model evaluation."""
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    auc_roc: float
    cross_val_mean: float
    cross_val_std: float


@dataclass
class PatternDiscovery:
    """A discovered pattern from ML analysis."""
    pattern_id: str
    description: str
    features_involved: List[str]
    correlation_strength: float
    p_value: float
    sample_size: int
    discovered_at: datetime
    human_readable: str  # Natural language description


class AstrologicalMLPipeline:
    """
    ML Pipeline for astrological pattern discovery.

    Responsibilities:
    1. Load and prepare training data
    2. Train multiple models
    3. Extract feature importance
    4. Discover new patterns
    5. Validate classical rules
    """

    def __init__(self, model_dir: str = "models"):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)

        self.extractor = DeepMatrixExtractor()
        self.scaler = StandardScaler()

        self.models = {
            "xgboost": XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                random_state=42
            ),
            "random_forest": RandomForestClassifier(
                n_estimators=200,
                max_depth=10,
                random_state=42
            ),
            "gradient_boosting": GradientBoostingClassifier(
                n_estimators=200,
                max_depth=5,
                learning_rate=0.1,
                random_state=42
            )
        }

        self.trained_models = {}
        self.feature_names = self.extractor.feature_names

    async def load_training_data(
        self,
        event_category: str,
        min_samples: int = 100
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Load training data for a specific event category.

        Returns:
            X: Feature matrix (n_samples, n_features)
            y: Labels (n_samples,)
        """
        # Query database for events and features
        query = """
            SELECT
                cf.feature_vector,
                mlt.event_happened,
                mlt.event_year,
                mlt.age_at_event,
                mlt.mahadasha,
                mlt.antardasha
            FROM ml_training_labels mlt
            JOIN chart_features cf ON cf.id = mlt.feature_vector_id
            WHERE mlt.event_category = $1
        """

        rows = await db.fetch_all(query, event_category)

        if len(rows) < min_samples:
            raise ValueError(f"Insufficient data: {len(rows)} samples, need {min_samples}")

        X = np.array([row["feature_vector"]["features"]["full"] for row in rows])
        y = np.array([1 if row["event_happened"] else 0 for row in rows])

        return X, y

    def train_models(
        self,
        X: np.ndarray,
        y: np.ndarray,
        event_category: str
    ) -> Dict[str, ModelMetrics]:
        """
        Train all models and return metrics.
        """
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        metrics = {}

        for name, model in self.models.items():
            # Train
            model.fit(X_train_scaled, y_train)

            # Predict
            y_pred = model.predict(X_test_scaled)
            y_proba = model.predict_proba(X_test_scaled)[:, 1]

            # Calculate metrics
            precision, recall, f1, _ = precision_recall_fscore_support(
                y_test, y_pred, average='binary'
            )

            # Cross validation
            cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)

            metrics[name] = ModelMetrics(
                accuracy=accuracy_score(y_test, y_pred),
                precision=precision,
                recall=recall,
                f1_score=f1,
                auc_roc=roc_auc_score(y_test, y_proba),
                cross_val_mean=cv_scores.mean(),
                cross_val_std=cv_scores.std()
            )

            # Save model
            self.trained_models[f"{event_category}_{name}"] = model
            joblib.dump(
                model,
                self.model_dir / f"{event_category}_{name}.joblib"
            )

        # Save scaler
        joblib.dump(
            self.scaler,
            self.model_dir / f"{event_category}_scaler.joblib"
        )

        return metrics

    def get_feature_importance(
        self,
        event_category: str,
        model_name: str = "xgboost",
        top_n: int = 50
    ) -> List[Tuple[str, float]]:
        """
        Get top N important features for a model.
        """
        model_key = f"{event_category}_{model_name}"
        model = self.trained_models.get(model_key)

        if model is None:
            model = joblib.load(self.model_dir / f"{model_key}.joblib")

        # Get importance
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        else:
            raise ValueError(f"Model {model_name} doesn't have feature_importances_")

        # Pair with names
        importance_pairs = list(zip(self.feature_names, importances))
        importance_pairs.sort(key=lambda x: x[1], reverse=True)

        return importance_pairs[:top_n]

    def discover_patterns(
        self,
        X: np.ndarray,
        y: np.ndarray,
        event_category: str,
        min_correlation: float = 0.3
    ) -> List[PatternDiscovery]:
        """
        Discover new patterns using SHAP values and interaction analysis.
        """
        model_key = f"{event_category}_xgboost"
        model = self.trained_models.get(model_key)

        if model is None:
            model = joblib.load(self.model_dir / f"{model_key}.joblib")

        # Scale features
        X_scaled = self.scaler.transform(X)

        # SHAP analysis
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_scaled)

        # Find top interactions
        shap_interaction = shap.TreeExplainer(model).shap_interaction_values(X_scaled[:100])

        patterns = []

        # Single feature patterns
        mean_shap = np.abs(shap_values).mean(axis=0)
        top_features = np.argsort(mean_shap)[-20:]

        for idx in top_features:
            feature_name = self.feature_names[idx]
            correlation = np.corrcoef(X[:, idx], y)[0, 1]

            if abs(correlation) >= min_correlation:
                patterns.append(PatternDiscovery(
                    pattern_id=f"single_{idx}",
                    description=f"Feature {feature_name} correlates with {event_category}",
                    features_involved=[feature_name],
                    correlation_strength=correlation,
                    p_value=self._calculate_p_value(X[:, idx], y),
                    sample_size=len(y),
                    discovered_at=datetime.now(),
                    human_readable=self._generate_human_readable(feature_name, correlation, event_category)
                ))

        # Interaction patterns (top 10 pairs)
        interaction_strength = np.abs(shap_interaction).mean(axis=0)

        for i in range(len(self.feature_names)):
            for j in range(i+1, len(self.feature_names)):
                if interaction_strength[i, j] > 0.01:  # Threshold
                    feat_i = self.feature_names[i]
                    feat_j = self.feature_names[j]

                    # Check if interaction improves prediction
                    interaction_term = X[:, i] * X[:, j]
                    corr = np.corrcoef(interaction_term, y)[0, 1]

                    if abs(corr) >= min_correlation:
                        patterns.append(PatternDiscovery(
                            pattern_id=f"interaction_{i}_{j}",
                            description=f"Interaction between {feat_i} and {feat_j}",
                            features_involved=[feat_i, feat_j],
                            correlation_strength=corr,
                            p_value=self._calculate_p_value(interaction_term, y),
                            sample_size=len(y),
                            discovered_at=datetime.now(),
                            human_readable=self._generate_interaction_readable(feat_i, feat_j, corr, event_category)
                        ))

        return patterns

    def validate_classical_rules(
        self,
        X: np.ndarray,
        y: np.ndarray,
        rules: List[Dict]
    ) -> List[Dict]:
        """
        Validate classical astrological rules against data.

        Args:
            rules: List of rules from knowledge base

        Returns:
            List of rules with empirical confidence scores
        """
        validated_rules = []

        for rule in rules:
            # Extract feature indices for this rule's conditions
            condition_indices = self._rule_to_feature_indices(rule["condition"])

            if not condition_indices:
                continue

            # Find samples matching rule conditions
            condition_mask = np.ones(len(X), dtype=bool)
            for idx, threshold in condition_indices:
                condition_mask &= (X[:, idx] > threshold)

            matching_samples = np.sum(condition_mask)

            if matching_samples < 10:
                # Not enough data to validate
                validated_rules.append({
                    **rule,
                    "empirical_confidence": None,
                    "sample_size": matching_samples,
                    "status": "insufficient_data"
                })
                continue

            # Calculate empirical probability
            positive_outcomes = np.sum(y[condition_mask])
            empirical_confidence = positive_outcomes / matching_samples

            # Statistical significance
            from scipy.stats import binom_test
            p_value = binom_test(positive_outcomes, matching_samples, y.mean())

            validated_rules.append({
                **rule,
                "empirical_confidence": empirical_confidence,
                "sample_size": matching_samples,
                "p_value": p_value,
                "status": "validated" if p_value < 0.05 else "not_significant",
                "confidence_change": empirical_confidence - rule.get("confidence", 0.5)
            })

        return validated_rules

    def _generate_human_readable(self, feature: str, correlation: float, event: str) -> str:
        """Generate human-readable pattern description."""
        direction = "increases" if correlation > 0 else "decreases"
        strength = "strongly" if abs(correlation) > 0.5 else "moderately"

        # Parse feature name to make it readable
        readable_feature = feature.replace("_", " ").title()

        return f"When {readable_feature} is present, it {strength} {direction} the likelihood of {event}."

    def _generate_interaction_readable(self, feat1: str, feat2: str, corr: float, event: str) -> str:
        """Generate human-readable interaction pattern."""
        f1 = feat1.replace("_", " ").title()
        f2 = feat2.replace("_", " ").title()
        effect = "increases" if corr > 0 else "decreases"

        return f"The combination of {f1} AND {f2} {effect} {event} likelihood by {abs(corr)*100:.1f}%."
```

### 6.4 Phase 3 Deliverables Checklist

- [ ] `deep_matrix/ml_pipeline.py` - Main ML orchestrator
- [ ] `deep_matrix/model_training.py` - Model training utilities
- [ ] `deep_matrix/pattern_discovery.py` - SHAP-based pattern finding
- [ ] `deep_matrix/rule_validator.py` - Classical rule validation
- [ ] Model storage infrastructure (MLflow or simple)
- [ ] Training data preparation scripts
- [ ] Model evaluation dashboard
- [ ] Pattern discovery report generator
- [ ] Rule confidence update pipeline

---

## 7. Phase 4: Prediction Generation

### 7.1 Objective
Generate granular predictions (monthly) for 10-15 years with confidence intervals.

### 7.2 Prediction Engine

```python
# backend/deep_matrix/prediction_engine.py

"""
Prediction Engine
Generates detailed predictions using trained ML models.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
import numpy as np

from .feature_extractor import DeepMatrixExtractor
from .ml_pipeline import AstrologicalMLPipeline


@dataclass
class PredictionWindow:
    """A prediction for a specific time window."""
    start_date: date
    end_date: date

    # Dasha context
    mahadasha: str
    antardasha: str
    pratyantardasha: str

    # Prediction
    event_type: str
    probability: float
    confidence_interval: tuple  # (lower, upper)

    # Explanation
    contributing_factors: List[Dict]  # Feature name, contribution
    similar_chart_outcomes: int  # How many similar charts had this
    classical_rules_matched: List[str]  # Which rules support this

    # Metadata
    model_version: str
    generated_at: datetime


@dataclass
class LifeForecast:
    """Complete forecast for a person."""
    chart_id: str
    generated_at: datetime
    forecast_years: int

    predictions: List[PredictionWindow]

    # Aggregated insights
    peak_periods: Dict[str, List[date]]  # event_type -> peak dates
    caution_periods: Dict[str, List[date]]  # health, loss, etc.
    opportunity_windows: List[Dict]


class PredictionEngine:
    """
    Generates predictions using trained ML models and astrological timing.
    """

    def __init__(self):
        self.extractor = DeepMatrixExtractor()
        self.ml_pipeline = AstrologicalMLPipeline()

        # Event types we can predict
        self.event_types = [
            "marriage", "career_change", "children", "property",
            "education", "health_issue", "foreign_travel", "promotion"
        ]

    def generate_forecast(
        self,
        chart_digest: Dict,
        dob: str,
        years: int = 10,
        event_types: List[str] = None
    ) -> LifeForecast:
        """
        Generate complete life forecast.

        Args:
            chart_digest: Birth chart data
            dob: Date of birth
            years: How many years to forecast
            event_types: Which events to predict (default: all)

        Returns:
            LifeForecast with monthly predictions
        """
        if event_types is None:
            event_types = self.event_types

        predictions = []
        start_date = date.today()

        # Generate predictions for each month
        current_date = start_date
        end_date = start_date + relativedelta(years=years)

        while current_date < end_date:
            # Get dasha for this period
            dasha = self._get_dasha_for_date(chart_digest, dob, current_date)

            # Extract features for this date
            features = self.extractor.extract(
                chart_digest,
                target_date=datetime.combine(current_date, datetime.min.time()),
                dob=dob
            )

            # Predict each event type
            for event_type in event_types:
                prediction = self._predict_event(
                    features=features.full_vector,
                    event_type=event_type,
                    dasha=dasha,
                    chart_digest=chart_digest,
                    target_date=current_date
                )

                if prediction.probability > 0.3:  # Only include meaningful predictions
                    predictions.append(prediction)

            # Move to next month
            current_date += relativedelta(months=1)

        # Aggregate insights
        peak_periods = self._find_peak_periods(predictions)
        caution_periods = self._find_caution_periods(predictions)
        opportunity_windows = self._find_opportunities(predictions)

        return LifeForecast(
            chart_id=chart_digest.get("chart_id", "unknown"),
            generated_at=datetime.now(),
            forecast_years=years,
            predictions=predictions,
            peak_periods=peak_periods,
            caution_periods=caution_periods,
            opportunity_windows=opportunity_windows
        )

    def _predict_event(
        self,
        features: np.ndarray,
        event_type: str,
        dasha: Dict,
        chart_digest: Dict,
        target_date: date
    ) -> PredictionWindow:
        """Generate prediction for a specific event and date."""

        # Load model
        model = self.ml_pipeline.load_model(event_type)
        scaler = self.ml_pipeline.load_scaler(event_type)

        # Scale features
        features_scaled = scaler.transform(features.reshape(1, -1))

        # Get probability
        proba = model.predict_proba(features_scaled)[0, 1]

        # Bootstrap confidence interval
        ci_lower, ci_upper = self._bootstrap_confidence_interval(
            model, scaler, features, n_bootstrap=100
        )

        # Get feature contributions (SHAP)
        contributions = self._get_feature_contributions(
            model, features_scaled, event_type
        )

        # Match classical rules
        matched_rules = self._match_classical_rules(
            chart_digest, dasha, event_type
        )

        # Find similar charts
        similar_count = self._count_similar_outcomes(
            features, event_type
        )

        return PredictionWindow(
            start_date=target_date,
            end_date=target_date + relativedelta(months=1),
            mahadasha=dasha["maha_dasha"],
            antardasha=dasha["antar_dasha"],
            pratyantardasha=dasha.get("pratyantar_dasha", ""),
            event_type=event_type,
            probability=proba,
            confidence_interval=(ci_lower, ci_upper),
            contributing_factors=contributions[:10],  # Top 10
            similar_chart_outcomes=similar_count,
            classical_rules_matched=matched_rules,
            model_version="1.0",
            generated_at=datetime.now()
        )

    def _find_peak_periods(
        self,
        predictions: List[PredictionWindow]
    ) -> Dict[str, List[date]]:
        """Find peak probability periods for each event type."""
        from collections import defaultdict

        peak_periods = defaultdict(list)

        # Group by event type
        by_type = defaultdict(list)
        for pred in predictions:
            by_type[pred.event_type].append(pred)

        # Find peaks (local maxima with prob > 0.6)
        for event_type, preds in by_type.items():
            preds_sorted = sorted(preds, key=lambda x: x.start_date)
            probas = [p.probability for p in preds_sorted]

            for i in range(1, len(probas) - 1):
                if probas[i] > 0.6 and probas[i] > probas[i-1] and probas[i] > probas[i+1]:
                    peak_periods[event_type].append(preds_sorted[i].start_date)

        return dict(peak_periods)
```

### 7.3 Phase 4 Deliverables Checklist

- [ ] `deep_matrix/prediction_engine.py` - Main prediction generator
- [ ] `deep_matrix/timing_refinement.py` - Transit-based timing
- [ ] `deep_matrix/confidence_calibration.py` - Probability calibration
- [ ] `deep_matrix/explanation_generator.py` - Human-readable explanations
- [ ] Prediction storage table
- [ ] Prediction API endpoints
- [ ] Frontend prediction dashboard
- [ ] Research report generator

---

## 8. Phase 5: Continuous Learning

### 8.1 Feedback Loop Implementation

```python
# backend/deep_matrix/feedback_loop.py

"""
Continuous Learning Feedback Loop
"""

from typing import Dict, List
from datetime import datetime
import numpy as np

from .ml_pipeline import AstrologicalMLPipeline


class FeedbackProcessor:
    """
    Processes user feedback to improve predictions.
    """

    def __init__(self):
        self.ml_pipeline = AstrologicalMLPipeline()

    async def process_event_feedback(
        self,
        prediction_id: str,
        actual_event: Dict,
        accuracy_rating: float  # 0-1
    ):
        """
        Process feedback when user confirms/denies a prediction.
        """
        # Load prediction
        prediction = await self._load_prediction(prediction_id)

        # Calculate accuracy metrics
        timing_accuracy = self._calculate_timing_accuracy(
            predicted_date=prediction["start_date"],
            actual_date=actual_event["event_date"]
        )

        type_match = prediction["event_type"] == actual_event["category"]

        # Update rule confidences
        for rule_id in prediction.get("classical_rules_matched", []):
            await self._update_rule_confidence(
                rule_id=rule_id,
                outcome_positive=type_match,
                weight=accuracy_rating
            )

        # Add to training data
        await self._add_training_example(
            feature_vector_id=prediction["feature_vector_id"],
            event_category=actual_event["category"],
            event_happened=True,
            prediction_id=prediction_id,
            accuracy=accuracy_rating
        )

        # Check if model retraining needed
        await self._check_retrain_trigger()

        return {
            "processed": True,
            "timing_accuracy": timing_accuracy,
            "type_match": type_match,
            "rules_updated": len(prediction.get("classical_rules_matched", []))
        }

    async def _update_rule_confidence(
        self,
        rule_id: str,
        outcome_positive: bool,
        weight: float = 1.0
    ):
        """
        Update confidence score for a classical rule.
        Uses Bayesian update.
        """
        rule = await self._load_rule(rule_id)

        # Bayesian update
        prior = rule.get("confidence", 0.5)
        n = rule.get("sample_count", 10)

        if outcome_positive:
            posterior = (prior * n + weight) / (n + 1)
        else:
            posterior = (prior * n) / (n + 1)

        await self._save_rule_confidence(
            rule_id=rule_id,
            confidence=posterior,
            sample_count=n + 1
        )

    async def _check_retrain_trigger(self):
        """
        Check if we should retrain models.
        Triggers: 100 new events, weekly schedule, accuracy drop.
        """
        stats = await self._get_feedback_stats()

        retrain_needed = (
            stats["new_events_since_train"] >= 100 or
            stats["days_since_train"] >= 7 or
            stats["recent_accuracy"] < stats["baseline_accuracy"] - 0.05
        )

        if retrain_needed:
            await self._queue_model_retrain()
```

### 8.2 Phase 5 Deliverables Checklist

- [ ] `deep_matrix/feedback_loop.py` - Main feedback processor
- [ ] `deep_matrix/rule_updater.py` - Rule confidence updates
- [ ] `deep_matrix/model_retrainer.py` - Automated retraining
- [ ] `deep_matrix/ab_testing.py` - Model comparison
- [ ] Feedback API endpoints
- [ ] Model versioning system
- [ ] Performance monitoring dashboard
- [ ] Anomaly detection for bad predictions

---

## 9. Database Schema

### Complete Schema

```sql
-- See individual phase sections for table definitions
-- This section contains the complete unified schema

-- Core tables (existing)
-- users, birth_data, timeline_events

-- Phase 1: Features
-- chart_features

-- Phase 2: Events
-- detailed_life_events, ml_training_labels

-- Phase 3: Models
CREATE TABLE ml_models (
    id UUID PRIMARY KEY,
    event_category VARCHAR(50),
    model_type VARCHAR(50),
    version VARCHAR(20),
    metrics JSONB,
    file_path VARCHAR(500),
    created_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT FALSE
);

CREATE TABLE discovered_patterns (
    id UUID PRIMARY KEY,
    pattern_id VARCHAR(100),
    description TEXT,
    features_involved JSONB,
    correlation_strength FLOAT,
    p_value FLOAT,
    sample_size INTEGER,
    human_readable TEXT,
    status VARCHAR(20) DEFAULT 'discovered',
    reviewed_by VARCHAR(100),
    discovered_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE rule_validations (
    id UUID PRIMARY KEY,
    rule_id VARCHAR(100),
    original_confidence FLOAT,
    empirical_confidence FLOAT,
    sample_size INTEGER,
    p_value FLOAT,
    status VARCHAR(20),
    validated_at TIMESTAMP DEFAULT NOW()
);

-- Phase 4: Predictions
CREATE TABLE predictions (
    id UUID PRIMARY KEY,
    chart_id UUID REFERENCES birth_data(id),
    event_type VARCHAR(50),
    predicted_date DATE,
    probability FLOAT,
    confidence_lower FLOAT,
    confidence_upper FLOAT,
    mahadasha VARCHAR(20),
    antardasha VARCHAR(20),
    contributing_factors JSONB,
    matched_rules JSONB,
    model_version VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW(),

    -- Outcome (filled later)
    outcome_recorded BOOLEAN DEFAULT FALSE,
    outcome_happened BOOLEAN,
    actual_date DATE,
    accuracy_score FLOAT
);

-- Phase 5: Feedback
CREATE TABLE prediction_feedback (
    id UUID PRIMARY KEY,
    prediction_id UUID REFERENCES predictions(id),
    user_id UUID REFERENCES users(id),
    outcome_type VARCHAR(50),  -- confirmed, denied, partial
    actual_date DATE,
    accuracy_rating FLOAT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE model_performance (
    id UUID PRIMARY KEY,
    model_id UUID REFERENCES ml_models(id),
    date DATE,
    predictions_count INTEGER,
    confirmed_count INTEGER,
    denied_count INTEGER,
    accuracy FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 10. API Endpoints

### Phase 1: Features
- `POST /api/v2/features/extract` - Extract features for a chart
- `GET /api/v2/features/{chart_id}` - Get stored features
- `GET /api/v2/features/schema` - Get feature schema/names

### Phase 2: Events
- `POST /api/v2/events/detailed` - Add detailed event
- `GET /api/v2/events/form-schema/{category}` - Get form schema
- `GET /api/v2/events/user/{user_id}/timeline` - Get timeline
- `PUT /api/v2/events/{event_id}` - Update event

### Phase 3: Patterns
- `GET /api/v2/patterns/discovered` - List discovered patterns
- `GET /api/v2/patterns/rules/validation` - Rule validation status
- `POST /api/v2/patterns/rules/{rule_id}/feedback` - Rule feedback

### Phase 4: Predictions
- `POST /api/v2/predictions/generate` - Generate forecast
- `GET /api/v2/predictions/user/{user_id}` - Get user predictions
- `GET /api/v2/predictions/{pred_id}/explain` - Get explanation

### Phase 5: Feedback
- `POST /api/v2/feedback/prediction/{pred_id}` - Submit feedback
- `GET /api/v2/feedback/stats` - Get feedback statistics
- `GET /api/v2/models/performance` - Model performance

---

## 11. Frontend Components

### New Components Needed

```
frontend/src/
├── components/
│   ├── deep-matrix/
│   │   ├── FeatureExplorer.jsx      # Visualize 2500+ features
│   │   ├── DetailedEventForm.jsx    # Rich event capture
│   │   ├── EventTimeline.jsx        # Events + Dasha overlay
│   │   ├── PredictionDashboard.jsx  # 10-year forecast view
│   │   ├── PredictionCard.jsx       # Individual prediction
│   │   ├── ConfidenceGauge.jsx      # Probability display
│   │   ├── ContributingFactors.jsx  # Explanation view
│   │   ├── FeedbackForm.jsx         # Outcome feedback
│   │   ├── PatternDiscovery.jsx     # Show discovered patterns
│   │   └── ResearchReport.jsx       # Full analysis report
│   │
├── screens/
│   ├── DeepAnalysis.jsx             # Main deep matrix view
│   ├── LifeForecast.jsx             # 10-year prediction view
│   ├── EventCapture.jsx             # Detailed event entry
│   ├── ResearchDashboard.jsx        # Pattern/rule dashboard
│   └── FeedbackCenter.jsx           # Track predictions
```

---

## 12. Timeline & Milestones

### Recommended Timeline

```
PHASE 1: Deep Feature Engineering
═════════════════════════════════
Duration: 3-4 weeks

Week 1: Core extractors (planet, dignity, combustion, retrograde)
Week 2: Relationship extractors (aspects, conjunctions, dispositors)
Week 3: Advanced extractors (yogas, divisional, shadbala, ashtakavarga)
Week 4: Integration, testing, database storage

Milestone: Extract 2,500+ features from any chart


PHASE 2: Outcome Data Collection
════════════════════════════════
Duration: 2-3 weeks

Week 5: Event schema, database tables
Week 6: Event capture API and frontend
Week 7: Feature snapshot on events, ML label generation

Milestone: Capture detailed events with feature vectors


PHASE 3: Pattern Discovery Engine
═════════════════════════════════
Duration: 3-4 weeks

Week 8: ML pipeline setup, data preparation
Week 9: Model training (XGBoost, RF, NN)
Week 10: SHAP analysis, pattern discovery
Week 11: Rule validation, confidence updates

Milestone: Trained models, discovered patterns


PHASE 4: Prediction Generation
══════════════════════════════
Duration: 2-3 weeks

Week 12: Prediction engine core
Week 13: Timing refinement, explanation generation
Week 14: API endpoints, frontend dashboard

Milestone: Generate 10-year forecasts with confidence


PHASE 5: Continuous Learning
════════════════════════════
Duration: 2-3 weeks

Week 15: Feedback loop implementation
Week 16: Model retraining, A/B testing
Week 17: Performance monitoring, optimization

Milestone: Self-improving prediction system


TOTAL: 12-17 weeks (3-4 months)
```

### Success Metrics

| Phase | Metric | Target |
|-------|--------|--------|
| 1 | Features extracted per chart | 2,500+ |
| 2 | Events with full attributes | 1,000+ |
| 3 | Model accuracy (cross-val) | >70% |
| 3 | Patterns discovered | 50+ |
| 4 | Predictions per user | 120/year |
| 5 | Prediction accuracy | >65% |
| 5 | User feedback rate | >30% |

---

## Conclusion

This implementation plan transforms VedicAstro from a rule-based system to an AI-driven research platform. The key innovations are:

1. **Deep Feature Matrix**: 2,500+ features capture every astrological nuance
2. **ML-Driven Patterns**: Discover correlations from data, not just apply rules
3. **Continuous Learning**: Every user interaction improves the system
4. **Confidence Calibration**: Probabilities with meaningful error bars
5. **Explainable AI**: Know WHY a prediction was made

The 18,444 classical rules become our starting hypothesis. ML validates them, discovers new patterns, and continuously improves accuracy.

---

*This document should be reviewed and updated as implementation progresses.*
