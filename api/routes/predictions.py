"""
Prediction API Endpoints

Handles all prediction-related API requests.
Includes feedback loop integration for tracking rule accuracy.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import logging

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from ..models import (
    PredictionRequest,
    MultiPredictionRequest,
    ChartAnalysisRequest,
    PredictionResponse,
    PredictionResultResponse,
    FactorResponse,
    TimingWindowResponse,
    ChartSummaryResponse,
    OutputFormatEnum,
    PredictionTopicEnum
)

# Import backend modules
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.prediction_engine import (
    PredictionEngine,
    PredictionRequest as EngineRequest,
    PredictionTopic,
    PredictionTimeframe
)
from backend.topic_predictors import TopicPredictorFactory
from backend.explanation_generator import ExplanationGenerator
from backend.response_formatter import ResponseFormatter, OutputFormat

# Try to import rule feedback loop
try:
    from backend.rule_feedback_loop import (
        RuleFeedbackLoop,
        create_feedback_loop,
        CONFIDENCE_CONFIG
    )
    FEEDBACK_LOOP_AVAILABLE = True
except ImportError:
    FEEDBACK_LOOP_AVAILABLE = False
    CONFIDENCE_CONFIG = {}


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Predictions"])

# Initialize services
_prediction_engine: Optional[PredictionEngine] = None
_explanation_generator: Optional[ExplanationGenerator] = None
_response_formatter: Optional[ResponseFormatter] = None


def get_prediction_engine() -> PredictionEngine:
    """Get or create prediction engine instance."""
    global _prediction_engine
    if _prediction_engine is None:
        _prediction_engine = PredictionEngine()
    return _prediction_engine


def get_explanation_generator() -> ExplanationGenerator:
    """Get or create explanation generator instance."""
    global _explanation_generator
    if _explanation_generator is None:
        _explanation_generator = ExplanationGenerator()
    return _explanation_generator


def get_response_formatter() -> ResponseFormatter:
    """Get or create response formatter instance."""
    global _response_formatter
    if _response_formatter is None:
        _response_formatter = ResponseFormatter()
    return _response_formatter


# =============================================================================
# FEEDBACK LOOP INTEGRATION (Task 24)
# =============================================================================

# Global feedback loop instance
_feedback_loop: Optional[RuleFeedbackLoop] = None

# In-memory storage for prediction tracking
_prediction_tracking: Dict[str, Dict] = {}


def get_feedback_loop() -> Optional[RuleFeedbackLoop]:
    """Get or create feedback loop instance."""
    global _feedback_loop
    if _feedback_loop is None and FEEDBACK_LOOP_AVAILABLE:
        try:
            _feedback_loop = create_feedback_loop()
        except Exception as e:
            logger.warning(f"Failed to create feedback loop: {e}")
    return _feedback_loop


# Pydantic models for outcome recording
class PredictionOutcomeRequest(BaseModel):
    """Request to record a prediction outcome."""
    prediction_id: str = Field(..., description="ID of the prediction to record outcome for")
    actual_outcome: str = Field(..., description="What actually happened")
    is_match: bool = Field(..., description="Whether prediction matched actual outcome")
    match_strength: str = Field("moderate", description="Strength of match: strong, moderate, weak, mismatch, contradiction")
    event_date: Optional[str] = Field(None, description="Date when outcome occurred (ISO format)")
    notes: str = Field("", description="Additional notes about the outcome")
    user_id: Optional[str] = Field(None, description="User ID for tracking")
    chart_id: Optional[str] = Field(None, description="Chart ID for tracking")

    model_config = {
        "json_schema_extra": {
            "example": {
                "prediction_id": "pred_123",
                "actual_outcome": "Got married in June 2025",
                "is_match": True,
                "match_strength": "strong",
                "event_date": "2025-06-15",
                "notes": "Marriage occurred during predicted Jupiter-Venus period"
            }
        }
    }


class RuleOutcomeRequest(BaseModel):
    """Request to record outcome for a specific rule."""
    rule_hash: str = Field(..., description="Hash of the rule")
    predicted_outcome: str = Field(..., description="What the rule predicted")
    actual_outcome: str = Field(..., description="What actually happened")
    is_match: bool = Field(..., description="Whether prediction matched")
    match_strength: str = Field("moderate", description="Strength: strong, moderate, weak, mismatch, contradiction")
    event_category: str = Field("", description="Category: marriage, career, wealth, health, children")
    predicted_probability: float = Field(0.7, ge=0, le=1, description="Original prediction confidence")
    user_id: Optional[str] = None
    chart_id: Optional[str] = None
    notes: str = ""


class AccuracyReportResponse(BaseModel):
    """Response containing accuracy report."""
    generated_at: str
    total_rules: int
    total_validations: int
    overall_accuracy: float
    overall_match_rate: float
    accuracy_by_category: Dict[str, float]
    accuracy_by_rule_type: Dict[str, float]
    top_performing_rules: List[Dict[str, Any]]
    worst_performing_rules: List[Dict[str, Any]]
    rules_needing_review: int
    confident_rules: int


def _track_prediction(
    request_id: str,
    topic: str,
    chart_data: Dict,
    prediction_result: Dict,
    rules_used: List[str] = None
):
    """Track a prediction for later outcome recording."""
    _prediction_tracking[request_id] = {
        "request_id": request_id,
        "topic": topic,
        "chart_data": chart_data,
        "prediction": prediction_result,
        "rules_used": rules_used or [],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "outcome_recorded": False
    }


def _convert_chart_data(chart_data) -> dict:
    """Convert Pydantic model to dict for engine."""
    return {
        "lagna": chart_data.lagna,
        "lagna_degree": chart_data.lagna_degree or 15.0,
        "planets": {
            planet: {
                "sign": pos.sign,
                "house": pos.house,
                "degree": pos.degree,
                "dignity": pos.dignity,
                "nakshatra": pos.nakshatra,
                "is_retrograde": pos.is_retrograde,
                "is_vargottama": pos.is_vargottama
            }
            for planet, pos in chart_data.planets.items()
        },
        "yogas": [
            {
                "name": yoga.name,
                "planets": yoga.planets,
                "strength": yoga.strength
            }
            for yoga in (chart_data.yogas or [])
        ],
        "nakshatra": chart_data.nakshatra,
        "dasha": {
            "current_mahadasha": chart_data.dasha.current_mahadasha,
            "current_antardasha": chart_data.dasha.current_antardasha
        } if chart_data.dasha else {}
    }


def _convert_topic(topic: PredictionTopicEnum) -> PredictionTopic:
    """Convert API topic enum to engine topic enum."""
    mapping = {
        PredictionTopicEnum.CAREER: PredictionTopic.CAREER,
        PredictionTopicEnum.RELATIONSHIP: PredictionTopic.RELATIONSHIP,
        PredictionTopicEnum.WEALTH: PredictionTopic.WEALTH,
        PredictionTopicEnum.HEALTH: PredictionTopic.HEALTH,
        PredictionTopicEnum.EDUCATION: PredictionTopic.EDUCATION,
        PredictionTopicEnum.SPIRITUAL: PredictionTopic.SPIRITUAL,
        PredictionTopicEnum.CHILDREN: PredictionTopic.CHILDREN,
        PredictionTopicEnum.TRAVEL: PredictionTopic.TRAVEL,
        PredictionTopicEnum.TIMING: PredictionTopic.TIMING,
        PredictionTopicEnum.GENERAL: PredictionTopic.GENERAL
    }
    return mapping.get(topic, PredictionTopic.GENERAL)


def _convert_timeframe(timeframe) -> PredictionTimeframe:
    """Convert API timeframe to engine timeframe."""
    from ..models import TimeframeEnum
    mapping = {
        TimeframeEnum.IMMEDIATE: PredictionTimeframe.IMMEDIATE,
        TimeframeEnum.SHORT_TERM: PredictionTimeframe.SHORT_TERM,
        TimeframeEnum.MEDIUM_TERM: PredictionTimeframe.MEDIUM_TERM,
        TimeframeEnum.LONG_TERM: PredictionTimeframe.LONG_TERM,
        TimeframeEnum.LIFETIME: PredictionTimeframe.LIFETIME
    }
    return mapping.get(timeframe, PredictionTimeframe.MEDIUM_TERM)


def _convert_response(engine_response, output_format: OutputFormatEnum) -> PredictionResponse:
    """Convert engine response to API response."""
    predictions = []

    for pred in engine_response.predictions:
        factors = [
            FactorResponse(
                name=f.name,
                category=f.category,
                influence=f.influence,
                strength=f.strength,
                description=f.description
            )
            for f in pred.factors
        ]

        timing_windows = [
            TimingWindowResponse(
                description=tw.description,
                intensity=tw.intensity,
                triggers=tw.triggers
            )
            for tw in pred.timing_windows
        ]

        predictions.append(PredictionResultResponse(
            topic=pred.topic,
            summary=pred.summary,
            detailed_analysis=pred.detailed_analysis,
            confidence=pred.confidence,
            confidence_level=pred.confidence_level.value,
            factors=factors,
            timing_windows=timing_windows,
            warnings=pred.warnings,
            suggestions=pred.suggestions
        ))

    chart_summary = ChartSummaryResponse(
        lagna=engine_response.chart_summary.get("lagna", ""),
        moon_sign=engine_response.chart_summary.get("moon_sign"),
        sun_sign=engine_response.chart_summary.get("sun_sign"),
        nakshatra=engine_response.chart_summary.get("nakshatra"),
        current_dasha=engine_response.chart_summary.get("current_dasha"),
        yoga_count=engine_response.chart_summary.get("yoga_count", 0)
    )

    return PredictionResponse(
        success=True,
        request_id=engine_response.request_id,
        generated_at=engine_response.generated_at,
        chart_summary=chart_summary,
        predictions=predictions,
        overall_confidence=engine_response.overall_confidence,
        sources_used=engine_response.sources_used,
        metadata=engine_response.metadata
    )


@router.post("/predict", response_model=PredictionResponse)
async def predict_single_topic(request: PredictionRequest):
    """
    Generate prediction for a single topic.

    Analyzes the provided chart data and generates a prediction
    for the specified topic with confidence scoring and explanation.
    """
    try:
        engine = get_prediction_engine()

        # Convert request
        chart_dict = _convert_chart_data(request.chart_data)
        topic = _convert_topic(request.topic)
        timeframe = _convert_timeframe(request.timeframe)

        # Create engine request
        engine_request = EngineRequest(
            chart_data=chart_dict,
            topic=topic,
            timeframe=timeframe,
            include_timing=request.include_timing,
            detail_level=request.detail_level.value
        )

        # Generate prediction
        engine_response = engine.predict(engine_request)

        # Convert to API response
        response = _convert_response(engine_response, request.output_format)

        # If non-JSON format requested, format accordingly
        if request.output_format != OutputFormatEnum.JSON:
            formatter = get_response_formatter()
            format_map = {
                OutputFormatEnum.MARKDOWN: OutputFormat.MARKDOWN,
                OutputFormatEnum.HTML: OutputFormat.HTML,
                OutputFormatEnum.PLAIN: OutputFormat.PLAIN
            }
            output_format = format_map.get(request.output_format, OutputFormat.JSON)
            formatted = formatter.format(engine_response, output_format)

            # Return as plain text for non-JSON formats
            return PlainTextResponse(
                content=formatted.content,
                media_type="text/plain" if output_format == OutputFormat.PLAIN else "text/html"
            )

        return response

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate prediction")


@router.post("/predict/multi", response_model=PredictionResponse)
async def predict_multiple_topics(request: MultiPredictionRequest):
    """
    Generate predictions for multiple topics.

    Analyzes the provided chart data and generates predictions
    for all specified topics in a single response.
    """
    try:
        engine = get_prediction_engine()

        # Convert request
        chart_dict = _convert_chart_data(request.chart_data)
        topics = [_convert_topic(t) for t in request.topics]
        timeframe = _convert_timeframe(request.timeframe)

        # Generate predictions
        engine_response = engine.predict_multiple(
            chart_data=chart_dict,
            topics=topics,
            timeframe=timeframe
        )

        # Convert to API response
        response = _convert_response(engine_response, request.output_format)

        return response

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Multi-prediction error: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate predictions")


@router.post("/chart/analyze")
async def analyze_chart(request: ChartAnalysisRequest):
    """
    Analyze a chart without generating predictions.

    Returns detailed analysis of planetary positions,
    yogas, strengths, and house significations.
    """
    try:
        chart_dict = _convert_chart_data(request.chart_data)

        analysis = {
            "lagna": chart_dict["lagna"],
            "lagna_degree": chart_dict.get("lagna_degree"),
            "analysis": {}
        }

        # Planetary analysis
        if request.include_strengths:
            from backend.topic_predictors import CareerPredictor
            predictor = CareerPredictor()

            planet_analysis = {}
            for planet, data in chart_dict.get("planets", {}).items():
                strength = predictor._assess_planet_strength(data)
                planet_analysis[planet] = {
                    "sign": data.get("sign"),
                    "house": data.get("house"),
                    "degree": data.get("degree"),
                    "dignity": data.get("dignity"),
                    "strength_score": round(strength, 3),
                    "is_vargottama": data.get("is_vargottama", False),
                    "is_retrograde": data.get("is_retrograde", False)
                }
            analysis["analysis"]["planets"] = planet_analysis

        # Yoga analysis
        if request.include_yogas:
            yogas = chart_dict.get("yogas", [])
            analysis["analysis"]["yogas"] = {
                "count": len(yogas),
                "yogas": yogas
            }

        # House analysis
        if request.include_houses:
            house_lords = {}
            for house in range(1, 13):
                from backend.topic_predictors import CareerPredictor
                predictor = CareerPredictor()
                lord = predictor._get_house_lord(house, chart_dict["lagna"])
                house_lords[house] = {
                    "lord": lord,
                    "lord_position": chart_dict.get("planets", {}).get(lord, {})
                }
            analysis["analysis"]["houses"] = house_lords

        return {
            "success": True,
            "chart_analysis": analysis,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    except Exception as e:
        logger.error(f"Chart analysis error: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze chart")


@router.get("/predict/topics")
async def get_prediction_topics():
    """
    Get available prediction topics with descriptions.
    """
    return {
        "topics": [
            {"id": t.value, "name": t.value.replace("_", " ").title()}
            for t in PredictionTopicEnum
        ]
    }


@router.get("/predict/timeframes")
async def get_timeframes():
    """
    Get available prediction timeframes.
    """
    from ..models import TimeframeEnum

    descriptions = {
        "immediate": "Next 1-3 months",
        "short_term": "3-12 months",
        "medium_term": "1-3 years",
        "long_term": "3-10 years",
        "lifetime": "Overall life patterns"
    }

    return {
        "timeframes": [
            {"id": t.value, "description": descriptions.get(t.value, "")}
            for t in TimeframeEnum
        ]
    }


# =============================================================================
# FEEDBACK LOOP ENDPOINTS (Task 24)
# =============================================================================

@router.post("/outcome/prediction")
async def record_prediction_outcome(request: PredictionOutcomeRequest):
    """
    Record the actual outcome of a prediction.

    This allows the system to track prediction accuracy and
    improve rule confidence scores over time.

    The outcome is matched against the original prediction and
    used to update rule confidence in the feedback loop.
    """
    if not FEEDBACK_LOOP_AVAILABLE:
        return {
            "success": True,
            "message": "Outcome recorded (feedback loop not available)",
            "prediction_id": request.prediction_id,
            "feedback_applied": False
        }

    feedback_loop = get_feedback_loop()
    if not feedback_loop:
        return {
            "success": True,
            "message": "Outcome recorded (feedback loop initialization failed)",
            "prediction_id": request.prediction_id,
            "feedback_applied": False
        }

    # Check if prediction exists in tracking
    tracked = _prediction_tracking.get(request.prediction_id)

    if tracked:
        # Record outcomes for all rules used in this prediction
        rules_updated = []
        for rule_hash in tracked.get("rules_used", []):
            try:
                outcome = feedback_loop.record_outcome(
                    rule_hash=rule_hash,
                    predicted_outcome=tracked["prediction"].get("summary", ""),
                    actual_outcome=request.actual_outcome,
                    is_match=request.is_match,
                    match_strength=request.match_strength,
                    event_category=tracked.get("topic", ""),
                    user_id=request.user_id,
                    chart_id=request.chart_id,
                    notes=request.notes
                )
                rules_updated.append(rule_hash)
            except Exception as e:
                logger.error(f"Error recording outcome for rule {rule_hash}: {e}")

        # Mark as recorded
        _prediction_tracking[request.prediction_id]["outcome_recorded"] = True
        _prediction_tracking[request.prediction_id]["outcome"] = {
            "actual": request.actual_outcome,
            "is_match": request.is_match,
            "match_strength": request.match_strength,
            "recorded_at": datetime.now(timezone.utc).isoformat()
        }

        return {
            "success": True,
            "message": f"Outcome recorded and {len(rules_updated)} rules updated",
            "prediction_id": request.prediction_id,
            "rules_updated": rules_updated,
            "feedback_applied": True
        }

    # No tracked prediction - just acknowledge
    return {
        "success": True,
        "message": "Outcome recorded (prediction not found in active tracking)",
        "prediction_id": request.prediction_id,
        "feedback_applied": False
    }


@router.post("/outcome/rule")
async def record_rule_outcome(request: RuleOutcomeRequest):
    """
    Record the outcome for a specific rule.

    Directly records an outcome against a rule hash, updating
    the rule's confidence score based on match/mismatch.

    Returns the rule's updated accuracy metrics.
    """
    if not FEEDBACK_LOOP_AVAILABLE:
        return {
            "success": False,
            "message": "Feedback loop not available",
            "rule_hash": request.rule_hash
        }

    feedback_loop = get_feedback_loop()
    if not feedback_loop:
        return {
            "success": False,
            "message": "Feedback loop initialization failed",
            "rule_hash": request.rule_hash
        }

    try:
        outcome = feedback_loop.record_outcome(
            rule_hash=request.rule_hash,
            predicted_outcome=request.predicted_outcome,
            actual_outcome=request.actual_outcome,
            is_match=request.is_match,
            match_strength=request.match_strength,
            predicted_probability=request.predicted_probability,
            event_category=request.event_category,
            user_id=request.user_id,
            chart_id=request.chart_id,
            notes=request.notes
        )

        # Get updated accuracy for this rule
        accuracy = feedback_loop.calculate_rule_accuracy(request.rule_hash)

        return {
            "success": True,
            "message": "Rule outcome recorded",
            "outcome_id": outcome.outcome_id,
            "rule_hash": request.rule_hash,
            "accuracy_metrics": accuracy
        }

    except Exception as e:
        logger.error(f"Error recording rule outcome: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to record outcome: {str(e)}")


@router.get("/accuracy/rule/{rule_hash}")
async def get_rule_accuracy(rule_hash: str):
    """
    Get accuracy metrics for a specific rule.

    Returns validation counts, accuracy rate, confidence changes,
    and performance breakdown by category.
    """
    if not FEEDBACK_LOOP_AVAILABLE:
        raise HTTPException(status_code=503, detail="Feedback loop not available")

    feedback_loop = get_feedback_loop()
    if not feedback_loop:
        raise HTTPException(status_code=503, detail="Feedback loop not initialized")

    accuracy = feedback_loop.calculate_rule_accuracy(rule_hash)

    if accuracy is None:
        return {
            "rule_hash": rule_hash,
            "found": False,
            "message": "No validations recorded for this rule"
        }

    return {
        "rule_hash": rule_hash,
        "found": True,
        "accuracy": accuracy
    }


@router.get("/accuracy/report")
async def get_accuracy_report():
    """
    Get comprehensive accuracy report for all rules.

    Returns overall accuracy, breakdown by category and rule type,
    top and worst performing rules, and recommendations.
    """
    if not FEEDBACK_LOOP_AVAILABLE:
        return {
            "success": False,
            "message": "Feedback loop not available",
            "report": None
        }

    feedback_loop = get_feedback_loop()
    if not feedback_loop:
        return {
            "success": False,
            "message": "Feedback loop not initialized",
            "report": None
        }

    try:
        report = feedback_loop.generate_accuracy_report()

        return {
            "success": True,
            "report": AccuracyReportResponse(
                generated_at=report.generated_at.isoformat(),
                total_rules=report.total_rules,
                total_validations=report.total_validations,
                overall_accuracy=report.overall_accuracy,
                overall_match_rate=report.overall_match_rate,
                accuracy_by_category=report.accuracy_by_category,
                accuracy_by_rule_type=report.accuracy_by_rule_type,
                top_performing_rules=report.top_performing_rules,
                worst_performing_rules=report.worst_performing_rules,
                rules_needing_review=len(report.rules_needing_review),
                confident_rules=len(report.confident_rules)
            )
        }

    except Exception as e:
        logger.error(f"Error generating accuracy report: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate accuracy report")


@router.get("/accuracy/summary")
async def get_feedback_summary():
    """
    Get quick summary of feedback loop state.

    Returns high-level statistics about rules, validations,
    and overall system accuracy.
    """
    if not FEEDBACK_LOOP_AVAILABLE:
        return {
            "success": False,
            "available": False,
            "message": "Feedback loop module not available"
        }

    feedback_loop = get_feedback_loop()
    if not feedback_loop:
        return {
            "success": False,
            "available": True,
            "initialized": False,
            "message": "Feedback loop not initialized"
        }

    try:
        summary = feedback_loop.get_summary()
        return {
            "success": True,
            "available": True,
            "initialized": True,
            "summary": summary
        }
    except Exception as e:
        logger.error(f"Error getting feedback summary: {e}")
        return {
            "success": False,
            "available": True,
            "error": str(e)
        }


@router.post("/accuracy/export")
async def export_refined_rules(
    output_filename: str = Query("refined_rules_validated.json", description="Output filename")
):
    """
    Export rules with updated confidence scores.

    Saves rules with validation metadata to a JSON file.
    Confidence scores are updated based on recorded outcomes.
    """
    if not FEEDBACK_LOOP_AVAILABLE:
        raise HTTPException(status_code=503, detail="Feedback loop not available")

    feedback_loop = get_feedback_loop()
    if not feedback_loop:
        raise HTTPException(status_code=503, detail="Feedback loop not initialized")

    try:
        import os
        output_path = os.path.join("backend", "extracted_knowledge", output_filename)

        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        count = feedback_loop.export_refined_rules(output_path)

        return {
            "success": True,
            "message": f"Exported {count} refined rules",
            "output_file": output_path,
            "rules_exported": count
        }

    except Exception as e:
        logger.error(f"Error exporting rules: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to export rules: {str(e)}")


@router.get("/tracking/predictions")
async def get_tracked_predictions(
    limit: int = Query(20, ge=1, le=100),
    outcome_recorded: Optional[bool] = Query(None, description="Filter by outcome status")
):
    """
    Get list of tracked predictions.

    Returns predictions that are being tracked for outcome recording.
    Can filter by whether outcome has been recorded.
    """
    predictions = list(_prediction_tracking.values())

    # Filter by outcome status if specified
    if outcome_recorded is not None:
        predictions = [p for p in predictions if p.get("outcome_recorded") == outcome_recorded]

    # Sort by created_at descending
    predictions.sort(key=lambda x: x.get("created_at", ""), reverse=True)

    # Limit results
    predictions = predictions[:limit]

    return {
        "total_tracked": len(_prediction_tracking),
        "returned": len(predictions),
        "predictions": [
            {
                "request_id": p.get("request_id"),
                "topic": p.get("topic"),
                "created_at": p.get("created_at"),
                "outcome_recorded": p.get("outcome_recorded", False),
                "rules_used": len(p.get("rules_used", [])),
                "outcome": p.get("outcome")
            }
            for p in predictions
        ]
    }


@router.delete("/tracking/clear")
async def clear_prediction_tracking():
    """
    Clear all tracked predictions.

    This removes all prediction tracking data. Use with caution.
    """
    global _prediction_tracking
    count = len(_prediction_tracking)
    _prediction_tracking = {}

    return {
        "success": True,
        "message": f"Cleared {count} tracked predictions"
    }
