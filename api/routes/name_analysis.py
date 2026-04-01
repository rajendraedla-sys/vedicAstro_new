"""
Name Analysis API Routes
========================

Exposes the deep name analysis and learning system via REST endpoints.

Features:
- Deep name-chart correlation analysis
- Sanskrit conjunct consonant handling (Praveen -> Ra -> Libra)
- Multi-signifier matching (house lord, karaka, aspects, etc.)
- Learning system that improves over time
- Both dominant and classical phonetic interpretations
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/names", tags=["Name Analysis"])


# =============================================================================
# REQUEST/RESPONSE MODELS
# =============================================================================

class NameAnalysisRequest(BaseModel):
    """Request for analyzing a single name."""
    name: str = Field(..., description="The name to analyze")
    relation: str = Field(
        "native",
        description="Relation: native, father, mother, spouse, child, elder_sibling, younger_sibling"
    )
    chart_data: Optional[Dict] = Field(
        None,
        description="Chart data with planets, lagna, houses. If not provided, returns phonetic analysis only."
    )
    use_conjunct_dominance: bool = Field(
        True,
        description="Use Sanskrit conjunct consonant dominant sound (Pra->Ra). Set False for classical interpretation."
    )


class FamilyNamesRequest(BaseModel):
    """Request for analyzing multiple family member names."""
    family_names: Dict[str, str] = Field(
        ...,
        description="Dict of relation -> name, e.g. {'father': 'Ramesh', 'mother': 'Lakshmi'}"
    )
    chart_data: Dict = Field(..., description="Chart data with planets, lagna, houses")


class NameFeedbackRequest(BaseModel):
    """Request to record feedback about name analysis accuracy."""
    name: str
    relation: str
    confirmed_match: bool = Field(..., description="Did the analysis match reality?")
    indicated_rashi: Optional[str] = Field(None, description="User-indicated correct rashi if different")
    interpretation_used: str = Field("dominant", description="Which interpretation was shown: dominant or classical")
    chart_data: Dict


class PhoneticAnalysisResponse(BaseModel):
    """Phonetic breakdown of a name."""
    name: str
    dominant: Dict[str, Any]
    classical: Dict[str, Any]
    has_conjunct: bool
    conjunct_type: Optional[str]


# =============================================================================
# PHONETIC ANALYSIS ENDPOINTS (No chart required)
# =============================================================================

@router.get("/phonetic/{name}")
async def get_phonetic_analysis(name: str):
    """
    Get phonetic analysis of a name without chart data.

    Returns both dominant-sound (Sanskrit conjunct) and classical interpretations.

    Example:
        GET /names/phonetic/Praveen

        Response:
        {
            "name": "praveen",
            "dominant": {
                "syllable": "ra",
                "nakshatras": ["Chitra"],
                "rashis": ["Libra"],
                "explanation": "Dominant 'R' sound from 'pr' conjunct"
            },
            "classical": {
                "syllable": "pa",
                "nakshatras": ["Uttara Phalguni"],
                "rashis": ["Virgo"],
                "explanation": "Classical interpretation using first consonant"
            },
            "has_conjunct": true,
            "conjunct_type": "pr"
        }
    """
    try:
        from backend.deep_name_analysis import get_all_name_interpretations

        result = get_all_name_interpretations(name)
        # Add name to result for response
        result["name"] = name.strip().lower()
        return result
    except Exception as e:
        logger.error(f"Error in phonetic analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/syllable/{name}")
async def get_syllable(
    name: str,
    use_conjunct_dominance: bool = Query(True, description="Use dominant sound from conjuncts")
):
    """
    Get the Vedic syllable for a name.

    With use_conjunct_dominance=True (default):
        "Praveen" -> "ra" (dominant R sound)

    With use_conjunct_dominance=False:
        "Praveen" -> "pa" (classical P sound)
    """
    try:
        from backend.deep_name_analysis import get_syllable_from_name

        syllable = get_syllable_from_name(name, use_conjunct_dominance)
        return {
            "name": name,
            "syllable": syllable,
            "interpretation": "dominant" if use_conjunct_dominance else "classical"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/nakshatra/{name}")
async def get_nakshatra_for_name(
    name: str,
    use_conjunct_dominance: bool = Query(True)
):
    """Get the nakshatra(s) associated with a name."""
    try:
        from backend.deep_name_analysis import get_nakshatras_for_name, get_rashis_for_name

        nakshatras = get_nakshatras_for_name(name, use_conjunct_dominance)
        rashis = get_rashis_for_name(name, use_conjunct_dominance)

        return {
            "name": name,
            "nakshatras": nakshatras,
            "rashis": rashis,
            "interpretation": "dominant" if use_conjunct_dominance else "classical"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# DEEP ANALYSIS ENDPOINTS (Require chart data)
# =============================================================================

@router.post("/analyze")
async def analyze_name(request: NameAnalysisRequest):
    """
    Perform deep analysis of a name against chart signifiers.

    Checks multiple correlations:
    - Primary house lord's nakshatra
    - House lord's placement sign
    - Natural karaka's nakshatra
    - Planets in the house
    - Secondary karakas
    - Combustion effects

    Returns match scores and interpretation.
    """
    try:
        from backend.deep_name_analysis import (
            get_all_name_interpretations,
            DeepNameAnalyzer
        )

        # Get phonetic analysis
        phonetic = get_all_name_interpretations(request.name)

        # If no chart data, return phonetic only
        if not request.chart_data:
            return {
                "name": request.name,
                "relation": request.relation,
                "phonetic_analysis": phonetic,
                "chart_analysis": None,
                "message": "Provide chart_data for full signifier analysis"
            }

        # Perform deep chart analysis
        analyzer = DeepNameAnalyzer(request.chart_data)
        analysis = analyzer.analyze_name(request.name, request.relation)

        return {
            "name": request.name,
            "relation": request.relation,
            "phonetic_analysis": phonetic,
            "chart_analysis": {
                "extracted_syllable": analysis.extracted_syllable,
                "possible_nakshatras": analysis.possible_nakshatras,
                "possible_rashis": analysis.possible_rashis,
                "total_score": analysis.total_score,
                "matches": [
                    {
                        "signifier_type": m.signifier_type,
                        "planet": m.planet,
                        "nakshatra": m.nakshatra,
                        "rashi": m.rashi,
                        "match_score": m.match_score,
                        "explanation": m.explanation
                    }
                    for m in analysis.matches
                ],
                "primary_match": {
                    "signifier_type": analysis.primary_match.signifier_type,
                    "planet": analysis.primary_match.planet,
                    "match_score": analysis.primary_match.match_score
                } if analysis.primary_match else None,
                "interpretation": analysis.interpretation
            }
        }
    except Exception as e:
        logger.error(f"Error analyzing name: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-family")
async def analyze_family_names(request: FamilyNamesRequest):
    """
    Analyze multiple family member names against chart.

    Example request:
    {
        "family_names": {
            "father": "Ramesh",
            "mother": "Lakshmi",
            "spouse": "Priya"
        },
        "chart_data": {...}
    }
    """
    try:
        from backend.deep_name_analysis import DeepNameAnalyzer

        analyzer = DeepNameAnalyzer(request.chart_data)
        results = analyzer.analyze_family(request.family_names)

        return {
            "family_analysis": {
                relation: {
                    "name": analysis.name,
                    "syllable": analysis.extracted_syllable,
                    "nakshatras": analysis.possible_nakshatras,
                    "rashis": analysis.possible_rashis,
                    "score": analysis.total_score,
                    "match_count": len(analysis.matches),
                    "interpretation": analysis.interpretation
                }
                for relation, analysis in results.items()
            },
            "summary": {
                "total_relations": len(results),
                "strong_matches": sum(1 for a in results.values() if a.total_score >= 0.7),
                "moderate_matches": sum(1 for a in results.values() if 0.4 <= a.total_score < 0.7),
                "weak_matches": sum(1 for a in results.values() if a.total_score < 0.4)
            }
        }
    except Exception as e:
        logger.error(f"Error analyzing family names: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# LEARNING SYSTEM ENDPOINTS
# =============================================================================

@router.post("/analyze-with-learning")
async def analyze_with_learning(request: NameAnalysisRequest):
    """
    Analyze name using both classical rules AND learned patterns.

    The learning system improves over time based on user feedback.
    It tracks which signifier types (house lord, karaka, etc.) work best
    for each relation type.
    """
    try:
        from backend.name_learning_system import LearningNameAnalyzer

        if not request.chart_data:
            raise HTTPException(
                status_code=400,
                detail="chart_data required for learning-enhanced analysis"
            )

        analyzer = LearningNameAnalyzer(request.chart_data)
        result = analyzer.analyze_with_learning(request.name, request.relation)

        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in learning analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/feedback")
async def record_name_feedback(request: NameFeedbackRequest):
    """
    Record user feedback about name analysis accuracy.

    This feedback trains the learning system to improve future predictions.

    Example:
    {
        "name": "Praveen",
        "relation": "native",
        "confirmed_match": true,
        "indicated_rashi": "Libra",  // Optional - if user knows the correct rashi
        "interpretation_used": "dominant",
        "chart_data": {...}
    }
    """
    try:
        from backend.name_learning_system import LearningNameAnalyzer

        analyzer = LearningNameAnalyzer(request.chart_data)
        result = analyzer.record_user_feedback(
            name=request.name,
            relation=request.relation,
            confirmed_match=request.confirmed_match,
            indicated_rashi=request.indicated_rashi,
            interpretation_used=request.interpretation_used
        )

        return result
    except Exception as e:
        logger.error(f"Error recording feedback: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/learning-stats")
async def get_learning_stats():
    """
    Get statistics about the name learning system.

    Returns:
    - Total observations recorded
    - Signifier type effectiveness by relation
    - Conjunct interpretation preferences learned
    """
    try:
        from backend.name_learning_system import NameLearningDatabase

        db = NameLearningDatabase()

        return {
            "total_observations": len(db.observations),
            "learned_mappings_count": len(db.learned_mappings),
            "signifier_weights": db.signifier_weights,
            "top_signifiers_by_relation": {
                relation: db.get_best_signifier_types(relation)[:3]
                for relation in ["native", "father", "mother", "spouse", "child"]
            }
        }
    except Exception as e:
        logger.error(f"Error getting learning stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# CONJUNCT CONSONANT REFERENCE
# =============================================================================

@router.get("/conjuncts")
async def get_conjunct_mappings():
    """
    Get the list of Sanskrit conjunct consonants and their dominant sounds.

    This explains why names like "Praveen" map to Libra (Ra sound)
    instead of Virgo (Pa sound in classical interpretation).
    """
    try:
        from backend.deep_name_analysis import CONJUNCT_DOMINANT_SOUND, CONJUNCT_FIRST_DOMINANT

        return {
            "dominant_sound_conjuncts": {
                conjunct: {
                    "dominant_sound": sound,
                    "example": _get_conjunct_example(conjunct)
                }
                for conjunct, sound in CONJUNCT_DOMINANT_SOUND.items()
            },
            "first_consonant_dominant": list(CONJUNCT_FIRST_DOMINANT),
            "explanation": (
                "In Sanskrit/Hindi naming tradition, certain conjunct consonants "
                "(संयुक्त व्यंजन) have a phonetically dominant second consonant. "
                "For example, in 'Praveen', the 'pr' (प्र) conjunct has dominant "
                "'r' (र) sound, so the name maps to Chitra nakshatra (Libra), "
                "not Uttara Phalguni (Virgo) as classical 'Pa' would suggest."
            )
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _get_conjunct_example(conjunct: str) -> str:
    """Get example name for a conjunct."""
    examples = {
        "pr": "Praveen, Pramod, Priya",
        "kr": "Krishna, Kripa, Kritika",
        "tr": "Trilok, Triveni",
        "dr": "Dravid, Draupadi",
        "br": "Brahma, Brij",
        "gr": "Grishma",
        "shr": "Shri, Shrinivas, Shree",
        "dhr": "Dhruva",
        "shy": "Shyam, Shyamala",
        "dv": "Dwivedi, Dwaraka",
        "sv": "Swami, Swapnil",
    }
    return examples.get(conjunct, "")
