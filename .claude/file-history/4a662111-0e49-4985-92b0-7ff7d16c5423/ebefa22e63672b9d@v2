"""
Chart Computation API Endpoints

Handles chart computation from birth details.
"""

from typing import Optional, Union
from datetime import datetime, timezone
import logging
import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

# Import backend modules
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.chart_service import compute_chart, compute_enhanced_chart, generate_south_indian_svg

# Shared session storage for chart data (used by forecast, oracle, etc.)
# Key: session_id, Value: dict with chart_digest, birth_data, etc.
_chart_sessions = {}

def get_chart_session(session_id: str) -> dict:
    """Get chart session data by session ID."""
    return _chart_sessions.get(session_id)

def store_chart_session(session_id: str, chart_data: dict, birth_data: dict):
    """Store chart session data."""
    _chart_sessions[session_id] = {
        "chart_digest": chart_data,
        "birth_data": birth_data,
        "stored_at": datetime.now(timezone.utc).isoformat()
    }

# Import Deep Matrix feature extraction
try:
    from backend.deep_matrix.feature_extractor import DeepMatrixExtractor
    DEEP_MATRIX_AVAILABLE = True
except ImportError:
    DEEP_MATRIX_AVAILABLE = False

# Import full Shadbala computation
try:
    from backend.shadbala import compute_full_shadbala
    SHADBALA_AVAILABLE = True
except ImportError:
    SHADBALA_AVAILABLE = False

# Import Ashtakavarga
try:
    from backend.ashtakavarga import compute_full_ashtakavarga
    ASHTAKAVARGA_AVAILABLE = True
except ImportError:
    ASHTAKAVARGA_AVAILABLE = False


logger = logging.getLogger(__name__)

router = APIRouter(tags=["Chart"])


class PlaceOfBirth(BaseModel):
    """Place of birth details with coordinates."""
    name: str = Field(..., description="Place name")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude")
    timezone: Optional[str] = Field(None, description="Timezone name")


class ChartComputeRequest(BaseModel):
    """Request to compute a birth chart."""
    name: Optional[str] = Field(None, description="Person's name")
    gender: Optional[str] = Field(None, description="Gender (male/female)")
    dob: str = Field(..., description="Date of birth (YYYY-MM-DD)")
    tob: str = Field(..., description="Time of birth (HH:MM or HH:MM:SS)")
    pob: Union[str, PlaceOfBirth] = Field(..., description="Place of birth (string or object with lat/long)")
    ayanamsha: Optional[str] = Field("lahiri", description="Ayanamsha system")
    source_reliability: Optional[str] = Field("medium", description="Birth time reliability")
    session_id: Optional[str] = Field(None, description="Session ID for tracking")
    enhanced: Optional[bool] = Field(True, description="Include enhanced computations (D9, karakas, special lagnas)")
    include_transits: Optional[bool] = Field(True, description="Include current gochara/transits")
    include_deep_matrix: Optional[bool] = Field(True, description="Extract Deep Matrix ML features")


@router.post("/chart/compute")
async def compute_birth_chart(request: ChartComputeRequest):
    """
    Compute a birth chart from birth details.

    Takes date, time, and place of birth and returns
    the computed Vedic astrological chart with optional enhancements:
    - Divisional charts (D9 Navamsa, D10 Dashamsa)
    - Special Lagnas (Arudha, Upapada, Hora, Ghati)
    - Jaimini Karakas (Atmakaraka, etc.)
    - Gochara/transits from Moon
    - Full Shadbala (6-fold strength)
    - Sarvashtakavarga
    - Deep Matrix ML feature extraction (2,583 features)

    Place of birth can be:
    - A string (city name, e.g., "Delhi" or "New York, USA")
    - An object with name, latitude, longitude
    """
    try:
        logger.info(f"Computing chart for: {request.name or 'Anonymous'}")

        # Handle pob as string or object
        if isinstance(request.pob, str):
            pob_str = request.pob
            pob_details = {"name": request.pob}
        else:
            # PlaceOfBirth object with lat/long
            pob_str = f"{request.pob.latitude},{request.pob.longitude}"
            pob_details = {
                "name": request.pob.name,
                "latitude": request.pob.latitude,
                "longitude": request.pob.longitude
            }

        # Compute the chart using enhanced backend service
        if request.enhanced:
            # Use full enhanced computation with D9, karakas, special lagnas, gochara
            chart_data = compute_enhanced_chart(
                dob=request.dob,
                tob=request.tob,
                pob=pob_str,
                ayanamsha=request.ayanamsha or "Lahiri",
                include_transits=request.include_transits
            )
        else:
            # Use basic computation
            chart_data = compute_chart(
                dob=request.dob,
                tob=request.tob,
                pob=pob_str,
                ayanamsha=request.ayanamsha or "Lahiri"
            )

        # Add full Shadbala if available
        if SHADBALA_AVAILABLE and chart_data.get("planets"):
            try:
                lagna_sign = chart_data.get("lagna", "Aries")
                # Parse birth datetime for temporal calculations
                try:
                    birth_dt = datetime.strptime(f"{request.dob} {request.tob}", "%Y-%m-%d %H:%M")
                except ValueError:
                    try:
                        birth_dt = datetime.strptime(f"{request.dob} {request.tob}", "%Y-%m-%d %H:%M:%S")
                    except ValueError:
                        birth_dt = None

                # Determine if day birth (6am-6pm)
                is_day_birth = True
                if birth_dt:
                    hour = birth_dt.hour
                    is_day_birth = 6 <= hour < 18

                chart_data["shadbala_full"] = compute_full_shadbala(
                    planets=chart_data["planets"],
                    lagna_sign=lagna_sign,
                    birth_datetime=birth_dt,
                    is_day_birth=is_day_birth
                )
            except Exception as e:
                logger.warning(f"Shadbala computation error: {e}")

        # Add full Ashtakavarga if available
        if ASHTAKAVARGA_AVAILABLE and chart_data.get("planets"):
            try:
                lagna_sign = chart_data.get("lagna", "Aries")
                chart_data["ashtakavarga_full"] = compute_full_ashtakavarga(
                    chart_data["planets"],
                    lagna_sign
                )
            except Exception as e:
                logger.warning(f"Ashtakavarga computation error: {e}")

        # Extract Deep Matrix ML features if available
        deep_matrix_features = None
        if DEEP_MATRIX_AVAILABLE and request.include_deep_matrix:
            try:
                extractor = DeepMatrixExtractor()
                # Use extract() method which returns FeatureVector
                feature_vector = extractor.extract(chart_data)
                feature_count = feature_vector.dimension if hasattr(feature_vector, 'dimension') else len(feature_vector.full_vector()) if hasattr(feature_vector, 'full_vector') else 0
                chart_data["deep_matrix"] = {
                    "features_extracted": feature_count,
                    "feature_status": "extracted",
                    "expected_dimension": extractor.expected_dimension
                }
                logger.info(f"Extracted {feature_count} Deep Matrix features")
            except Exception as e:
                logger.warning(f"Deep Matrix extraction error: {e}")
                chart_data["deep_matrix"] = {"feature_status": "error", "error": str(e)}

        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())

        # Generate SVG chart
        svg = None
        try:
            svg = generate_south_indian_svg(chart_data)
        except Exception as e:
            logger.warning(f"SVG generation error: {e}")

        # Store chart in shared session storage for other endpoints (forecast, oracle)
        birth_data = {
            "dob": request.dob,
            "tob": request.tob,
            "pob": pob_str,
            "name": request.name,
            "gender": request.gender,
        }
        # Add dob to chart_data for forecast calculations
        chart_data["dob"] = request.dob
        store_chart_session(session_id, chart_data, birth_data)

        # Build response
        response = {
            "success": True,
            "session_id": session_id,
            "name": request.name,
            "birth_details": {
                "date": request.dob,
                "time": request.tob,
                "place": pob_details,
                "ayanamsha": request.ayanamsha or "lahiri",
                "source_reliability": request.source_reliability or "medium"
            },
            "chart": chart_data,
            "chart_digest": chart_data,
            "svg": svg,
            "computed_at": datetime.now(timezone.utc).isoformat(),
            "modules_used": {
                "enhanced": request.enhanced,
                "shadbala_full": SHADBALA_AVAILABLE,
                "ashtakavarga_full": ASHTAKAVARGA_AVAILABLE,
                "deep_matrix": DEEP_MATRIX_AVAILABLE and request.include_deep_matrix
            }
        }

        logger.info(f"Chart computed successfully for session: {session_id}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chart computation error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to compute chart: {str(e)}")


@router.get("/chart/{session_id}")
async def get_chart(session_id: str):
    """
    Get a previously computed chart by session ID.

    Note: Currently returns a placeholder. In a full implementation,
    this would retrieve from database/cache.
    """
    # TODO: Implement chart retrieval from storage
    raise HTTPException(
        status_code=404,
        detail="Chart not found. Charts are not persisted in this version."
    )


@router.get("/session/{session_id}/state")
async def get_session_state(session_id: str):
    """
    Get session state.

    Note: Currently returns a placeholder. In a full implementation,
    this would retrieve session state from database/cache.
    """
    # Return minimal session state for frontend compatibility
    return {
        "session_id": session_id,
        "state": "active",
        "chart_computed": False,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
