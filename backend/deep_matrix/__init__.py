"""
Deep Matrix Feature Extraction & Prediction System
===================================================

Complete ML-driven astrological analysis system implementing all 5 phases
of the Deep Matrix architecture.

Phase 1: Feature Extraction (2,583 features)
=============================================
Comprehensive feature engineering from birth charts:
- planet_features: Basic planet positions (63)
- dignity_features: Planet dignity matrix (54)
- combustion_features: Sun proximity analysis (32)
- retrograde_features: Retrograde status (21)
- aspect_features: Planet-planet aspects (405)
- conjunction_features: Conjunction analysis (180)
- dispositor_features: Dispositor chains (45)
- house_lord_features: House lord matrix (96)
- karaka_features: Natural + Chara karakas (50)
- nakshatra_features: Deep nakshatra analysis (90)
- yoga_features: 100+ yoga detection (200)
- divisional_features: D9, D10, D7 analysis (150)
- shadbala_features: 6-fold strength (63)
- ashtakavarga_features: Bindus computation (84)
- dasha_features: MD-AD-PD features (100)
- transit_features: Transit overlay (200)
- extended_yoga_features: Raja/Dhana/Nabhasa yogas (100)
- extended_divisional_features: D12, D30, D60 (150)
- house_composite_features: Argala, Arudha (100)
- strength_composite_features: Vimsopaka, Ishta/Kashta (70)
- extended_transit_features: Double transit, Vedha (100)
- timing_features: Age progression, event windows (51)
- relationship_features: Marriage/partnership analysis (80)

Phase 2: Outcome Data Collection
================================
Event recording for supervised learning:
- outcome_models: Event and label data models
- event_service: Event CRUD and ML label generation
- event_api: FastAPI routes for event collection
- db_schema.sql: PostgreSQL schema

Phase 3: Pattern Discovery Engine
=================================
ML pipeline for pattern identification:
- pattern_discovery: XGBoost training, SHAP analysis
- Clustering for pattern discovery
- Rule extraction from patterns

Phase 4: Prediction Generation
==============================
Multi-year forecasting:
- prediction_generator: 10-year life forecasts
- Timing window identification
- Interpretable explanations

Phase 5: Continuous Learning
============================
Feedback and improvement loop:
- continuous_learning: Feedback collection
- Performance monitoring
- Automated retraining triggers

Usage Examples
==============

Feature Extraction:
    from backend.deep_matrix import DeepMatrixExtractor
    extractor = DeepMatrixExtractor()
    features = extractor.extract(chart_digest, target_date=event_date, dob=dob)
    vector = features.full_vector  # 2583 dimensional numpy array

Event Collection:
    from backend.deep_matrix import EventService, EventCategory
    service = EventService()
    event = await service.create_event(user_id, chart_id, chart_digest, dob, event_data)

Pattern Discovery:
    from backend.deep_matrix import PatternDiscoveryEngine
    engine = PatternDiscoveryEngine()
    engine.preprocess_data(features, labels, weights, feature_names)
    result = engine.train_model(X_train, y_train, X_val, y_val, w_train, "overall")
    patterns = engine.discover_patterns(features, labels)

Prediction:
    from backend.deep_matrix import PredictionGenerator
    generator = PredictionGenerator(model_dir="models")
    forecast = generator.generate_forecast(chart_digest, dob, forecast_years=10)

Continuous Learning:
    from backend.deep_matrix import ContinuousLearningSystem
    learning = ContinuousLearningSystem()
    await learning.record_feedback(prediction_id, chart_id, user_id, ...)
    metrics = await learning.evaluate_model_performance()
"""

# Phase 1: Feature Extraction
from .feature_extractor import DeepMatrixExtractor, FeatureVector
from .constants import PLANETS, SIGNS, NAKSHATRAS, HOUSES
from .feature_schema import FeatureSchema

# Phase 2: Outcome Data Collection
from .outcome_models import (
    DetailedLifeEvent,
    MLTrainingLabel,
    EventCategory,
    EventOutcome,
    EventCertainty,
    EventFormSchema,
    EVENT_SUBTYPES,
    OUTCOME_SCORES
)
from .event_service import EventService, import_historical_events

# Phase 3: Pattern Discovery
from .pattern_discovery import (
    PatternDiscoveryEngine,
    ModelConfig,
    TrainingResult,
    DiscoveredPattern
)

# Phase 4: Prediction Generation
from .prediction_generator import (
    PredictionGenerator,
    PredictionWindow,
    LifeForecast,
    generate_forecast_api
)

# Phase 5: Continuous Learning
from .continuous_learning import (
    ContinuousLearningSystem,
    PredictionFeedback,
    ModelPerformanceMetrics,
    FeedbackAPI
)

# VedAstro Dataset Integration (HuggingFace)
from .vedastro_dataset import (
    VedAstroDataLoader,
    VedAstroFeatureGenerator,
    FamousPerson,
    MarriageEvent,
    TrainingPair
)

# Specialized Features
from .relationship_features import (
    extract_relationship_features,
    analyze_7th_house,
    analyze_venus,
    analyze_darakaraka,
    calculate_marriage_timing_indicators,
    predict_marriage_type
)

__all__ = [
    # Phase 1: Feature Extraction
    'DeepMatrixExtractor',
    'FeatureVector',
    'FeatureSchema',
    'PLANETS',
    'SIGNS',
    'NAKSHATRAS',
    'HOUSES',

    # Phase 2: Outcome Data Collection
    'DetailedLifeEvent',
    'MLTrainingLabel',
    'EventCategory',
    'EventOutcome',
    'EventCertainty',
    'EventFormSchema',
    'EVENT_SUBTYPES',
    'OUTCOME_SCORES',
    'EventService',
    'import_historical_events',

    # Phase 3: Pattern Discovery
    'PatternDiscoveryEngine',
    'ModelConfig',
    'TrainingResult',
    'DiscoveredPattern',

    # Phase 4: Prediction Generation
    'PredictionGenerator',
    'PredictionWindow',
    'LifeForecast',
    'generate_forecast_api',

    # Phase 5: Continuous Learning
    'ContinuousLearningSystem',
    'PredictionFeedback',
    'ModelPerformanceMetrics',
    'FeedbackAPI',

    # VedAstro Dataset Integration
    'VedAstroDataLoader',
    'VedAstroFeatureGenerator',
    'FamousPerson',
    'MarriageEvent',
    'TrainingPair',

    # Specialized Features
    'extract_relationship_features',
    'analyze_7th_house',
    'analyze_venus',
    'analyze_darakaraka',
    'calculate_marriage_timing_indicators',
    'predict_marriage_type',
]

__version__ = '2.1.0'
