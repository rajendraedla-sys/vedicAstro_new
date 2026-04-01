"""
Event Service
=============

Phase 2: Outcome Data Collection

Service layer for managing life events and generating ML training labels.
Handles event CRUD, feature vector attachment, and label generation.
"""

import uuid
import json
from datetime import datetime, date
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import asdict
import numpy as np

from .outcome_models import (
    DetailedLifeEvent, MLTrainingLabel, EventFormSchema,
    EventCategory, EventOutcome, EventCertainty,
    OUTCOME_SCORES, CERTAINTY_WEIGHTS, CATEGORY_INDICES,
    DASHA_LORD_INDICES, EVENT_SUBTYPES
)
from .feature_extractor import DeepMatrixExtractor
from .dasha_features import compute_dasha_for_date


class EventService:
    """
    Service for managing life events and ML training data.

    Responsibilities:
    - Create/update/delete life events
    - Attach feature vectors to events
    - Generate ML training labels
    - Query events for analysis
    """

    def __init__(self, db_connection=None):
        """
        Initialize event service.

        Args:
            db_connection: Database connection (PostgreSQL/SQLite)
        """
        self.db = db_connection
        self.extractor = DeepMatrixExtractor()
        self._cache = {}  # In-memory cache for development

    async def create_event(
        self,
        user_id: str,
        chart_id: str,
        chart_digest: Dict,
        dob: str,
        event_data: Dict[str, Any]
    ) -> DetailedLifeEvent:
        """
        Create a new life event with feature vector.

        Args:
            user_id: User identifier
            chart_id: Birth chart identifier
            chart_digest: Chart data for feature extraction
            dob: Date of birth (YYYY-MM-DD)
            event_data: Event details from form

        Returns:
            Created DetailedLifeEvent
        """
        event_id = str(uuid.uuid4())

        # Parse event date
        event_date_str = event_data.get("event_date", date.today().isoformat())
        if isinstance(event_date_str, str):
            event_date = date.fromisoformat(event_date_str)
        else:
            event_date = event_date_str

        # Parse category and outcome
        category = EventCategory(event_data.get("category", "other"))
        outcome = EventOutcome(event_data.get("outcome", "neutral"))

        # Get dasha context at event time
        event_datetime = datetime.combine(event_date, datetime.min.time())
        moon_lon = chart_digest.get("planets", {}).get("Moon", {}).get("longitude", 0.0)
        dasha = compute_dasha_for_date(moon_lon, dob, event_datetime)

        # Extract feature vector at event time
        feature_vector = self.extractor.extract(
            chart_digest,
            target_date=event_datetime,
            dob=dob,
            include_extended=True
        )

        # Create event
        event = DetailedLifeEvent(
            id=event_id,
            user_id=user_id,
            chart_id=chart_id,
            category=category,
            subtype=event_data.get("subtype", "other"),
            title=event_data.get("title", ""),
            description=event_data.get("description", ""),
            event_date=event_date,
            date_certainty=EventCertainty(event_data.get("date_certainty", "approximate")),
            duration_days=event_data.get("duration_days"),
            outcome=outcome,
            outcome_score=OUTCOME_SCORES.get(outcome, 0.5),
            impact_score=event_data.get("impact_score", 0.5),
            mahadasha_lord=dasha["mahadasha"]["lord"],
            antardasha_lord=dasha["antardasha"]["lord"],
            pratyantardasha_lord=dasha["pratyantardasha"]["lord"],
            feature_vector=feature_vector.full_vector,
            feature_version=self.extractor.VERSION,
            notes=event_data.get("notes", ""),
            tags=event_data.get("tags", []),
            source=event_data.get("source", "user_input")
        )

        # Store event
        await self._store_event(event)

        # Generate ML training label
        await self._generate_training_label(event, dob)

        return event

    async def update_event(
        self,
        event_id: str,
        updates: Dict[str, Any]
    ) -> Optional[DetailedLifeEvent]:
        """Update an existing event."""
        event = await self.get_event(event_id)
        if not event:
            return None

        # Update fields
        for key, value in updates.items():
            if hasattr(event, key):
                if key == "category":
                    value = EventCategory(value)
                elif key == "outcome":
                    value = EventOutcome(value)
                    event.outcome_score = OUTCOME_SCORES.get(value, 0.5)
                elif key == "date_certainty":
                    value = EventCertainty(value)
                setattr(event, key, value)

        event.updated_at = datetime.now()

        await self._store_event(event)
        return event

    async def delete_event(self, event_id: str) -> bool:
        """Delete an event."""
        if event_id in self._cache:
            del self._cache[event_id]
            return True
        return False

    async def get_event(self, event_id: str) -> Optional[DetailedLifeEvent]:
        """Get event by ID."""
        return self._cache.get(event_id)

    async def get_user_events(
        self,
        user_id: str,
        category: Optional[EventCategory] = None,
        limit: int = 100
    ) -> List[DetailedLifeEvent]:
        """Get all events for a user."""
        events = [
            e for e in self._cache.values()
            if e.user_id == user_id
        ]

        if category:
            events = [e for e in events if e.category == category]

        events.sort(key=lambda e: e.event_date, reverse=True)
        return events[:limit]

    async def get_chart_events(self, chart_id: str) -> List[DetailedLifeEvent]:
        """Get all events for a chart."""
        events = [
            e for e in self._cache.values()
            if e.chart_id == chart_id
        ]
        events.sort(key=lambda e: e.event_date)
        return events

    async def get_training_data(
        self,
        category: Optional[EventCategory] = None,
        min_certainty: EventCertainty = EventCertainty.MONTH,
        verified_only: bool = False
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Get training data for ML model.

        Returns:
            (feature_matrix, outcome_labels, sample_weights)
        """
        events = list(self._cache.values())

        # Filter by criteria
        if category:
            events = [e for e in events if e.category == category]

        if verified_only:
            events = [e for e in events if e.verified]

        # Filter by certainty
        certainty_order = [
            EventCertainty.YEAR,
            EventCertainty.MONTH,
            EventCertainty.APPROXIMATE,
            EventCertainty.EXACT
        ]
        min_idx = certainty_order.index(min_certainty)
        events = [
            e for e in events
            if certainty_order.index(e.date_certainty) >= min_idx
        ]

        if not events:
            return np.array([]), np.array([]), np.array([])

        # Build matrices
        features = []
        labels = []
        weights = []

        for event in events:
            if event.feature_vector is not None:
                features.append(event.feature_vector)
                labels.append(event.outcome_score)
                weights.append(CERTAINTY_WEIGHTS[event.date_certainty])

        return (
            np.array(features, dtype=np.float32),
            np.array(labels, dtype=np.float32),
            np.array(weights, dtype=np.float32)
        )

    async def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about collected events."""
        events = list(self._cache.values())

        stats = {
            "total_events": len(events),
            "verified_events": sum(1 for e in events if e.verified),
            "events_by_category": {},
            "events_by_outcome": {},
            "events_by_certainty": {},
            "date_range": {"earliest": None, "latest": None}
        }

        for cat in EventCategory:
            count = sum(1 for e in events if e.category == cat)
            if count > 0:
                stats["events_by_category"][cat.value] = count

        for outcome in EventOutcome:
            count = sum(1 for e in events if e.outcome == outcome)
            if count > 0:
                stats["events_by_outcome"][outcome.value] = count

        for certainty in EventCertainty:
            count = sum(1 for e in events if e.date_certainty == certainty)
            if count > 0:
                stats["events_by_certainty"][certainty.value] = count

        if events:
            dates = [e.event_date for e in events]
            stats["date_range"]["earliest"] = min(dates).isoformat()
            stats["date_range"]["latest"] = max(dates).isoformat()

        return stats

    async def _store_event(self, event: DetailedLifeEvent):
        """Store event (in-memory for now, will add DB later)."""
        self._cache[event.id] = event

    async def _generate_training_label(
        self,
        event: DetailedLifeEvent,
        dob: str
    ) -> MLTrainingLabel:
        """Generate ML training label from event."""
        # Calculate age at event
        birth_date = date.fromisoformat(dob)
        age_days = (event.event_date - birth_date).days
        age_at_event = age_days / 365.25

        # Create label
        label = MLTrainingLabel(
            id=str(uuid.uuid4()),
            event_id=event.id,
            chart_id=event.chart_id,
            feature_vector=event.feature_vector if event.feature_vector is not None else np.zeros(2404),
            feature_version=event.feature_version,
            category_label=CATEGORY_INDICES.get(event.category, 0),
            outcome_label=event.outcome_score,
            event_year=event.event_date.year,
            event_month=event.event_date.month,
            age_at_event=age_at_event,
            mahadasha_idx=DASHA_LORD_INDICES.get(event.mahadasha_lord, 0),
            antardasha_idx=DASHA_LORD_INDICES.get(event.antardasha_lord, 0),
            certainty_weight=CERTAINTY_WEIGHTS[event.date_certainty],
            verification_weight=1.0 if event.verified else 0.5
        )

        # Set category-specific labels
        if event.category == EventCategory.CAREER:
            label.career_positive = event.outcome_score
        elif event.category == EventCategory.RELATIONSHIP:
            label.relationship_positive = event.outcome_score
        elif event.category == EventCategory.HEALTH:
            label.health_concern = 1.0 - event.outcome_score
        elif event.category == EventCategory.FINANCE:
            label.finance_positive = event.outcome_score

        return label

    def get_form_schema(self, category: EventCategory) -> Dict[str, Any]:
        """Get form schema for event category."""
        schema = EventFormSchema.get_schema(category)
        return {
            "category": schema.category.value,
            "required_fields": schema.required_fields,
            "optional_fields": schema.optional_fields,
            "subtype_options": schema.subtype_options,
            "outcome_hints": schema.outcome_hints
        }

    def get_all_categories(self) -> List[Dict[str, Any]]:
        """Get all event categories with descriptions."""
        return [
            {
                "value": cat.value,
                "label": cat.value.replace("_", " ").title(),
                "subtypes": EVENT_SUBTYPES.get(cat, [])
            }
            for cat in EventCategory
        ]


# Batch import utilities
async def import_historical_events(
    service: EventService,
    events_data: List[Dict],
    chart_digest: Dict,
    user_id: str,
    chart_id: str,
    dob: str
) -> Tuple[int, int]:
    """
    Import historical events in batch.

    Returns:
        (success_count, error_count)
    """
    success = 0
    errors = 0

    for event_data in events_data:
        try:
            await service.create_event(
                user_id=user_id,
                chart_id=chart_id,
                chart_digest=chart_digest,
                dob=dob,
                event_data=event_data
            )
            success += 1
        except Exception as e:
            print(f"Error importing event: {e}")
            errors += 1

    return success, errors


# Export utilities
def export_training_data(
    features: np.ndarray,
    labels: np.ndarray,
    weights: np.ndarray,
    output_path: str
):
    """Export training data to NPZ file."""
    np.savez_compressed(
        output_path,
        features=features,
        labels=labels,
        weights=weights
    )


def load_training_data(input_path: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Load training data from NPZ file."""
    data = np.load(input_path)
    return data["features"], data["labels"], data["weights"]
