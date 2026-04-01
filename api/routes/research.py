"""
Research API Endpoints

Handles research, famous charts, and classical texts API requests.
"""

from typing import List, Optional
from datetime import datetime, timezone
import logging

from fastapi import APIRouter, HTTPException, Query

from ..models import (
    ResearchRequest,
    CompareChartsRequest,
    ClassicalSearchRequest,
    ResearchResultResponse,
    ChartComparisonResponse,
    ClassicalTextResponse
)

# Import backend modules
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.research_integration import ResearchIntegration
from backend.famous_charts import FamousChartsDatabase
from backend.classical_texts import ClassicalTextsKB


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Research"])

# Initialize services
_research_integration: Optional[ResearchIntegration] = None
_famous_charts_db: Optional[FamousChartsDatabase] = None
_classical_kb: Optional[ClassicalTextsKB] = None


def get_research_integration() -> ResearchIntegration:
    """Get or create research integration instance."""
    global _research_integration
    if _research_integration is None:
        _research_integration = ResearchIntegration()
    return _research_integration


def get_famous_charts_db() -> FamousChartsDatabase:
    """Get or create famous charts database instance."""
    global _famous_charts_db
    if _famous_charts_db is None:
        _famous_charts_db = FamousChartsDatabase()
    return _famous_charts_db


def get_classical_kb() -> ClassicalTextsKB:
    """Get or create classical texts KB instance."""
    global _classical_kb
    if _classical_kb is None:
        _classical_kb = ClassicalTextsKB()
    return _classical_kb


def _convert_chart_context(chart_data) -> Optional[dict]:
    """Convert chart data to context dict."""
    if chart_data is None:
        return None

    return {
        "lagna": chart_data.lagna,
        "planets": {
            planet: {
                "sign": pos.sign,
                "house": pos.house,
                "degree": pos.degree,
                "dignity": pos.dignity
            }
            for planet, pos in chart_data.planets.items()
        },
        "yogas": [
            {"name": yoga.name, "strength": yoga.strength}
            for yoga in (chart_data.yogas or [])
        ],
        "nakshatra": chart_data.nakshatra,
        "dasha": chart_data.dasha.current_mahadasha if chart_data.dasha else None
    }


@router.post("/research", response_model=ResearchResultResponse)
async def research_topic(request: ResearchRequest):
    """
    Research a topic using multiple sources.

    Combines classical text references, famous chart patterns,
    and optionally web search results for comprehensive research.
    """
    try:
        integration = get_research_integration()

        # Convert chart context if provided
        chart_context = _convert_chart_context(request.chart_context)

        # Perform research
        result = integration.research_topic(
            topic=request.topic,
            chart_context=chart_context,
            include_web=request.include_web
        )

        return ResearchResultResponse(
            topic=result.topic,
            classical_references=result.classical_references,
            famous_chart_matches=result.famous_chart_matches,
            web_references=result.web_references,
            synthesis=result.synthesis,
            confidence=result.confidence,
            sources_count=result.sources_count
        )

    except Exception as e:
        logger.error(f"Research error: {e}")
        raise HTTPException(status_code=500, detail="Failed to complete research")


@router.post("/research/compare", response_model=List[ChartComparisonResponse])
async def compare_with_famous_charts(request: CompareChartsRequest):
    """
    Compare a chart with famous charts database.

    Returns similarities and relevant outcomes from
    historically verified horoscopes.
    """
    try:
        integration = get_research_integration()

        # Convert chart data
        chart_context = _convert_chart_context(request.chart_data)

        # Get comparisons
        comparisons = integration.compare_with_famous(
            chart_context=chart_context,
            category=request.category
        )

        # Convert to response
        results = []
        for comp in comparisons[:request.max_results]:
            results.append(ChartComparisonResponse(
                famous_chart_id=comp.famous_chart_id,
                famous_chart_name=comp.famous_chart_name,
                category="",  # Would need to look up
                similarities=comp.similarities,
                differences=comp.differences,
                relevant_outcomes=comp.relevant_outcomes,
                relevance_score=comp.relevance_score
            ))

        return results

    except Exception as e:
        logger.error(f"Chart comparison error: {e}")
        raise HTTPException(status_code=500, detail="Failed to compare charts")


@router.get("/famous-charts")
async def list_famous_charts(
    category: Optional[str] = Query(None, description="Filter by category"),
    lagna: Optional[str] = Query(None, description="Filter by lagna sign"),
    limit: int = Query(50, ge=1, le=100, description="Maximum results")
):
    """
    List famous charts in the database.

    Filter by category (scientist, leader, etc.) or lagna sign.
    """
    try:
        db = get_famous_charts_db()

        if category:
            charts = db.get_by_category(category)
        elif lagna:
            charts = db.get_by_lagna(lagna)
        else:
            charts = db.get_all_charts()

        results = []
        for chart in charts[:limit]:
            results.append({
                "id": chart.id,
                "name": chart.name,
                "birth_date": chart.birth_date,
                "birth_place": chart.birth_place,
                "category": chart.category,
                "lagna": chart.chart_data.get("lagna"),
                "nakshatra": chart.chart_data.get("nakshatra"),
                "verified": chart.verified
            })

        return {
            "total": len(results),
            "charts": results
        }

    except Exception as e:
        logger.error(f"Famous charts list error: {e}")
        raise HTTPException(status_code=500, detail="Failed to list famous charts")


@router.get("/famous-charts/{chart_id}")
async def get_famous_chart(chart_id: str):
    """
    Get detailed information about a famous chart.
    """
    try:
        integration = get_research_integration()

        insights = integration.get_famous_chart_insights(chart_id)

        if insights is None:
            raise HTTPException(status_code=404, detail=f"Chart not found: {chart_id}")

        return {
            "success": True,
            "chart": insights
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Famous chart detail error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get chart details")


@router.get("/famous-charts/categories")
async def list_chart_categories():
    """
    List available famous chart categories.
    """
    from backend.famous_charts import CATEGORIES

    return {
        "categories": CATEGORIES
    }


@router.post("/classical-texts/search", response_model=List[ClassicalTextResponse])
async def search_classical_texts(request: ClassicalSearchRequest):
    """
    Search classical Jyotish texts.

    Searches BPHS, Jataka Parijata, and other classical sources
    for relevant references.
    """
    try:
        kb = get_classical_kb()

        results = kb.search_by_keyword(
            keyword=request.query,
            category=request.category
        )

        responses = []
        for item in results[:request.max_results]:
            responses.append(ClassicalTextResponse(
                id=item.get("id", ""),
                name=item.get("name", item.get("planet", "")),
                source=item.get("source", "Classical Text"),
                interpretation=item.get("interpretation", ""),
                keywords=item.get("keywords", [])
            ))

        return responses

    except Exception as e:
        logger.error(f"Classical text search error: {e}")
        raise HTTPException(status_code=500, detail="Failed to search classical texts")


@router.get("/classical-texts/yogas")
async def list_yogas(
    name: Optional[str] = Query(None, description="Filter by yoga name")
):
    """
    List yoga definitions from classical texts.
    """
    try:
        kb = get_classical_kb()

        if name:
            yoga = kb.get_yoga(name)
            if yoga:
                return {"yogas": [yoga]}
            else:
                return {"yogas": []}
        else:
            from backend.classical_texts import YOGA_DEFINITIONS
            return {
                "total": len(YOGA_DEFINITIONS),
                "yogas": YOGA_DEFINITIONS
            }

    except Exception as e:
        logger.error(f"Yoga list error: {e}")
        raise HTTPException(status_code=500, detail="Failed to list yogas")


@router.get("/classical-texts/nakshatras")
async def list_nakshatras(
    name: Optional[str] = Query(None, description="Filter by nakshatra name")
):
    """
    List nakshatra descriptions from classical texts.
    """
    try:
        kb = get_classical_kb()

        if name:
            nakshatra = kb.get_nakshatra(name)
            if nakshatra:
                return {"nakshatras": [nakshatra]}
            else:
                return {"nakshatras": []}
        else:
            from backend.classical_texts import NAKSHATRA_DESCRIPTIONS
            return {
                "total": len(NAKSHATRA_DESCRIPTIONS),
                "nakshatras": NAKSHATRA_DESCRIPTIONS
            }

    except Exception as e:
        logger.error(f"Nakshatra list error: {e}")
        raise HTTPException(status_code=500, detail="Failed to list nakshatras")


@router.get("/classical-texts/dashas/{planet}")
async def get_dasha_interpretation(planet: str):
    """
    Get dasha interpretation for a planet.
    """
    try:
        kb = get_classical_kb()

        dasha = kb.get_dasha_interpretation(planet)

        if dasha is None:
            raise HTTPException(
                status_code=404,
                detail=f"Dasha interpretation not found for: {planet}"
            )

        return {
            "success": True,
            "dasha": dasha
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Dasha interpretation error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get dasha interpretation")
