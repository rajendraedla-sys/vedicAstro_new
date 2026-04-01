"""
Horoscope API Routes
====================

REST API endpoints for rule-grounded horoscope analysis and Q&A.
Integrates 1,389 validated astrological rules from classical texts.
"""

from typing import Dict, Optional, List
from datetime import datetime, timezone
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/horoscope", tags=["Horoscope"])


# Request/Response Models
class AskRequest(BaseModel):
    """Request model for horoscope Q&A."""
    chart_digest: Dict = Field(..., description="Chart data with planets, houses, dashas")
    question: str = Field(..., description="User's question about their chart")
    temporal: Optional[str] = Field(None, description="Override temporal context: past, present, future")


class AskResponse(BaseModel):
    """Response model for horoscope Q&A."""
    question: str
    temporal: str
    topic: str
    answer: str
    confidence: float
    rules_count: int
    sources: List[str]
    timestamp: str


class ReportRequest(BaseModel):
    """Request model for full horoscope report."""
    chart_digest: Dict = Field(..., description="Chart data with planets, houses, dashas")
    dob: str = Field(..., description="Date of birth (YYYY-MM-DD)")
    name: str = Field(..., description="Name for the report")


class IntelligentReportRequest(BaseModel):
    """Request model for intelligent, age-aware horoscope report."""
    chart_digest: Dict = Field(..., description="Chart data with planets, houses, dashas")
    dob: str = Field(..., description="Date of birth (YYYY-MM-DD)")
    name: str = Field(..., description="Name for the report")
    gender: Optional[str] = Field(None, description="Gender: 'male' or 'female' (auto-inferred from name if not provided)")
    culture: str = Field("indian", description="Cultural context: 'indian' or 'western'")


class IntelligentReportV2Request(BaseModel):
    """Request model for Intelligent Report V2 with full temporal analysis."""
    chart_digest: Dict = Field(..., description="Chart data with planets, houses, dashas")
    dob: str = Field(..., description="Date of birth (YYYY-MM-DD)")
    name: str = Field(..., description="Native's name for nakshatra-syllable correlation")
    session_id: Optional[str] = Field(None, description="Session ID for retrospective validation tracking")
    gender: Optional[str] = Field(None, description="Gender: 'male' or 'female'")
    culture: str = Field("indian", description="Cultural context: 'indian' or 'western'")

    # Family names for correlation
    father_name: Optional[str] = Field(None, description="Father's name for 9th house correlation")
    mother_name: Optional[str] = Field(None, description="Mother's name for 4th house correlation")
    spouse_name: Optional[str] = Field(None, description="Spouse's name for 7th house correlation")

    # Feature toggles
    include_past_validation: bool = Field(True, description="Include retrospective validation from session")
    include_name_analysis: bool = Field(True, description="Include name-nakshatra correlation analysis")
    include_tattva_health: bool = Field(True, description="Include Tattva/Ayurvedic health analysis")
    include_temporal_sections: bool = Field(True, description="Include Past/Present/Future sections in chapters")

    # Topic selection
    topics: List[str] = Field(
        default=["marriage", "career", "wealth", "health", "children"],
        description="Topics to include in report"
    )

    # Output options
    output_format: str = Field("json", description="Output format: json, markdown")

    model_config = {
        "json_schema_extra": {
            "example": {
                "chart_digest": {
                    "lagna": "Libra",
                    "planets": {
                        "Sun": {"sign": "Cancer", "house": 10, "degree": 15.0},
                        "Moon": {"sign": "Pushya", "house": 10, "degree": 22.0, "nakshatra": "Pushya"}
                    }
                },
                "dob": "1990-07-15",
                "name": "Rahul Sharma",
                "session_id": "session_123",
                "father_name": "Rajesh",
                "include_name_analysis": True,
                "topics": ["marriage", "career"]
            }
        }
    }


class BhavaRequest(BaseModel):
    """Request model for single bhava analysis."""
    chart_digest: Dict = Field(..., description="Chart data")
    house: int = Field(..., ge=1, le=12, description="House number (1-12)")


# Helper functions
def _get_horoscope_engine():
    """Lazy load HoroscopePredictionEngine."""
    try:
        from backend.horoscope_engine import HoroscopePredictionEngine
        return HoroscopePredictionEngine()
    except ImportError as e:
        logger.warning(f"Could not import HoroscopePredictionEngine: {e}")
        return None


def _get_enhanced_engine():
    """Lazy load EnhancedHoroscopeEngine."""
    try:
        from backend.enhanced_horoscope_engine import EnhancedHoroscopeEngine
        return EnhancedHoroscopeEngine()
    except ImportError as e:
        logger.warning(f"Could not import EnhancedHoroscopeEngine: {e}")
        return None


def _get_rule_retriever():
    """Lazy load RuleRetriever."""
    try:
        from backend.rule_retriever import get_rule_retriever
        return get_rule_retriever()
    except ImportError as e:
        logger.warning(f"Could not import RuleRetriever: {e}")
        return None


def _get_question_classifier():
    """Lazy load question classifier."""
    try:
        from backend.question_classifier import classify_question
        return classify_question
    except ImportError as e:
        logger.warning(f"Could not import question_classifier: {e}")
        return None


# API Endpoints
@router.post("/ask", response_model=AskResponse)
async def ask_question(request: AskRequest):
    """
    Answer a user's astrological question using 1,389 validated rules.

    The response includes:
    - Direct answer to the question
    - Confidence score based on rule matching
    - Number of rules applied
    - Classical text sources cited

    Questions are classified by:
    - Temporal context: past, present, or future
    - Topic: career, marriage, wealth, health, etc.
    - Intent: prediction, validation, explanation, timing
    """
    engine = _get_horoscope_engine()

    if not engine:
        # Fallback to simple analysis
        return await _fallback_ask(request)

    try:
        result = engine.answer_question(
            chart_digest=request.chart_digest,
            question=request.question,
            temporal=request.temporal
        )

        return AskResponse(
            question=result.get("question", request.question),
            temporal=result.get("temporal", "future"),
            topic=result.get("topic", "general"),
            answer=result.get("answer", "Unable to generate answer."),
            confidence=result.get("confidence", 0.5),
            rules_count=len(result.get("rules_applied", [])),
            sources=result.get("sources", []),
            timestamp=datetime.now(timezone.utc).isoformat()
        )

    except Exception as e:
        logger.error(f"Error in ask_question: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report")
async def generate_report(request: ReportRequest):
    """
    Generate a comprehensive horoscope report with 20 chapters.

    The report includes:
    - Birth profile and personality analysis
    - 12 bhava predictions (using 8-layer rule system)
    - Active yoga analysis
    - Dasha period summary
    - Timing windows for major events
    - Transit forecast
    """
    engine = _get_horoscope_engine()

    if not engine:
        raise HTTPException(
            status_code=503,
            detail="Horoscope engine not available"
        )

    try:
        report = engine.generate_report(
            chart_digest=request.chart_digest,
            dob=request.dob,
            name=request.name
        )

        # Convert dataclass to dict for JSON response
        return {
            "name": report.name,
            "dob": report.dob,
            "generated_at": report.generated_at,
            "lagna": report.lagna,
            "moon_sign": report.moon_sign,
            "sun_sign": report.sun_sign,
            "nakshatra": report.nakshatra,
            "chapters": [
                {
                    "number": ch.chapter_number,
                    "title": ch.title,
                    "content": ch.narrative,
                    "key_points": ch.key_points,
                    "rules_applied": [r.get("rule_hash", str(r)) if isinstance(r, dict) else str(r) for r in ch.rules_applied],
                    "confidence": ch.confidence,
                    "nature": ch.nature
                }
                for ch in report.chapters
            ],
            "summary": getattr(report, 'summary', '')
        }

    except Exception as e:
        logger.error(f"Error generating report: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report/enhanced")
async def generate_enhanced_report(request: ReportRequest):
    """
    Generate enhanced horoscope report with multi-layer analysis.

    Each chapter includes:
    - CLASSICAL ANALYSIS: BPHS/Phaladeepika citations
    - PLANETARY INFLUENCE: Aspects with sloka notes
    - ML PREDICTION: Score with feature importance
    - SIMILAR CHARTS: Nadi search statistics
    - TIMING: 6-layer timing analysis
    - CONFIDENCE: Breakdown by source
    - COMPARISON: vs generic astrology
    """
    engine = _get_enhanced_engine()

    if not engine:
        # Fallback to standard engine
        engine = _get_horoscope_engine()
        if engine:
            report = engine.generate_report(
                chart_digest=request.chart_digest,
                dob=request.dob,
                name=request.name
            )
            return {
                "name": report.name,
                "dob": report.dob,
                "generated_at": report.generated_at,
                "lagna": report.lagna,
                "format": "standard",
                "chapters": [
                    {
                        "number": ch.chapter_number,
                        "title": ch.title,
                        "content": ch.narrative,
                        "confidence": ch.confidence
                    }
                    for ch in report.chapters
                ]
            }
        raise HTTPException(status_code=503, detail="Horoscope engine not available")

    try:
        report = engine.generate_full_report(
            chart_digest=request.chart_digest,
            dob=request.dob,
            name=request.name
        )
        return report

    except Exception as e:
        logger.error(f"Error generating enhanced report: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report/intelligent")
async def generate_intelligent_report(request: IntelligentReportRequest):
    """
    Generate intelligent, age-aware horoscope report.

    This enhanced report:
    1. Considers the native's age and life stage
    2. Prioritizes relevant topics for their current life phase
    3. Analyzes dasha periods covering key life events
    4. Provides specific timing windows, not just rule citations

    Returns intelligent report with:
    - life_context: Age, gender, life stage, primary concerns
    - dasha_analysis: Current period with MD/AD/PAD breakdown
    - event_timing: Marriage, career, children timing analysis
    - chapters: Prioritized by life stage relevance
    """
    try:
        from backend.horoscope_engine import create_horoscope_engine
    except ImportError:
        try:
            from horoscope_engine import create_horoscope_engine
        except ImportError:
            raise HTTPException(status_code=503, detail="Horoscope engine not available")

    try:
        engine = create_horoscope_engine()
        report = engine.generate_intelligent_report(
            chart_digest=request.chart_digest,
            dob=request.dob,
            name=request.name,
            gender=request.gender,
            culture=request.culture
        )
        return report

    except Exception as e:
        logger.error(f"Error generating intelligent report: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report/intelligent/v2")
async def generate_intelligent_report_v2(request: IntelligentReportV2Request):
    """
    Generate Intelligent Horoscope Report V2 with full temporal analysis.

    This is the most comprehensive report format that includes:

    **TEMPORAL ANALYSIS**
    - Past: What has happened based on past dasha periods
    - Present: Current MD-AD-PAD with dates and active influences
    - Future: Timing recommendations and favorable windows

    **NAME ANALYSIS**
    - Native name correlation with Moon nakshatra syllables
    - Father's name correlation with 9th house nakshatra
    - Mother's name correlation with 4th house nakshatra
    - Spouse name correlation with 7th house nakshatra

    **TATTVA HEALTH**
    - Pancha Tattva (5 elements) balance analysis
    - Tridosha (Vata/Pitta/Kapha) imbalance detection
    - Vulnerable body parts based on afflicted houses
    - Ayurvedic remedial recommendations

    **RETROSPECTIVE VALIDATION**
    - If session_id provided, includes validation summary
    - Shows events validated against dasha periods
    - Displays confidence adjustments from past event matches

    **CHAPTERS**
    Each topic chapter (marriage, career, etc.) contains:
    - MD-AD-PAD context with dates
    - Past section with validated events
    - Present section with current period analysis
    - Future section with timing windows
    - Confidence score with breakdown
    """
    # Try to import required engines
    try:
        from backend.horoscope_engine import create_horoscope_engine
    except ImportError:
        try:
            from horoscope_engine import create_horoscope_engine
        except ImportError:
            raise HTTPException(status_code=503, detail="Horoscope engine not available")

    # Optional imports for enhanced features
    chapter_assembler = None
    name_correlation_engine = None
    tattva_analyzer = None
    retrospective_engine = None

    try:
        from backend.chapter_assembler import ChapterAssembler
        chapter_assembler = ChapterAssembler
    except ImportError:
        logger.warning("ChapterAssembler not available")

    try:
        from backend.name_correlation_engine import NameCorrelationEngine
        name_correlation_engine = NameCorrelationEngine
    except ImportError:
        logger.warning("NameCorrelationEngine not available")

    try:
        from backend.tattva_health_analyzer import TattvaHealthAnalyzer
        tattva_analyzer = TattvaHealthAnalyzer
    except ImportError:
        logger.warning("TattvaHealthAnalyzer not available")

    try:
        from backend.retrospective_validation_engine import RetrospectiveValidationEngine
        retrospective_engine = RetrospectiveValidationEngine
    except ImportError:
        logger.warning("RetrospectiveValidationEngine not available")

    try:
        # Create horoscope engine
        engine = create_horoscope_engine()

        # Generate base intelligent report
        base_report = engine.generate_intelligent_report(
            chart_digest=request.chart_digest,
            dob=request.dob,
            name=request.name,
            gender=request.gender,
            culture=request.culture,
            father_name=request.father_name,
            mother_name=request.mother_name,
            spouse_name=request.spouse_name
        )

        # Build V2 response
        v2_report = {
            "version": "2.0",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "name": request.name,
            "dob": request.dob,
            "session_id": request.session_id,
            "features_enabled": {
                "temporal_sections": request.include_temporal_sections,
                "name_analysis": request.include_name_analysis,
                "tattva_health": request.include_tattva_health,
                "retrospective_validation": request.include_past_validation
            }
        }

        # Copy base report fields
        v2_report["life_context"] = base_report.get("life_context", {})
        v2_report["dasha_analysis"] = base_report.get("dasha_analysis", {})
        v2_report["event_timing"] = base_report.get("event_timing", {})

        # Add name analysis if enabled
        if request.include_name_analysis and base_report.get("name_analysis"):
            v2_report["name_analysis"] = base_report["name_analysis"]
        elif request.include_name_analysis and name_correlation_engine:
            try:
                nce = name_correlation_engine(request.chart_digest, request.culture)
                v2_report["name_analysis"] = {
                    "native": nce.analyze_native_name(request.name),
                    "family": nce.analyze_family_name_correlations(
                        father_name=request.father_name,
                        mother_name=request.mother_name,
                        spouse_name=request.spouse_name
                    ) if any([request.father_name, request.mother_name, request.spouse_name]) else None
                }
            except Exception as e:
                logger.warning(f"Name analysis failed: {e}")
                v2_report["name_analysis"] = {"error": str(e)}

        # Add Tattva health if enabled
        if request.include_tattva_health and base_report.get("tattva_health"):
            v2_report["tattva_health"] = base_report["tattva_health"]
        elif request.include_tattva_health and tattva_analyzer:
            try:
                ta = tattva_analyzer(request.chart_digest)
                v2_report["tattva_health"] = {
                    "element_distribution": ta.calculate_element_distribution(),
                    "dosha_balance": ta.identify_dosha_imbalances(),
                    "health_predictions": ta.get_health_predictions()
                }
            except Exception as e:
                logger.warning(f"Tattva analysis failed: {e}")
                v2_report["tattva_health"] = {"error": str(e)}

        # Add retrospective validation if session provided
        if request.include_past_validation and request.session_id:
            # Check for validation data in session storage
            from api.routes.intelligent_feedback import _retrospective_sessions
            if request.session_id in _retrospective_sessions:
                session = _retrospective_sessions[request.session_id]
                events = session.get("events", [])
                if events:
                    validated = sum(1 for e in events if e.get("match_strength") in ["perfect", "strong"])
                    v2_report["retrospective_validation"] = {
                        "session_id": request.session_id,
                        "total_events": len(events),
                        "validated_events": validated,
                        "events": events[:10],  # Limit to 10 most recent
                        "confidence_adjustment": sum(e.get("confidence_adjustment", 0) for e in events)
                    }
                else:
                    v2_report["retrospective_validation"] = {
                        "session_id": request.session_id,
                        "total_events": 0,
                        "message": "No events validated yet"
                    }
            else:
                v2_report["retrospective_validation"] = {
                    "session_id": request.session_id,
                    "message": "Session not found - submit events via /api/intelligent-feedback/retrospective/event"
                }

        # Build chapters with temporal sections
        # PRIORITY: Use intelligent chapters from ChapterAssembler if available
        chapters = []

        # Check if intelligent chapters are available (from ChapterAssembler)
        intelligent_chapters = base_report.get("intelligent_chapters", [])

        if intelligent_chapters:
            # Use ChapterAssembler output (LLM-powered flowing narratives)
            logger.info(f"Using {len(intelligent_chapters)} intelligent chapters from ChapterAssembler")

            for ch in intelligent_chapters:
                chapter_data = {
                    "number": ch.get("chapter_number", 0),
                    "title": ch.get("title", ""),
                    "topic": ch.get("topic", "general"),
                    "chapter_type": "intelligent_narrative"
                }

                # Add native context from ChapterAssembler
                chapter_data["native_context"] = ch.get("native_context", "")

                # Add dasha context from assembled chapter
                chapter_data["dasha_context"] = {
                    "display": ch.get("current_dasha", ""),
                    "mahadasha": base_report.get("dasha_analysis", {}).get("current_mahadasha"),
                    "antardasha": base_report.get("dasha_analysis", {}).get("current_antardasha"),
                    "pratyantardasha": base_report.get("dasha_analysis", {}).get("current_pratyantardasha"),
                }

                # Add temporal sections from ChapterAssembler (Past/Present/Future)
                sections = ch.get("sections", {})
                if sections:
                    chapter_data["past"] = {
                        "title": sections.get("past", {}).get("header", "What Happened (Past)"),
                        "content": sections.get("past", {}).get("content", "")
                    }
                    chapter_data["present"] = {
                        "title": sections.get("present", {}).get("header", "Current Situation (Present)"),
                        "content": sections.get("present", {}).get("content", "")
                    }
                    chapter_data["future"] = {
                        "title": sections.get("future", {}).get("header", "Timing Recommendation (Future)"),
                        "content": sections.get("future", {}).get("content", "")
                    }

                # Add name analysis if present
                if ch.get("name_analysis"):
                    chapter_data["name_analysis"] = ch["name_analysis"]

                # Add Tattva display for health topics
                if ch.get("tattva_display"):
                    chapter_data["tattva_display"] = ch["tattva_display"]

                # Add confidence from ChapterAssembler
                conf = ch.get("confidence", {})
                chapter_data["confidence"] = conf.get("score", 0.7) if isinstance(conf, dict) else conf
                chapter_data["confidence_factors"] = conf.get("factors", []) if isinstance(conf, dict) else []

                # Add key rules and classical references
                chapter_data["key_rules"] = ch.get("key_rules", [])
                chapter_data["classical_references"] = ch.get("classical_references", [])

                # Add rule synthesis metadata (shows LLM architect approach)
                if ch.get("rule_synthesis"):
                    chapter_data["rule_synthesis"] = ch["rule_synthesis"]

                # Add temporal status and relevance
                chapter_data["temporal_status"] = ch.get("temporal_status", "")
                chapter_data["relevance_score"] = ch.get("relevance_score", 0.5)
                chapter_data["life_stage"] = ch.get("life_stage", "")

                chapters.append(chapter_data)

            v2_report["chapters_source"] = "chapter_assembler"

        else:
            # Fallback to base chapters (manual construction)
            logger.info("Using base chapters (ChapterAssembler not used)")
            base_chapters = base_report.get("chapters", [])

            for ch in base_chapters:
                chapter_data = {
                    "number": ch.get("number") or ch.get("chapter_number"),
                    "title": ch.get("title"),
                    "topic": ch.get("topic", "general"),
                    "chapter_type": "standard"
                }

                # Add MD-AD-PAD context if available
                if base_report.get("dasha_analysis"):
                    dasha = base_report["dasha_analysis"]
                    chapter_data["dasha_context"] = {
                        "mahadasha": dasha.get("current_mahadasha"),
                        "antardasha": dasha.get("current_antardasha"),
                        "pratyantardasha": dasha.get("current_pratyantardasha"),
                        "md_remaining_years": dasha.get("md_remaining_years"),
                        "ad_remaining_days": dasha.get("ad_remaining_days")
                    }

                # Add temporal sections if enabled
                if request.include_temporal_sections:
                    if ch.get("past_section"):
                        chapter_data["past"] = ch["past_section"]
                    if ch.get("present_section"):
                        chapter_data["present"] = ch["present_section"]
                    if ch.get("future_section"):
                        chapter_data["future"] = ch["future_section"]

                    # If temporal sections not in base, add structure
                    if not any(k in chapter_data for k in ["past", "present", "future"]):
                        chapter_data["past"] = {
                            "title": "What Has Happened",
                            "content": ch.get("past_analysis", ch.get("content", "")[:500])
                        }
                        chapter_data["present"] = {
                            "title": "Current Period",
                            "content": ch.get("present_analysis", "Analysis of current dasha influence.")
                        }
                        chapter_data["future"] = {
                            "title": "Timing Recommendations",
                            "content": ch.get("future_analysis", ch.get("timing", "See event timing section."))
                        }

                # Add standard chapter fields
                chapter_data["content"] = ch.get("content") or ch.get("narrative", "")
                chapter_data["key_points"] = ch.get("key_points", [])
                chapter_data["confidence"] = ch.get("confidence", 0.7)
                chapter_data["rules_applied"] = len(ch.get("rules_applied", []))
                chapter_data["nature"] = ch.get("nature", "neutral")

                chapters.append(chapter_data)

            v2_report["chapters_source"] = "base_report"

        v2_report["chapters"] = chapters

        # Add summary
        intelligence_features = base_report.get("intelligence_features", {})
        v2_report["summary"] = {
            "total_chapters": len(chapters),
            "topics_covered": request.topics,
            "overall_confidence": base_report.get("overall_confidence", 0.65),
            "intelligence_features": intelligence_features,
            "sources_used": ["BPHS", "Phaladeepika", "Jataka Parijata", "Nadi Texts"],
            "chapter_assembler_used": intelligence_features.get("chapter_assembler_used", False),
            "intelligent_chapters_enabled": intelligence_features.get("intelligent_chapters_enabled", False),
            "narrative_style": "llm_architect" if intelligent_chapters else "rule_based"
        }

        # Format output
        if request.output_format == "markdown":
            return _format_v2_report_markdown(v2_report)

        return v2_report

    except Exception as e:
        logger.error(f"Error generating intelligent report v2: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


def _format_v2_report_markdown(report: Dict) -> Dict:
    """Format V2 report as markdown."""
    md_lines = []

    # Header
    md_lines.append(f"# Intelligent Horoscope Report V2")
    md_lines.append(f"**Name:** {report.get('name')}")
    md_lines.append(f"**Date of Birth:** {report.get('dob')}")
    md_lines.append(f"**Generated:** {report.get('generated_at')}")
    md_lines.append("")

    # Life Context
    if report.get("life_context"):
        ctx = report["life_context"]
        md_lines.append("## Life Context")
        md_lines.append(f"- **Age:** {ctx.get('age')} years")
        md_lines.append(f"- **Life Stage:** {ctx.get('life_stage')}")
        md_lines.append(f"- **Primary Concerns:** {', '.join(ctx.get('primary_concerns', []))}")
        md_lines.append("")

    # Dasha Analysis
    if report.get("dasha_analysis"):
        dasha = report["dasha_analysis"]
        md_lines.append("## Current Dasha Period")
        md_lines.append(f"- **Mahadasha:** {dasha.get('current_mahadasha')} ({dasha.get('md_remaining_years', 0):.1f} years remaining)")
        md_lines.append(f"- **Antardasha:** {dasha.get('current_antardasha')}")
        md_lines.append(f"- **Pratyantardasha:** {dasha.get('current_pratyantardasha')}")
        md_lines.append("")

    # Name Analysis
    if report.get("name_analysis") and not report["name_analysis"].get("error"):
        md_lines.append("## Name Analysis")
        native = report["name_analysis"].get("native", {})
        if native:
            match_str = "matches" if native.get("matches") else "does not match"
            md_lines.append(f"- **Native Name:** {native.get('name')} {match_str} {native.get('expected_nakshatra', 'nakshatra')}")
        family = report["name_analysis"].get("family")
        if family:
            for relation, data in family.items():
                if data:
                    md_lines.append(f"- **{relation.title()}:** {data.get('name')} - {data.get('match_status', 'Unknown')}")
        md_lines.append("")

    # Tattva Health
    if report.get("tattva_health") and not report["tattva_health"].get("error"):
        md_lines.append("## Tattva Health Analysis")
        tattva = report["tattva_health"]
        if tattva.get("element_distribution"):
            md_lines.append("### Element Balance")
            for elem, val in tattva["element_distribution"].items():
                md_lines.append(f"- {elem}: {val:.1%}")
        if tattva.get("dosha_balance"):
            md_lines.append("### Dosha Balance")
            for dosha, val in tattva["dosha_balance"].items():
                md_lines.append(f"- {dosha}: {val}")
        md_lines.append("")

    # Chapters
    md_lines.append("## Chapters")
    for ch in report.get("chapters", []):
        md_lines.append(f"### {ch.get('number', '')}. {ch.get('title', 'Chapter')}")
        md_lines.append(f"**Confidence:** {ch.get('confidence', 0.7):.0%} | **Nature:** {ch.get('nature', 'neutral')}")
        md_lines.append("")

        # Dasha context
        if ch.get("dasha_context"):
            dc = ch["dasha_context"]
            md_lines.append(f"*Active Period: {dc.get('mahadasha', 'N/A')}-{dc.get('antardasha', 'N/A')}-{dc.get('pratyantardasha', 'N/A')}*")
            md_lines.append("")

        # Temporal sections
        if ch.get("past"):
            md_lines.append(f"**{ch['past'].get('title', 'Past')}**")
            md_lines.append(ch["past"].get("content", ""))
            md_lines.append("")

        if ch.get("present"):
            md_lines.append(f"**{ch['present'].get('title', 'Present')}**")
            md_lines.append(ch["present"].get("content", ""))
            md_lines.append("")

        if ch.get("future"):
            md_lines.append(f"**{ch['future'].get('title', 'Future')}**")
            md_lines.append(ch["future"].get("content", ""))
            md_lines.append("")

        # Main content if no temporal sections
        if not any(ch.get(k) for k in ["past", "present", "future"]):
            md_lines.append(ch.get("content", ""))
            md_lines.append("")

        # Key points
        if ch.get("key_points"):
            md_lines.append("**Key Points:**")
            for point in ch["key_points"]:
                md_lines.append(f"- {point}")
            md_lines.append("")

    return {
        "format": "markdown",
        "content": "\n".join(md_lines),
        "metadata": report.get("summary", {})
    }


@router.post("/bhava/enhanced")
async def analyze_bhava_enhanced(request: BhavaRequest):
    """
    Analyze a single bhava with enhanced multi-layer analysis.

    Returns rich format with:
    - Classical analysis with BPHS references
    - ML prediction with feature breakdown
    - Similar charts with outcome statistics
    - 6-layer timing analysis
    - Confidence breakdown by source
    """
    engine = _get_enhanced_engine()

    if not engine:
        raise HTTPException(status_code=503, detail="Enhanced engine not available")

    try:
        chapter = engine.generate_bhava_chapter(
            chart_digest=request.chart_digest,
            house=request.house
        )

        return {
            "house": request.house,
            "chapter": chapter.to_dict(),
            "rich_format": chapter.format_rich()
        }

    except Exception as e:
        logger.error(f"Error in enhanced bhava analysis: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bhava")
async def analyze_bhava(request: BhavaRequest):
    """
    Analyze a single bhava using the 8-layer rule system.

    Layers:
    1. House lord placement rules
    2. Planets in house rules
    3. Aspect rules
    4. Dignity rules (planet in sign)
    5. Avastha rules (degree-based)
    6. Nadi rules (combinations)
    7. Yoga rules affecting this house
    """
    retriever = _get_rule_retriever()

    if not retriever:
        raise HTTPException(
            status_code=503,
            detail="Rule retriever not available"
        )

    try:
        rules = retriever.get_rules_for_bhava(
            chart_digest=request.chart_digest,
            house=request.house
        )

        # Convert MatchedRule objects to dicts
        def rules_to_dicts(rule_list):
            return [r.to_dict() if hasattr(r, 'to_dict') else str(r) for r in rule_list]

        all_rules = rules.all_rules()

        return {
            "house": request.house,
            "house_lord": rules.house_lord,
            "house_lord_position": rules.house_lord_position,
            "layers": {
                "lord_placement": rules_to_dicts(rules.lord_placement_rules),
                "planets_in_house": rules_to_dicts(rules.planets_in_house_rules),
                "aspect": rules_to_dicts(rules.aspect_rules),
                "dignity": rules_to_dicts(rules.dignity_rules),
                "avastha": rules_to_dicts(rules.avastha_rules),
                "nadi": rules_to_dicts(rules.nadi_rules),
                "yoga": rules_to_dicts(rules.yoga_rules)
            },
            "total_rules": len(all_rules),
            "top_rules": rules_to_dicts(rules.top_rules(5))
        }

    except Exception as e:
        logger.error(f"Error analyzing bhava: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rules/count")
async def get_rules_count():
    """Get the count of loaded astrological rules by category."""
    retriever = _get_rule_retriever()

    if not retriever:
        return {
            "status": "unavailable",
            "message": "Rule retriever not loaded"
        }

    # Count rules by type
    by_type = {k: len(v) for k, v in retriever.rules_by_type.items()}

    return {
        "status": "available",
        "total_rules": len(retriever.all_rules),
        "by_type": by_type
    }


@router.post("/classify")
async def classify_question(question: str):
    """
    Classify a question by temporal context, topic, and intent.

    Returns classification details useful for debugging and understanding
    how questions are routed to appropriate rule sets.
    """
    classifier = _get_question_classifier()

    if not classifier:
        raise HTTPException(
            status_code=503,
            detail="Question classifier not available"
        )

    try:
        result = classifier(question)

        return {
            "question": result.original,
            "temporal": result.temporal.value,
            "topic": result.topic.value,
            "intent": result.intent.value,
            "confidence": result.confidence,
            "keywords_matched": result.keywords_matched
        }

    except Exception as e:
        logger.error(f"Error classifying question: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _fallback_ask(request: AskRequest) -> AskResponse:
    """Fallback answer when horoscope engine is unavailable."""
    chart_digest = request.chart_digest
    question = request.question.lower()

    # Simple topic detection
    topic = "general"
    if any(w in question for w in ["job", "career", "work", "promotion"]):
        topic = "career"
    elif any(w in question for w in ["marriage", "marry", "spouse", "relationship"]):
        topic = "marriage"
    elif any(w in question for w in ["money", "wealth", "finance"]):
        topic = "wealth"
    elif any(w in question for w in ["health", "illness", "body"]):
        topic = "health"

    # Simple temporal detection
    temporal = "future"
    if any(w in question for w in ["did", "was", "happened", "past"]):
        temporal = "past"
    elif any(w in question for w in ["is", "am", "currently", "now"]):
        temporal = "present"

    # Build basic answer
    dasha = chart_digest.get("active_dasha", {})
    maha = dasha.get("maha_dasha", "Saturn")
    antar = dasha.get("antar_dasha", "Mercury")
    lagna = chart_digest.get("lagna", "Aries")

    answer = f"Based on your {lagna} lagna chart with {maha}-{antar} dasha: "

    if topic == "career":
        answer += "Career developments are influenced by the 10th house and its lord. "
    elif topic == "marriage":
        answer += "Marriage timing is seen from the 7th house, Venus, and Jupiter. "
    elif topic == "wealth":
        answer += "Wealth prospects depend on the 2nd and 11th house activation. "
    else:
        answer += "Your query relates to matters governed by specific houses. "

    answer += f"The current {maha}-{antar} period shapes the timing of events."

    return AskResponse(
        question=request.question,
        temporal=temporal,
        topic=topic,
        answer=answer,
        confidence=0.4,
        rules_count=0,
        sources=["Fallback analysis - rule engine unavailable"],
        timestamp=datetime.now(timezone.utc).isoformat()
    )
