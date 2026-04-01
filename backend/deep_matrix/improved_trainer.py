"""
Improved Deep Matrix Trainer
============================

Phase A: Fixes ML training issues identified in architect review:
1. Feature selection to reduce overfitting (2,484 -> top 300 features)
2. Stronger regularization (higher reg_alpha, reg_lambda)
3. Cross-validation for robust evaluation
4. Feature name mapping for interpretability
5. Proper train/val/test split

This module provides a drop-in replacement for train_models.py with
better generalization and interpretability.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import json
import logging

# ML imports
try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

try:
    from sklearn.model_selection import (
        train_test_split, cross_val_score, KFold, StratifiedKFold
    )
    from sklearn.preprocessing import StandardScaler
    from sklearn.feature_selection import (
        SelectKBest, f_regression, mutual_info_regression,
        VarianceThreshold
    )
    from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ImprovedConfig:
    """Enhanced configuration for ML training with overfitting prevention."""

    # Feature selection
    max_features: int = 300  # Reduce from 2,484 to 300
    variance_threshold: float = 0.01  # Remove near-constant features
    use_mutual_info: bool = True  # Use mutual information for selection

    # XGBoost with stronger regularization
    n_estimators: int = 300  # Reduced from 500
    max_depth: int = 4  # Reduced from 6 to prevent overfitting
    learning_rate: float = 0.03  # Lower learning rate
    min_child_weight: int = 10  # Increased from 5
    subsample: float = 0.7  # Reduced from 0.8
    colsample_bytree: float = 0.5  # Reduced from 0.8 - sample fewer features
    reg_alpha: float = 1.0  # L1 regularization - increased 10x
    reg_lambda: float = 5.0  # L2 regularization - increased 5x
    gamma: float = 0.1  # Minimum loss reduction

    # Cross-validation
    n_folds: int = 5
    use_stratified: bool = False  # Not for regression

    # Train/val/test split
    test_size: float = 0.15
    val_size: float = 0.15  # 70/15/15 split
    random_state: int = 42

    # Early stopping
    early_stopping_rounds: int = 30  # Reduced for faster stopping


@dataclass
class ImprovedTrainingResult:
    """Results with cross-validation metrics."""
    model_id: str
    trained_at: datetime

    # Cross-validation metrics (more reliable)
    cv_rmse_mean: float
    cv_rmse_std: float
    cv_r2_mean: float
    cv_r2_std: float

    # Holdout test metrics
    test_rmse: float
    test_r2: float
    test_mae: float

    # Feature analysis
    selected_feature_count: int
    original_feature_count: int
    top_features: List[Tuple[str, float, str]]  # (name, importance, interpretation)

    # Training details
    samples_used: int
    effective_n_estimators: int
    config: ImprovedConfig = None


class FeatureInterpreter:
    """Maps feature indices to astrological meanings."""

    def __init__(self, feature_schema=None):
        """Initialize with optional feature schema."""
        self.schema = feature_schema
        self._feature_names = None

    def set_feature_names(self, names: List[str]):
        """Set feature names directly."""
        self._feature_names = names

    def get_name(self, index: int) -> str:
        """Get feature name by index."""
        if self._feature_names and index < len(self._feature_names):
            return self._feature_names[index]
        if self.schema:
            return self.schema.get_feature_by_index(index)
        return f"feature_{index}"

    def interpret(self, feature_name: str) -> str:
        """Get human-readable interpretation of feature."""
        name_lower = feature_name.lower()

        # Planet-specific interpretations
        planets = {
            "sun": "Sun (soul, authority, father)",
            "moon": "Moon (mind, emotions, mother)",
            "mars": "Mars (energy, courage, siblings)",
            "mercury": "Mercury (intellect, speech, business)",
            "jupiter": "Jupiter (wisdom, fortune, children)",
            "venus": "Venus (love, beauty, marriage)",
            "saturn": "Saturn (discipline, delays, karma)",
            "rahu": "Rahu (obsession, foreign, unconventional)",
            "ketu": "Ketu (spirituality, past life, detachment)"
        }

        for planet, meaning in planets.items():
            if planet in name_lower:
                # Add specific context
                if "dignity" in name_lower:
                    if "exalted" in name_lower:
                        return f"{meaning} - Exalted (very strong)"
                    elif "own" in name_lower:
                        return f"{meaning} - In own sign (strong)"
                    elif "debilitated" in name_lower:
                        return f"{meaning} - Debilitated (weak)"
                    return f"{meaning} - Dignity state"
                elif "house" in name_lower:
                    # Extract house number if present
                    for i in range(1, 13):
                        if f"house_{i}" in name_lower or f"h{i}_" in name_lower:
                            return f"{meaning} - In house {i}"
                    return f"{meaning} - House placement"
                elif "aspect" in name_lower:
                    return f"{meaning} - Aspect influence"
                elif "conjunction" in name_lower:
                    return f"{meaning} - Conjunction"
                elif "retrograde" in name_lower:
                    return f"{meaning} - Retrograde motion"
                elif "combust" in name_lower:
                    return f"{meaning} - Combust (near Sun)"
                return meaning

        # House-specific interpretations
        house_meanings = {
            "1": "1st House (self, personality, body)",
            "2": "2nd House (wealth, family, speech)",
            "3": "3rd House (siblings, courage, communication)",
            "4": "4th House (mother, home, happiness)",
            "5": "5th House (children, creativity, romance)",
            "6": "6th House (enemies, disease, service)",
            "7": "7th House (marriage, partnerships, business)",
            "8": "8th House (longevity, transformation, secrets)",
            "9": "9th House (fortune, father, higher learning)",
            "10": "10th House (career, status, public life)",
            "11": "11th House (gains, friends, aspirations)",
            "12": "12th House (losses, moksha, foreign lands)"
        }

        for house_num, meaning in house_meanings.items():
            if f"house_{house_num}_" in name_lower or f"h{house_num}_" in name_lower:
                if "lord" in name_lower:
                    return f"Lord of {meaning}"
                return meaning

        # Yoga interpretations
        if "yoga_" in name_lower:
            yogas = {
                "gajakesari": "Gajakesari Yoga - Prosperity & intelligence",
                "raja": "Raja Yoga - Power & authority",
                "dhana": "Dhana Yoga - Wealth accumulation",
                "hamsa": "Hamsa Yoga - Purity & spirituality",
                "malavya": "Malavya Yoga - Luxury & arts",
                "ruchaka": "Ruchaka Yoga - Courage & leadership",
                "bhadra": "Bhadra Yoga - Intellect & business",
                "sasa": "Sasa Yoga - Authority & land",
                "lakshmi": "Lakshmi Yoga - Great fortune",
                "kemadruma": "Kemadruma Yoga - Poverty (negative)",
                "shakata": "Shakata Yoga - Fluctuations"
            }
            for yoga, meaning in yogas.items():
                if yoga in name_lower:
                    return meaning
            return "Yoga indicator"

        # Dasha interpretations
        if "dasha" in name_lower or "md_" in name_lower or "ad_" in name_lower:
            if "md_" in name_lower:
                return "Mahadasha (major period) - 6-20 year cycle"
            elif "ad_" in name_lower:
                return "Antardasha (sub-period) - months to years"
            elif "pd_" in name_lower:
                return "Pratyantardasha (sub-sub-period)"
            return "Dasha timing indicator"

        # Relationship/marriage features
        if "rel_" in name_lower or "marriage" in name_lower:
            if "7th" in name_lower:
                return "7th house/lord - Marriage & partnerships"
            elif "venus" in name_lower:
                return "Venus - Natural significator of marriage"
            elif "darakaraka" in name_lower:
                return "Darakaraka - Jaimini spouse indicator"
            elif "upapada" in name_lower:
                return "Upapada Lagna - Marriage circumstances"
            return "Relationship/marriage indicator"

        # Ashtakavarga
        if "ashtakavarga" in name_lower:
            return "Ashtakavarga bindu - Transit strength indicator"

        # Shadbala
        if "bala" in name_lower:
            return "Shadbala - Six-fold planetary strength"

        # Transit
        if "transit" in name_lower:
            return "Transit influence - Current planetary position"

        # Nakshatra
        if "nakshatra" in name_lower:
            return "Nakshatra (lunar mansion) - Subtle influence"

        return "Astrological indicator"


class ImprovedTrainer:
    """
    Improved ML trainer with overfitting prevention.

    Key improvements over original:
    1. Feature selection reduces 2,484 -> 300 features
    2. Stronger regularization prevents memorization
    3. Cross-validation provides reliable metrics
    4. Feature interpretation shows actual astrological meanings
    """

    def __init__(self, config: ImprovedConfig = None, output_dir: str = None):
        self.config = config or ImprovedConfig()
        self.output_dir = Path(output_dir) if output_dir else Path(__file__).parent / "models"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Components
        self.interpreter = FeatureInterpreter()
        self.scaler = None
        self.feature_selector = None
        self.variance_selector = None
        self.model = None

        # Track selected features
        self.selected_indices = None
        self.selected_names = None
        self.original_names = None

    def select_features(
        self,
        X: np.ndarray,
        y: np.ndarray,
        feature_names: List[str]
    ) -> Tuple[np.ndarray, List[str], List[int]]:
        """
        Select top features to reduce dimensionality.

        Uses two-stage selection:
        1. Remove near-constant features (variance threshold)
        2. Select top K by mutual information or f-regression
        """
        logger.info(f"Feature selection: {X.shape[1]} -> {self.config.max_features}")

        self.original_names = feature_names
        self.interpreter.set_feature_names(feature_names)

        # Stage 1: Remove low-variance features
        self.variance_selector = VarianceThreshold(threshold=self.config.variance_threshold)
        X_var = self.variance_selector.fit_transform(X)
        var_mask = self.variance_selector.get_support()
        var_indices = np.where(var_mask)[0]

        logger.info(f"After variance threshold: {X_var.shape[1]} features")

        # Stage 2: Select top K by mutual information
        k = min(self.config.max_features, X_var.shape[1])

        if self.config.use_mutual_info:
            # Mutual information is better for non-linear relationships
            selector = SelectKBest(score_func=mutual_info_regression, k=k)
        else:
            selector = SelectKBest(score_func=f_regression, k=k)

        X_selected = selector.fit_transform(X_var, y)
        self.feature_selector = selector

        # Track which features were selected
        selected_mask = selector.get_support()
        selected_in_var = np.where(selected_mask)[0]

        # Map back to original indices
        self.selected_indices = var_indices[selected_in_var]

        # Safely get feature names (handle mismatch)
        self.selected_names = []
        for i in self.selected_indices:
            if i < len(feature_names):
                self.selected_names.append(feature_names[i])
            else:
                self.selected_names.append(f"feature_{i}")

        logger.info(f"Final selected features: {len(self.selected_names)}")

        return X_selected, self.selected_names, self.selected_indices.tolist()

    def cross_validate(
        self,
        X: np.ndarray,
        y: np.ndarray,
        sample_weights: np.ndarray = None
    ) -> Dict[str, float]:
        """
        Perform k-fold cross-validation for robust metrics.
        """
        logger.info(f"Running {self.config.n_folds}-fold cross-validation...")

        kfold = KFold(
            n_splits=self.config.n_folds,
            shuffle=True,
            random_state=self.config.random_state
        )

        cv_rmse = []
        cv_r2 = []
        cv_mae = []

        for fold, (train_idx, val_idx) in enumerate(kfold.split(X)):
            X_train, X_val = X[train_idx], X[val_idx]
            y_train, y_val = y[train_idx], y[val_idx]
            w_train = sample_weights[train_idx] if sample_weights is not None else None

            # Train fold model
            dtrain = xgb.DMatrix(X_train, label=y_train, weight=w_train)
            dval = xgb.DMatrix(X_val, label=y_val)

            params = self._get_xgb_params()

            fold_model = xgb.train(
                params,
                dtrain,
                num_boost_round=self.config.n_estimators,
                evals=[(dval, "val")],
                early_stopping_rounds=self.config.early_stopping_rounds,
                verbose_eval=False
            )

            # Evaluate
            predictions = fold_model.predict(dval)
            cv_rmse.append(np.sqrt(mean_squared_error(y_val, predictions)))
            cv_r2.append(r2_score(y_val, predictions))
            cv_mae.append(mean_absolute_error(y_val, predictions))

        return {
            "cv_rmse_mean": np.mean(cv_rmse),
            "cv_rmse_std": np.std(cv_rmse),
            "cv_r2_mean": np.mean(cv_r2),
            "cv_r2_std": np.std(cv_r2),
            "cv_mae_mean": np.mean(cv_mae),
            "cv_mae_std": np.std(cv_mae)
        }

    def train(
        self,
        features: np.ndarray,
        labels: np.ndarray,
        feature_names: List[str] = None,
        sample_weights: np.ndarray = None
    ) -> ImprovedTrainingResult:
        """
        Train model with all improvements.

        1. Feature selection
        2. Normalization
        3. Cross-validation
        4. Final model training on train+val
        5. Test set evaluation
        """
        if not HAS_XGBOOST or not HAS_SKLEARN:
            raise ImportError("XGBoost and scikit-learn required")

        logger.info("=" * 60)
        logger.info("IMPROVED DEEP MATRIX TRAINING")
        logger.info("=" * 60)
        logger.info(f"Input: {features.shape[0]} samples, {features.shape[1]} features")

        # Generate feature names if not provided
        if feature_names is None:
            feature_names = [f"feature_{i}" for i in range(features.shape[1])]

        # Handle NaN/Inf
        features = np.nan_to_num(features, nan=0.0, posinf=1.0, neginf=0.0)

        # Step 1: Initial train/test split (hold out test set)
        X_trainval, X_test, y_trainval, y_test = train_test_split(
            features, labels,
            test_size=self.config.test_size,
            random_state=self.config.random_state
        )

        if sample_weights is not None:
            w_trainval, w_test = train_test_split(
                sample_weights,
                test_size=self.config.test_size,
                random_state=self.config.random_state
            )
        else:
            w_trainval = None

        logger.info(f"Train+Val: {len(X_trainval)}, Test: {len(X_test)}")

        # Step 2: Feature selection on trainval (to prevent data leakage)
        X_trainval_selected, selected_names, selected_indices = self.select_features(
            X_trainval, y_trainval, feature_names
        )

        # Apply same selection to test
        X_test_selected = X_test[:, selected_indices]

        # Step 3: Normalize
        self.scaler = StandardScaler()
        X_trainval_scaled = self.scaler.fit_transform(X_trainval_selected)
        X_test_scaled = self.scaler.transform(X_test_selected)

        # Step 4: Cross-validation for robust metrics
        cv_metrics = self.cross_validate(X_trainval_scaled, y_trainval, w_trainval)

        logger.info(f"\nCross-Validation Results:")
        logger.info(f"  RMSE: {cv_metrics['cv_rmse_mean']:.4f} +/- {cv_metrics['cv_rmse_std']:.4f}")
        logger.info(f"  R2:   {cv_metrics['cv_r2_mean']:.4f} +/- {cv_metrics['cv_r2_std']:.4f}")

        # Step 5: Train final model on full trainval
        logger.info("\nTraining final model...")

        # Further split for early stopping
        X_train, X_val, y_train, y_val = train_test_split(
            X_trainval_scaled, y_trainval,
            test_size=self.config.val_size / (1 - self.config.test_size),
            random_state=self.config.random_state
        )

        if w_trainval is not None:
            w_train, w_val = train_test_split(
                w_trainval,
                test_size=self.config.val_size / (1 - self.config.test_size),
                random_state=self.config.random_state
            )
        else:
            w_train = None

        dtrain = xgb.DMatrix(X_train, label=y_train, weight=w_train)
        dval = xgb.DMatrix(X_val, label=y_val)

        params = self._get_xgb_params()

        self.model = xgb.train(
            params,
            dtrain,
            num_boost_round=self.config.n_estimators,
            evals=[(dtrain, "train"), (dval, "val")],
            early_stopping_rounds=self.config.early_stopping_rounds,
            verbose_eval=50
        )

        effective_rounds = self.model.best_iteration + 1

        # Step 6: Evaluate on held-out test set
        dtest = xgb.DMatrix(X_test_scaled)
        test_predictions = self.model.predict(dtest)

        test_rmse = np.sqrt(mean_squared_error(y_test, test_predictions))
        test_r2 = r2_score(y_test, test_predictions)
        test_mae = mean_absolute_error(y_test, test_predictions)

        logger.info(f"\nTest Set Results (held-out):")
        logger.info(f"  RMSE: {test_rmse:.4f}")
        logger.info(f"  R2:   {test_r2:.4f}")
        logger.info(f"  MAE:  {test_mae:.4f}")

        # Step 7: Get feature importance with interpretations
        importance = self.model.get_score(importance_type="gain")
        total_gain = sum(importance.values()) if importance else 1

        top_features = []
        for fname, gain in sorted(importance.items(), key=lambda x: x[1], reverse=True)[:30]:
            fidx = int(fname.replace("f", ""))
            if fidx < len(selected_names):
                feature_name = selected_names[fidx]
                interpretation = self.interpreter.interpret(feature_name)
                top_features.append((
                    feature_name,
                    gain / total_gain,
                    interpretation
                ))

        logger.info(f"\nTop 10 Important Features:")
        for i, (name, imp, interp) in enumerate(top_features[:10]):
            logger.info(f"  {i+1}. {name} ({imp:.4f})")
            logger.info(f"      -> {interp}")

        # Create result
        result = ImprovedTrainingResult(
            model_id=f"improved_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            trained_at=datetime.now(),
            cv_rmse_mean=cv_metrics["cv_rmse_mean"],
            cv_rmse_std=cv_metrics["cv_rmse_std"],
            cv_r2_mean=cv_metrics["cv_r2_mean"],
            cv_r2_std=cv_metrics["cv_r2_std"],
            test_rmse=test_rmse,
            test_r2=test_r2,
            test_mae=test_mae,
            selected_feature_count=len(selected_names),
            original_feature_count=len(feature_names),
            top_features=top_features,
            samples_used=len(features),
            effective_n_estimators=effective_rounds,
            config=self.config
        )

        # Save model and metadata
        self._save_model(result)

        logger.info("\n" + "=" * 60)
        logger.info("TRAINING COMPLETE")
        logger.info(f"CV R2: {cv_metrics['cv_r2_mean']:.4f} +/- {cv_metrics['cv_r2_std']:.4f}")
        logger.info(f"Test R2: {test_r2:.4f}")
        logger.info("=" * 60)

        return result

    def _get_xgb_params(self) -> Dict:
        """Get XGBoost parameters from config."""
        return {
            "objective": "reg:squarederror",
            "eval_metric": ["rmse", "mae"],
            "max_depth": self.config.max_depth,
            "learning_rate": self.config.learning_rate,
            "min_child_weight": self.config.min_child_weight,
            "subsample": self.config.subsample,
            "colsample_bytree": self.config.colsample_bytree,
            "reg_alpha": self.config.reg_alpha,
            "reg_lambda": self.config.reg_lambda,
            "gamma": self.config.gamma,
            "seed": self.config.random_state,
        }

    def _save_model(self, result: ImprovedTrainingResult):
        """Save model and all metadata."""
        # Save XGBoost model
        model_path = self.output_dir / f"improved_model_{result.model_id}.json"
        self.model.save_model(str(model_path))

        # Save metadata
        metadata = {
            "model_id": result.model_id,
            "trained_at": result.trained_at.isoformat(),
            "cv_rmse_mean": result.cv_rmse_mean,
            "cv_rmse_std": result.cv_rmse_std,
            "cv_r2_mean": result.cv_r2_mean,
            "cv_r2_std": result.cv_r2_std,
            "test_rmse": result.test_rmse,
            "test_r2": result.test_r2,
            "test_mae": result.test_mae,
            "selected_feature_count": result.selected_feature_count,
            "original_feature_count": result.original_feature_count,
            "samples_used": result.samples_used,
            "effective_n_estimators": result.effective_n_estimators,
            "selected_features": self.selected_names,
            "selected_indices": self.selected_indices.tolist() if self.selected_indices is not None else [],
            "top_features": [
                {"name": name, "importance": imp, "interpretation": interp}
                for name, imp, interp in result.top_features
            ],
            "config": {
                "max_features": self.config.max_features,
                "max_depth": self.config.max_depth,
                "learning_rate": self.config.learning_rate,
                "reg_alpha": self.config.reg_alpha,
                "reg_lambda": self.config.reg_lambda
            }
        }

        metadata_path = self.output_dir / f"improved_metadata_{result.model_id}.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)

        logger.info(f"Model saved to: {model_path}")
        logger.info(f"Metadata saved to: {metadata_path}")

    def predict(self, features: np.ndarray) -> np.ndarray:
        """Make predictions with the trained model."""
        if self.model is None:
            raise ValueError("Model not trained yet")

        # Apply same feature selection
        if self.variance_selector and self.feature_selector:
            features = self.variance_selector.transform(features)
            features = self.feature_selector.transform(features)
        elif self.selected_indices is not None:
            features = features[:, self.selected_indices]

        # Apply scaling
        if self.scaler:
            features = self.scaler.transform(features)

        # Predict
        dmatrix = xgb.DMatrix(features)
        return self.model.predict(dmatrix)


def run_improved_training(
    vedastro_limit: int = None,
    include_pvr: bool = True
) -> ImprovedTrainingResult:
    """
    Run improved training pipeline.

    This is a drop-in replacement for the original train_models.py
    with better generalization.
    """
    # Import data loaders
    from .vedastro_dataset import VedAstroDataLoader
    from .train_models import PVRCaseStudyLoader
    from .feature_schema import FeatureSchema

    logger.info("Loading training data...")

    # Load VedAstro data
    vedastro_loader = VedAstroDataLoader()
    training_pairs = vedastro_loader.create_training_pairs(
        min_credibility="medium",
        rodden_ratings=["AA", "A"],
        limit=vedastro_limit
    )

    if not training_pairs:
        raise ValueError("No training data available from VedAstro")

    logger.info(f"Loaded {len(training_pairs)} VedAstro training pairs")

    # Extract features
    from backend.deep_matrix.feature_extractor import DeepMatrixExtractor
    from backend.chart_service import compute_chart

    extractor = DeepMatrixExtractor()
    schema = FeatureSchema()

    features_list = []
    labels_list = []

    for pair in training_pairs:
        try:
            chart_input = pair.person.to_chart_input()
            chart_data = compute_chart(
                dob=chart_input["dob"],
                tob=chart_input["tob"],
                pob=chart_input["pob"],
                ayanamsha="Lahiri"
            )

            feature_vec = extractor.extract(chart_data)
            if hasattr(feature_vec, 'full_vector'):
                features = feature_vec.full_vector
            else:
                features = np.array(feature_vec) if not isinstance(feature_vec, np.ndarray) else feature_vec

            features_list.append(features)
            labels_list.append(pair.event.outcome_score)

        except Exception as e:
            continue

    if not features_list:
        raise ValueError("Failed to extract features from training data")

    features = np.array(features_list)
    labels = np.array(labels_list)
    feature_names = schema.feature_names if len(schema.feature_names) >= features.shape[1] else \
                   [f"feature_{i}" for i in range(features.shape[1])]

    logger.info(f"Prepared {len(features)} samples with {features.shape[1]} features")

    # Train with improved trainer
    trainer = ImprovedTrainer()
    result = trainer.train(features, labels, feature_names)

    return result


if __name__ == "__main__":
    result = run_improved_training(vedastro_limit=5000)
    print(f"\nFinal Results:")
    print(f"  CV R2: {result.cv_r2_mean:.4f} +/- {result.cv_r2_std:.4f}")
    print(f"  Test R2: {result.test_r2:.4f}")
    print(f"  Features: {result.original_feature_count} -> {result.selected_feature_count}")
