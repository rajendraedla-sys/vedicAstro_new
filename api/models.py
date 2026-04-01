"""
API Models

Pydantic models for request/response validation.
"""

from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, field_validator


# =============================================================================
# Enums
# =============================================================================

class PredictionTopicEnum(str, Enum):
    """Available prediction topics."""
    CAREER = "career"
    RELATIONSHIP = "relationship"
    WEALTH = "wealth"
    HEALTH = "health"
    EDUCATION = "education"
    SPIRITUAL = "spiritual"
    CHILDREN = "children"
    TRAVEL = "travel"
    TIMING = "timing"
    GENERAL = "general"


class TimeframeEnum(str, Enum):
    """Prediction timeframes."""
    IMMEDIATE = "immediate"
    SHORT_TERM = "short_term"
    MEDIUM_TERM = "medium_term"
    LONG_TERM = "long_term"
    LIFETIME = "lifetime"


class OutputFormatEnum(str, Enum):
    """Output format options."""
    JSON = "json"
    MARKDOWN = "markdown"
    HTML = "html"
    PLAIN = "plain"


class DetailLevelEnum(str, Enum):
    """Detail level options."""
    BRIEF = "brief"
    STANDARD = "standard"
    DETAILED = "detailed"


# =============================================================================
# Chart Models
# =============================================================================

class PlanetPosition(BaseModel):
    """Position of a planet in the chart."""
    sign: str = Field(..., description="Zodiac sign")
    house: int = Field(..., ge=1, le=12, description="House number (1-12)")
    degree: float = Field(..., ge=0, lt=30, description="Degree within sign (0-30)")
    dignity: Optional[str] = Field(None, description="Dignity: exalted, own, friend, neutral, enemy, debilitated")
    nakshatra: Optional[str] = Field(None, description="Nakshatra name")
    is_retrograde: Optional[bool] = Field(False, description="Whether planet is retrograde")
    is_vargottama: Optional[bool] = Field(False, description="Whether planet is Vargottama")


class YogaInfo(BaseModel):
    """Yoga information."""
    name: str = Field(..., description="Yoga name")
    planets: List[str] = Field(default_factory=list, description="Planets involved")
    strength: str = Field("moderate", description="Strength: strong, moderate, weak")


class DashaInfo(BaseModel):
    """Dasha period information."""
    current_mahadasha: str = Field(..., description="Current Mahadasha lord")
    current_antardasha: Optional[str] = Field(None, description="Current Antardasha lord")
    mahadasha_start: Optional[str] = Field(None, description="Mahadasha start date")
    mahadasha_end: Optional[str] = Field(None, description="Mahadasha end date")


class ChartData(BaseModel):
    """Complete chart data."""
    lagna: str = Field(..., description="Ascendant/Lagna sign")
    lagna_degree: Optional[float] = Field(None, ge=0, lt=30, description="Lagna degree")
    planets: Dict[str, PlanetPosition] = Field(..., description="Planet positions")
    yogas: Optional[List[YogaInfo]] = Field(default_factory=list, description="Yogas in chart")
    nakshatra: Optional[str] = Field(None, description="Moon's Nakshatra")
    dasha: Optional[DashaInfo] = Field(None, description="Current Dasha information")

    @field_validator('lagna')
    @classmethod
    def validate_lagna(cls, v):
        valid_signs = [
            "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
            "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
        ]
        if v not in valid_signs:
            raise ValueError(f"Invalid lagna: {v}. Must be one of {valid_signs}")
        return v

    @field_validator('planets')
    @classmethod
    def validate_planets(cls, v):
        valid_planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
        for planet in v.keys():
            if planet not in valid_planets:
                raise ValueError(f"Invalid planet: {planet}. Must be one of {valid_planets}")
        return v


# =============================================================================
# Request Models
# =============================================================================

class PredictionRequest(BaseModel):
    """Request for a prediction."""
    chart_data: ChartData = Field(..., description="Chart data for prediction")
    topic: PredictionTopicEnum = Field(..., description="Prediction topic")
    timeframe: TimeframeEnum = Field(TimeframeEnum.MEDIUM_TERM, description="Prediction timeframe")
    detail_level: DetailLevelEnum = Field(DetailLevelEnum.STANDARD, description="Level of detail")
    output_format: OutputFormatEnum = Field(OutputFormatEnum.JSON, description="Output format")
    include_timing: bool = Field(True, description="Include timing analysis")
    include_explanation: bool = Field(True, description="Include detailed explanation")

    model_config = {
        "json_schema_extra": {
            "example": {
                "chart_data": {
                    "lagna": "Aries",
                    "lagna_degree": 15.0,
                    "planets": {
                        "Sun": {"sign": "Leo", "house": 5, "degree": 12.0, "dignity": "own"},
                        "Moon": {"sign": "Cancer", "house": 4, "degree": 18.0, "dignity": "own"}
                    },
                    "yogas": [{"name": "Gaja-Kesari", "planets": ["Jupiter", "Moon"], "strength": "strong"}]
                },
                "topic": "career",
                "timeframe": "medium_term",
                "detail_level": "standard"
            }
        }
    }


class MultiPredictionRequest(BaseModel):
    """Request for multiple topic predictions."""
    chart_data: ChartData = Field(..., description="Chart data for prediction")
    topics: List[PredictionTopicEnum] = Field(..., min_length=1, max_length=10, description="Topics to predict")
    timeframe: TimeframeEnum = Field(TimeframeEnum.MEDIUM_TERM, description="Prediction timeframe")
    detail_level: DetailLevelEnum = Field(DetailLevelEnum.STANDARD, description="Level of detail")
    output_format: OutputFormatEnum = Field(OutputFormatEnum.JSON, description="Output format")


class ChartAnalysisRequest(BaseModel):
    """Request for chart analysis."""
    chart_data: ChartData = Field(..., description="Chart data to analyze")
    include_yogas: bool = Field(True, description="Include yoga analysis")
    include_strengths: bool = Field(True, description="Include planetary strengths")
    include_houses: bool = Field(True, description="Include house analysis")


class ResearchRequest(BaseModel):
    """Request for topic research."""
    topic: str = Field(..., min_length=2, max_length=100, description="Research topic")
    chart_context: Optional[ChartData] = Field(None, description="Optional chart for context")
    include_web: bool = Field(False, description="Include web search results")
    include_classical: bool = Field(True, description="Include classical text references")
    include_famous_charts: bool = Field(True, description="Include famous chart comparisons")


class CompareChartsRequest(BaseModel):
    """Request to compare chart with famous charts."""
    chart_data: ChartData = Field(..., description="Chart to compare")
    category: Optional[str] = Field(None, description="Filter by category (scientist, leader, etc.)")
    max_results: int = Field(10, ge=1, le=50, description="Maximum comparisons to return")


class ClassicalSearchRequest(BaseModel):
    """Request to search classical texts."""
    query: str = Field(..., min_length=2, max_length=200, description="Search query")
    category: Optional[str] = Field(None, description="Category filter: yoga, nakshatra, dasha, house, planet")
    max_results: int = Field(10, ge=1, le=50, description="Maximum results")


# =============================================================================
# Response Models
# =============================================================================

class FactorResponse(BaseModel):
    """A prediction factor."""
    name: str
    category: str
    influence: str
    strength: float
    description: str


class TimingWindowResponse(BaseModel):
    """A timing window."""
    description: str
    intensity: float
    triggers: List[str]


class PredictionResultResponse(BaseModel):
    """Single prediction result."""
    topic: str
    summary: str
    detailed_analysis: Optional[str] = None
    confidence: float
    confidence_level: str
    factors: List[FactorResponse]
    timing_windows: List[TimingWindowResponse]
    warnings: List[str]
    suggestions: List[str]


class ChartSummaryResponse(BaseModel):
    """Chart summary."""
    lagna: str
    moon_sign: Optional[str] = None
    sun_sign: Optional[str] = None
    nakshatra: Optional[str] = None
    current_dasha: Optional[str] = None
    yoga_count: int = 0


class PredictionResponse(BaseModel):
    """Complete prediction response."""
    success: bool = True
    request_id: str
    generated_at: str
    chart_summary: ChartSummaryResponse
    predictions: List[PredictionResultResponse]
    overall_confidence: float
    sources_used: List[str]
    metadata: Optional[Dict[str, Any]] = None


class ResearchResultResponse(BaseModel):
    """Research result."""
    topic: str
    classical_references: List[Dict[str, Any]]
    famous_chart_matches: List[Dict[str, Any]]
    web_references: List[Dict[str, Any]]
    synthesis: Optional[str] = None
    confidence: float
    sources_count: int


class ChartComparisonResponse(BaseModel):
    """Chart comparison result."""
    famous_chart_id: str
    famous_chart_name: str
    category: str
    similarities: List[str]
    differences: List[str]
    relevant_outcomes: List[str]
    relevance_score: float


class ClassicalTextResponse(BaseModel):
    """Classical text search result."""
    id: str
    name: str
    source: str
    interpretation: str
    keywords: List[str]


class ErrorResponse(BaseModel):
    """Error response."""
    success: bool = False
    error: Dict[str, Any]
    timestamp: str


class SuccessResponse(BaseModel):
    """Generic success response."""
    success: bool = True
    message: str
    data: Optional[Any] = None
    timestamp: str
