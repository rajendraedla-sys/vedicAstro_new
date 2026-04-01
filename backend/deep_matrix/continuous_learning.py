"""
Continuous Learning System
==========================

Phase 5: Continuous Learning

Implements feedback loops and model retraining for continuous improvement.

Features:
- Prediction feedback collection
- Model performance monitoring
- Automated retraining triggers
- A/B testing for model versions
- Performance dashboards
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from pathlib import Path
import json
import hashlib


@dataclass
class PredictionFeedback:
    """Feedback on a prediction."""
    feedback_id: str
    prediction_id: str
    chart_id: str
    user_id: str

    # What was predicted
    predicted_date: date
    predicted_category: str
    predicted_score: float

    # What actually happened
    actual_date: Optional[date] = None
    actual_outcome: Optional[str] = None
    actual_score: Optional[float] = None

    # User feedback
    accuracy_rating: int = 0  # 1-5 stars
    helpful_rating: int = 0  # 1-5 stars
    comments: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    model_version: str = ""
    feature_version: str = ""


@dataclass
class ModelPerformanceMetrics:
    """Metrics for model performance tracking."""
    model_id: str
    model_version: str
    evaluation_date: datetime

    # Prediction accuracy
    mae: float  # Mean Absolute Error
    rmse: float  # Root Mean Squared Error
    accuracy_at_threshold: float  # % correct above/below 0.5

    # Category-specific metrics
    category_metrics: Dict[str, Dict[str, float]]

    # User satisfaction
    avg_accuracy_rating: float
    avg_helpful_rating: float
    feedback_count: int

    # Model quality
    calibration_error: float  # How well confidence matches accuracy
    coverage: float  # % of predictions with feedback

    # Comparison
    baseline_improvement: float  # % improvement over baseline


@dataclass
class RetrainingTrigger:
    """Conditions that trigger model retraining."""
    trigger_id: str
    trigger_type: str  # performance, data_volume, schedule, manual
    triggered_at: datetime
    reason: str

    # Metrics at trigger time
    current_mae: float
    threshold_mae: float
    new_samples_since_train: int

    # Action taken
    action: str  # retrain, alert, none
    completed: bool = False
    result: Optional[str] = None


class ContinuousLearningSystem:
    """
    System for continuous model improvement.

    Responsibilities:
    1. Collect and store prediction feedback
    2. Monitor model performance over time
    3. Trigger retraining when needed
    4. Manage model versions
    5. Run A/B tests between models
    """

    def __init__(
        self,
        models_dir: str = "models",
        min_retrain_samples: int = 100,
        mae_threshold: float = 0.25,
        retrain_interval_days: int = 30
    ):
        """
        Initialize continuous learning system.

        Args:
            models_dir: Directory for model storage
            min_retrain_samples: Minimum new samples for retraining
            mae_threshold: MAE threshold for triggering retrain
            retrain_interval_days: Days between scheduled retrains
        """
        self.models_dir = Path(models_dir)
        self.min_retrain_samples = min_retrain_samples
        self.mae_threshold = mae_threshold
        self.retrain_interval_days = retrain_interval_days

        # In-memory stores (replace with DB in production)
        self.feedback_store: List[PredictionFeedback] = []
        self.metrics_history: List[ModelPerformanceMetrics] = []
        self.triggers: List[RetrainingTrigger] = []

        # Current model info
        self.current_model_version: str = "1.0.0"
        self.last_train_date: Optional[datetime] = None
        self.samples_since_train: int = 0

    async def record_feedback(
        self,
        prediction_id: str,
        chart_id: str,
        user_id: str,
        predicted_category: str,
        predicted_score: float,
        predicted_date: date,
        accuracy_rating: int = 0,
        helpful_rating: int = 0,
        actual_outcome: Optional[str] = None,
        actual_score: Optional[float] = None,
        comments: str = ""
    ) -> PredictionFeedback:
        """
        Record feedback on a prediction.

        Args:
            prediction_id: ID of the prediction
            chart_id: User's chart ID
            user_id: User ID
            predicted_category: Category that was predicted
            predicted_score: Score that was predicted (0-1)
            predicted_date: Date the prediction was for
            accuracy_rating: User's accuracy rating (1-5)
            helpful_rating: User's helpfulness rating (1-5)
            actual_outcome: What actually happened
            actual_score: Actual outcome score (0-1)
            comments: User comments

        Returns:
            Created feedback record
        """
        feedback = PredictionFeedback(
            feedback_id=self._generate_id("fb"),
            prediction_id=prediction_id,
            chart_id=chart_id,
            user_id=user_id,
            predicted_date=predicted_date,
            predicted_category=predicted_category,
            predicted_score=predicted_score,
            actual_date=date.today(),
            actual_outcome=actual_outcome,
            actual_score=actual_score,
            accuracy_rating=accuracy_rating,
            helpful_rating=helpful_rating,
            comments=comments,
            model_version=self.current_model_version,
            feature_version="2.0.0"
        )

        self.feedback_store.append(feedback)
        self.samples_since_train += 1

        # Check if retraining is needed
        await self._check_retrain_triggers()

        return feedback

    async def evaluate_model_performance(
        self,
        lookback_days: int = 30
    ) -> ModelPerformanceMetrics:
        """
        Evaluate current model performance based on feedback.

        Args:
            lookback_days: Days of feedback to consider

        Returns:
            Performance metrics
        """
        cutoff = datetime.now() - timedelta(days=lookback_days)

        # Filter recent feedback with actual outcomes
        recent = [
            f for f in self.feedback_store
            if f.created_at > cutoff and f.actual_score is not None
        ]

        if len(recent) < 10:
            return self._default_metrics()

        # Calculate metrics
        predicted = np.array([f.predicted_score for f in recent])
        actual = np.array([f.actual_score for f in recent])

        mae = float(np.mean(np.abs(predicted - actual)))
        rmse = float(np.sqrt(np.mean((predicted - actual) ** 2)))

        # Accuracy at threshold
        pred_positive = predicted >= 0.5
        actual_positive = actual >= 0.5
        accuracy = float(np.mean(pred_positive == actual_positive))

        # Category metrics
        category_metrics = {}
        for category in set(f.predicted_category for f in recent):
            cat_feedback = [f for f in recent if f.predicted_category == category]
            if len(cat_feedback) >= 3:
                cat_pred = np.array([f.predicted_score for f in cat_feedback])
                cat_actual = np.array([f.actual_score for f in cat_feedback])
                category_metrics[category] = {
                    "mae": float(np.mean(np.abs(cat_pred - cat_actual))),
                    "count": len(cat_feedback)
                }

        # User ratings
        rated = [f for f in recent if f.accuracy_rating > 0]
        avg_accuracy_rating = np.mean([f.accuracy_rating for f in rated]) if rated else 0
        avg_helpful_rating = np.mean([f.helpful_rating for f in rated]) if rated else 0

        # Calibration error
        calibration = self._calculate_calibration_error(predicted, actual)

        metrics = ModelPerformanceMetrics(
            model_id=self._generate_id("metrics"),
            model_version=self.current_model_version,
            evaluation_date=datetime.now(),
            mae=mae,
            rmse=rmse,
            accuracy_at_threshold=accuracy,
            category_metrics=category_metrics,
            avg_accuracy_rating=avg_accuracy_rating,
            avg_helpful_rating=avg_helpful_rating,
            feedback_count=len(recent),
            calibration_error=calibration,
            coverage=len(recent) / max(1, self.samples_since_train),
            baseline_improvement=0  # TODO: Compare with baseline
        )

        self.metrics_history.append(metrics)
        return metrics

    async def _check_retrain_triggers(self):
        """Check if retraining should be triggered."""
        # Performance-based trigger
        if len(self.feedback_store) >= 20:
            recent_feedback = self.feedback_store[-20:]
            recent_with_actual = [f for f in recent_feedback if f.actual_score is not None]

            if len(recent_with_actual) >= 10:
                predicted = np.array([f.predicted_score for f in recent_with_actual])
                actual = np.array([f.actual_score for f in recent_with_actual])
                current_mae = float(np.mean(np.abs(predicted - actual)))

                if current_mae > self.mae_threshold:
                    await self._create_trigger(
                        trigger_type="performance",
                        reason=f"MAE {current_mae:.3f} exceeds threshold {self.mae_threshold}",
                        current_mae=current_mae
                    )

        # Data volume trigger
        if self.samples_since_train >= self.min_retrain_samples:
            await self._create_trigger(
                trigger_type="data_volume",
                reason=f"New samples ({self.samples_since_train}) exceeds minimum ({self.min_retrain_samples})",
                current_mae=0
            )

        # Schedule-based trigger
        if self.last_train_date:
            days_since = (datetime.now() - self.last_train_date).days
            if days_since >= self.retrain_interval_days:
                await self._create_trigger(
                    trigger_type="schedule",
                    reason=f"Scheduled retrain after {days_since} days",
                    current_mae=0
                )

    async def _create_trigger(
        self,
        trigger_type: str,
        reason: str,
        current_mae: float
    ):
        """Create a retraining trigger."""
        trigger = RetrainingTrigger(
            trigger_id=self._generate_id("trigger"),
            trigger_type=trigger_type,
            triggered_at=datetime.now(),
            reason=reason,
            current_mae=current_mae,
            threshold_mae=self.mae_threshold,
            new_samples_since_train=self.samples_since_train,
            action="pending"
        )
        self.triggers.append(trigger)

    async def run_retraining(
        self,
        event_service,
        feature_schema,
        trigger_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run model retraining.

        Args:
            event_service: EventService for getting training data
            feature_schema: Feature schema for names
            trigger_id: Optional trigger that initiated this

        Returns:
            Retraining result
        """
        from .pattern_discovery import run_training_pipeline

        # Run training
        result = await run_training_pipeline(
            event_service=event_service,
            feature_schema=feature_schema,
            output_dir=str(self.models_dir / f"v{self._next_version()}")
        )

        if result["status"] == "success":
            # Update version
            self.current_model_version = self._next_version()
            self.last_train_date = datetime.now()
            self.samples_since_train = 0

            # Mark trigger complete
            if trigger_id:
                for trigger in self.triggers:
                    if trigger.trigger_id == trigger_id:
                        trigger.completed = True
                        trigger.action = "retrained"
                        trigger.result = json.dumps(result["summary"])

        return result

    def get_feedback_statistics(self) -> Dict[str, Any]:
        """Get statistics about collected feedback."""
        if not self.feedback_store:
            return {"total": 0}

        with_outcome = [f for f in self.feedback_store if f.actual_score is not None]
        with_rating = [f for f in self.feedback_store if f.accuracy_rating > 0]

        return {
            "total_feedback": len(self.feedback_store),
            "with_outcome": len(with_outcome),
            "with_rating": len(with_rating),
            "avg_accuracy_rating": np.mean([f.accuracy_rating for f in with_rating]) if with_rating else 0,
            "avg_helpful_rating": np.mean([f.helpful_rating for f in with_rating]) if with_rating else 0,
            "samples_since_train": self.samples_since_train,
            "pending_triggers": len([t for t in self.triggers if not t.completed])
        }

    def get_performance_trend(
        self,
        metric: str = "mae",
        lookback_evaluations: int = 10
    ) -> List[Dict[str, Any]]:
        """Get performance trend over time."""
        recent = self.metrics_history[-lookback_evaluations:]

        return [
            {
                "date": m.evaluation_date.isoformat(),
                "value": getattr(m, metric, 0),
                "feedback_count": m.feedback_count
            }
            for m in recent
        ]

    def export_feedback_for_training(self) -> Tuple[List[Dict], int]:
        """
        Export feedback as training data.

        Returns:
            (feedback_dicts, count)
        """
        exportable = [
            f for f in self.feedback_store
            if f.actual_score is not None
        ]

        data = []
        for f in exportable:
            data.append({
                "chart_id": f.chart_id,
                "category": f.predicted_category,
                "event_date": f.predicted_date.isoformat(),
                "outcome": f.actual_outcome or "neutral",
                "outcome_score": f.actual_score,
                "source": "feedback"
            })

        return data, len(data)

    def _calculate_calibration_error(
        self,
        predicted: np.ndarray,
        actual: np.ndarray
    ) -> float:
        """Calculate calibration error (ECE)."""
        # Bin predictions
        n_bins = 10
        bin_boundaries = np.linspace(0, 1, n_bins + 1)

        ece = 0
        for i in range(n_bins):
            in_bin = (predicted >= bin_boundaries[i]) & (predicted < bin_boundaries[i + 1])
            if in_bin.sum() > 0:
                avg_confidence = predicted[in_bin].mean()
                avg_accuracy = actual[in_bin].mean()
                ece += abs(avg_confidence - avg_accuracy) * in_bin.sum() / len(predicted)

        return float(ece)

    def _default_metrics(self) -> ModelPerformanceMetrics:
        """Return default metrics when insufficient data."""
        return ModelPerformanceMetrics(
            model_id="insufficient_data",
            model_version=self.current_model_version,
            evaluation_date=datetime.now(),
            mae=0,
            rmse=0,
            accuracy_at_threshold=0,
            category_metrics={},
            avg_accuracy_rating=0,
            avg_helpful_rating=0,
            feedback_count=0,
            calibration_error=0,
            coverage=0,
            baseline_improvement=0
        )

    def _generate_id(self, prefix: str) -> str:
        """Generate unique ID."""
        timestamp = datetime.now().isoformat()
        hash_input = f"{prefix}_{timestamp}_{len(self.feedback_store)}"
        return f"{prefix}_{hashlib.md5(hash_input.encode()).hexdigest()[:12]}"

    def _next_version(self) -> str:
        """Get next model version."""
        parts = self.current_model_version.split(".")
        parts[-1] = str(int(parts[-1]) + 1)
        return ".".join(parts)


# ============================================
# API Endpoints
# ============================================

class FeedbackAPI:
    """API for feedback collection."""

    def __init__(self, learning_system: ContinuousLearningSystem):
        self.system = learning_system

    async def submit_feedback(
        self,
        prediction_id: str,
        chart_id: str,
        user_id: str,
        category: str,
        predicted_score: float,
        predicted_date: str,
        accuracy_rating: int = 0,
        helpful_rating: int = 0,
        actual_outcome: Optional[str] = None,
        comments: str = ""
    ) -> Dict[str, Any]:
        """Submit prediction feedback."""
        feedback = await self.system.record_feedback(
            prediction_id=prediction_id,
            chart_id=chart_id,
            user_id=user_id,
            predicted_category=category,
            predicted_score=predicted_score,
            predicted_date=date.fromisoformat(predicted_date),
            accuracy_rating=accuracy_rating,
            helpful_rating=helpful_rating,
            actual_outcome=actual_outcome,
            comments=comments
        )

        return {
            "feedback_id": feedback.feedback_id,
            "status": "recorded"
        }

    async def get_statistics(self) -> Dict[str, Any]:
        """Get feedback statistics."""
        return self.system.get_feedback_statistics()

    async def get_performance(self) -> Dict[str, Any]:
        """Get model performance metrics."""
        metrics = await self.system.evaluate_model_performance()
        return {
            "mae": metrics.mae,
            "rmse": metrics.rmse,
            "accuracy": metrics.accuracy_at_threshold,
            "feedback_count": metrics.feedback_count,
            "avg_rating": metrics.avg_accuracy_rating
        }


# ============================================
# Scheduled Tasks
# ============================================

async def daily_evaluation_task(learning_system: ContinuousLearningSystem):
    """Run daily model evaluation."""
    metrics = await learning_system.evaluate_model_performance()
    return metrics


async def check_retrain_needed(
    learning_system: ContinuousLearningSystem,
    event_service,
    feature_schema
) -> Optional[Dict[str, Any]]:
    """Check if retraining is needed and run if so."""
    pending_triggers = [t for t in learning_system.triggers if not t.completed]

    if pending_triggers:
        trigger = pending_triggers[0]
        result = await learning_system.run_retraining(
            event_service=event_service,
            feature_schema=feature_schema,
            trigger_id=trigger.trigger_id
        )
        return result

    return None
