"""
Learning Loop - Closes the Feedback-to-Training Pipeline
=========================================================

Phase C: Implements the real learning loop:
1. Feedback Collection -> Training Dataset
2. Automatic Retraining Triggers
3. Model Version Management
4. Rule Refinement from User Confirmations

This module bridges the gap between:
- ContinuousLearningSystem (collects feedback)
- ImprovedTrainer (trains models)
- RuleValidator (discovers patterns)

The loop:
    User Prediction -> User Confirms/Denies -> Add to Training Data
        -> Accumulate Samples -> Trigger Retrain -> Update Model
        -> Better Predictions -> ...
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from pathlib import Path
import json
import logging
import asyncio
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FeedbackTrainingRecord:
    """A feedback record converted to training format."""
    record_id: str
    chart_id: str
    user_id: str

    # Chart features at prediction time
    features: np.ndarray

    # Prediction that was made
    predicted_category: str
    predicted_score: float
    predicted_date: date

    # User feedback (ground truth)
    feedback_type: str  # confirmed, denied, partial
    actual_score: float  # 0-1 based on user feedback
    accuracy_rating: int  # 1-5 stars
    comments: str

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    used_in_training: bool = False
    training_run_id: Optional[str] = None


@dataclass
class RetrainingSession:
    """Record of a retraining session."""
    session_id: str
    started_at: datetime
    trigger_type: str  # data_volume, performance_drop, scheduled, manual
    trigger_reason: str

    # Optional fields with defaults
    completed_at: Optional[datetime] = None

    # Training data
    total_samples: int = 0
    new_samples: int = 0  # From feedback
    vedastro_samples: int = 0  # From VedAstro

    # Results
    old_cv_r2: float = 0
    new_cv_r2: float = 0
    improvement: float = 0

    # Model info
    old_model_version: str = ""
    new_model_version: str = ""

    status: str = "in_progress"  # in_progress, completed, failed
    error_message: Optional[str] = None


class LearningLoop:
    """
    Manages the feedback-to-training pipeline.

    Responsibilities:
    1. Convert user feedback to training records
    2. Store and manage feedback dataset
    3. Trigger retraining based on conditions
    4. Track model versions and improvements
    5. Coordinate with RuleValidator for pattern updates
    """

    def __init__(
        self,
        data_dir: str = None,
        min_feedback_for_retrain: int = 50,
        max_days_between_retrain: int = 30,
        min_r2_drop_for_retrain: float = 0.05
    ):
        """
        Initialize the learning loop.

        Args:
            data_dir: Directory for storing feedback data
            min_feedback_for_retrain: Minimum new samples to trigger retrain
            max_days_between_retrain: Maximum days before scheduled retrain
            min_r2_drop_for_retrain: R² drop that triggers emergency retrain
        """
        self.data_dir = Path(data_dir) if data_dir else Path(__file__).parent / "feedback_data"
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.min_feedback_for_retrain = min_feedback_for_retrain
        self.max_days_between_retrain = max_days_between_retrain
        self.min_r2_drop_for_retrain = min_r2_drop_for_retrain

        # In-memory stores
        self.feedback_records: List[FeedbackTrainingRecord] = []
        self.retraining_sessions: List[RetrainingSession] = []

        # Current state
        self.current_model_version: str = "1.0.0"
        self.last_retrain_date: Optional[datetime] = None
        self.pending_feedback_count: int = 0

        # Load existing data
        self._load_feedback_data()

    def _load_feedback_data(self):
        """Load existing feedback records from disk."""
        feedback_file = self.data_dir / "feedback_records.json"
        if feedback_file.exists():
            try:
                with open(feedback_file, 'r') as f:
                    data = json.load(f)

                for record_data in data.get("records", []):
                    # Reconstruct feature array
                    features = np.array(record_data["features"]) if record_data.get("features") else np.array([])

                    record = FeedbackTrainingRecord(
                        record_id=record_data["record_id"],
                        chart_id=record_data["chart_id"],
                        user_id=record_data["user_id"],
                        features=features,
                        predicted_category=record_data["predicted_category"],
                        predicted_score=record_data["predicted_score"],
                        predicted_date=date.fromisoformat(record_data["predicted_date"]),
                        feedback_type=record_data["feedback_type"],
                        actual_score=record_data["actual_score"],
                        accuracy_rating=record_data["accuracy_rating"],
                        comments=record_data.get("comments", ""),
                        created_at=datetime.fromisoformat(record_data["created_at"]),
                        used_in_training=record_data.get("used_in_training", False),
                        training_run_id=record_data.get("training_run_id")
                    )
                    self.feedback_records.append(record)

                # Count pending (unused) feedback
                self.pending_feedback_count = len([
                    r for r in self.feedback_records if not r.used_in_training
                ])

                logger.info(f"Loaded {len(self.feedback_records)} feedback records ({self.pending_feedback_count} pending)")

            except Exception as e:
                logger.error(f"Error loading feedback data: {e}")

    def _save_feedback_data(self):
        """Save feedback records to disk."""
        feedback_file = self.data_dir / "feedback_records.json"

        records_data = []
        for record in self.feedback_records:
            records_data.append({
                "record_id": record.record_id,
                "chart_id": record.chart_id,
                "user_id": record.user_id,
                "features": record.features.tolist() if isinstance(record.features, np.ndarray) else [],
                "predicted_category": record.predicted_category,
                "predicted_score": record.predicted_score,
                "predicted_date": record.predicted_date.isoformat(),
                "feedback_type": record.feedback_type,
                "actual_score": record.actual_score,
                "accuracy_rating": record.accuracy_rating,
                "comments": record.comments,
                "created_at": record.created_at.isoformat(),
                "used_in_training": record.used_in_training,
                "training_run_id": record.training_run_id
            })

        with open(feedback_file, 'w') as f:
            json.dump({
                "records": records_data,
                "pending_count": self.pending_feedback_count,
                "current_model_version": self.current_model_version,
                "last_retrain_date": self.last_retrain_date.isoformat() if self.last_retrain_date else None,
                "updated_at": datetime.now().isoformat()
            }, f, indent=2)

    async def record_feedback(
        self,
        chart_id: str,
        user_id: str,
        features: np.ndarray,
        predicted_category: str,
        predicted_score: float,
        predicted_date: date,
        feedback_type: str,  # confirmed, denied, partial
        accuracy_rating: int = 3,
        comments: str = ""
    ) -> FeedbackTrainingRecord:
        """
        Record user feedback and convert to training format.

        Args:
            chart_id: User's chart ID
            user_id: User ID
            features: Feature vector at prediction time
            predicted_category: What was predicted (career, marriage, etc.)
            predicted_score: Predicted score (0-1)
            predicted_date: Date of prediction
            feedback_type: confirmed, denied, or partial
            accuracy_rating: User's accuracy rating (1-5)
            comments: User comments

        Returns:
            Created feedback record
        """
        # Convert feedback to actual score
        if feedback_type == "confirmed":
            # User confirmed prediction was accurate
            actual_score = predicted_score
        elif feedback_type == "denied":
            # Prediction was wrong - invert the score
            actual_score = 1.0 - predicted_score
        else:  # partial
            # Partially accurate - move toward middle
            actual_score = 0.5 + (predicted_score - 0.5) * 0.3

        # Adjust based on star rating
        # 5 stars = prediction was spot on
        # 1 star = prediction was very wrong
        rating_adjustment = (accuracy_rating - 3) * 0.1
        actual_score = np.clip(actual_score + rating_adjustment, 0.0, 1.0)

        record = FeedbackTrainingRecord(
            record_id=f"fb_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.feedback_records)}",
            chart_id=chart_id,
            user_id=user_id,
            features=features,
            predicted_category=predicted_category,
            predicted_score=predicted_score,
            predicted_date=predicted_date,
            feedback_type=feedback_type,
            actual_score=actual_score,
            accuracy_rating=accuracy_rating,
            comments=comments
        )

        self.feedback_records.append(record)
        self.pending_feedback_count += 1

        # Save to disk
        self._save_feedback_data()

        # Check if retraining is needed
        should_retrain, reason = await self._check_retrain_conditions()
        if should_retrain:
            logger.info(f"Retraining triggered: {reason}")
            # Don't await retrain here - schedule it async
            asyncio.create_task(self._schedule_retrain(reason))

        return record

    async def _check_retrain_conditions(self) -> Tuple[bool, str]:
        """Check if retraining should be triggered."""
        # Condition 1: Enough new feedback
        if self.pending_feedback_count >= self.min_feedback_for_retrain:
            return True, f"Accumulated {self.pending_feedback_count} new feedback samples"

        # Condition 2: Too long since last retrain
        if self.last_retrain_date:
            days_since = (datetime.now() - self.last_retrain_date).days
            if days_since >= self.max_days_between_retrain:
                return True, f"Scheduled retrain after {days_since} days"

        return False, ""

    async def _schedule_retrain(self, reason: str):
        """Schedule a retraining session."""
        logger.info(f"Scheduling retrain: {reason}")

        # Create session record
        session = RetrainingSession(
            session_id=f"retrain_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            started_at=datetime.now(),
            trigger_type="data_volume" if "feedback" in reason else "scheduled",
            trigger_reason=reason,
            old_model_version=self.current_model_version
        )
        self.retraining_sessions.append(session)

        try:
            # Run retraining
            await self.run_retraining(session)
        except Exception as e:
            session.status = "failed"
            session.error_message = str(e)
            logger.error(f"Retraining failed: {e}")

    async def run_retraining(self, session: RetrainingSession = None):
        """
        Run a full retraining cycle.

        1. Collect all feedback data
        2. Combine with VedAstro base data
        3. Train new model with ImprovedTrainer
        4. Update rules with RuleValidator
        5. Update model version
        """
        logger.info("=" * 60)
        logger.info("RUNNING RETRAINING CYCLE")
        logger.info("=" * 60)

        if session is None:
            session = RetrainingSession(
                session_id=f"retrain_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                started_at=datetime.now(),
                trigger_type="manual",
                trigger_reason="Manual retrain",
                old_model_version=self.current_model_version
            )
            self.retraining_sessions.append(session)

        # Step 1: Gather feedback training data
        pending_records = [r for r in self.feedback_records if not r.used_in_training]
        feedback_features = []
        feedback_labels = []

        for record in pending_records:
            if len(record.features) > 0:
                feedback_features.append(record.features)
                feedback_labels.append(record.actual_score)

        session.new_samples = len(feedback_features)
        logger.info(f"New feedback samples: {session.new_samples}")

        # Step 2: Load VedAstro base data
        try:
            from .vedastro_dataset import VedAstroDataLoader
            from .feature_extractor import DeepMatrixExtractor
            from .feature_schema import FeatureSchema
            from backend.chart_service import compute_chart

            vedastro_loader = VedAstroDataLoader()
            training_pairs = vedastro_loader.create_training_pairs(
                min_credibility="medium",
                rodden_ratings=["AA", "A"],
                limit=5000  # Limit for faster training
            )

            extractor = DeepMatrixExtractor()
            schema = FeatureSchema()

            vedastro_features = []
            vedastro_labels = []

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
                        features = np.array(feature_vec)

                    vedastro_features.append(features)
                    vedastro_labels.append(pair.event.outcome_score)

                except Exception:
                    continue

            session.vedastro_samples = len(vedastro_features)
            logger.info(f"VedAstro samples: {session.vedastro_samples}")

        except Exception as e:
            logger.warning(f"Could not load VedAstro data: {e}")
            vedastro_features = []
            vedastro_labels = []
            session.vedastro_samples = 0

        # Step 3: Combine data
        all_features = vedastro_features + feedback_features
        all_labels = vedastro_labels + feedback_labels

        if len(all_features) < 100:
            session.status = "failed"
            session.error_message = f"Insufficient training data: {len(all_features)} samples"
            logger.error(session.error_message)
            return

        session.total_samples = len(all_features)

        features_array = np.array(all_features)
        labels_array = np.array(all_labels)

        # Add sample weights - give feedback data higher weight
        weights = np.ones(len(all_labels))
        if len(vedastro_features) > 0 and len(feedback_features) > 0:
            # Feedback data gets 2x weight (it's more recent and directly relevant)
            weights[len(vedastro_features):] = 2.0

        # Step 4: Train with ImprovedTrainer
        try:
            from .improved_trainer import ImprovedTrainer, ImprovedConfig

            # Get feature names
            feature_names = schema.feature_names if len(schema.feature_names) >= features_array.shape[1] else \
                           [f"feature_{i}" for i in range(features_array.shape[1])]

            config = ImprovedConfig(
                max_features=300,
                n_estimators=300,
                max_depth=4
            )

            trainer = ImprovedTrainer(config=config)
            result = trainer.train(
                features_array,
                labels_array,
                feature_names,
                sample_weights=weights
            )

            session.new_cv_r2 = result.cv_r2_mean
            session.improvement = result.cv_r2_mean - session.old_cv_r2

            logger.info(f"Training complete. CV R²: {result.cv_r2_mean:.4f}")

        except Exception as e:
            session.status = "failed"
            session.error_message = f"Training failed: {e}"
            logger.error(session.error_message)
            return

        # Step 5: Update rules with RuleValidator
        try:
            from .rule_validator import run_rule_discovery

            # Get feature importance from trained model
            feature_importance = {
                name: imp for name, imp, _ in result.top_features
            }

            rules_output_path = self.data_dir / f"rules_{session.session_id}.json"

            validator = run_rule_discovery(
                features_array,
                labels_array,
                feature_names,
                feature_importance=feature_importance,
                event_type="marriage",  # Primary event type
                output_path=str(rules_output_path)
            )

            logger.info(f"Discovered {len(validator.discovered_rules)} rules")

        except Exception as e:
            logger.warning(f"Rule discovery failed: {e}")

        # Step 6: Mark feedback as used
        for record in pending_records:
            record.used_in_training = True
            record.training_run_id = session.session_id

        self.pending_feedback_count = 0

        # Step 7: Update model version
        version_parts = self.current_model_version.split(".")
        version_parts[-1] = str(int(version_parts[-1]) + 1)
        self.current_model_version = ".".join(version_parts)

        session.new_model_version = self.current_model_version
        session.completed_at = datetime.now()
        session.status = "completed"

        self.last_retrain_date = datetime.now()

        # Save updated feedback data
        self._save_feedback_data()
        self._save_session(session)

        logger.info("=" * 60)
        logger.info(f"RETRAINING COMPLETE - Model {session.new_model_version}")
        logger.info(f"Improvement: {session.improvement:+.4f} R²")
        logger.info("=" * 60)

    def _save_session(self, session: RetrainingSession):
        """Save retraining session record."""
        session_file = self.data_dir / f"session_{session.session_id}.json"
        with open(session_file, 'w') as f:
            json.dump({
                "session_id": session.session_id,
                "started_at": session.started_at.isoformat(),
                "completed_at": session.completed_at.isoformat() if session.completed_at else None,
                "trigger_type": session.trigger_type,
                "trigger_reason": session.trigger_reason,
                "total_samples": session.total_samples,
                "new_samples": session.new_samples,
                "vedastro_samples": session.vedastro_samples,
                "old_cv_r2": session.old_cv_r2,
                "new_cv_r2": session.new_cv_r2,
                "improvement": session.improvement,
                "old_model_version": session.old_model_version,
                "new_model_version": session.new_model_version,
                "status": session.status,
                "error_message": session.error_message
            }, f, indent=2)

    def get_feedback_statistics(self) -> Dict[str, Any]:
        """Get statistics about collected feedback."""
        if not self.feedback_records:
            return {
                "total_feedback": 0,
                "pending_feedback": 0,
                "feedback_by_type": {},
                "avg_accuracy_rating": 0,
                "model_version": self.current_model_version
            }

        by_type = defaultdict(int)
        ratings = []
        by_category = defaultdict(int)

        for record in self.feedback_records:
            by_type[record.feedback_type] += 1
            if record.accuracy_rating > 0:
                ratings.append(record.accuracy_rating)
            by_category[record.predicted_category] += 1

        return {
            "total_feedback": len(self.feedback_records),
            "pending_feedback": self.pending_feedback_count,
            "used_in_training": len(self.feedback_records) - self.pending_feedback_count,
            "feedback_by_type": dict(by_type),
            "feedback_by_category": dict(by_category),
            "avg_accuracy_rating": np.mean(ratings) if ratings else 0,
            "model_version": self.current_model_version,
            "last_retrain": self.last_retrain_date.isoformat() if self.last_retrain_date else None,
            "next_retrain_trigger": self.min_feedback_for_retrain - self.pending_feedback_count
        }

    def get_recent_sessions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent retraining sessions."""
        sessions = sorted(
            self.retraining_sessions,
            key=lambda s: s.started_at,
            reverse=True
        )[:limit]

        return [
            {
                "session_id": s.session_id,
                "started_at": s.started_at.isoformat(),
                "status": s.status,
                "trigger_reason": s.trigger_reason,
                "total_samples": s.total_samples,
                "new_samples": s.new_samples,
                "improvement": s.improvement,
                "new_version": s.new_model_version
            }
            for s in sessions
        ]


# Singleton instance
_learning_loop: Optional[LearningLoop] = None


def get_learning_loop() -> LearningLoop:
    """Get the global learning loop instance."""
    global _learning_loop
    if _learning_loop is None:
        _learning_loop = LearningLoop()
    return _learning_loop


# API Integration
async def record_prediction_feedback(
    chart_id: str,
    user_id: str,
    features: np.ndarray,
    predicted_category: str,
    predicted_score: float,
    predicted_date: date,
    feedback_type: str,
    accuracy_rating: int = 3,
    comments: str = ""
) -> Dict[str, Any]:
    """
    API endpoint for recording prediction feedback.

    This is the main entry point for integrating with the Nadi session.
    """
    loop = get_learning_loop()

    record = await loop.record_feedback(
        chart_id=chart_id,
        user_id=user_id,
        features=features,
        predicted_category=predicted_category,
        predicted_score=predicted_score,
        predicted_date=predicted_date,
        feedback_type=feedback_type,
        accuracy_rating=accuracy_rating,
        comments=comments
    )

    stats = loop.get_feedback_statistics()

    return {
        "record_id": record.record_id,
        "status": "recorded",
        "actual_score_derived": record.actual_score,
        "pending_feedback": stats["pending_feedback"],
        "next_retrain_in": stats["next_retrain_trigger"],
        "model_version": stats["model_version"]
    }


if __name__ == "__main__":
    # Test the learning loop
    import asyncio

    async def test():
        loop = LearningLoop()

        # Simulate some feedback
        for i in range(5):
            features = np.random.randn(100)
            await loop.record_feedback(
                chart_id=f"chart_{i}",
                user_id=f"user_{i}",
                features=features,
                predicted_category="marriage",
                predicted_score=0.7,
                predicted_date=date.today(),
                feedback_type="confirmed" if i % 2 == 0 else "denied",
                accuracy_rating=4 if i % 2 == 0 else 2,
                comments=f"Test feedback {i}"
            )

        stats = loop.get_feedback_statistics()
        print(f"Feedback statistics: {json.dumps(stats, indent=2)}")

    asyncio.run(test())
