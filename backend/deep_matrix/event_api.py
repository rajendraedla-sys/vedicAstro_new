"""
Event Collection API
====================

Phase 2: Outcome Data Collection

FastAPI routes for collecting life events and managing training data.
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import date, datetime
from enum import Enum
import numpy as np

from .outcome_models import (
    EventCategory, EventOutcome, EventCertainty,
    EVENT_SUBTYPES, OUTCOME_SCORES
)
from .event_service import EventService, import_historical_events


# Create router
router = APIRouter(prefix="/api/events", tags=["events"])

# Global service instance (will be injected via dependency)
_event_service = None


def get_event_service() -> EventService:
    """Dependency to get event service."""
    global _event_service
    if _event_service is None:
        _event_service = EventService()
    return _event_service


# ============================================
# Request/Response Models
# ============================================

class EventCreateRequest(BaseModel):
    """Request model for creating an event."""
    chart_id: str
    category: str = Field(..., description="Event category")
    subtype: str = Field(default="other", description="Event subtype")
    title: str = Field(..., min_length=3, max_length=255)
    description: Optional[str] = None
    event_date: date
    date_certainty: str = Field(default="approximate")
    duration_days: Optional[int] = None
    outcome: str = Field(..., description="Outcome classification")
    impact_score: float = Field(default=0.5, ge=0, le=1)
    notes: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class EventUpdateRequest(BaseModel):
    """Request model for updating an event."""
    title: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[date] = None
    date_certainty: Optional[str] = None
    outcome: Optional[str] = None
    impact_score: Optional[float] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    verified: Optional[bool] = None


class EventResponse(BaseModel):
    """Response model for an event."""
    id: str
    user_id: str
    chart_id: str
    category: str
    subtype: str
    title: str
    description: Optional[str]
    event_date: date
    date_certainty: str
    duration_days: Optional[int]
    outcome: str
    outcome_score: float
    impact_score: float
    mahadasha_lord: str
    antardasha_lord: str
    pratyantardasha_lord: str
    has_feature_vector: bool
    feature_version: str
    created_at: datetime
    updated_at: datetime
    verified: bool
    source: str
    notes: Optional[str]
    tags: List[str]

    class Config:
        from_attributes = True


class EventListResponse(BaseModel):
    """Response for listing events."""
    events: List[EventResponse]
    total: int
    page: int
    page_size: int


class FormSchemaResponse(BaseModel):
    """Response for form schema."""
    category: str
    required_fields: List[str]
    optional_fields: List[str]
    subtype_options: List[str]
    outcome_hints: Dict[str, str]


class CategoryResponse(BaseModel):
    """Response for category info."""
    value: str
    label: str
    subtypes: List[str]


class StatisticsResponse(BaseModel):
    """Response for event statistics."""
    total_events: int
    verified_events: int
    events_by_category: Dict[str, int]
    events_by_outcome: Dict[str, int]
    events_by_certainty: Dict[str, int]
    date_range: Dict[str, Optional[str]]


class BatchImportRequest(BaseModel):
    """Request for batch import."""
    chart_id: str
    events: List[Dict[str, Any]]


class BatchImportResponse(BaseModel):
    """Response for batch import."""
    success_count: int
    error_count: int
    total: int


class TrainingDataExportRequest(BaseModel):
    """Request for exporting training data."""
    category: Optional[str] = None
    min_certainty: str = "month"
    verified_only: bool = False
    output_format: str = "npz"


# ============================================
# API Endpoints
# ============================================

@router.get("/categories", response_model=List[CategoryResponse])
async def get_categories():
    """Get all event categories with subtypes."""
    service = get_event_service()
    return service.get_all_categories()


@router.get("/schema/{category}", response_model=FormSchemaResponse)
async def get_form_schema(category: str):
    """Get form schema for a specific category."""
    try:
        cat = EventCategory(category)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid category: {category}")

    service = get_event_service()
    return service.get_form_schema(cat)


@router.post("/", response_model=EventResponse)
async def create_event(
    request: EventCreateRequest,
    user_id: str = Query(..., description="User ID"),
    service: EventService = Depends(get_event_service)
):
    """
    Create a new life event.

    This endpoint:
    1. Validates the event data
    2. Extracts the feature vector at the event date
    3. Calculates dasha lords at event time
    4. Stores the event with all metadata
    """
    # Validate category
    try:
        category = EventCategory(request.category)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid category: {request.category}")

    # Validate outcome
    try:
        outcome = EventOutcome(request.outcome)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid outcome: {request.outcome}")

    # Validate subtype
    valid_subtypes = EVENT_SUBTYPES.get(category, ["other"])
    if request.subtype not in valid_subtypes and request.subtype != "other":
        raise HTTPException(
            status_code=400,
            detail=f"Invalid subtype '{request.subtype}' for category '{category.value}'"
        )

    # Get chart data (in real implementation, fetch from DB)
    # For now, use placeholder
    chart_digest = await _get_chart_digest(request.chart_id)
    dob = chart_digest.get("dob", "1990-01-01")

    # Create event
    event = await service.create_event(
        user_id=user_id,
        chart_id=request.chart_id,
        chart_digest=chart_digest,
        dob=dob,
        event_data=request.model_dump()
    )

    return _event_to_response(event)


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    service: EventService = Depends(get_event_service)
):
    """Get a specific event by ID."""
    event = await service.get_event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return _event_to_response(event)


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    request: EventUpdateRequest,
    service: EventService = Depends(get_event_service)
):
    """Update an existing event."""
    updates = {k: v for k, v in request.model_dump().items() if v is not None}
    event = await service.update_event(event_id, updates)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return _event_to_response(event)


@router.delete("/{event_id}")
async def delete_event(
    event_id: str,
    service: EventService = Depends(get_event_service)
):
    """Delete an event."""
    success = await service.delete_event(event_id)
    if not success:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"status": "deleted", "event_id": event_id}


@router.get("/user/{user_id}", response_model=EventListResponse)
async def get_user_events(
    user_id: str,
    category: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: EventService = Depends(get_event_service)
):
    """Get all events for a user."""
    cat = EventCategory(category) if category else None
    events = await service.get_user_events(user_id, cat, limit=page_size * page)

    # Paginate
    start = (page - 1) * page_size
    end = start + page_size
    page_events = events[start:end]

    return EventListResponse(
        events=[_event_to_response(e) for e in page_events],
        total=len(events),
        page=page,
        page_size=page_size
    )


@router.get("/chart/{chart_id}", response_model=List[EventResponse])
async def get_chart_events(
    chart_id: str,
    service: EventService = Depends(get_event_service)
):
    """Get all events for a chart."""
    events = await service.get_chart_events(chart_id)
    return [_event_to_response(e) for e in events]


@router.post("/batch-import", response_model=BatchImportResponse)
async def batch_import_events(
    request: BatchImportRequest,
    user_id: str = Query(..., description="User ID"),
    service: EventService = Depends(get_event_service)
):
    """
    Import multiple events at once.

    Useful for adding historical events from journals/records.
    """
    chart_digest = await _get_chart_digest(request.chart_id)
    dob = chart_digest.get("dob", "1990-01-01")

    success, errors = await import_historical_events(
        service=service,
        events_data=request.events,
        chart_digest=chart_digest,
        user_id=user_id,
        chart_id=request.chart_id,
        dob=dob
    )

    return BatchImportResponse(
        success_count=success,
        error_count=errors,
        total=len(request.events)
    )


@router.get("/statistics/summary", response_model=StatisticsResponse)
async def get_statistics(
    user_id: Optional[str] = None,
    service: EventService = Depends(get_event_service)
):
    """Get event collection statistics."""
    stats = await service.get_statistics()
    return StatisticsResponse(**stats)


@router.post("/training-data/export")
async def export_training_data(
    request: TrainingDataExportRequest,
    service: EventService = Depends(get_event_service)
):
    """
    Export training data for ML model training.

    Returns feature vectors, labels, and sample weights.
    """
    category = EventCategory(request.category) if request.category else None
    min_certainty = EventCertainty(request.min_certainty)

    features, labels, weights = await service.get_training_data(
        category=category,
        min_certainty=min_certainty,
        verified_only=request.verified_only
    )

    if len(features) == 0:
        return {
            "status": "empty",
            "message": "No training data matches the criteria",
            "sample_count": 0
        }

    return {
        "status": "success",
        "sample_count": len(features),
        "feature_dim": features.shape[1] if len(features.shape) > 1 else 0,
        "label_distribution": {
            "mean": float(labels.mean()),
            "std": float(labels.std()),
            "min": float(labels.min()),
            "max": float(labels.max())
        },
        "weight_sum": float(weights.sum())
    }


# ============================================
# Helper Functions
# ============================================

def _event_to_response(event) -> EventResponse:
    """Convert event model to response."""
    return EventResponse(
        id=event.id,
        user_id=event.user_id,
        chart_id=event.chart_id,
        category=event.category.value,
        subtype=event.subtype,
        title=event.title,
        description=event.description,
        event_date=event.event_date,
        date_certainty=event.date_certainty.value,
        duration_days=event.duration_days,
        outcome=event.outcome.value,
        outcome_score=event.outcome_score,
        impact_score=event.impact_score,
        mahadasha_lord=event.mahadasha_lord,
        antardasha_lord=event.antardasha_lord,
        pratyantardasha_lord=event.pratyantardasha_lord,
        has_feature_vector=event.feature_vector is not None,
        feature_version=event.feature_version,
        created_at=event.created_at,
        updated_at=event.updated_at,
        verified=event.verified,
        source=event.source,
        notes=event.notes,
        tags=event.tags
    )


async def _get_chart_digest(chart_id: str) -> Dict[str, Any]:
    """
    Get chart digest from database.

    In real implementation, this would fetch from birth_data table.
    For now, returns placeholder data.
    """
    # TODO: Integrate with actual chart service
    # from ..chart_service import get_chart_by_id
    # return await get_chart_by_id(chart_id)

    # Placeholder for development
    return {
        "planets": {
            "Sun": {"longitude": 45.5, "sign": "Taurus", "house": 1, "degree": 15.5, "retrograde": False},
            "Moon": {"longitude": 120.3, "sign": "Leo", "house": 4, "degree": 0.3, "retrograde": False},
            "Mars": {"longitude": 280.7, "sign": "Capricorn", "house": 9, "degree": 10.7, "retrograde": False},
            "Mercury": {"longitude": 60.2, "sign": "Gemini", "house": 2, "degree": 0.2, "retrograde": True},
            "Jupiter": {"longitude": 95.8, "sign": "Cancer", "house": 3, "degree": 5.8, "retrograde": False},
            "Venus": {"longitude": 350.1, "sign": "Pisces", "house": 11, "degree": 20.1, "retrograde": False},
            "Saturn": {"longitude": 210.4, "sign": "Libra", "house": 6, "degree": 0.4, "retrograde": True},
            "Rahu": {"longitude": 75.6, "sign": "Gemini", "house": 2, "degree": 15.6, "retrograde": True},
            "Ketu": {"longitude": 255.6, "sign": "Sagittarius", "house": 8, "degree": 15.6, "retrograde": True},
            "Lagna": {"longitude": 30.0, "sign": "Taurus", "house": 1, "degree": 0.0}
        },
        "dob": "1990-05-15"
    }


# ============================================
# Router Registration Helper
# ============================================

def register_event_routes(app):
    """Register event routes with FastAPI app."""
    app.include_router(router)
