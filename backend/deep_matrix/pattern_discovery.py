"""
Pattern Discovery Engine
========================

Phase 3: Pattern Discovery Engine

ML pipeline for discovering patterns in astrological data.
Uses XGBoost, SHAP for interpretability, and clustering for pattern discovery.

Components:
1. Feature preprocessing and normalization
2. Multi-task learning for different event types
3. SHAP-based feature importance
4. Pattern clustering and rule extraction
5. Model persistence and versioning
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import json
import pickle
from pathlib import Path

# ML imports (with fallbacks)
try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

try:
    import shap
    HAS_SHAP = True
except ImportError:
    HAS_SHAP = False

try:
    from sklearn.model_selection import train_test_split, cross_val_score
    from sklearn.preprocessing import StandardScaler
    from sklearn.cluster import KMeans
    from sklearn.metrics import (
        mean_squared_error, mean_absolute_error, r2_score,
        accuracy_score, classification_report
    )
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False


@dataclass
class ModelConfig:
    """Configuration for ML model training."""
    # Model type
    model_type: str = "xgboost"  # xgboost, lightgbm, random_forest

    # XGBoost parameters
    n_estimators: int = 500
    max_depth: int = 6
    learning_rate: float = 0.05
    min_child_weight: int = 5
    subsample: float = 0.8
    colsample_bytree: float = 0.8
    reg_alpha: float = 0.1
    reg_lambda: float = 1.0

    # Training parameters
    test_size: float = 0.2
    random_state: int = 42
    early_stopping_rounds: int = 50

    # Feature selection
    min_feature_importance: float = 0.001
    max_features: Optional[int] = None

    # Multi-task
    tasks: List[str] = field(default_factory=lambda: [
        "overall_outcome",
        "career_outcome",
        "relationship_outcome",
        "health_outcome",
        "finance_outcome"
    ])


@dataclass
class TrainingResult:
    """Results from model training."""
    model_id: str
    model_type: str
    trained_at: datetime
    feature_version: str

    # Metrics
    train_rmse: float
    val_rmse: float
    train_r2: float
    val_r2: float

    # Feature importance
    top_features: List[Tuple[str, float]]
    feature_importance: Dict[str, float]

    # SHAP values (if computed)
    shap_values: Optional[np.ndarray] = None

    # Training details
    samples_used: int = 0
    training_time_seconds: float = 0
    config: Optional[ModelConfig] = None


@dataclass
class DiscoveredPattern:
    """A discovered astrological pattern."""
    pattern_id: str
    name: str
    description: str

    # Pattern definition
    feature_conditions: Dict[str, Tuple[float, float]]  # feature -> (min, max)
    cluster_center: Optional[np.ndarray] = None

    # Pattern statistics
    sample_count: int = 0
    avg_outcome: float = 0.5
    outcome_std: float = 0.0
    confidence: float = 0.0

    # Astrological interpretation
    interpretation: str = ""
    relevant_houses: List[int] = field(default_factory=list)
    relevant_planets: List[str] = field(default_factory=list)
    timing_context: str = ""


class PatternDiscoveryEngine:
    """
    Main engine for discovering patterns in astrological data.

    Workflow:
    1. Load and preprocess training data
    2. Train prediction models
    3. Extract feature importance with SHAP
    4. Discover patterns via clustering
    5. Generate interpretable rules
    """

    def __init__(self, config: Optional[ModelConfig] = None):
        """Initialize pattern discovery engine."""
        self.config = config or ModelConfig()
        self.models: Dict[str, Any] = {}
        self.scalers: Dict[str, Any] = {}
        self.feature_names: List[str] = []
        self.training_results: Dict[str, TrainingResult] = {}
        self.discovered_patterns: List[DiscoveredPattern] = []

        # Check dependencies
        self._check_dependencies()

    def _check_dependencies(self):
        """Check that required ML libraries are available."""
        if not HAS_SKLEARN:
            print("Warning: scikit-learn not available. Install with: pip install scikit-learn")
        if not HAS_XGBOOST:
            print("Warning: XGBoost not available. Install with: pip install xgboost")
        if not HAS_SHAP:
            print("Warning: SHAP not available. Install with: pip install shap")

    def preprocess_data(
        self,
        features: np.ndarray,
        labels: np.ndarray,
        weights: Optional[np.ndarray] = None,
        feature_names: Optional[List[str]] = None
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Preprocess data for training.

        Returns:
            X_train, X_val, y_train, y_val, w_train, w_val
        """
        if not HAS_SKLEARN:
            raise ImportError("scikit-learn required for preprocessing")

        # Store feature names
        if feature_names:
            self.feature_names = feature_names
        else:
            self.feature_names = [f"feature_{i}" for i in range(features.shape[1])]

        # Handle missing values
        features = np.nan_to_num(features, nan=0.5)

        # Normalize features
        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(features)
        self.scalers["main"] = scaler

        # Default weights if not provided
        if weights is None:
            weights = np.ones(len(labels))

        # Train/validation split
        X_train, X_val, y_train, y_val, w_train, w_val = train_test_split(
            features_scaled, labels, weights,
            test_size=self.config.test_size,
            random_state=self.config.random_state
        )

        return X_train, X_val, y_train, y_val, w_train, w_val

    def train_model(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        w_train: Optional[np.ndarray] = None,
        task_name: str = "overall"
    ) -> TrainingResult:
        """
        Train a prediction model.

        Args:
            X_train: Training features
            y_train: Training labels
            X_val: Validation features
            y_val: Validation labels
            w_train: Sample weights
            task_name: Name of the prediction task

        Returns:
            TrainingResult with metrics and feature importance
        """
        import time
        start_time = time.time()

        if not HAS_XGBOOST:
            raise ImportError("XGBoost required for training")

        # Create DMatrix
        dtrain = xgb.DMatrix(X_train, label=y_train, weight=w_train)
        dval = xgb.DMatrix(X_val, label=y_val)

        # XGBoost parameters
        params = {
            "objective": "reg:squarederror",
            "eval_metric": ["rmse", "mae"],
            "max_depth": self.config.max_depth,
            "learning_rate": self.config.learning_rate,
            "min_child_weight": self.config.min_child_weight,
            "subsample": self.config.subsample,
            "colsample_bytree": self.config.colsample_bytree,
            "reg_alpha": self.config.reg_alpha,
            "reg_lambda": self.config.reg_lambda,
            "seed": self.config.random_state,
        }

        # Train with early stopping
        evals = [(dtrain, "train"), (dval, "val")]
        model = xgb.train(
            params,
            dtrain,
            num_boost_round=self.config.n_estimators,
            evals=evals,
            early_stopping_rounds=self.config.early_stopping_rounds,
            verbose_eval=False
        )

        # Store model
        self.models[task_name] = model

        # Calculate metrics
        train_pred = model.predict(dtrain)
        val_pred = model.predict(dval)

        train_rmse = np.sqrt(mean_squared_error(y_train, train_pred))
        val_rmse = np.sqrt(mean_squared_error(y_val, val_pred))
        train_r2 = r2_score(y_train, train_pred)
        val_r2 = r2_score(y_val, val_pred)

        # Feature importance
        importance = model.get_score(importance_type="gain")
        total_gain = sum(importance.values()) if importance else 1

        feature_importance = {}
        for fname, gain in importance.items():
            # XGBoost uses f0, f1, etc. Convert to our feature names
            fidx = int(fname.replace("f", ""))
            if fidx < len(self.feature_names):
                feature_importance[self.feature_names[fidx]] = gain / total_gain

        # Sort by importance
        sorted_features = sorted(
            feature_importance.items(),
            key=lambda x: x[1],
            reverse=True
        )

        training_time = time.time() - start_time

        result = TrainingResult(
            model_id=f"{task_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            model_type="xgboost",
            trained_at=datetime.now(),
            feature_version="2.0.0",
            train_rmse=train_rmse,
            val_rmse=val_rmse,
            train_r2=train_r2,
            val_r2=val_r2,
            top_features=sorted_features[:50],
            feature_importance=feature_importance,
            samples_used=len(y_train),
            training_time_seconds=training_time,
            config=self.config
        )

        self.training_results[task_name] = result
        return result

    def compute_shap_values(
        self,
        model_name: str,
        X_sample: np.ndarray,
        max_samples: int = 1000
    ) -> np.ndarray:
        """
        Compute SHAP values for feature interpretability.

        Args:
            model_name: Name of trained model
            X_sample: Sample features to explain
            max_samples: Maximum samples for SHAP computation

        Returns:
            SHAP values array
        """
        if not HAS_SHAP:
            raise ImportError("SHAP required for interpretability")

        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not found")

        model = self.models[model_name]

        # Subsample if needed
        if len(X_sample) > max_samples:
            indices = np.random.choice(len(X_sample), max_samples, replace=False)
            X_sample = X_sample[indices]

        # Create SHAP explainer
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_sample)

        # Update training result
        if model_name in self.training_results:
            self.training_results[model_name].shap_values = shap_values

        return shap_values

    def discover_patterns(
        self,
        features: np.ndarray,
        labels: np.ndarray,
        n_clusters: int = 10,
        min_cluster_size: int = 20
    ) -> List[DiscoveredPattern]:
        """
        Discover patterns via clustering.

        Args:
            features: Feature matrix
            labels: Outcome labels
            n_clusters: Number of clusters to find
            min_cluster_size: Minimum samples per cluster

        Returns:
            List of discovered patterns
        """
        if not HAS_SKLEARN:
            raise ImportError("scikit-learn required for clustering")

        # Normalize features
        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(features)

        # K-means clustering
        kmeans = KMeans(
            n_clusters=n_clusters,
            random_state=self.config.random_state,
            n_init=10
        )
        cluster_labels = kmeans.fit_predict(features_scaled)

        patterns = []
        for cluster_id in range(n_clusters):
            mask = cluster_labels == cluster_id
            cluster_size = mask.sum()

            if cluster_size < min_cluster_size:
                continue

            cluster_features = features[mask]
            cluster_labels_subset = labels[mask]

            # Calculate statistics
            avg_outcome = float(np.mean(cluster_labels_subset))
            outcome_std = float(np.std(cluster_labels_subset))

            # Find defining features (those with narrow range)
            feature_conditions = {}
            for i, fname in enumerate(self.feature_names[:100]):  # Top 100 features
                feat_vals = cluster_features[:, i]
                feat_mean = np.mean(feat_vals)
                feat_std = np.std(feat_vals)

                # If this feature is consistent in the cluster
                if feat_std < 0.2:
                    feature_conditions[fname] = (
                        float(feat_mean - feat_std),
                        float(feat_mean + feat_std)
                    )

            # Calculate confidence based on outcome consistency
            confidence = 1.0 - outcome_std if outcome_std < 1.0 else 0.0

            pattern = DiscoveredPattern(
                pattern_id=f"pattern_{cluster_id}",
                name=f"Pattern {cluster_id + 1}",
                description=f"Cluster of {cluster_size} events",
                feature_conditions=feature_conditions,
                cluster_center=kmeans.cluster_centers_[cluster_id],
                sample_count=cluster_size,
                avg_outcome=avg_outcome,
                outcome_std=outcome_std,
                confidence=confidence
            )

            patterns.append(pattern)

        self.discovered_patterns = patterns
        return patterns

    def extract_rules(
        self,
        pattern: DiscoveredPattern,
        feature_importance: Dict[str, float]
    ) -> List[Dict[str, Any]]:
        """
        Extract interpretable rules from a pattern.

        Args:
            pattern: Discovered pattern
            feature_importance: Feature importance scores

        Returns:
            List of rules as dictionaries
        """
        rules = []

        # Sort conditions by feature importance
        sorted_conditions = sorted(
            pattern.feature_conditions.items(),
            key=lambda x: feature_importance.get(x[0], 0),
            reverse=True
        )

        for feature_name, (min_val, max_val) in sorted_conditions[:10]:
            # Parse feature name for interpretation
            parts = feature_name.split("_")

            rule = {
                "feature": feature_name,
                "condition": f"{min_val:.3f} <= {feature_name} <= {max_val:.3f}",
                "importance": feature_importance.get(feature_name, 0),
                "interpretation": self._interpret_feature(feature_name, min_val, max_val)
            }
            rules.append(rule)

        return rules

    def _interpret_feature(
        self,
        feature_name: str,
        min_val: float,
        max_val: float
    ) -> str:
        """Generate human-readable interpretation of a feature condition."""
        # Parse feature name
        parts = feature_name.lower().split("_")

        # Common interpretations
        if "dignity" in parts:
            if min_val > 0.7:
                return "Planet in strong dignity (exalted/own sign)"
            elif max_val < 0.3:
                return "Planet in weak dignity (debilitated/enemy sign)"

        if "aspect" in parts:
            if min_val > 0.5:
                return "Strong planetary aspect present"
            elif max_val < 0.2:
                return "Aspect weak or absent"

        if "yoga" in parts:
            if min_val > 0.5:
                return "Yoga formation present"

        if "dasha" in parts:
            return "Dasha period indicator"

        if "transit" in parts:
            return "Transit influence"

        if "house" in parts:
            for i in range(1, 13):
                if f"house_{i}" in feature_name or f"h{i}" in feature_name:
                    return f"Related to {i}th house matters"

        return "Astrological indicator"

    def predict(
        self,
        features: np.ndarray,
        task_name: str = "overall"
    ) -> np.ndarray:
        """
        Make predictions using trained model.

        Args:
            features: Feature vector(s)
            task_name: Which model to use

        Returns:
            Predictions array
        """
        if task_name not in self.models:
            raise ValueError(f"Model {task_name} not trained")

        # Ensure 2D
        if len(features.shape) == 1:
            features = features.reshape(1, -1)

        # Normalize
        if "main" in self.scalers:
            features = self.scalers["main"].transform(features)

        # Predict
        dmatrix = xgb.DMatrix(features)
        predictions = self.models[task_name].predict(dmatrix)

        return predictions

    def save_models(self, directory: str):
        """Save all trained models to directory."""
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)

        # Save models
        for name, model in self.models.items():
            model.save_model(str(path / f"{name}_model.json"))

        # Save scalers
        for name, scaler in self.scalers.items():
            with open(path / f"{name}_scaler.pkl", "wb") as f:
                pickle.dump(scaler, f)

        # Save feature names
        with open(path / "feature_names.json", "w") as f:
            json.dump(self.feature_names, f)

        # Save training results
        results_data = {}
        for name, result in self.training_results.items():
            results_data[name] = {
                "model_id": result.model_id,
                "model_type": result.model_type,
                "trained_at": result.trained_at.isoformat(),
                "train_rmse": result.train_rmse,
                "val_rmse": result.val_rmse,
                "train_r2": result.train_r2,
                "val_r2": result.val_r2,
                "top_features": result.top_features,
                "samples_used": result.samples_used,
                "training_time_seconds": result.training_time_seconds
            }

        with open(path / "training_results.json", "w") as f:
            json.dump(results_data, f, indent=2)

        # Save patterns
        patterns_data = []
        for pattern in self.discovered_patterns:
            patterns_data.append({
                "pattern_id": pattern.pattern_id,
                "name": pattern.name,
                "description": pattern.description,
                "feature_conditions": pattern.feature_conditions,
                "sample_count": pattern.sample_count,
                "avg_outcome": pattern.avg_outcome,
                "confidence": pattern.confidence
            })

        with open(path / "patterns.json", "w") as f:
            json.dump(patterns_data, f, indent=2)

    def load_models(self, directory: str):
        """Load models from directory."""
        path = Path(directory)

        # Load feature names
        with open(path / "feature_names.json", "r") as f:
            self.feature_names = json.load(f)

        # Load scalers
        for scaler_file in path.glob("*_scaler.pkl"):
            name = scaler_file.stem.replace("_scaler", "")
            with open(scaler_file, "rb") as f:
                self.scalers[name] = pickle.load(f)

        # Load models
        for model_file in path.glob("*_model.json"):
            name = model_file.stem.replace("_model", "")
            model = xgb.Booster()
            model.load_model(str(model_file))
            self.models[name] = model

    def get_model_summary(self) -> Dict[str, Any]:
        """Get summary of all trained models."""
        summary = {
            "models": {},
            "total_patterns": len(self.discovered_patterns),
            "feature_count": len(self.feature_names)
        }

        for name, result in self.training_results.items():
            summary["models"][name] = {
                "val_rmse": round(result.val_rmse, 4),
                "val_r2": round(result.val_r2, 4),
                "samples": result.samples_used,
                "top_features": [f for f, _ in result.top_features[:10]]
            }

        return summary


# ============================================
# Training Pipeline
# ============================================

async def run_training_pipeline(
    event_service,
    feature_schema,
    output_dir: str = "models"
) -> Dict[str, Any]:
    """
    Run the full training pipeline.

    Args:
        event_service: EventService instance
        feature_schema: Feature schema for names
        output_dir: Directory to save models

    Returns:
        Training summary
    """
    from .outcome_models import EventCategory, EventCertainty

    engine = PatternDiscoveryEngine()

    # Get training data
    features, labels, weights = await event_service.get_training_data(
        min_certainty=EventCertainty.MONTH
    )

    if len(features) < 50:
        return {
            "status": "insufficient_data",
            "message": f"Need at least 50 events, have {len(features)}",
            "samples": len(features)
        }

    # Get feature names from schema
    feature_names = feature_schema.get_all_feature_names()

    # Preprocess
    X_train, X_val, y_train, y_val, w_train, w_val = engine.preprocess_data(
        features, labels, weights, feature_names
    )

    # Train overall model
    result = engine.train_model(
        X_train, y_train, X_val, y_val, w_train, "overall"
    )

    # Compute SHAP values
    try:
        shap_values = engine.compute_shap_values("overall", X_val)
    except Exception as e:
        print(f"SHAP computation failed: {e}")

    # Discover patterns
    patterns = engine.discover_patterns(features, labels)

    # Save models
    engine.save_models(output_dir)

    return {
        "status": "success",
        "summary": engine.get_model_summary(),
        "patterns_discovered": len(patterns)
    }
