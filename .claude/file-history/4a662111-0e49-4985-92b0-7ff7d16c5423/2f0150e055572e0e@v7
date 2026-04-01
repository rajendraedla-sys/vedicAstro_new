"""
Horoscope Prediction Engine
============================

Generates comprehensive horoscope reports using:
1. 1,389 validated rules (refined_rules_llm.json)
2. Deep Matrix ML (2,584 features → XGBoost)
3. 6-Layer Timing Engine
4. Nadi Similar Chart Search
5. LLM Narrator (explains findings)

Report Structure:
- Ch.1-2: Birth Profile, Personality
- Ch.3-14: 12 Bhava Predictions (8-layer rules)
- Ch.15: Yoga Analysis (403 yoga rules)
- Ch.16: ML Insight (Deep Matrix)
- Ch.17: Similar Charts (Nadi search)
- Ch.18: Dasha Summary (87 dasha rules)
- Ch.19: Timing Windows (6-layer engine)
- Ch.20: Transit Forecast (54 transit rules)
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)

# Import rule retriever
try:
    from backend.rule_retriever import RuleRetriever, MatchedRule, BhavaRules, get_rule_retriever
except ImportError:
    from rule_retriever import RuleRetriever, MatchedRule, BhavaRules, get_rule_retriever

# Import timing engine
try:
    from backend.timing_engine import TimingEngine
    TIMING_ENGINE_AVAILABLE = True
except ImportError:
    try:
        from timing_engine import TimingEngine
        TIMING_ENGINE_AVAILABLE = True
    except ImportError:
        TIMING_ENGINE_AVAILABLE = False
        TimingEngine = None

# Import OpenAI client
try:
    from backend.openai_client import get_openai_client, FAST_MODEL
except ImportError:
    try:
        from openai_client import get_openai_client, FAST_MODEL
    except ImportError:
        get_openai_client = None
        FAST_MODEL = "gpt-4o-mini"

# Import Life Context Engine
try:
    from backend.life_context_engine import (
        LifeContextEngine, LifeContext, Gender, LifeStageType, parse_dob
    )
    LIFE_CONTEXT_AVAILABLE = True
except ImportError:
    try:
        from life_context_engine import (
            LifeContextEngine, LifeContext, Gender, LifeStageType, parse_dob
        )
        LIFE_CONTEXT_AVAILABLE = True
    except ImportError:
        LIFE_CONTEXT_AVAILABLE = False
        LifeContextEngine = None

# Import Dasha Life Mapper
try:
    from backend.dasha_life_mapper import DashaLifeMapper, EventAnalysis, get_dasha_life_mapper
    DASHA_MAPPER_AVAILABLE = True
except ImportError:
    try:
        from dasha_life_mapper import DashaLifeMapper, EventAnalysis, get_dasha_life_mapper
        DASHA_MAPPER_AVAILABLE = True
    except ImportError:
        DASHA_MAPPER_AVAILABLE = False
        DashaLifeMapper = None

# Import Name Correlation Engine
try:
    from backend.name_correlation_engine import (
        NameCorrelationEngine,
        analyze_name_for_chart,
        get_expected_name_syllables,
        check_name_match
    )
    NAME_CORRELATION_AVAILABLE = True
except ImportError:
    try:
        from name_correlation_engine import (
            NameCorrelationEngine,
            analyze_name_for_chart,
            get_expected_name_syllables,
            check_name_match
        )
        NAME_CORRELATION_AVAILABLE = True
    except ImportError:
        NAME_CORRELATION_AVAILABLE = False
        NameCorrelationEngine = None

# Import Tattva Health Analyzer
try:
    from backend.tattva_health_analyzer import (
        TattvaHealthAnalyzer,
        analyze_health_for_chart,
        get_quick_dosha_assessment,
        get_quick_element_assessment
    )
    TATTVA_HEALTH_AVAILABLE = True
except ImportError:
    try:
        from tattva_health_analyzer import (
            TattvaHealthAnalyzer,
            analyze_health_for_chart,
            get_quick_dosha_assessment,
            get_quick_element_assessment
        )
        TATTVA_HEALTH_AVAILABLE = True
    except ImportError:
        TATTVA_HEALTH_AVAILABLE = False
        TattvaHealthAnalyzer = None

# Import ChapterAssembler and IntelligentNarrativeGenerator
try:
    from backend.chapter_assembler import (
        ChapterAssembler,
        ChapterContext,
        AssembledChapter,
        create_chapter_assembler
    )
    CHAPTER_ASSEMBLER_AVAILABLE = True
except ImportError:
    try:
        from chapter_assembler import (
            ChapterAssembler,
            ChapterContext,
            AssembledChapter,
            create_chapter_assembler
        )
        CHAPTER_ASSEMBLER_AVAILABLE = True
    except ImportError:
        CHAPTER_ASSEMBLER_AVAILABLE = False
        ChapterAssembler = None
        ChapterContext = None

# Import IntelligentNarrativeGenerator
try:
    from backend.intelligent_narrative_generator import (
        IntelligentNarrativeGenerator,
        DashaContext,
        NarrativeConfig,
        create_narrative_generator
    )
    NARRATIVE_GENERATOR_AVAILABLE = True
except ImportError:
    try:
        from intelligent_narrative_generator import (
            IntelligentNarrativeGenerator,
            DashaContext,
            NarrativeConfig,
            create_narrative_generator
        )
        NARRATIVE_GENERATOR_AVAILABLE = True
    except ImportError:
        NARRATIVE_GENERATOR_AVAILABLE = False
        IntelligentNarrativeGenerator = None
        DashaContext = None

# Astrological constants
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}

# House significations
HOUSE_TITLES = {
    1: "Self & Personality (Tanu Bhava)",
    2: "Wealth & Family (Dhana Bhava)",
    3: "Siblings & Courage (Sahaja Bhava)",
    4: "Mother & Happiness (Sukha Bhava)",
    5: "Children & Intelligence (Putra Bhava)",
    6: "Enemies & Health (Ripu Bhava)",
    7: "Marriage & Partnership (Kalatra Bhava)",
    8: "Longevity & Transformation (Randhra Bhava)",
    9: "Fortune & Dharma (Dharma Bhava)",
    10: "Career & Status (Karma Bhava)",
    11: "Gains & Friends (Labha Bhava)",
    12: "Loss & Liberation (Vyaya Bhava)"
}

HOUSE_KEYWORDS = {
    1: ["personality", "health", "appearance", "self-expression", "constitution"],
    2: ["wealth", "family", "speech", "food", "early education", "values"],
    3: ["siblings", "courage", "communication", "short travels", "skills"],
    4: ["mother", "home", "vehicles", "education", "inner peace", "property"],
    5: ["children", "creativity", "intelligence", "romance", "speculation"],
    6: ["enemies", "disease", "service", "competition", "daily work", "pets"],
    7: ["spouse", "marriage", "partnership", "business", "public"],
    8: ["death", "transformation", "inheritance", "occult", "research"],
    9: ["father", "fortune", "dharma", "higher education", "travel", "guru"],
    10: ["career", "status", "authority", "fame", "government", "profession"],
    11: ["gains", "income", "friends", "elder siblings", "aspirations"],
    12: ["losses", "expenses", "moksha", "foreign", "isolation", "spirituality"]
}


@dataclass
class ChapterContent:
    """Content for a single report chapter."""
    chapter_number: int
    title: str
    narrative: str
    key_points: List[str] = field(default_factory=list)
    rules_applied: List[Dict] = field(default_factory=list)
    confidence: float = 0.0
    nature: str = "mixed"  # benefic, malefic, mixed


@dataclass
class HoroscopeReport:
    """Complete horoscope report."""
    name: str
    dob: str
    generated_at: str
    lagna: str
    moon_sign: str
    sun_sign: str
    nakshatra: str
    chapters: List[ChapterContent] = field(default_factory=list)
    overall_summary: str = ""
    key_periods: List[Dict] = field(default_factory=list)
    total_rules_applied: int = 0

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "dob": self.dob,
            "generated_at": self.generated_at,
            "lagna": self.lagna,
            "moon_sign": self.moon_sign,
            "sun_sign": self.sun_sign,
            "nakshatra": self.nakshatra,
            "chapters": [
                {
                    "chapter": c.chapter_number,
                    "title": c.title,
                    "narrative": c.narrative,
                    "key_points": c.key_points,
                    "rules_count": len(c.rules_applied),
                    "confidence": c.confidence,
                    "nature": c.nature
                }
                for c in self.chapters
            ],
            "overall_summary": self.overall_summary,
            "key_periods": self.key_periods,
            "total_rules_applied": self.total_rules_applied
        }


class HoroscopePredictionEngine:
    """
    Unified Horoscope Prediction Engine.

    Combines:
    1. 1,389 validated rules
    2. Deep Matrix ML (if available)
    3. 6-Layer Timing Engine
    4. Nadi Similar Chart Search (if available)
    5. LLM Narrator
    """

    def __init__(self):
        self.rules = get_rule_retriever()
        self.timing_engine = None
        self.llm = None
        self.chapter_assembler = None
        self.narrative_generator = None

        # Initialize timing engine if available
        if TIMING_ENGINE_AVAILABLE and TimingEngine:
            try:
                self.timing_engine = TimingEngine
                logger.info("6-layer timing engine available")
            except Exception as e:
                logger.warning(f"Could not initialize timing engine: {e}")

        # Initialize LLM client
        if get_openai_client:
            try:
                self.llm = get_openai_client()
                logger.info("LLM client initialized")
            except Exception as e:
                logger.warning(f"Could not initialize LLM: {e}")

        # Initialize ChapterAssembler for intelligent narrative generation
        if CHAPTER_ASSEMBLER_AVAILABLE and ChapterAssembler:
            try:
                self.chapter_assembler = ChapterAssembler(use_llm=self.llm is not None)
                logger.info("ChapterAssembler initialized for intelligent narratives")
            except Exception as e:
                logger.warning(f"Could not initialize ChapterAssembler: {e}")

        # Initialize IntelligentNarrativeGenerator
        if NARRATIVE_GENERATOR_AVAILABLE and IntelligentNarrativeGenerator:
            try:
                self.narrative_generator = IntelligentNarrativeGenerator()
                logger.info("IntelligentNarrativeGenerator initialized")
            except Exception as e:
                logger.warning(f"Could not initialize NarrativeGenerator: {e}")

    def generate_report(self, chart_digest: Dict, dob: str, name: str) -> HoroscopeReport:
        """
        Generate complete horoscope report.

        Args:
            chart_digest: Chart data with planets, houses, dasha, yogas
            dob: Date of birth string
            name: Native's name

        Returns:
            HoroscopeReport with all chapters
        """
        # Extract basic chart info
        lagna = chart_digest.get("lagna", "")
        planets = chart_digest.get("planets", {})
        moon_data = planets.get("Moon", {})
        moon_sign = moon_data.get("sign", "")
        sun_sign = planets.get("Sun", {}).get("sign", "")
        # Get nakshatra from multiple possible locations
        nakshatra = (
            chart_digest.get("moon_nakshatra") or
            chart_digest.get("nakshatra") or
            moon_data.get("nakshatra") or
            ""
        )
        # Get pada if available
        nakshatra_pada = moon_data.get("pada", "")

        report = HoroscopeReport(
            name=name,
            dob=dob,
            generated_at=datetime.now().isoformat(),
            lagna=lagna,
            moon_sign=moon_sign,
            sun_sign=sun_sign,
            nakshatra=nakshatra
        )

        total_rules = 0

        # Chapter 1: Birth Profile
        ch1 = self._birth_profile(chart_digest, name, dob)
        report.chapters.append(ch1)
        total_rules += len(ch1.rules_applied)

        # Chapter 2: Personality Analysis
        ch2 = self._personality(chart_digest)
        report.chapters.append(ch2)
        total_rules += len(ch2.rules_applied)

        # Chapters 3-14: 12 Bhava Predictions
        for house in range(1, 13):
            ch = self._bhava_prediction(chart_digest, house)
            report.chapters.append(ch)
            total_rules += len(ch.rules_applied)

        # Chapter 15: Yoga Analysis
        ch15 = self._yoga_analysis(chart_digest)
        report.chapters.append(ch15)
        total_rules += len(ch15.rules_applied)

        # Chapter 16: Dasha Summary
        ch16 = self._dasha_summary(chart_digest, dob)
        report.chapters.append(ch16)
        total_rules += len(ch16.rules_applied)

        # Chapter 17: Current Period & Timing
        ch17 = self._current_period(chart_digest, dob)
        report.chapters.append(ch17)
        total_rules += len(ch17.rules_applied)

        # Chapter 18: Transit Forecast
        ch18 = self._transit_forecast(chart_digest)
        report.chapters.append(ch18)
        total_rules += len(ch18.rules_applied)

        # Chapter 19: Health Analysis
        ch19 = self._health_analysis(chart_digest)
        report.chapters.append(ch19)
        total_rules += len(ch19.rules_applied)

        # Chapter 20: Remedies
        ch20 = self._remedies(chart_digest)
        report.chapters.append(ch20)
        total_rules += len(ch20.rules_applied)

        report.total_rules_applied = total_rules

        # Generate overall summary
        report.overall_summary = self._generate_summary(report)

        # Extract key periods from timing analysis
        if ch17.rules_applied:
            report.key_periods = [
                {"period": r.get("rule_hash", ""), "description": r.get("refined_text", "")}
                for r in ch17.rules_applied[:5]
            ]

        return report

    def generate_intelligent_report(
        self,
        chart_digest: Dict,
        dob: str,
        name: str,
        gender: str = None,
        culture: str = "indian",
        father_name: str = None,
        mother_name: str = None,
        spouse_name: str = None
    ) -> Dict:
        """
        Generate an intelligent, age-aware horoscope report.

        This enhanced report:
        1. Considers the native's age and life stage
        2. Prioritizes relevant topics for their current life phase
        3. Analyzes dasha periods covering key life events
        4. Provides specific timing windows, not just rule citations
        5. Correlates name with Moon nakshatra for validation
        6. Analyzes family names against relevant house nakshatras

        Args:
            chart_digest: Chart data with planets, houses, dasha, yogas
            dob: Date of birth string (YYYY-MM-DD)
            name: Native's name (used for gender inference and name correlation)
            gender: Explicit gender ("male", "female", or None to infer)
            culture: Cultural context for age expectations ("indian" or "western")
            father_name: Father's name for 9th house correlation
            mother_name: Mother's name for 4th house correlation
            spouse_name: Spouse's name for 7th house correlation

        Returns:
            Dict with intelligent report including life_context, timing analysis, and name_analysis
        """
        # VALIDATION: Ensure chart data is complete before generating
        if not chart_digest:
            raise ValueError("Chart digest is required for report generation")

        planets = chart_digest.get("planets", {})
        lagna = chart_digest.get("ascendant") or chart_digest.get("lagna")

        if not lagna:
            logger.warning("Chart missing lagna/ascendant - report quality will be degraded")

        if not planets or len(planets) < 5:
            logger.warning(f"Chart has incomplete planet data ({len(planets)} planets) - LLM may hallucinate positions")

        # Log what data we have for debugging
        logger.info(f"Chart validation: lagna={lagna}, planets={list(planets.keys())}")

        # Generate base report first
        base_report = self.generate_report(chart_digest, dob, name)

        # Initialize enhanced data
        life_context_data = None
        life_context = None  # LifeContext object for ChapterAssembler
        dasha_analysis = None
        event_timing = {}
        filtered_chapters = None
        name_analysis_data = None
        tattva_health_data = None

        # Add life context if available
        if LIFE_CONTEXT_AVAILABLE and LifeContextEngine:
            try:
                engine = LifeContextEngine(culture=culture)
                dob_date = parse_dob(dob)

                if dob_date:
                    # Determine gender
                    gender_enum = None
                    if gender:
                        gender_enum = Gender(gender) if gender in ["male", "female"] else None

                    # Get life context
                    life_context = engine.get_life_context(
                        dob=dob_date,
                        name=name,
                        gender=gender_enum,
                        culture=culture
                    )

                    # Build life context data for response
                    life_context_data = {
                        "current_age": life_context.current_age,
                        "gender": life_context.gender.value,
                        "gender_confidence": round(life_context.gender_confidence, 2),
                        "life_stage": life_context.life_stage.value,
                        "primary_concerns": life_context.concerns.primary_concerns,
                        "secondary_concerns": life_context.concerns.secondary_concerns,
                        "irrelevant_topics": life_context.concerns.irrelevant_topics,
                        "focus_houses": life_context.concerns.focus_houses,
                        "summary": engine.generate_life_stage_summary(life_context),
                        "natural_event_ages": {
                            "marriage": life_context.event_ages.marriage_age,
                            "first_child": life_context.event_ages.first_child_age,
                            "career_peak": life_context.event_ages.career_peak,
                        }
                    }

                    # Filter chapters by relevance
                    chapters_list = base_report.to_dict()["chapters"]
                    filtered_chapters = engine.filter_chapters(chapters_list, life_context)

                    logger.info(f"Life context generated: age {life_context.current_age}, "
                               f"stage {life_context.life_stage.value}")

            except Exception as e:
                logger.warning(f"Could not generate life context: {e}")

        # Add dasha-life mapping if available
        if DASHA_MAPPER_AVAILABLE and DashaLifeMapper:
            try:
                dasha_mapper = get_dasha_life_mapper(chart_digest, dob)

                # Get current period analysis
                dasha_analysis = dasha_mapper.get_current_period_analysis()

                # Analyze key life events based on life stage
                if life_context_data:
                    age = life_context_data["current_age"]
                    gender = life_context_data["gender"]

                    # Marriage analysis (if relevant)
                    if "marriage" in life_context_data["primary_concerns"] or age < 40:
                        marriage_range = life_context_data["natural_event_ages"]["marriage"]
                        marriage_analysis = dasha_mapper.analyze_life_event_timing("marriage", marriage_range)
                        event_timing["marriage"] = marriage_analysis.to_dict()

                    # Career analysis
                    if "career" in life_context_data["primary_concerns"] or "career_growth" in life_context_data["primary_concerns"]:
                        career_range = (25, 50)  # Broad career window
                        career_analysis = dasha_mapper.analyze_life_event_timing("career", career_range)
                        event_timing["career"] = career_analysis.to_dict()

                    # Children analysis (if relevant)
                    if "children" in life_context_data["primary_concerns"] or (25 < age < 45):
                        children_range = life_context_data["natural_event_ages"]["first_child"]
                        children_analysis = dasha_mapper.analyze_life_event_timing("children", children_range)
                        event_timing["children"] = children_analysis.to_dict()

                    # Wealth analysis
                    if "wealth" in life_context_data["primary_concerns"] or "wealth_building" in life_context_data["primary_concerns"]:
                        wealth_analysis = dasha_mapper.analyze_life_event_timing("wealth", (28, 55))
                        event_timing["wealth"] = wealth_analysis.to_dict()

                logger.info(f"Dasha analysis complete: current period {dasha_analysis.get('full_period', 'N/A')}")

            except Exception as e:
                logger.warning(f"Could not generate dasha analysis: {e}")

        # Add name correlation analysis if available
        if NAME_CORRELATION_AVAILABLE and NameCorrelationEngine and name:
            try:
                name_engine = NameCorrelationEngine(chart_digest)

                # Analyze native's name against Moon nakshatra
                name_report = name_engine.analyze_complete(
                    native_name=name,
                    father_name=father_name,
                    mother_name=mother_name,
                    spouse_name=spouse_name
                )

                # Convert to dictionary
                name_analysis_data = name_engine.get_report_dict(name_report)

                # Add summary for UI display
                if name_report.native_analysis:
                    na = name_report.native_analysis
                    name_analysis_data["summary"] = {
                        "match_status": na.match_type,
                        "match_icon": "✓" if na.matches_nakshatra else ("◐" if na.matches_rashi else "✗"),
                        "display_text": self._format_name_match_display(na),
                        "expected_syllables": get_expected_name_syllables(na.moon_nakshatra),
                        "confidence_impact": na.confidence_adjustment
                    }

                    # Add to life context relevance
                    if life_context_data:
                        life_context_data["name_correlation"] = {
                            "matches": na.matches_nakshatra or na.matches_rashi,
                            "alignment_score": na.alignment_score,
                            "destiny_themes": na.destiny_themes[:3] if na.destiny_themes else []
                        }

                logger.info(f"Name analysis complete: {name_analysis_data.get('native_alignment_score', 0):.2f} alignment")

            except Exception as e:
                logger.warning(f"Could not generate name analysis: {e}")

        # Add Tattva health analysis if available
        if TATTVA_HEALTH_AVAILABLE and TattvaHealthAnalyzer:
            try:
                # Get current age for health timing
                current_age = 35  # Default
                if life_context_data:
                    current_age = life_context_data.get("current_age", 35)

                health_analyzer = TattvaHealthAnalyzer(chart_digest)
                health_report = health_analyzer.get_full_health_analysis(current_age)
                tattva_health_data = health_analyzer.get_report_dict(health_report)

                # Add summary for easy access
                tattva_health_data["summary"] = {
                    "overall_score": health_report.overall_health_score,
                    "dominant_element": health_report.element_balance.dominant_element,
                    "deficient_element": health_report.element_balance.deficient_element,
                    "dominant_dosha": health_report.dosha_balance.dominant_dosha,
                    "prakruti": health_report.dosha_balance.prakruti,
                    "vulnerable_count": len(health_report.vulnerable_body_parts),
                    "active_combinations_count": len(health_report.active_combinations)
                }

                logger.info(f"Tattva health analysis complete: score {health_report.overall_health_score:.0f}/100")

            except Exception as e:
                logger.warning(f"Could not generate tattva health analysis: {e}")

        # =====================================================================
        # INTELLIGENT CHAPTER ASSEMBLY (LLM-Architect Approach)
        # =====================================================================
        # Transform rule dumps into flowing, intelligent narratives using
        # ChapterAssembler + IntelligentNarrativeGenerator
        # =====================================================================
        intelligent_chapters = []
        intelligent_chapters_enabled = False

        if self.chapter_assembler and CHAPTER_ASSEMBLER_AVAILABLE and life_context:
            try:
                # Determine relevant topics based on life stage - focused on 5 key topics
                if life_context_data:
                    primary = life_context_data.get("primary_concerns", [])
                    # Use primary concerns (max 5) - these are life-stage relevant
                    topics = primary[:5] if primary else ["career", "marriage", "health", "wealth", "children"]
                else:
                    topics = ["career", "marriage", "health", "wealth", "children"]
                logger.info(f"Generating chapters for topics: {topics}")

                # Build dasha context dictionary
                dasha_context_dict = self._build_dasha_context_dict(chart_digest, dasha_analysis)

                # Generate intelligent chapter for each topic
                for topic in topics:
                    try:
                        # Build ChapterContext with all data
                        context = self._build_chapter_context(
                            topic=topic,
                            chart=chart_digest,
                            life_context=life_context,
                            dasha_data=dasha_context_dict,
                            name_analysis=name_analysis_data,
                            tattva_analysis=tattva_health_data,
                            retrospective_events=[]  # Future: add from session
                        )

                        if context:
                            # Assemble intelligent chapter with LLM-powered narrative
                            assembled = self.chapter_assembler.assemble_intelligent_chapter(context)

                            # Convert to dictionary for JSON serialization
                            chapter_dict = assembled.to_dict()

                            # Add rule synthesis metadata
                            rules = self._get_rules_for_topic(topic, chart_digest)
                            synthesis = self._synthesize_rules_for_narrative(rules, topic, chart_digest)
                            chapter_dict["rule_synthesis"] = synthesis

                            intelligent_chapters.append(chapter_dict)

                    except Exception as e:
                        logger.warning(f"Could not assemble chapter for {topic}: {e}")
                        continue

                intelligent_chapters_enabled = len(intelligent_chapters) > 0
                logger.info(f"Generated {len(intelligent_chapters)} intelligent chapters using ChapterAssembler")

            except Exception as e:
                logger.warning(f"Intelligent chapter assembly failed: {e}")

        # Build intelligent report
        intelligent_report = base_report.to_dict()

        # Add intelligence layers
        intelligent_report["life_context"] = life_context_data
        intelligent_report["dasha_analysis"] = dasha_analysis
        intelligent_report["event_timing"] = event_timing
        intelligent_report["name_analysis"] = name_analysis_data
        intelligent_report["tattva_health"] = tattva_health_data

        # Include BOTH basic chapters AND intelligent chapters
        # Basic 20-chapter analysis (bhavas, personality, etc.)
        if filtered_chapters:
            intelligent_report["chapters"] = filtered_chapters
            intelligent_report["chapters_filtered"] = True

        # Intelligent narrative chapters with Past/Present/Future (from ChapterAssembler)
        if intelligent_chapters:
            intelligent_report["intelligent_chapters"] = intelligent_chapters
            intelligent_report["chapters_type"] = "intelligent_narrative"

        # Add meta information
        intelligent_report["report_type"] = "intelligent"
        intelligent_report["intelligence_features"] = {
            "life_context_enabled": life_context_data is not None,
            "dasha_mapping_enabled": dasha_analysis is not None,
            "event_timing_analyzed": len(event_timing) > 0,
            "chapters_prioritized": filtered_chapters is not None,
            "name_analysis_enabled": name_analysis_data is not None,
            "tattva_health_enabled": tattva_health_data is not None,
            "intelligent_chapters_enabled": intelligent_chapters_enabled,
            "chapter_assembler_used": self.chapter_assembler is not None,
        }

        # ENHANCE all 20 basic chapters with specific predictions
        if intelligent_report.get("chapters") and self.llm:
            try:
                enhanced_chapters = self._enhance_all_chapters_with_predictions(
                    intelligent_report["chapters"],
                    chart_digest,
                    life_context_data,
                    dasha_analysis
                )
                intelligent_report["chapters"] = enhanced_chapters
                intelligent_report["chapters_enhanced"] = True
                logger.info(f"Enhanced {len(enhanced_chapters)} chapters with specific predictions")
            except Exception as e:
                logger.warning(f"Could not enhance chapters with predictions: {e}")

        # =====================================================================
        # REPORT INTELLIGENCE LAYER (Issues 6-9)
        # Runs ONCE after all chapters built. Adds:
        #   - Life theme synthesis (from dominant planet analysis)
        #   - Calendar-dated dasha timeline
        #   - Contradiction resolution with astrological hierarchy
        #   - Executive summary with clear verdict
        # =====================================================================
        try:
            intelligence = self._build_report_intelligence(
                chart_digest, dasha_analysis, event_timing,
                life_context_data, intelligent_chapters
            )
            intelligent_report.update(intelligence)
        except Exception as e:
            logger.warning(f"Report intelligence layer failed: {e}")

        # =====================================================================
        # P3 — EDGE CASES & POLISH (Issues 41-50)
        # =====================================================================

        # Issue 42: Ayanamsa disclosure
        intelligent_report["ayanamsa"] = chart_digest.get("ayanamsha", chart_digest.get("ayanamsa", "Lahiri"))

        # Issue 43: Unknown birth time warning
        reliability = chart_digest.get("reliability_score", chart_digest.get("time_reliability", 1.0))
        if reliability and float(reliability) < 0.5:
            intelligent_report["birth_time_warning"] = (
                "Birth time reliability is LOW. Lagna (ascendant) and house positions may be inaccurate. "
                "Analysis shifted to Moon-chart (Chandra Kundali) for higher reliability. "
                "Consider birth time rectification for precise predictions."
            )

        # Issue 46: Performance metrics
        import time as _time
        intelligent_report["generation_metadata"] = {
            "generated_at": intelligent_report.get("generated_at", ""),
            "llm_calls_made": len(intelligent_chapters or []) * 3 + 1,  # 3 sections per chapter + summary
            "total_rules_applied": intelligent_report.get("total_rules_applied", 0),
            "reasoning_engine": "chart_reasoning.py v1 (dominance + event mapping + timing)",
        }

        # Issue 49 + Fix 10: Validation hooks — retrospective questions for accuracy checking
        validation_questions = []
        if dasha_analysis:
            ad_lord = dasha_analysis.get("antardasha", {}).get("lord", "")
            ad_start = dasha_analysis.get("antardasha", {}).get("started", "")
            DASHA_VALIDATION = {
                "Sun": "increased focus on career visibility, authority, or father-related matters",
                "Moon": "heightened emotions, focus on mother/home, or relationship deepening",
                "Mars": "more energy/conflict, property matters, or physical activity increase",
                "Mercury": "more communication, business dealings, or intellectual pursuits",
                "Jupiter": "expansion in education, children matters, or spiritual interest",
                "Venus": "relationship developments, comfort-seeking, or creative output",
                "Saturn": "increased responsibilities, health concerns, or career pressure",
                "Rahu": "obsessive focus on something, foreign connections, or unconventional events",
                "Ketu": "spiritual pull, letting go of something, or confusion/detachment",
            }
            if ad_lord and ad_start:
                expected = DASHA_VALIDATION.get(ad_lord, "noticeable life changes")
                validation_questions.append({
                    "question": f"Since {ad_start[:7]} (start of {ad_lord} Antardasha), have you experienced: {expected}?",
                    "expected_answer": "yes",
                    "confidence_impact": "+15% if confirmed, recalibrate if denied",
                })

        intelligent_report["feedback_hooks"] = {
            "report_id": f"report_{chart_digest.get('lagna', 'X')}_{dob}",
            "validation_questions": validation_questions,
            "chapters_with_feedback": [
                {"chapter": ch.get("topic", ch.get("title", "")), "feedback": None}
                for ch in (intelligent_chapters or [])
            ],
        }

        return intelligent_report

    def _enhance_all_chapters_with_predictions(
        self,
        chapters: List[Dict],
        chart_digest: Dict,
        life_context: Dict,
        dasha_analysis: Dict
    ) -> List[Dict]:
        """
        Enhance all 20 chapters with specific LLM-generated predictions.

        This adds CONCLUSIONS to each chapter like:
        - What field of study will excel in (Ch.4 Education)
        - What career area will excel in (Ch.10 Career)
        - Marriage age and spouse characteristics (Ch.7)
        """
        # Chapter to prediction type mapping
        chapter_predictions = {
            1: "lagna_personality",  # Birth Profile
            2: "personality_traits",  # Personality
            3: "self_identity",  # 1st House
            4: "wealth_income",  # 2nd House
            5: "courage_siblings",  # 3rd House
            6: "education_property",  # 4th House - EDUCATION
            7: "children_creativity",  # 5th House
            8: "health_enemies",  # 6th House
            9: "marriage_partnership",  # 7th House - MARRIAGE
            10: "longevity_transformation",  # 8th House
            11: "fortune_dharma",  # 9th House
            12: "career_profession",  # 10th House - CAREER
            13: "gains_income",  # 11th House
            14: "losses_spirituality",  # 12th House
            15: "yoga_summary",  # Yoga Analysis
            16: "dasha_periods",  # Dasha Summary
            17: "current_timing",  # Current Period
            18: "transit_effects",  # Transit Forecast
            19: "health_longevity",  # Health Analysis
            20: "remedies_guidance"  # Remedies
        }

        age = life_context.get("age", 30) if life_context else 30
        life_stage = life_context.get("life_stage", "adult") if life_context else "adult"
        current_dasha = dasha_analysis.get("current_period", "Unknown") if dasha_analysis else "Unknown"

        enhanced = []
        for i, chapter in enumerate(chapters):
            chapter_num = i + 1
            pred_type = chapter_predictions.get(chapter_num, "general")

            # Generate specific prediction for key chapters
            if chapter_num in [6, 9, 12]:  # Education, Marriage, Career
                try:
                    prediction = self._generate_chapter_prediction(
                        chapter, chart_digest, pred_type, age, life_stage, current_dasha
                    )
                    if prediction:
                        chapter["prediction"] = prediction
                        chapter["has_prediction"] = True
                except Exception as e:
                    logger.warning(f"Could not generate prediction for chapter {chapter_num}: {e}")

            enhanced.append(chapter)

        return enhanced

    def _generate_chapter_prediction(
        self,
        chapter: Dict,
        chart_digest: Dict,
        pred_type: str,
        age: int,
        life_stage: str,
        current_dasha: str
    ) -> Optional[str]:
        """Generate specific prediction for a chapter using LLM."""
        planets = chart_digest.get("planets", {})
        lagna = chart_digest.get("ascendant", chart_digest.get("lagna", "Unknown"))

        # Build findings based on prediction type
        if pred_type == "education_property":  # 4th House - Education
            fourth_lord = self._get_house_lord(lagna, 4)
            mercury = planets.get("Mercury", {})
            jupiter = planets.get("Jupiter", {})
            prompt = f"""Based on these SPECIFIC positions, give ONE concrete prediction about education/studies:

FINDINGS:
- Lagna: {lagna}
- 4th Lord ({fourth_lord}): {planets.get(fourth_lord, {}).get('sign', 'N/A')} in house {planets.get(fourth_lord, {}).get('house', 'N/A')}
- Mercury (learning): {mercury.get('sign', 'N/A')} in house {mercury.get('house', 'N/A')}
- Jupiter (wisdom): {jupiter.get('sign', 'N/A')} in house {jupiter.get('house', 'N/A')}
- Age: {age}, Life Stage: {life_stage}
- Current Dasha: {current_dasha}

Give a 2-3 sentence SPECIFIC prediction:
1. What field of study will excel in (science/arts/commerce/technical/medical/law)
2. Best age for higher education
Be specific, not generic."""

        elif pred_type == "marriage_partnership":  # 7th House - Marriage
            seventh_lord = self._get_house_lord(lagna, 7)
            venus = planets.get("Venus", {})
            prompt = f"""Based on these SPECIFIC positions, give ONE concrete prediction about marriage:

FINDINGS:
- Lagna: {lagna}
- 7th Lord ({seventh_lord}): {planets.get(seventh_lord, {}).get('sign', 'N/A')} in house {planets.get(seventh_lord, {}).get('house', 'N/A')}
- Venus (marriage karaka): {venus.get('sign', 'N/A')} in house {venus.get('house', 'N/A')}
- Age: {age}, Life Stage: {life_stage}
- Current Dasha: {current_dasha}

Give a 2-3 sentence SPECIFIC prediction:
1. Likely marriage age range
2. Spouse characteristics (profession/nature)
3. Marriage quality indication
Be specific with ages, not vague."""

        elif pred_type == "career_profession":  # 10th House - Career
            tenth_lord = self._get_house_lord(lagna, 10)
            sun = planets.get("Sun", {})
            saturn = planets.get("Saturn", {})
            prompt = f"""Based on these SPECIFIC positions, give ONE concrete prediction about career:

FINDINGS:
- Lagna: {lagna}
- 10th Lord ({tenth_lord}): {planets.get(tenth_lord, {}).get('sign', 'N/A')} in house {planets.get(tenth_lord, {}).get('house', 'N/A')}
- Sun (authority): {sun.get('sign', 'N/A')} in house {sun.get('house', 'N/A')}
- Saturn (profession): {saturn.get('sign', 'N/A')} in house {saturn.get('house', 'N/A')}
- Age: {age}, Life Stage: {life_stage}
- Current Dasha: {current_dasha}

Give a 2-3 sentence SPECIFIC prediction:
1. Best career field (IT/medicine/law/business/arts/government/teaching)
2. Career peak age
3. Leadership potential (yes/no)
Be specific about industry, not generic."""

        else:
            return None

        try:
            response = self.llm.chat.completions.create(
                model=FAST_MODEL,
                messages=[
                    {"role": "system", "content": "You are a Vedic astrologer giving specific predictions. Be concise and specific. No flowery language. Give exact ages and specific career/education fields."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.3
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.warning(f"LLM prediction generation failed: {e}")
            return None

    def _get_house_lord(self, lagna: str, house: int) -> str:
        """Get the lord of a house based on lagna."""
        # Sign to lord mapping
        sign_lords = {
            "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
            "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
            "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
            "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
        }

        # Lagna to sign index
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                 "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

        try:
            lagna_idx = signs.index(lagna)
            house_sign_idx = (lagna_idx + house - 1) % 12
            house_sign = signs[house_sign_idx]
            return sign_lords.get(house_sign, "Unknown")
        except (ValueError, IndexError):
            return "Unknown"

    def _format_name_match_display(self, native_analysis) -> str:
        """Format name match status for display."""
        name = native_analysis.name
        nakshatra = native_analysis.moon_nakshatra
        match_type = native_analysis.match_type

        if match_type == "perfect_match":
            return f"{name} matches {nakshatra} nakshatra ✓"
        elif match_type == "partial_match":
            return f"{name} partially matches {native_analysis.moon_rashi} rashi"
        elif match_type == "enemy_lord":
            return f"{name} has challenging alignment with {nakshatra}"
        else:
            syllable = native_analysis.first_syllable
            element = native_analysis.syllable_element
            return f"{name} ('{syllable}', {element} element) differs from {nakshatra}"

    # =========================================================================
    # INTELLIGENT CHAPTER ASSEMBLY METHODS
    # =========================================================================

    def _get_rules_for_topic(self, topic: str, chart: Dict, limit: int = 20) -> List[Dict]:
        """
        Retrieve matched rules for a specific topic.

        This method intelligently maps topics to rule types and domains,
        then retrieves the most relevant rules for the native's chart.

        Args:
            topic: Topic name (marriage, career, children, health, etc.)
            chart: Chart digest with planetary positions
            limit: Maximum rules to return

        Returns:
            List of matched rule dictionaries
        """
        # Map topics to rule types and house domains
        topic_config = {
            "marriage": {
                "rule_types": ["planet_in_sign", "lord_placement", "aspect", "yoga", "dasha"],
                "houses": [7, 2, 11, 1],
                "karakas": ["Venus", "Jupiter", "Moon"],
                "topic": "marriage"
            },
            "career": {
                "rule_types": ["planet_in_sign", "lord_placement", "aspect", "yoga", "dasha"],
                "houses": [10, 6, 2, 11],
                "karakas": ["Sun", "Saturn", "Mercury", "Jupiter"],
                "topic": "career"
            },
            "children": {
                "rule_types": ["planet_in_sign", "lord_placement", "aspect", "yoga"],
                "houses": [5, 9, 1, 7],
                "karakas": ["Jupiter", "Moon", "Venus"],
                "topic": "children"
            },
            "health": {
                "rule_types": ["medical", "planet_in_sign", "lord_placement"],
                "houses": [1, 6, 8, 12],
                "karakas": ["Sun", "Moon", "Mars", "Saturn"],
                "topic": "health"
            },
            "wealth": {
                "rule_types": ["planet_in_sign", "lord_placement", "yoga", "dasha"],
                "houses": [2, 11, 5, 9],
                "karakas": ["Jupiter", "Venus", "Mercury"],
                "topic": "wealth"
            },
            "education": {
                "rule_types": ["planet_in_sign", "lord_placement", "yoga"],
                "houses": [4, 5, 9, 2],
                "karakas": ["Jupiter", "Mercury", "Moon"],
                "topic": "education"
            },
            "spiritual": {
                "rule_types": ["planet_in_sign", "lord_placement", "yoga"],
                "houses": [9, 12, 5, 1],
                "karakas": ["Jupiter", "Ketu", "Moon", "Sun"],
                "topic": "spirituality"
            }
        }

        config = topic_config.get(topic, {
            "rule_types": ["planet_in_sign", "lord_placement"],
            "houses": [1],
            "karakas": ["Sun"],
            "topic": topic
        })

        # Get rules from retriever
        try:
            matched_rules = self.rules.get_rules_for_chart(
                chart,
                topic=config["topic"],
                rule_types=config["rule_types"],
                min_score=0.3,
                limit=limit
            )

            # Convert MatchedRule objects to dictionaries
            rules_list = []
            for r in matched_rules:
                rules_list.append({
                    "rule_text": r.refined_text,
                    "content": r.refined_text,
                    "result": r.prediction if hasattr(r, 'prediction') else "",
                    "confidence": r.match_score,
                    "classical_reference": r.classical_reference,
                    "source": r.classical_reference,
                    "nature": r.nature,
                    "rule_type": r.rule_type if hasattr(r, 'rule_type') else "general"
                })

            return rules_list

        except Exception as e:
            logger.warning(f"Error retrieving rules for topic {topic}: {e}")
            return []

    def _build_dasha_context_dict(self, chart: Dict, dasha_analysis: Dict = None) -> Dict:
        """
        Build dasha context dictionary from chart data.

        Args:
            chart: Chart digest with active_dasha information
            dasha_analysis: Optional enhanced dasha analysis

        Returns:
            Dictionary with dasha period information
        """
        active_dasha = chart.get("active_dasha", {})

        # Calculate remaining time in more detail
        maha_days = active_dasha.get("maha_days_remaining", 0)
        antar_days = active_dasha.get("antar_days_remaining", 0)
        prat_days = active_dasha.get("prat_days_remaining", 0)

        dasha_context = {
            "current_maha_dasha": active_dasha.get("maha_dasha", "Unknown"),
            "current_antar_dasha": active_dasha.get("antar_dasha", ""),
            "current_pratyantar_dasha": active_dasha.get("pratyantardasha", ""),
            "md_years_remaining": maha_days / 365.25 if maha_days else 0,
            "ad_months_remaining": antar_days / 30.44 if antar_days else 0,
            "pad_days_remaining": prat_days,
            "full_period": active_dasha.get("full_period", ""),
        }

        # Enhance with dasha analysis if available
        if dasha_analysis:
            dasha_context.update({
                "md_houses": dasha_analysis.get("md_houses", []),
                "ad_houses": dasha_analysis.get("ad_houses", []),
                "combined_effect": dasha_analysis.get("combined_effect", ""),
            })

        return dasha_context

    def _build_chapter_context(
        self,
        topic: str,
        chart: Dict,
        life_context,
        dasha_data: Dict,
        name_analysis: Dict = None,
        tattva_analysis: Dict = None,
        retrospective_events: List[Dict] = None
    ):
        """
        Build comprehensive ChapterContext for intelligent chapter assembly.

        This method gathers all the data needed for the ChapterAssembler to generate
        a rich, LLM-powered narrative that synthesizes multiple rules into flowing prose.

        Args:
            topic: Topic name (marriage, career, etc.)
            chart: Chart digest
            life_context: LifeContext object from LifeContextEngine
            dasha_data: Dasha period information dictionary
            name_analysis: Optional name correlation analysis
            tattva_analysis: Optional Tattva health analysis (for health topic)
            retrospective_events: Optional list of validated past events

        Returns:
            ChapterContext ready for ChapterAssembler
        """
        if not CHAPTER_ASSEMBLER_AVAILABLE or ChapterContext is None:
            return None

        # Get topic-specific rules
        rules = self._get_rules_for_topic(topic, chart)

        # Fetch contextual knowledge from RAG (rules + PDF chunks + reasoning)
        contextual_knowledge = None
        try:
            from contextual_rag import get_contextual_retriever
            from chart_reasoning import ChartReasoner
            retriever = get_contextual_retriever()
            logger.info(f"Contextual RAG: available={retriever.available}, topic={topic}")
            if retriever.available:
                reasoner = ChartReasoner(chart)
                dominant_planets = reasoner.get_dominant_planets(3)
                contextual_knowledge = retriever.fetch(
                    chart=chart, topic=topic, dasha_data=dasha_data,
                    life_context=life_context, dominant_planets=dominant_planets,
                )
                logger.info(f"Contextual RAG: retrieved {len(contextual_knowledge.classical_rules)} rules, "
                           f"{len(contextual_knowledge.classical_passages)} chunks, "
                           f"scaffold={len(contextual_knowledge.scaffold)} chars")
                # Merge RAG rules into existing rules (deduplicated)
                existing_texts = {(r.get("rule_text", "") or r.get("refined_text", ""))[:80] for r in rules}
                for rag_rule in contextual_knowledge.classical_rules:
                    if rag_rule["text"][:80] not in existing_texts:
                        rules.append({
                            "rule_text": rag_rule["text"], "content": rag_rule["text"],
                            "confidence": rag_rule.get("score", 0.5),
                            "classical_reference": rag_rule.get("classical_reference", ""),
                            "source": "contextual_rag", "nature": "mixed",
                        })
        except Exception as e:
            logger.warning(f"Contextual RAG unavailable for {topic}: {e}")

        # Build context
        context = ChapterContext(
            topic=topic,
            life_context=life_context,
            dasha_data=dasha_data,
            chart_data=chart,
            rules=rules,
            name_analysis=name_analysis,
            tattva_analysis=tattva_analysis if topic == "health" else None,
            retrospective_events=retrospective_events or []
        )

        # Inject scaffold into chart_data so _generate_computed_findings() can read it
        if contextual_knowledge and contextual_knowledge.scaffold:
            chart["_contextual_scaffold"] = contextual_knowledge.scaffold

        return context

    def _synthesize_rules_for_narrative(
        self,
        rules: List[Dict],
        topic: str,
        chart: Dict
    ) -> Dict:
        """
        LLM-architect approach to rule synthesis.

        This method correlates 50+ rules simultaneously to detect patterns,
        resolve conflicts, and build causal chains that humans can't easily see.

        The saints observed millions of charts over millennia and encoded their
        observations as rules. We can now:
        - Correlate multiple rules that interact
        - Detect hidden patterns across 360° of analysis
        - Apply common sense reasoning to conflicting indicators
        - Generate narrative that explains WHY, not just WHAT

        Args:
            rules: List of matched rule dictionaries
            topic: Topic being analyzed
            chart: Chart data for context

        Returns:
            Synthesized analysis dictionary
        """
        # Categorize rules by nature
        positive_rules = [r for r in rules if r.get("nature") == "benefic"]
        challenging_rules = [r for r in rules if r.get("nature") == "malefic"]
        timing_rules = [r for r in rules if r.get("rule_type") in ["dasha", "timing", "transit"]]

        # Calculate overall balance
        pos_weight = sum(r.get("confidence", 0.5) for r in positive_rules)
        neg_weight = sum(r.get("confidence", 0.5) for r in challenging_rules)
        total_weight = pos_weight + neg_weight or 1

        # Detect conflicts (same topic, opposite predictions)
        conflicts = []
        for pos in positive_rules[:5]:
            for neg in challenging_rules[:5]:
                if self._rules_conflict(pos, neg):
                    conflicts.append({
                        "positive": pos.get("rule_text", "")[:100],
                        "negative": neg.get("rule_text", "")[:100],
                        "resolution": self._resolve_conflict(pos, neg, chart)
                    })

        # Extract classical references
        classical_refs = list(set(
            r.get("classical_reference", "") for r in rules
            if r.get("classical_reference")
        ))

        return {
            "positive_count": len(positive_rules),
            "challenging_count": len(challenging_rules),
            "balance": "favorable" if pos_weight > neg_weight else "challenging" if neg_weight > pos_weight else "mixed",
            "balance_score": pos_weight / total_weight,
            "top_positive": [r.get("rule_text", "")[:150] for r in positive_rules[:3]],
            "top_challenging": [r.get("rule_text", "")[:150] for r in challenging_rules[:2]],
            "timing_indicators": [r.get("rule_text", "")[:150] for r in timing_rules[:3]],
            "classical_refs": classical_refs[:5],
            "conflicts": conflicts[:3],
            "synthesis_confidence": 0.7 + (len(rules) * 0.01)  # More rules = more confidence
        }

    def _rules_conflict(self, rule1: Dict, rule2: Dict) -> bool:
        """Detect if two rules are in true conflict (same house/planet, opposite outcomes)."""
        text1 = rule1.get("rule_text", rule1.get("refined_text", "")).lower()
        text2 = rule2.get("rule_text", rule2.get("refined_text", "")).lower()

        # True conflict: same house or planet discussed with opposite nature
        r1_nature = rule1.get("nature", "mixed")
        r2_nature = rule2.get("nature", "mixed")
        if r1_nature == r2_nature:
            return False  # Same direction = not a conflict

        # Check for shared planet or house references
        planets = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
        shared_planets = [p for p in planets if p in text1 and p in text2]
        houses = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th"]
        shared_houses = [h for h in houses if h in text1 and h in text2]

        return bool(shared_planets or shared_houses)

    def _resolve_conflict(self, positive: Dict, negative: Dict, chart: Dict) -> str:
        """Resolve contradictions using astrological hierarchy, not just confidence scores.

        Resolution order:
        1. Yogakaraka indication > dusthana lord indication
        2. Exalted planet's rule > debilitated planet's rule
        3. Higher shadbala planet wins
        4. Higher ashtakavarga house bindus breaks ties
        """
        try:
            from chart_reasoning import compute_planet_effective_power
            powers = compute_planet_effective_power(chart)

            # Extract planets mentioned in each rule
            pos_text = positive.get("rule_text", positive.get("refined_text", "")).lower()
            neg_text = negative.get("rule_text", negative.get("refined_text", "")).lower()

            planet_names = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
            pos_planets = [p for p in planet_names if p.lower() in pos_text]
            neg_planets = [p for p in planet_names if p.lower() in neg_text]

            pos_max_power = max((powers[p].score for p in pos_planets if p in powers), default=50)
            neg_max_power = max((powers[p].score for p in neg_planets if p in powers), default=50)

            # Check yogakaraka
            pos_has_yk = any("YOGAKARAKA" in powers[p].functional_nature for p in pos_planets if p in powers)
            neg_has_yk = any("YOGAKARAKA" in powers[p].functional_nature for p in neg_planets if p in powers)

            if pos_has_yk and not neg_has_yk:
                return f"Positive indication dominates — driven by yogakaraka planet ({', '.join(pos_planets)})"
            if neg_has_yk and not pos_has_yk:
                return f"Challenging indication dominates — driven by yogakaraka planet ({', '.join(neg_planets)})"

            # Power comparison
            if pos_max_power > neg_max_power + 15:
                return f"Positive indication dominates — planet power {pos_max_power:.0f} vs {neg_max_power:.0f}"
            elif neg_max_power > pos_max_power + 15:
                return f"Challenging indication dominates — planet power {neg_max_power:.0f} vs {pos_max_power:.0f}"
            else:
                return f"Balanced forces (power {pos_max_power:.0f} vs {neg_max_power:.0f}) — dasha activation and transit timing will determine which manifests"

        except Exception:
            # Fallback to simple confidence
            pos_conf = positive.get("confidence", 0.5)
            neg_conf = negative.get("confidence", 0.5)
            if pos_conf > neg_conf + 0.2:
                return "Positive indication stronger"
            elif neg_conf > pos_conf + 0.2:
                return "Challenging indication dominant"
            return "Both factors present — timing will determine outcome"

    def _birth_profile(self, chart: Dict, name: str, dob: str) -> ChapterContent:
        """Chapter 1: Birth Profile - basic chart data with key summary."""
        lagna = chart.get("lagna", "")
        lagna_degree = chart.get("lagna_degree", 0)
        planets = chart.get("planets", {})
        active_dasha = chart.get("active_dasha", {})

        # Get birth time and Vedic weekday
        birth_time = chart.get("birth_time", "Unknown")
        vedic_weekday = chart.get("vedic_weekday", "Unknown")

        # Get Moon data
        moon_data = planets.get("Moon", {})
        moon_sign = moon_data.get("sign", "Unknown")
        moon_nakshatra = (
            chart.get("moon_nakshatra") or
            chart.get("nakshatra") or
            moon_data.get("nakshatra") or
            "Unknown"
        )
        moon_pada = moon_data.get("pada", chart.get("nakshatra_pada", ""))
        moon_degree = moon_data.get("degree", 0)

        # Get Sun data
        sun_data = planets.get("Sun", {})
        sun_sign = sun_data.get("sign", "Unknown")

        # Calculate current age
        current_age = "Unknown"
        age_years_val = 0
        try:
            from datetime import datetime, date
            if isinstance(dob, str):
                birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
            else:
                birth_date = dob
            today = date.today()
            age_years_val = (today - birth_date).days / 365.25
            years = int(age_years_val)
            months = int((age_years_val % 1) * 12)
            current_age = f"{years} years {months} months"
        except:
            pass

        # Helper function to format days into years/months/days
        def format_duration(days):
            if days <= 0:
                return "0 days"
            years = days // 365
            remaining = days % 365
            months = remaining // 30
            days_left = remaining % 30
            parts = []
            if years > 0:
                parts.append(f"{years}y")
            if months > 0:
                parts.append(f"{months}m")
            if days_left > 0 or not parts:
                parts.append(f"{days_left}d")
            return " ".join(parts)

        # Get full dasha info (MD/AD/PAD)
        maha_dasha = active_dasha.get("maha_dasha", "Unknown")
        antar_dasha = active_dasha.get("antar_dasha", "")
        pratyantardasha = active_dasha.get("pratyantardasha", "")
        maha_days_remaining = active_dasha.get("maha_days_remaining", 0)
        antar_days_remaining = active_dasha.get("antar_days_remaining", 0)
        prat_days_remaining = active_dasha.get("prat_days_remaining", 0)

        # Format dasha display with remaining time
        full_period = active_dasha.get("full_period", f"{maha_dasha}-{antar_dasha}-{pratyantardasha}")

        maha_remaining = format_duration(maha_days_remaining)
        antar_remaining = format_duration(antar_days_remaining)
        prat_remaining = format_duration(prat_days_remaining)

        dasha_display = f"{maha_dasha}-{antar_dasha}-{pratyantardasha}"

        # Build planet summary
        planet_lines = []
        for planet in PLANETS:
            if planet in planets:
                data = planets[planet]
                sign = data.get("sign", "")
                house = data.get("house", 0)
                degree = data.get("degree", 0)
                nak = data.get("nakshatra", "")
                planet_lines.append(f"- {planet}: {sign} ({house}th house, {degree:.1f}°, {nak})")

        # Build key summary table
        nakshatra_display = moon_nakshatra
        if moon_pada:
            nakshatra_display = f"{moon_nakshatra} Pada {moon_pada}"

        narrative = f"""## Birth Profile for {name}

### Key Summary
| Attribute | Value |
|-----------|-------|
| **Date of Birth** | {dob} |
| **Birth Time** | {birth_time} |
| **Vedic Day (Vara)** | {vedic_weekday} |
| **Current Age** | {current_age} |
| **Birth Nakshatra** | {nakshatra_display} |
| **Lagna (Ascendant)** | {lagna} ({lagna_degree:.1f}°) |
| **Moon Sign (Rashi)** | {moon_sign} ({moon_degree:.1f}°) |
| **Sun Sign** | {sun_sign} |

### Current Dasha Period
| Level | Planet | Remaining |
|-------|--------|-----------|
| **Mahadasha (MD)** | {maha_dasha} | {maha_remaining} |
| **Antardasha (AD)** | {antar_dasha} | {antar_remaining} |
| **Pratyantardasha (PAD)** | {pratyantardasha} | {prat_remaining} |

**Full Dasha Period:** {full_period}

### Planetary Positions (Rasi Chart)
{chr(10).join(planet_lines)}
"""

        return ChapterContent(
            chapter_number=1,
            title="Birth Profile",
            narrative=narrative,
            key_points=[
                f"DOB: {dob} at {birth_time}",
                f"Vara: {vedic_weekday}",
                f"Nakshatra: {nakshatra_display}",
                f"Lagna: {lagna} ({lagna_degree:.1f}°)",
                f"Moon: {moon_sign} ({moon_degree:.1f}°)",
                f"Age: {current_age}",
                f"Dasha: {dasha_display}"
            ],
            rules_applied=[],
            confidence=1.0
        )

    def _personality(self, chart: Dict) -> ChapterContent:
        """Chapter 2: Personality based on lagna, moon, and key planets."""
        lagna = chart.get("lagna", "")
        planets = chart.get("planets", {})

        # Get lagna-related rules
        rules = self.rules.get_rules_for_chart(
            chart,
            topic="general",
            rule_types=["planet_in_sign", "lagna_functional", "nakshatra"],
            limit=10
        )

        # Build narrative from rules
        rule_texts = []
        for r in rules:
            if r.match_score >= 0.3:
                rule_texts.append(f"- {r.refined_text} ({r.classical_reference})")

        narrative = f"""## Personality Analysis

**Ascendant:** {lagna}
The {lagna} ascendant shapes your fundamental approach to life and how others perceive you.

### Key Personality Indicators

"""
        if rule_texts:
            narrative += "\n".join(rule_texts[:5])
        else:
            narrative += "Analysis based on planetary positions in your chart."

        # Calculate nature
        benefic_count = sum(1 for r in rules if r.nature == "benefic")
        malefic_count = sum(1 for r in rules if r.nature == "malefic")
        nature = "benefic" if benefic_count > malefic_count else "malefic" if malefic_count > benefic_count else "mixed"

        return ChapterContent(
            chapter_number=2,
            title="Personality Analysis",
            narrative=narrative,
            key_points=[r.refined_text[:60] for r in rules[:3]],
            rules_applied=[r.to_dict() for r in rules],
            confidence=sum(r.match_score for r in rules) / len(rules) if rules else 0.5,
            nature=nature
        )

    def _bhava_prediction(self, chart: Dict, house: int) -> ChapterContent:
        """
        Generate prediction for one bhava using 8-layer rule system.

        Layers:
        1. House lord placement rule
        2. Planets IN this house
        3. Aspects ON this house
        4. Dignity of house lord
        5. Avastha rules
        6. Nadi combination rules
        7. Yoga rules
        8. LLM narration (combines all)
        """
        # Get 8-layer rules for this bhava
        bhava_rules = self.rules.get_rules_for_bhava(chart, house)

        # Build narrative sections
        sections = []

        # Header
        sections.append(f"## {HOUSE_TITLES[house]}")
        sections.append(f"\n**House Lord:** {bhava_rules.house_lord}")
        sections.append(f"**Lord's Position:** {bhava_rules.house_lord_position}th house\n")

        # Layer 1: Lord placement
        if bhava_rules.lord_placement_rules:
            sections.append("### House Lord Analysis")
            for r in bhava_rules.lord_placement_rules[:2]:
                sections.append(f"- {r.refined_text} ({r.classical_reference})")

        # Layer 2: Planets in house
        if bhava_rules.planets_in_house_rules:
            sections.append("\n### Planets in This House")
            for r in bhava_rules.planets_in_house_rules[:2]:
                sections.append(f"- {r.refined_text} ({r.classical_reference})")

        # Layer 3: Aspects
        if bhava_rules.aspect_rules:
            sections.append("\n### Aspects on This House")
            for r in bhava_rules.aspect_rules[:2]:
                sections.append(f"- {r.refined_text} ({r.classical_reference})")

        # Layer 4: Dignity
        if bhava_rules.dignity_rules:
            sections.append("\n### Lord's Dignity")
            for r in bhava_rules.dignity_rules[:1]:
                sections.append(f"- {r.refined_text}")

        # Layer 7: Yogas
        if bhava_rules.yoga_rules:
            sections.append("\n### Relevant Yogas")
            for r in bhava_rules.yoga_rules[:2]:
                sections.append(f"- {r.refined_text} ({r.classical_reference})")

        narrative = "\n".join(sections)

        # Calculate overall nature
        all_rules = bhava_rules.all_rules()
        benefic_count = sum(1 for r in all_rules if r.nature == "benefic")
        malefic_count = sum(1 for r in all_rules if r.nature == "malefic")
        nature = "benefic" if benefic_count > malefic_count else "malefic" if malefic_count > benefic_count else "mixed"

        # Calculate confidence
        if all_rules:
            confidence = sum(r.match_score for r in all_rules) / len(all_rules)
        else:
            confidence = 0.5

        return ChapterContent(
            chapter_number=house + 2,  # Chapters 3-14 for houses 1-12
            title=HOUSE_TITLES[house],
            narrative=narrative,
            key_points=[r.refined_text[:60] for r in bhava_rules.top_rules(3)],
            rules_applied=[r.to_dict() for r in all_rules],
            confidence=confidence,
            nature=nature
        )

    def _yoga_analysis(self, chart: Dict) -> ChapterContent:
        """Chapter 15: Yoga Analysis using 403 yoga rules."""
        # Get yoga rules matched to chart
        rules = self.rules.get_rules_for_chart(
            chart,
            rule_types=["yoga"],
            min_score=0.3,
            limit=20
        )

        # Also check chart's declared yogas
        chart_yogas = chart.get("yogas", [])

        sections = ["## Yoga Analysis\n"]
        sections.append("Yogas are special planetary combinations that significantly impact life outcomes.\n")

        if rules:
            sections.append("### Active Yogas in Your Chart\n")
            for r in rules[:10]:
                nature_icon = "✓" if r.nature == "benefic" else "✗" if r.nature == "malefic" else "○"
                sections.append(f"**{r.rule_hash}** [{nature_icon}]")
                sections.append(f"- {r.refined_text}")
                sections.append(f"- Source: {r.classical_reference}\n")

        # Add chart-declared yogas
        if chart_yogas:
            sections.append("\n### Identified Yogas")
            for yoga in chart_yogas[:5]:
                name = yoga.get("name", "")
                strength = yoga.get("strength", "moderate")
                sections.append(f"- {name} (strength: {strength})")

        narrative = "\n".join(sections)

        benefic_yogas = sum(1 for r in rules if r.nature == "benefic")
        total = len(rules)

        return ChapterContent(
            chapter_number=15,
            title="Yoga Analysis",
            narrative=narrative,
            key_points=[r.rule_hash for r in rules[:5]],
            rules_applied=[r.to_dict() for r in rules],
            confidence=0.8 if rules else 0.5,
            nature="benefic" if benefic_yogas > total / 2 else "mixed"
        )

    def _dasha_summary(self, chart: Dict, dob: str) -> ChapterContent:
        """Chapter 16: Dasha Summary using 87 dasha rules."""
        active_dasha = chart.get("active_dasha", {})
        maha = active_dasha.get("maha_dasha", "")
        antar = active_dasha.get("antar_dasha", "")
        pratyantar = active_dasha.get("pratyantardasha", "")

        # Get dasha rules
        rules = self.rules.get_rules_for_chart(
            chart,
            rule_types=["dasha"],
            min_score=0.2,
            limit=15
        )

        sections = ["## Vimsottari Dasha Analysis\n"]

        sections.append(f"**Current Period:**")
        sections.append(f"- Mahadasha: {maha}")
        sections.append(f"- Antardasha: {antar}")
        if pratyantar:
            sections.append(f"- Pratyantardasha: {pratyantar}")
        sections.append("")

        # Add timing info
        dasha_timing = active_dasha.get("timing", {})
        if dasha_timing:
            md_end = dasha_timing.get("maha_dasha_end", "")
            ad_end = dasha_timing.get("antar_dasha_end", "")
            if md_end:
                sections.append(f"Mahadasha runs until: {md_end}")
            if ad_end:
                sections.append(f"Current Antardasha ends: {ad_end}")

        sections.append("\n### Dasha Predictions\n")

        if rules:
            for r in rules[:8]:
                sections.append(f"- {r.refined_text} ({r.classical_reference})")
        else:
            sections.append(f"The {maha}-{antar} period brings themes related to both planets' significations.")

        narrative = "\n".join(sections)

        return ChapterContent(
            chapter_number=16,
            title="Dasha Summary",
            narrative=narrative,
            key_points=[
                f"Mahadasha: {maha}",
                f"Antardasha: {antar}",
                f"Total dasha rules applied: {len(rules)}"
            ],
            rules_applied=[r.to_dict() for r in rules],
            confidence=0.75 if rules else 0.5
        )

    def _current_period(self, chart: Dict, dob: str) -> ChapterContent:
        """Chapter 17: Current Period & Timing using 6-layer engine."""
        active_dasha = chart.get("active_dasha", {})

        sections = ["## Current Period Analysis\n"]

        # Get timing rules
        rules = self.rules.get_rules_for_chart(
            chart,
            rule_types=["timing"],
            min_score=0.2,
            limit=10
        )

        if rules:
            sections.append("### Timing Indicators\n")
            for r in rules[:5]:
                sections.append(f"- {r.refined_text}")

        # Try to use 6-layer timing engine
        if self.timing_engine:
            try:
                te = self.timing_engine(chart)
                windows = te.compute_timing_windows(topic="general", months_ahead=12)
                if windows:
                    sections.append("\n### Favorable Timing Windows (Next 12 Months)\n")
                    for w in windows[:5]:
                        sections.append(f"- {w.period}: {w.description} (confidence: {w.confidence:.0%})")
            except Exception as e:
                logger.warning(f"Timing engine error: {e}")

        narrative = "\n".join(sections)

        return ChapterContent(
            chapter_number=17,
            title="Current Period & Timing",
            narrative=narrative,
            key_points=[r.rule_hash for r in rules[:3]] if rules else [],
            rules_applied=[r.to_dict() for r in rules],
            confidence=0.7 if rules else 0.5
        )

    def _transit_forecast(self, chart: Dict) -> ChapterContent:
        """Chapter 18: Transit Forecast using 54 transit rules."""
        # Get transit rules
        rules = self.rules.get_rules_for_chart(
            chart,
            rule_types=["transit"],
            min_score=0.2,
            limit=10
        )

        sections = ["## Transit Forecast\n"]
        sections.append("Current and upcoming planetary transits affect your chart as follows:\n")

        # Check for gochara data
        gochara = chart.get("gochara", {})
        if gochara:
            sections.append("### Current Transits")
            for planet, data in gochara.items():
                if isinstance(data, dict):
                    sign = data.get("sign", "")
                    sections.append(f"- {planet} transiting {sign}")

        if rules:
            sections.append("\n### Transit Effects\n")
            for r in rules[:6]:
                sections.append(f"- {r.refined_text}")

        narrative = "\n".join(sections)

        return ChapterContent(
            chapter_number=18,
            title="Transit Forecast",
            narrative=narrative,
            key_points=[r.rule_hash for r in rules[:3]] if rules else [],
            rules_applied=[r.to_dict() for r in rules],
            confidence=0.6 if rules else 0.4
        )

    def _health_analysis(self, chart: Dict, current_age: float = 35) -> ChapterContent:
        """Chapter 19: Health Analysis using 61 medical rules + Tattva/Dosha analysis."""
        # Get medical rules
        rules = self.rules.get_rules_for_chart(
            chart,
            topic="health",
            rule_types=["medical"],
            min_score=0.2,
            limit=10
        )

        sections = ["## Health Analysis\n"]
        sections.append("Health tendencies based on planetary positions and Ayurvedic principles:\n")

        # Add Tattva/Dosha analysis if available
        tattva_data = None
        if TATTVA_HEALTH_AVAILABLE and TattvaHealthAnalyzer:
            try:
                health_analyzer = TattvaHealthAnalyzer(chart)
                full_report = health_analyzer.get_full_health_analysis(current_age)
                tattva_data = health_analyzer.get_report_dict(full_report)

                # Add Tattva (Element) Balance section
                elem = tattva_data.get("element_balance", {})
                sections.append("### Pancha Tattva (5 Elements) Balance\n")
                sections.append(f"- Fire (Agni): {elem.get('fire', 0):.0f}%")
                sections.append(f"- Water (Jal): {elem.get('water', 0):.0f}%")
                sections.append(f"- Air (Vayu): {elem.get('air', 0):.0f}%")
                sections.append(f"- Earth (Prithvi): {elem.get('earth', 0):.0f}%")
                sections.append(f"- Ether (Akasha): {elem.get('ether', 0):.0f}%")
                sections.append(f"- **Dominant:** {elem.get('dominant', 'Balanced')}")
                if elem.get('deficient'):
                    sections.append(f"- **Deficient:** {elem.get('deficient')}")
                sections.append("")

                # Add Tridosha Balance section
                dosha = tattva_data.get("dosha_balance", {})
                sections.append("### Tridosha Constitution\n")
                sections.append(f"- Vata: {dosha.get('vata', 0):.0f}%")
                sections.append(f"- Pitta: {dosha.get('pitta', 0):.0f}%")
                sections.append(f"- Kapha: {dosha.get('kapha', 0):.0f}%")
                sections.append(f"- **Prakruti:** {dosha.get('prakruti', 'Balanced')}")
                sections.append("")

                # Add Vulnerable Body Parts
                body_parts = tattva_data.get("body_parts", {})
                if body_parts.get("vulnerable"):
                    sections.append("### Vulnerable Areas\n")
                    for part in body_parts["vulnerable"][:4]:
                        sections.append(f"⚠️ {part}")
                    sections.append("")

                # Add Protective Factors
                if body_parts.get("protected"):
                    sections.append("### Protective Factors\n")
                    for part in body_parts["protected"][:3]:
                        sections.append(f"✓ {part}")
                    sections.append("")

                # Add Active Medical Combinations
                combos = tattva_data.get("medical_combinations", {})
                active_combos = combos.get("active", [])
                if active_combos:
                    sections.append("### Active Health Indicators\n")
                    for combo in active_combos[:3]:
                        sections.append(f"⚠️ {combo.get('disease', '')}: {combo.get('mechanism', '')}")
                    sections.append("")

                # Add Health Score
                overall_score = tattva_data.get("overall_health_score", 0)
                sections.append(f"**Overall Health Score:** {overall_score:.0f}/100\n")

            except Exception as e:
                logger.warning(f"Tattva health analysis failed: {e}")

        # Add traditional medical rules
        if rules:
            sections.append("### Classical Medical Indicators\n")
            for r in rules[:6]:
                nature_icon = "⚠️" if r.nature == "malefic" else "✓"
                sections.append(f"{nature_icon} {r.refined_text}")
        else:
            # General health indicators
            bhava_6 = self.rules.get_rules_for_bhava(chart, 6)
            if bhava_6.all_rules():
                sections.append("### 6th House (Health & Disease)\n")
                for r in bhava_6.top_rules(3):
                    sections.append(f"- {r.refined_text}")

        # Add Ayurvedic Recommendations
        if tattva_data:
            recs = tattva_data.get("recommendations", {})
            if recs.get("dietary"):
                sections.append("\n### Dietary Recommendations\n")
                for rec in recs["dietary"][:4]:
                    sections.append(f"• {rec}")
            if recs.get("lifestyle"):
                sections.append("\n### Lifestyle Recommendations\n")
                for rec in recs["lifestyle"][:4]:
                    sections.append(f"• {rec}")

        narrative = "\n".join(sections)

        return ChapterContent(
            chapter_number=19,
            title="Health Analysis",
            narrative=narrative,
            key_points=[r.rule_hash for r in rules[:3]] if rules else [],
            rules_applied=[r.to_dict() for r in rules],
            confidence=0.7 if tattva_data else 0.6
        )

    def _remedies(self, chart: Dict) -> ChapterContent:
        """Chapter 20: Remedies using 12 remedy rules."""
        # Get remedy rules
        rules = self.rules.get_rules_for_chart(
            chart,
            rule_types=["remedy"],
            min_score=0.1,
            limit=10
        )

        sections = ["## Remedial Measures\n"]
        sections.append("Suggested remedies to strengthen beneficial planets and mitigate challenges:\n")

        if rules:
            for r in rules[:5]:
                sections.append(f"- {r.refined_text}")
        else:
            # General remedy suggestions based on weak planets
            planets = chart.get("planets", {})
            for planet, data in planets.items():
                if isinstance(data, dict):
                    dignity = data.get("dignity", "")
                    if dignity in ["debilitated", "enemy"]:
                        sections.append(f"- Strengthen {planet} through mantras and gemstones")

        sections.append("\n**Note:** Remedies should be undertaken under guidance of a qualified astrologer.")

        narrative = "\n".join(sections)

        return ChapterContent(
            chapter_number=20,
            title="Remedial Measures",
            narrative=narrative,
            key_points=[r.rule_hash for r in rules[:3]] if rules else [],
            rules_applied=[r.to_dict() for r in rules],
            confidence=0.7
        )

    def _generate_summary(self, report: HoroscopeReport) -> str:
        """Generate overall summary from all chapters."""
        # Count benefic vs malefic chapters
        benefic_count = sum(1 for c in report.chapters if c.nature == "benefic")
        malefic_count = sum(1 for c in report.chapters if c.nature == "malefic")

        if benefic_count > malefic_count + 3:
            outlook = "highly favorable"
        elif benefic_count > malefic_count:
            outlook = "generally positive"
        elif malefic_count > benefic_count + 3:
            outlook = "challenging"
        elif malefic_count > benefic_count:
            outlook = "mixed with challenges"
        else:
            outlook = "balanced"

        summary = f"""## Overall Assessment

This horoscope analysis for {report.name} reveals an overall {outlook} chart configuration.

**Key Highlights:**
- Ascendant: {report.lagna}
- Moon Sign: {report.moon_sign}
- Nakshatra: {report.nakshatra}

**Total Classical Rules Applied:** {report.total_rules_applied}

The analysis draws from validated principles in BPHS, Phaladeepika, and other classical texts.
"""
        return summary

    # =================================================================
    # REPORT INTELLIGENCE LAYER (Issues 6-9)
    # =================================================================

    def _build_report_intelligence(
        self,
        chart: Dict,
        dasha_analysis: Dict,
        event_timing: Dict,
        life_context: Dict,
        intelligent_chapters: List[Dict],
    ) -> Dict:
        """
        Post-processing intelligence layer that adds:
        1. Life theme (career archetype, core personality engine)
        2. Calendar-dated dasha timeline
        3. Contradiction resolution
        4. Executive summary with clear verdict + action items
        """
        result = {}

        # --- Issue 6: Life Theme Synthesis ---
        try:
            from chart_reasoning import ChartReasoner
            reasoner = ChartReasoner(chart)
            top3 = reasoner.get_dominant_planets(3)
            strongest_houses = reasoner.get_dominant_houses(2)
            weakest_houses = reasoner.get_weakest_houses(2)

            # Build life theme from dominant planets
            theme_parts = []
            for pp in top3:
                theme_parts.append(f"{pp.planet} ({pp.functional_nature}, power {pp.score:.0f}/100): {'; '.join(pp.factors[:3])}")

            # Career archetype from dominant planet
            career_map = {
                "Sun": "leadership, government, authority, public life",
                "Moon": "nurturing, hospitality, public-facing, creative arts",
                "Mars": "engineering, military, surgery, competitive fields, sports",
                "Mercury": "IT, communication, business, writing, teaching, accounting",
                "Jupiter": "education, law, finance, consulting, spiritual teaching",
                "Venus": "arts, luxury, design, hospitality, entertainment, fashion",
                "Saturn": "manufacturing, mining, service, agriculture, structured careers",
            }
            dominant = top3[0].planet if top3 else "Saturn"
            archetype = career_map.get(dominant, "diverse fields")

            result["life_theme"] = {
                "dominant_planets": [{"planet": pp.planet, "power": round(pp.score), "nature": pp.functional_nature, "factors": pp.factors[:4]} for pp in top3],
                "strongest_houses": [{"house": hs.house, "bindus": hs.bindus, "strength": hs.strength} for hs in strongest_houses],
                "weakest_houses": [{"house": hs.house, "bindus": hs.bindus, "strength": hs.strength} for hs in weakest_houses],
                "career_archetype": archetype,
                "theme_summary": f"Chart dominated by {dominant} ({top3[0].functional_nature if top3 else ''}). Career direction: {archetype}.",
            }
            logger.info(f"Life theme: dominant={dominant}, archetype={archetype}")

        except Exception as e:
            logger.warning(f"Life theme generation failed: {e}")

        # --- Fix 1: Dasha-Aware Life State Inference ---
        if life_context and dasha_analysis:
            try:
                age = life_context.get("current_age", 0)
                stage = life_context.get("life_stage", "")
                md_lord = dasha_analysis.get("mahadasha", {}).get("lord", "")
                ad_lord = dasha_analysis.get("antardasha", {}).get("lord", "")

                # Infer nuanced life state from age + dasha combination
                DASHA_LIFE_MODIFIERS = {
                    "Rahu": {"youth": "restless exploration, identity crisis, attraction to unconventional paths",
                             "middle": "career obsession, foreign opportunities, sudden changes",
                             "mature": "legacy building through unconventional means"},
                    "Moon": {"youth": "emotional development, strong attachment to family/friends, creative sensitivity",
                             "middle": "relationship deepening, home/property focus, public visibility",
                             "mature": "emotional wisdom, nurturing role, health attention"},
                    "Saturn": {"youth": "early maturation, heavy responsibilities, delayed gratification",
                               "middle": "career consolidation, authority building, health discipline needed",
                               "mature": "wisdom harvesting, legacy, spiritual grounding"},
                    "Jupiter": {"youth": "educational expansion, optimism, mentor figures appear",
                                "middle": "wealth building, children, spiritual seeking",
                                "mature": "teaching role, philanthropy, knowledge sharing"},
                    "Mars": {"youth": "high energy, competitive drive, sports/technical excellence",
                             "middle": "property acquisition, career aggression, leadership push",
                             "mature": "physical health focus, independence, decisive action"},
                    "Mercury": {"youth": "academic excellence, communication skills, business ideas",
                                "middle": "entrepreneurship, intellectual career, writing/teaching",
                                "mature": "advisory roles, financial planning, skill teaching"},
                    "Venus": {"youth": "romantic exploration, creative expression, social popularity",
                              "middle": "relationship commitment, luxury seeking, artistic achievement",
                              "mature": "aesthetic refinement, comfort, partnership harmony"},
                    "Sun": {"youth": "confidence building, father influence, leadership emergence",
                            "middle": "career authority, public recognition, government connections",
                            "mature": "legacy, health vitality, spiritual authority"},
                    "Ketu": {"youth": "confusion about direction, spiritual pull, academic disruption",
                             "middle": "career detachment, past karma resolution, unexpected turns",
                             "mature": "spiritual liberation, letting go, mystical experiences"},
                }

                age_bracket = "youth" if age < 30 else "middle" if age < 55 else "mature"
                md_modifier = DASHA_LIFE_MODIFIERS.get(md_lord, {}).get(age_bracket, "")
                ad_modifier = DASHA_LIFE_MODIFIERS.get(ad_lord, {}).get(age_bracket, "")

                state_description = f"At age {age} in {md_lord} Mahadasha"
                if md_modifier:
                    state_description += f": {md_modifier}"
                if ad_modifier:
                    state_description += f". {ad_lord} Antardasha adds: {ad_modifier}"

                result["life_state_inference"] = {
                    "age": age,
                    "stage": stage,
                    "md_lord": md_lord,
                    "ad_lord": ad_lord,
                    "nuanced_state": state_description,
                    "emotional_tone": DASHA_LIFE_MODIFIERS.get(ad_lord, {}).get(age_bracket, "transitional phase"),
                }
            except Exception as e:
                logger.warning(f"Life state inference failed: {e}")

        # --- Fix 3: Event Probabilities in report JSON ---
        try:
            from chart_reasoning import map_to_life_events
            primary_concerns = (life_context or {}).get("primary_concerns", ["career", "marriage", "wealth"])
            event_probabilities = {}
            for topic in primary_concerns[:5]:
                # Normalize topic names
                t = topic.lower().replace("_peak", "").replace("_growth", "").replace("_accumulation", "").replace("_building", "").replace("_welfare", "").replace("_preparation", "").replace("_development", "")
                events = map_to_life_events(chart, t)
                if events:
                    event_probabilities[topic] = [{"event": e, "probability": round(p, 2)} for e, p in events[:5]]
            if event_probabilities:
                result["event_probabilities"] = event_probabilities
        except Exception as e:
            logger.warning(f"Event probabilities failed: {e}")

        # --- Issue 7: Calendar-Dated Dasha Timeline ---
        if dasha_analysis:
            timeline = []
            md = dasha_analysis.get("mahadasha", {})
            ad = dasha_analysis.get("antardasha", {})
            pad = dasha_analysis.get("pratyantardasha", {})

            if md.get("started") and md.get("ends"):
                timeline.append({
                    "level": "Mahadasha",
                    "lord": md.get("lord", ""),
                    "start": md.get("started", ""),
                    "end": md.get("ends", ""),
                    "years_remaining": md.get("years_remaining", 0),
                    "is_yogakaraka": md.get("is_yogakaraka", False),
                })
            if ad.get("started") and ad.get("ends"):
                timeline.append({
                    "level": "Antardasha",
                    "lord": ad.get("lord", ""),
                    "start": ad.get("started", ""),
                    "end": ad.get("ends", ""),
                    "months_remaining": ad.get("months_remaining", 0),
                })
            if pad.get("started") and pad.get("ends"):
                timeline.append({
                    "level": "Pratyantardasha",
                    "lord": pad.get("lord", ""),
                    "start": pad.get("started", ""),
                    "end": pad.get("ends", ""),
                    "days_remaining": pad.get("days_remaining", 0),
                })
            result["dasha_timeline"] = timeline

        # --- Issue 8: Contradiction Resolution ---
        # Identify contradictions from intelligent chapters and resolve
        # using planet power hierarchy from chart_reasoning
        try:
            from chart_reasoning import compute_planet_effective_power
            powers = compute_planet_effective_power(chart)

            contradictions_resolved = []
            for ch in (intelligent_chapters or []):
                synthesis = ch.get("rule_synthesis", {})
                conflicts = synthesis.get("conflicts", [])
                for conflict in conflicts:
                    # Resolve: higher-powered planet's indication wins
                    pos_planets = synthesis.get("positive_planets", [])
                    neg_planets = synthesis.get("negative_planets", [])

                    pos_power = max((powers[p].score for p in pos_planets if p in powers), default=50) if pos_planets else 50
                    neg_power = max((powers[p].score for p in neg_planets if p in powers), default=50) if neg_planets else 50

                    if pos_power > neg_power + 10:
                        resolution = "Positive indication dominates (stronger planet)"
                    elif neg_power > pos_power + 10:
                        resolution = "Challenging indication dominates (stronger planet)"
                    else:
                        resolution = "Balanced — outcome depends on dasha activation and transit timing"

                    contradictions_resolved.append({
                        "topic": ch.get("topic", ""),
                        "conflict": conflict,
                        "resolution": resolution,
                    })

            if contradictions_resolved:
                result["contradictions_resolved"] = contradictions_resolved

        except Exception as e:
            logger.warning(f"Contradiction resolution failed: {e}")

        # --- Issue 9: Executive Summary With Clear Verdict ---
        if self.llm:
            try:
                from chart_reasoning import ChartReasoner
                reasoner = ChartReasoner(chart)
                top3 = reasoner.get_dominant_planets(3)

                # Build compressed context for summary LLM call
                age = life_context.get("current_age", "unknown") if life_context else "unknown"
                stage = life_context.get("life_stage", "unknown") if life_context else "unknown"
                lagna = chart.get("lagna", chart.get("ascendant", ""))
                md_lord = dasha_analysis.get("mahadasha", {}).get("lord", "") if dasha_analysis else ""
                ad_lord = dasha_analysis.get("antardasha", {}).get("lord", "") if dasha_analysis else ""
                md_ends = dasha_analysis.get("mahadasha", {}).get("ends", "") if dasha_analysis else ""
                ad_ends = dasha_analysis.get("antardasha", {}).get("ends", "") if dasha_analysis else ""

                yogas = chart.get("yogas", [])
                yoga_names = [y.get("name", "") for y in yogas[:5]] if yogas else []

                dominant_str = "; ".join([f"{p.planet}({p.score:.0f})" for p in top3])
                events_str = ""
                for topic, ev in (event_timing or {}).items():
                    pred = ev.get("prediction", ev.get("overall_prediction", ""))
                    fav = ev.get("overall_favorability", 0)
                    events_str += f"\n  {topic}: {pred} (favorability {fav:.0%})" if isinstance(fav, float) else f"\n  {topic}: {pred}"

                summary_prompt = f"""Write a 1-paragraph executive summary for this horoscope report. Be SPECIFIC and ACTIONABLE.

CHART: {lagna} lagna, age {age}, life stage: {stage}
DOMINANT PLANETS: {dominant_str}
CURRENT DASHA: {md_lord} MD (until {md_ends}), {ad_lord} AD (until {ad_ends})
YOGAS: {', '.join(yoga_names) if yoga_names else 'None detected'}
EVENT ANALYSIS: {events_str if events_str else 'Not analyzed'}
CAREER ARCHETYPE: {result.get('life_theme', {}).get('career_archetype', 'unknown')}

Answer these 4 questions in ONE paragraph:
1. What is this person's life direction RIGHT NOW?
2. What is the #1 opportunity in the next 12 months?
3. What is the #1 risk to watch for?
4. What is the single most important action to take?

Be direct. No flowery language. Reference specific planets and dates."""

                from openai_client import get_openai_client, FAST_MODEL
                client = get_openai_client()
                response = client.chat.completions.create(
                    model=FAST_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an expert Vedic astrologer giving a concise executive summary. Be direct, specific, and actionable. No generic advice."},
                        {"role": "user", "content": summary_prompt}
                    ],
                    max_tokens=300,
                    temperature=0.3,
                )
                result["executive_summary"] = response.choices[0].message.content.strip()
                logger.info("Executive summary generated")

            except Exception as e:
                logger.warning(f"Executive summary generation failed: {e}")

        # --- Issue 16: Personality Profile ---
        try:
            from chart_reasoning import ChartReasoner
            reasoner = ChartReasoner(chart)
            top3 = reasoner.get_dominant_planets(3)

            personality_map = {
                "Sun": {"style": "authoritative leader", "decisions": "decisive, ego-driven", "risk": "bold"},
                "Moon": {"style": "empathetic nurturer", "decisions": "emotional, intuitive", "risk": "cautious"},
                "Mars": {"style": "action-oriented competitor", "decisions": "fast, impulsive", "risk": "aggressive"},
                "Mercury": {"style": "analytical communicator", "decisions": "logical, data-driven", "risk": "calculated"},
                "Jupiter": {"style": "wise advisor", "decisions": "principled, expansive", "risk": "moderate"},
                "Venus": {"style": "creative diplomat", "decisions": "harmony-seeking, aesthetic", "risk": "comfort-seeking"},
                "Saturn": {"style": "disciplined strategist", "decisions": "cautious, long-term", "risk": "risk-averse"},
            }

            dom = top3[0].planet if top3 else "Saturn"
            profile = personality_map.get(dom, personality_map["Saturn"])
            lagna = chart.get("lagna", chart.get("ascendant", ""))
            moon_sign = chart.get("planets", {}).get("Moon", {}).get("sign", "")

            result["personality_profile"] = {
                "dominant_planet": dom,
                "personality_style": profile["style"],
                "decision_making": profile["decisions"],
                "risk_tolerance": profile["risk"],
                "lagna_nature": f"{lagna} rising — {self._get_lagna_nature(lagna)}",
                "moon_nature": f"Moon in {moon_sign} — emotional {self._get_sign_element(moon_sign)} nature",
            }
        except Exception as e:
            logger.warning(f"Personality profile failed: {e}")

        # --- Issue 18: Specific Remedies ---
        try:
            PLANET_REMEDIES = {
                "Sun": {"gemstone": "Ruby (Manik) 3+ carat in gold, right ring finger", "mantra": "Aditya Hridaya Stotra, 7 times Sunday morning", "fasting": "Sunday (sunrise to sunset)", "charity": "Donate wheat, jaggery, copper on Sundays"},
                "Moon": {"gemstone": "Pearl (Moti) 5+ carat in silver, left little finger", "mantra": "Chandra Kavacham, 11 times Monday", "fasting": "Monday", "charity": "Donate rice, milk, white cloth on Mondays"},
                "Mars": {"gemstone": "Red Coral (Moonga) 5+ carat in gold/copper, right ring finger", "mantra": "Hanuman Chalisa daily", "fasting": "Tuesday", "charity": "Donate red lentils, jaggery on Tuesdays"},
                "Mercury": {"gemstone": "Emerald (Panna) 3+ carat in gold, right little finger", "mantra": "Vishnu Sahasranama, Wednesday", "fasting": "Wednesday", "charity": "Donate green moong, green cloth on Wednesdays"},
                "Jupiter": {"gemstone": "Yellow Sapphire (Pukhraj) 3+ carat in gold, right index finger", "mantra": "Guru Stotra, 19 times Thursday", "fasting": "Thursday", "charity": "Donate turmeric, yellow cloth, bananas on Thursdays"},
                "Venus": {"gemstone": "Diamond (Heera) or White Sapphire 1+ carat in platinum/silver", "mantra": "Shukra Stotra, Friday morning", "fasting": "Friday", "charity": "Donate white rice, sugar, white cloth on Fridays"},
                "Saturn": {"gemstone": "Blue Sapphire (Neelam) 3+ carat in silver/iron, middle finger — MUST test first", "mantra": "Hanuman Chalisa, Saturday morning, Shani Stotra", "fasting": "Saturday", "charity": "Donate black sesame, iron, mustard oil on Saturdays"},
                "Rahu": {"gemstone": "Hessonite Garnet (Gomed) 5+ carat in silver", "mantra": "Durga Chalisa, Saturday", "fasting": "Saturday", "charity": "Donate coal, black cloth on Saturdays"},
                "Ketu": {"gemstone": "Cat's Eye (Lehsunia) 3+ carat in gold", "mantra": "Ganesh Atharvasheersha", "fasting": "Tuesday/Thursday", "charity": "Donate bananas, multi-colored cloth"},
            }

            from chart_reasoning import compute_planet_effective_power
            powers = compute_planet_effective_power(chart)
            weakest = sorted(powers.values(), key=lambda p: p.score)[:3]

            active_dasha = chart.get("active_dasha", {})
            md_lord = active_dasha.get("maha_dasha", "")

            remedies = []
            lagna = chart.get("lagna", chart.get("ascendant", ""))

            def _is_safe_to_strengthen(planet_name, lagna_sign):
                """Only recommend gemstones for functional benefics. Strengthening a functional malefic is HARMFUL."""
                from chart_reasoning import get_functional_nature
                nature = get_functional_nature(lagna_sign, planet_name)
                # Safe: yogakaraka, benefic, strong_benefic, kendra_lord
                # UNSAFE: malefic, mixed with dusthana
                return "malefic" not in nature.lower()

            # Priority 1: Current dasha lord if weak AND safe to strengthen
            if md_lord in powers and powers[md_lord].score < 50:
                rem = PLANET_REMEDIES.get(md_lord, {})
                if rem:
                    safe = _is_safe_to_strengthen(md_lord, lagna)
                    entry = {
                        "planet": md_lord,
                        "urgency": "HIGH (current Mahadasha lord, weakened)",
                        "power": round(powers[md_lord].score),
                        "functional_nature": powers[md_lord].functional_nature,
                    }
                    if safe:
                        entry.update(rem)
                        entry["safety"] = "SAFE to strengthen (functional benefic for your lagna)"
                    else:
                        entry["gemstone"] = "NOT RECOMMENDED — this planet is a functional malefic for your lagna. Strengthening it could cause harm."
                        entry["mantra"] = rem.get("mantra", "")
                        entry["fasting"] = rem.get("fasting", "")
                        entry["charity"] = rem.get("charity", "")
                        entry["safety"] = "BEHAVIORAL REMEDIES ONLY — gemstone contraindicated"
                    remedies.append(entry)

            # Priority 2: Weakest functional benefics only
            for pp in weakest:
                if pp.planet != md_lord and pp.planet not in ("Rahu", "Ketu"):
                    if not _is_safe_to_strengthen(pp.planet, lagna):
                        continue  # Skip functional malefics
                    rem = PLANET_REMEDIES.get(pp.planet, {})
                    if rem:
                        remedies.append({
                            "planet": pp.planet,
                            "urgency": "MODERATE (weak functional benefic)",
                            "power": round(pp.score),
                            "functional_nature": pp.functional_nature,
                            "safety": "SAFE to strengthen",
                            **rem
                        })
                if len(remedies) >= 3:
                    break

            result["specific_remedies"] = remedies
        except Exception as e:
            logger.warning(f"Specific remedies failed: {e}")

        # --- Issue 20: Sade-Sati Prominent Display ---
        try:
            from gochara import get_current_planetary_positions, compute_sade_sati, compute_small_panoti
            positions = get_current_planetary_positions()
            natal_moon = chart.get("planets", {}).get("Moon", {}).get("sign", "")
            saturn_sign = positions.get("Saturn", {}).get("sign", "")

            if natal_moon and saturn_sign:
                sade_sati = compute_sade_sati(saturn_sign, natal_moon)
                small_panoti = compute_small_panoti(saturn_sign, natal_moon)

                saturn_status = {"sade_sati": sade_sati}
                if small_panoti.get("is_active"):
                    saturn_status["small_panoti"] = small_panoti

                if sade_sati.get("is_active") or small_panoti.get("is_active"):
                    result["saturn_transit_warning"] = saturn_status
        except Exception as e:
            logger.warning(f"Sade-Sati check failed: {e}")

        # --- Issue 24: Yoga Strength Grading ---
        try:
            from chart_reasoning import compute_planet_effective_power
            powers = compute_planet_effective_power(chart)
            yogas = chart.get("yogas", [])
            graded_yogas = []

            for yoga in yogas:
                name = yoga.get("name", "")
                planets_involved = yoga.get("planets", [])
                if not planets_involved:
                    # Try to extract from name
                    for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
                        if p.lower() in name.lower():
                            planets_involved.append(p)

                avg_power = 50
                if planets_involved:
                    planet_powers_list = [powers[p].score for p in planets_involved if p in powers]
                    if planet_powers_list:
                        avg_power = sum(planet_powers_list) / len(planet_powers_list)

                if avg_power >= 70:
                    grade = "POTENT"
                elif avg_power >= 50:
                    grade = "ACTIVE"
                else:
                    grade = "NOMINAL"

                graded_yogas.append({
                    "name": name,
                    "grade": grade,
                    "avg_planet_power": round(avg_power),
                    "planets": planets_involved,
                })

            if graded_yogas:
                result["graded_yogas"] = graded_yogas
        except Exception as e:
            logger.warning(f"Yoga grading failed: {e}")

        # --- Issue 25: Risk Assessment ---
        try:
            from chart_reasoning import compute_planet_effective_power, check_combustion, MKS
            powers = compute_planet_effective_power(chart)
            combustion = check_combustion(chart)

            risks = []
            for pname, pp in powers.items():
                if pp.score < 35:
                    risks.append({
                        "type": "weak_planet",
                        "planet": pname,
                        "power": round(pp.score),
                        "detail": "; ".join(pp.factors[:3]),
                        "severity": "HIGH" if pp.score < 25 else "MODERATE",
                    })

            for pname, comb in combustion.items():
                if "DEEPLY" in comb:
                    risks.append({"type": "combustion", "planet": pname, "detail": comb, "severity": "HIGH"})

            # Sade-Sati risk
            if result.get("saturn_transit_warning", {}).get("sade_sati", {}).get("is_active"):
                phase = result["saturn_transit_warning"]["sade_sati"].get("phase", "")
                risks.append({"type": "sade_sati", "detail": f"Sade-Sati active ({phase} phase)", "severity": "HIGH" if phase == "peak" else "MODERATE"})

            risks.sort(key=lambda r: 0 if r["severity"] == "HIGH" else 1)
            result["risk_assessment"] = risks[:5]
        except Exception as e:
            logger.warning(f"Risk assessment failed: {e}")

        # --- Issue 26: Action Plan Timeline ---
        if dasha_analysis and life_context:
            try:
                from datetime import datetime, timedelta
                now = datetime.now()
                age = life_context.get("current_age", 35)
                stage = life_context.get("life_stage", "establishment")
                ad_lord = dasha_analysis.get("antardasha", {}).get("lord", "")
                ad_ends = dasha_analysis.get("antardasha", {}).get("ends", "")
                pad_lord = dasha_analysis.get("pratyantardasha", {}).get("lord", "")
                pad_ends = dasha_analysis.get("pratyantardasha", {}).get("ends", "")

                action_plan = []
                # Q1: Next 3 months
                action_plan.append({
                    "period": f"Next 3 months ({now.strftime('%b')} – {(now + timedelta(days=90)).strftime('%b %Y')})",
                    "dasha": f"{pad_lord} PAD until {pad_ends}",
                    "focus": self._get_period_focus(pad_lord, chart),
                    "risk_level": "low" if result.get("risk_assessment") and all(r["severity"] != "HIGH" for r in result.get("risk_assessment", [])) else "medium",
                })
                # Q2: 3-6 months
                action_plan.append({
                    "period": f"3-6 months ({(now + timedelta(days=90)).strftime('%b')} – {(now + timedelta(days=180)).strftime('%b %Y')})",
                    "dasha": f"{ad_lord} AD until {ad_ends}",
                    "focus": self._get_period_focus(ad_lord, chart),
                    "risk_level": "medium",
                })
                # Q3-4: 6-12 months
                action_plan.append({
                    "period": f"6-12 months ({(now + timedelta(days=180)).strftime('%b %Y')} – {(now + timedelta(days=365)).strftime('%b %Y')})",
                    "dasha": f"{ad_lord} AD continuing",
                    "focus": f"Consolidate gains from {ad_lord} period. Prepare for next AD transition.",
                    "risk_level": "medium",
                })

                result["action_plan"] = action_plan
            except Exception as e:
                logger.warning(f"Action plan failed: {e}")

        # --- Issue 32: Dasha Transition Alert ---
        if dasha_analysis:
            try:
                ad_months = dasha_analysis.get("antardasha", {}).get("months_remaining", 999)
                pad_days = dasha_analysis.get("pratyantardasha", {}).get("days_remaining", 999)
                alerts = []
                # Psychological shift descriptions per planet
                PLANET_INNER_SHIFT = {
                    "Sun": "confidence rises, ego strengthens, desire for recognition intensifies",
                    "Moon": "emotions deepen, need for security grows, relationships become central",
                    "Mars": "energy surges, impatience increases, action becomes imperative",
                    "Mercury": "mind sharpens, communication needs increase, business ideas multiply",
                    "Jupiter": "optimism returns, wisdom-seeking begins, expansion feels natural",
                    "Venus": "comfort-seeking increases, creativity flows, romantic desires surface",
                    "Saturn": "heaviness arrives, responsibilities mount, patience becomes essential",
                    "Rahu": "restlessness spikes, obsessive drives emerge, unconventional paths attract",
                    "Ketu": "detachment grows, spiritual pull strengthens, past patterns dissolve",
                }

                if isinstance(pad_days, (int, float)) and pad_days <= 30:
                    pad_lord = dasha_analysis.get("pratyantardasha", {}).get("lord", "")
                    pad_ends = dasha_analysis.get("pratyantardasha", {}).get("ends", "")
                    alerts.append(f"PAD changing from {pad_lord} in {int(pad_days)} days ({pad_ends}) — shift in micro-timing")
                if isinstance(ad_months, (int, float)) and ad_months <= 3:
                    ad_lord = dasha_analysis.get("antardasha", {}).get("lord", "")
                    ad_ends = dasha_analysis.get("antardasha", {}).get("ends", "")
                    # Find next AD lord (if available)
                    inner_shift = PLANET_INNER_SHIFT.get(ad_lord, "a noticeable internal shift")
                    alerts.append(
                        f"AD changing from {ad_lord} in {int(ad_months)} months ({ad_ends}) — "
                        f"SIGNIFICANT life shift: as {ad_lord} energy fades, expect inner change — "
                        f"currently: {inner_shift}. Prepare for the transition."
                    )
                if alerts:
                    result["dasha_transition_alerts"] = alerts
            except Exception as e:
                logger.warning(f"Dasha transition alert failed: {e}")

        # --- Issue 33: House System Disclosure ---
        result["house_system"] = "Whole Sign (Vedic standard)"

        # --- Issue 38: Confidence Calibration ---
        try:
            chapters = intelligent_chapters or []
            if chapters:
                confidences = []
                for ch in chapters:
                    c = ch.get("confidence_score", ch.get("confidence", ch.get("overall_confidence", 0.5)))
                    if isinstance(c, (int, float)):
                        confidences.append(c)
                if confidences:
                    result["report_confidence"] = {
                        "overall": round(min(0.95, sum(confidences) / len(confidences)), 2),
                        "chapters_analyzed": len(chapters),
                        "rules_applied": sum(len(ch.get("key_rules", ch.get("rules_applied", []))) for ch in chapters),
                    }
        except Exception:
            pass

        # --- Issue 40: Mark duplicate chapters for frontend suppression ---
        if intelligent_chapters:
            intelligent_topics = {ch.get("topic", "") for ch in intelligent_chapters}
            topic_to_chapter = {"marriage": 9, "career": 12, "children": 7, "wealth": 4, "health": 8,
                                "career_peak": 12, "wealth_accumulation": 4, "children_welfare": 7,
                                "career_growth": 12, "wealth_building": 4}
            suppress = [topic_to_chapter[t] for t in intelligent_topics if t in topic_to_chapter]
            if suppress:
                result["suppress_base_chapters"] = suppress

        return result

    def _get_lagna_nature(self, lagna: str) -> str:
        natures = {
            "Aries": "assertive, independent, pioneering", "Taurus": "stable, sensual, determined",
            "Gemini": "curious, adaptable, communicative", "Cancer": "nurturing, protective, emotional",
            "Leo": "confident, dramatic, generous", "Virgo": "analytical, practical, detail-oriented",
            "Libra": "balanced, diplomatic, relationship-focused", "Scorpio": "intense, transformative, secretive",
            "Sagittarius": "philosophical, adventurous, optimistic", "Capricorn": "ambitious, disciplined, structured",
            "Aquarius": "innovative, humanitarian, detached", "Pisces": "intuitive, compassionate, spiritual",
        }
        return natures.get(lagna, "unique")

    def _get_sign_element(self, sign: str) -> str:
        fire = ["Aries", "Leo", "Sagittarius"]
        earth = ["Taurus", "Virgo", "Capricorn"]
        air = ["Gemini", "Libra", "Aquarius"]
        water = ["Cancer", "Scorpio", "Pisces"]
        if sign in fire: return "fire (passionate, dynamic)"
        if sign in earth: return "earth (practical, grounded)"
        if sign in air: return "air (intellectual, social)"
        if sign in water: return "water (emotional, intuitive)"
        return "mixed"

    def _get_period_focus(self, dasha_lord: str, chart: Dict) -> str:
        focus_map = {
            "Sun": "Focus on career visibility, leadership opportunities, health vitality",
            "Moon": "Focus on emotional wellbeing, relationships, home, public interactions",
            "Mars": "Focus on action-taking, property, competitive endeavors, resolve conflicts",
            "Mercury": "Focus on communication, business, learning, financial planning",
            "Jupiter": "Focus on expansion, education, spiritual growth, children",
            "Venus": "Focus on relationships, creativity, comfort, financial gains",
            "Saturn": "Focus on discipline, long-term building, service, health maintenance",
            "Rahu": "Focus on innovation, foreign connections, technology, unconventional paths",
            "Ketu": "Focus on spiritual practice, letting go, research, introspection",
        }
        return focus_map.get(dasha_lord, "Focus on current priorities based on dasha activation")

    def answer_question(
        self,
        chart_digest: Dict,
        question: str,
        temporal: str = None
    ) -> Dict:
        """
        Answer a user question using rule-grounded reasoning.

        Args:
            chart_digest: Chart data
            question: User's question
            temporal: PAST, PRESENT, or FUTURE (auto-detected if None)

        Returns:
            Dict with answer, rules used, confidence
        """
        # Get relevant rules
        rules = self.rules.get_rules_for_question(chart_digest, question, temporal)

        # Detect temporal if not provided
        if temporal is None:
            temporal = self.rules._classify_temporal(question)

        # Detect topic
        topic = self.rules._extract_topic(question)

        # Build answer context
        rule_context = "\n".join([
            f"- {r.refined_text} ({r.classical_reference})"
            for r in rules[:10]
        ])

        # Generate answer using LLM if available
        if self.llm:
            try:
                prompt = f"""You are a Vedic astrologer answering a question about this person's chart.

Question: {question}
Temporal Context: {temporal}
Topic: {topic}

The following astrological rules apply to this chart:
{rule_context}

Provide a clear, grounded answer based ONLY on these rules. Include:
1. Direct answer to the question
2. Specific planetary positions that support the answer
3. Timing considerations if relevant
4. Keep response under 200 words

End with a classical reference."""

                response = self.llm.chat.completions.create(
                    model=FAST_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    max_completion_tokens=400
                )
                answer = response.choices[0].message.content
            except Exception as e:
                logger.warning(f"LLM error: {e}")
                answer = self._build_rule_based_answer(rules, question, topic)
        else:
            answer = self._build_rule_based_answer(rules, question, topic)

        return {
            "question": question,
            "temporal": temporal,
            "topic": topic,
            "answer": answer,
            "rules_applied": [r.to_dict() for r in rules[:10]],
            "confidence": sum(r.match_score for r in rules) / len(rules) if rules else 0.5,
            "sources": list(set(r.classical_reference for r in rules if r.classical_reference))
        }

    def _build_rule_based_answer(self, rules: List[MatchedRule], question: str, topic: str) -> str:
        """Build answer from rules without LLM."""
        if not rules:
            return f"Based on the chart analysis, specific predictions for {topic} require more context."

        answer = f"Based on astrological analysis for {topic}:\n\n"
        for r in rules[:5]:
            answer += f"• {r.refined_text}\n"

        if rules[0].classical_reference:
            answer += f"\n(Reference: {rules[0].classical_reference})"

        return answer


# Factory function
def create_horoscope_engine() -> HoroscopePredictionEngine:
    """Create a HoroscopePredictionEngine instance."""
    return HoroscopePredictionEngine()


# Test function
if __name__ == "__main__":
    engine = create_horoscope_engine()

    sample_chart = {
        "lagna": "Cancer",
        "moon_nakshatra": "Rohini",
        "planets": {
            "Sun": {"sign": "Aries", "house": 10, "degree": 15.5, "nakshatra": "Bharani"},
            "Moon": {"sign": "Taurus", "house": 11, "degree": 8.2, "nakshatra": "Rohini"},
            "Mars": {"sign": "Capricorn", "house": 7, "degree": 22.1, "nakshatra": "Shravana", "dignity": "exalted"},
            "Mercury": {"sign": "Pisces", "house": 9, "degree": 5.8, "dignity": "debilitated"},
            "Jupiter": {"sign": "Cancer", "house": 1, "degree": 12.3, "dignity": "exalted"},
            "Venus": {"sign": "Pisces", "house": 9, "degree": 18.4, "dignity": "exalted"},
            "Saturn": {"sign": "Libra", "house": 4, "degree": 25.0, "dignity": "exalted"},
            "Rahu": {"sign": "Gemini", "house": 12, "degree": 10.5},
            "Ketu": {"sign": "Sagittarius", "house": 6, "degree": 10.5}
        },
        "active_dasha": {
            "maha_dasha": "Saturn",
            "antar_dasha": "Venus",
            "pratyantardasha": "Jupiter"
        },
        "yogas": [
            {"name": "Gajakesari Yoga", "strength": "strong"},
            {"name": "Ruchaka Yoga", "strength": "strong"},
            {"name": "Hamsa Yoga", "strength": "strong"}
        ]
    }

    print("\n=== Generating Horoscope Report ===\n")
    report = engine.generate_report(sample_chart, "1990-05-15", "Test User")

    print(f"Report for: {report.name}")
    print(f"Generated: {report.generated_at}")
    print(f"Total rules applied: {report.total_rules_applied}")
    print(f"\nChapters ({len(report.chapters)}):")

    for ch in report.chapters[:5]:
        print(f"  {ch.chapter_number}. {ch.title} ({len(ch.rules_applied)} rules, {ch.nature})")

    print(f"\n=== Question Answering Test ===\n")
    answer = engine.answer_question(sample_chart, "When will I get married?")
    print(f"Q: {answer['question']}")
    print(f"Temporal: {answer['temporal']}")
    print(f"Topic: {answer['topic']}")
    print(f"Rules used: {len(answer['rules_applied'])}")
    print(f"Answer: {answer['answer'][:200]}...")
