from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import date, time

class BirthDataRequest(BaseModel):
    name: Optional[str] = None
    dob: str
    tob: str
    pob: str
    ayanamsha: str = "Lahiri"
    source_reliability: str = "birth_certificate"
    session_id: str

class ChartComputeResponse(BaseModel):
    chart_digest: dict
    svg: Optional[str] = None
    session_id: str

class ObservableProfileRequest(BaseModel):
    session_id: str
    career_function: Optional[str] = None
    industry: Optional[str] = None
    family_descriptors: Optional[dict] = {}
    health_markers: Optional[list] = []

class TimelineEventRequest(BaseModel):
    session_id: str
    event_type: str
    year: Optional[int] = None
    body_part: Optional[str] = None
    context: Optional[str] = None

class PatternSwipeRequest(BaseModel):
    session_id: str
    card_id: int
    direction: str

class PredictionOutcomeRequest(BaseModel):
    outcome: str
    notes: Optional[str] = None

class FamilyChartRequest(BaseModel):
    session_id: str
    relation: str
    dob: Optional[str] = None
    tob: Optional[str] = None
    pob: Optional[str] = None

class SessionMessage(BaseModel):
    session_id: str
    question_id: Optional[str] = None
    answer: Optional[str] = None
    message_type: str = "confirm"
