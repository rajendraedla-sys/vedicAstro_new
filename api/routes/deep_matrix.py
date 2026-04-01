"""
Deep Matrix API Routes
======================

ML prediction and feedback endpoints for the Deep Matrix system.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/deep-matrix", tags=["deep-matrix"])


# ============================================
# Request/Response Models
# ============================================

class ForecastRequest(BaseModel):
    """Request for generating a forecast."""
    session_id: str
    years: int = Field(default=10, ge=1, le=20)


class ForecastWindow(BaseModel):
    """A prediction window."""
    start_date: str
    end_date: str
    duration_months: int
    overall_score: float
    category_scores: Dict[str, float]
    confidence: float
    data_quality: str
    mahadasha_lord: str
    antardasha_lord: str
    transit_summary: str
    positive_factors: List[str]
    challenging_factors: List[str]
    matched_patterns: List[str]


class ForecastResponse(BaseModel):
    """Response for forecast generation."""
    session_id: str
    generated_at: str
    forecast_years: int
    windows: List[ForecastWindow]
    category_forecasts: Dict[str, Any]
    overall_outlook: str


class FeedbackRequest(BaseModel):
    """Request for submitting prediction feedback."""
    prediction_id: str
    chart_id: str
    user_id: str
    actual_outcome: float = Field(ge=0.0, le=1.0)
    feedback_text: Optional[str] = None
    occurred_date: Optional[str] = None


class FeedbackResponse(BaseModel):
    """Response for feedback submission."""
    feedback_id: str
    status: str
    message: str


class StatusResponse(BaseModel):
    """Response for Deep Matrix status."""
    status: str
    version: str
    feature_count: int
    models_loaded: Dict[str, bool]
    last_training: Optional[str]
    training_samples: int


# ============================================
# API Endpoints
# ============================================

@router.get("/status", response_model=StatusResponse)
async def get_deep_matrix_status():
    """
    Get Deep Matrix system status.

    Returns information about:
    - Feature extraction version
    - Loaded ML models
    - Training data statistics
    """
    try:
        from backend.deep_matrix import DeepMatrixExtractor

        extractor = DeepMatrixExtractor()

        return StatusResponse(
            status="operational",
            version=extractor.VERSION,
            feature_count=extractor.expected_dimension,
            models_loaded={
                "overall": False,  # Will be True when models are trained
                "career": False,
                "relationship": False,
                "health": False,
                "finance": False
            },
            last_training=None,
            training_samples=0
        )
    except Exception as e:
        logger.error(f"Error getting Deep Matrix status: {e}")
        return StatusResponse(
            status="error",
            version="unknown",
            feature_count=0,
            models_loaded={},
            last_training=None,
            training_samples=0
        )


@router.post("/forecast/generate", response_model=ForecastResponse)
async def generate_forecast(
    session_id: str = Query(..., description="Session ID"),
    years: int = Query(default=10, ge=1, le=20, description="Forecast years")
):
    """
    Generate a multi-year life forecast.

    Uses the Deep Matrix ML models to predict outcomes
    across different life areas over the specified timeframe.
    """
    try:
        from backend.deep_matrix import PredictionGenerator

        # Get chart data (placeholder - would fetch from DB)
        chart_digest = await _get_chart_for_session(session_id)
        dob = chart_digest.get("dob", "1990-01-01")

        generator = PredictionGenerator()
        forecast = generator.generate_forecast(
            chart_digest=chart_digest,
            dob=dob,
            forecast_years=years
        )

        return ForecastResponse(
            session_id=session_id,
            generated_at=datetime.now().isoformat(),
            forecast_years=years,
            windows=[
                ForecastWindow(
                    start_date=w.start_date.isoformat() if hasattr(w.start_date, 'isoformat') else str(w.start_date),
                    end_date=w.end_date.isoformat() if hasattr(w.end_date, 'isoformat') else str(w.end_date),
                    duration_months=w.duration_months,
                    overall_score=w.overall_score,
                    category_scores=w.category_scores,
                    confidence=w.confidence,
                    data_quality=w.data_quality,
                    mahadasha_lord=w.mahadasha_lord,
                    antardasha_lord=w.antardasha_lord,
                    transit_summary=w.transit_summary,
                    positive_factors=w.positive_factors,
                    challenging_factors=w.challenging_factors,
                    matched_patterns=w.matched_patterns
                )
                for w in forecast.windows
            ],
            category_forecasts=forecast.category_forecasts,
            overall_outlook=forecast.general_theme
        )

    except ImportError as e:
        logger.error(f"Deep Matrix import error: {e}")
        raise HTTPException(
            status_code=503,
            detail="Deep Matrix system not available"
        )
    except Exception as e:
        logger.error(f"Forecast generation error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate forecast: {str(e)}"
        )


@router.get("/forecast/{session_id}", response_model=ForecastResponse)
async def get_forecast(session_id: str):
    """
    Get existing forecast for a session.

    Returns the most recent forecast if available,
    or generates a new one if none exists.
    """
    # For now, generate a new forecast
    # In production, would cache and retrieve
    return await generate_forecast(session_id=session_id, years=10)


@router.post("/feedback/submit", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """
    Submit feedback on a prediction outcome.

    This feedback is used for:
    - Model performance tracking
    - Continuous learning and retraining
    - Calibration improvement
    """
    try:
        from backend.deep_matrix import ContinuousLearningSystem

        learning = ContinuousLearningSystem()

        occurred_date = None
        if request.occurred_date:
            occurred_date = datetime.fromisoformat(request.occurred_date)

        feedback_id = await learning.record_feedback(
            prediction_id=request.prediction_id,
            chart_id=request.chart_id,
            user_id=request.user_id,
            actual_outcome=request.actual_outcome,
            feedback_text=request.feedback_text,
            occurred_date=occurred_date
        )

        return FeedbackResponse(
            feedback_id=feedback_id,
            status="recorded",
            message="Thank you for your feedback. It will help improve predictions."
        )

    except ImportError:
        raise HTTPException(
            status_code=503,
            detail="Feedback system not available"
        )
    except Exception as e:
        logger.error(f"Feedback submission error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit feedback: {str(e)}"
        )


@router.get("/feedback/statistics")
async def get_feedback_statistics():
    """
    Get feedback and model performance statistics.
    """
    try:
        from backend.deep_matrix import ContinuousLearningSystem

        learning = ContinuousLearningSystem()
        metrics = await learning.evaluate_model_performance()

        return {
            "status": "success",
            "metrics": {
                "mae": metrics.mae,
                "rmse": metrics.rmse,
                "accuracy_at_threshold": metrics.accuracy_at_threshold,
                "avg_accuracy_rating": metrics.avg_accuracy_rating,
                "category_metrics": metrics.category_metrics
            },
            "model_info": {
                "model_id": metrics.model_id,
                "model_version": metrics.model_version,
                "evaluation_date": metrics.evaluation_date.isoformat()
            },
            "last_evaluation": datetime.now().isoformat()
        }

    except ImportError:
        return {
            "status": "unavailable",
            "message": "Feedback system not initialized"
        }
    except Exception as e:
        logger.error(f"Statistics error: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


@router.get("/features/info")
async def get_feature_info():
    """
    Get information about the feature extraction system.
    """
    try:
        from backend.deep_matrix import DeepMatrixExtractor

        extractor = DeepMatrixExtractor()
        summary = extractor.summary()

        return {
            "version": summary["version"],
            "total_features": summary["schema"]["total_features"],
            "feature_groups": summary["feature_groups"],
            "group_sizes": summary["schema"]["groups"]
        }

    except Exception as e:
        logger.error(f"Feature info error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get feature info: {str(e)}"
        )


# ============================================
# Helper Functions
# ============================================

async def _get_chart_for_session(session_id: str) -> Dict[str, Any]:
    """
    Get chart data for a session.

    Checks multiple sources in order:
    1. Shared chart sessions (from /chart/compute)
    2. Nadi sessions (from /nadi/session/start)
    3. Fallback placeholder (for testing)
    """
    # Try shared chart sessions first (from /chart/compute)
    try:
        from api.routes.chart import get_chart_session
        chart_session = get_chart_session(session_id)
        if chart_session and chart_session.get("chart_digest"):
            logger.info(f"Found chart in shared session: {session_id}")
            return chart_session["chart_digest"]
    except ImportError:
        pass

    # Try nadi sessions (from /nadi/session/start)
    try:
        from api.routes.nadi_session import _sessions as nadi_sessions
        if session_id in nadi_sessions:
            nadi_session = nadi_sessions[session_id]
            if nadi_session.get("chart_digest"):
                logger.info(f"Found chart in nadi session: {session_id}")
                chart = nadi_session["chart_digest"]
                # Add DOB from birth_data if available
                if nadi_session.get("birth_data", {}).get("dob"):
                    chart["dob"] = nadi_session["birth_data"]["dob"]
                return chart
    except ImportError:
        pass

    # Fallback placeholder (should rarely hit this in production)
    logger.warning(f"No chart found for session {session_id}, using placeholder")
    return {
        "planets": {
            "Sun": {"longitude": 45.5, "sign": "Taurus", "house": 1, "degree": 15.5},
            "Moon": {"longitude": 120.3, "sign": "Leo", "house": 4, "degree": 0.3},
            "Mars": {"longitude": 280.7, "sign": "Capricorn", "house": 9, "degree": 10.7},
            "Mercury": {"longitude": 60.2, "sign": "Gemini", "house": 2, "degree": 0.2},
            "Jupiter": {"longitude": 95.8, "sign": "Cancer", "house": 3, "degree": 5.8},
            "Venus": {"longitude": 350.1, "sign": "Pisces", "house": 11, "degree": 20.1},
            "Saturn": {"longitude": 210.4, "sign": "Libra", "house": 6, "degree": 0.4},
            "Rahu": {"longitude": 75.6, "sign": "Gemini", "house": 2, "degree": 15.6},
            "Ketu": {"longitude": 255.6, "sign": "Sagittarius", "house": 8, "degree": 15.6},
            "Lagna": {"longitude": 30.0, "sign": "Taurus", "house": 1, "degree": 0.0}
        },
        "dob": "1990-05-15"
    }
