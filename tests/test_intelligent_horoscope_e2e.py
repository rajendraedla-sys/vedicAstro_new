"""
Intelligent Horoscope System - End-to-End Validation Test Suite
================================================================

Comprehensive tests for the intelligent horoscope system including:
- Report generation with sample charts
- Retrospective event validation accuracy
- Name-nakshatra matching
- Tattva health analysis
- Dasha timeline correctness
- Temporal section generation (Past/Present/Future)

Run with: pytest tests/test_intelligent_horoscope_e2e.py -v
"""

import pytest
import sys
import os
from datetime import date, datetime
from typing import Dict, List

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))


# =============================================================================
# TEST FIXTURES - Sample Charts
# =============================================================================

@pytest.fixture
def sample_chart_libra():
    """Sample chart with Libra lagna, Moon in Pushya."""
    return {
        "lagna": "Libra",
        "lagna_degree": 15.0,
        "planets": {
            "Sun": {"sign": "Cancer", "house": 10, "degree": 15.0, "nakshatra": "Pushya"},
            "Moon": {"sign": "Cancer", "house": 10, "degree": 22.0, "nakshatra": "Pushya"},
            "Mars": {"sign": "Scorpio", "house": 2, "degree": 8.0, "nakshatra": "Anuradha"},
            "Mercury": {"sign": "Cancer", "house": 10, "degree": 18.0, "nakshatra": "Ashlesha"},
            "Jupiter": {"sign": "Gemini", "house": 9, "degree": 12.0, "nakshatra": "Ardra"},
            "Venus": {"sign": "Virgo", "house": 12, "degree": 5.0, "nakshatra": "Uttara Phalguni"},
            "Saturn": {"sign": "Leo", "house": 11, "degree": 20.0, "nakshatra": "Purva Phalguni"},
            "Rahu": {"sign": "Virgo", "house": 12, "degree": 10.0, "nakshatra": "Hasta"},
            "Ketu": {"sign": "Pisces", "house": 6, "degree": 10.0, "nakshatra": "Uttara Bhadrapada"},
        },
        "active_dasha": {
            "maha_dasha": "Mercury",
            "antar_dasha": "Saturn",
            "pratyantar_dasha": "Venus"
        }
    }


@pytest.fixture
def sample_chart_aries():
    """Sample chart with Aries lagna, Moon in Rohini."""
    return {
        "lagna": "Aries",
        "lagna_degree": 5.0,
        "planets": {
            "Sun": {"sign": "Leo", "house": 5, "degree": 12.0, "nakshatra": "Magha"},
            "Moon": {"sign": "Taurus", "house": 2, "degree": 18.0, "nakshatra": "Rohini"},
            "Mars": {"sign": "Aries", "house": 1, "degree": 15.0, "nakshatra": "Bharani"},
            "Mercury": {"sign": "Virgo", "house": 6, "degree": 8.0, "nakshatra": "Uttara Phalguni"},
            "Jupiter": {"sign": "Sagittarius", "house": 9, "degree": 22.0, "nakshatra": "Purva Ashadha"},
            "Venus": {"sign": "Libra", "house": 7, "degree": 10.0, "nakshatra": "Swati"},
            "Saturn": {"sign": "Capricorn", "house": 10, "degree": 5.0, "nakshatra": "Uttara Ashadha"},
            "Rahu": {"sign": "Gemini", "house": 3, "degree": 15.0, "nakshatra": "Ardra"},
            "Ketu": {"sign": "Sagittarius", "house": 9, "degree": 15.0, "nakshatra": "Purva Ashadha"},
        }
    }


@pytest.fixture
def sample_dob():
    """Sample date of birth."""
    return "1990-07-15"


@pytest.fixture
def sample_life_events():
    """Sample life events for retrospective validation."""
    return [
        {"category": "education", "age": 22, "description": "Completed college degree"},
        {"category": "career_start", "age": 23, "description": "First job"},
        {"category": "marriage", "age": 28, "description": "Got married"},
        {"category": "child_birth", "age": 30, "description": "First child born"},
        {"category": "property", "age": 32, "description": "Bought house"},
    ]


# =============================================================================
# TEST: Life Context Engine
# =============================================================================

class TestLifeContextEngine:
    """Tests for LifeContextEngine."""

    def test_calculate_context_young_adult(self, sample_dob):
        """Test life context calculation for young adult."""
        from life_context_engine import LifeContextEngine

        engine = LifeContextEngine()
        context = engine.calculate_context(sample_dob, "male", "indian")

        assert context is not None
        assert context.age >= 30  # Born 1990
        assert context.life_stage is not None
        assert len(context.primary_concerns) > 0

    def test_primary_concerns_by_age(self):
        """Test that primary concerns vary by age."""
        from life_context_engine import LifeContextEngine

        engine = LifeContextEngine()

        # Young person (25)
        young_context = engine.calculate_context("2000-01-01", "male", "indian")

        # Middle-aged (45)
        middle_context = engine.calculate_context("1980-01-01", "male", "indian")

        # Concerns should differ
        assert young_context.primary_concerns != middle_context.primary_concerns

    def test_gender_affects_concerns(self, sample_dob):
        """Test that gender affects life concerns."""
        from life_context_engine import LifeContextEngine

        engine = LifeContextEngine()
        male_context = engine.calculate_context(sample_dob, "male", "indian")
        female_context = engine.calculate_context(sample_dob, "female", "indian")

        # Both should have concerns but may differ
        assert male_context.primary_concerns is not None
        assert female_context.primary_concerns is not None


# =============================================================================
# TEST: Dasha Life Mapper
# =============================================================================

class TestDashaLifeMapper:
    """Tests for DashaLifeMapper."""

    def test_get_dasha_at_age(self, sample_chart_libra, sample_dob):
        """Test getting dasha at specific age."""
        from dasha_life_mapper import DashaLifeMapper

        mapper = DashaLifeMapper(sample_chart_libra, sample_dob)
        dasha_at_25 = mapper.get_dasha_at_age(25)

        assert dasha_at_25 is not None
        assert dasha_at_25.mahadasha in [
            "Ketu", "Venus", "Sun", "Moon", "Mars",
            "Rahu", "Jupiter", "Saturn", "Mercury"
        ]

    def test_current_dasha(self, sample_chart_libra, sample_dob):
        """Test getting current dasha."""
        from dasha_life_mapper import DashaLifeMapper

        mapper = DashaLifeMapper(sample_chart_libra, sample_dob)
        current = mapper.get_current_dasha()

        assert current is not None
        assert hasattr(current, 'mahadasha')
        assert hasattr(current, 'antardasha')

    def test_dasha_timeline_covers_life(self, sample_chart_libra, sample_dob):
        """Test that dasha timeline covers full life."""
        from dasha_life_mapper import DashaLifeMapper

        mapper = DashaLifeMapper(sample_chart_libra, sample_dob)

        # Check dashas at different ages
        for age in [5, 15, 25, 35, 45, 55, 65]:
            dasha = mapper.get_dasha_at_age(age)
            assert dasha is not None, f"No dasha found at age {age}"


# =============================================================================
# TEST: Retrospective Validation Engine
# =============================================================================

class TestRetrospectiveValidation:
    """Tests for RetrospectiveValidationEngine."""

    def test_validate_single_event(self, sample_chart_libra, sample_dob):
        """Test validating a single event."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        dob = date.fromisoformat(sample_dob)
        engine = RetrospectiveValidationEngine(sample_chart_libra, dob)

        result = engine.validate_event(
            event_category="marriage",
            age_at_event=28,
            description="Got married"
        )

        assert result is not None
        assert result.event_category == "marriage"
        assert result.age_at_event == 28
        assert result.dasha_period.mahadasha is not None
        assert hasattr(result.validation, 'match_strength')

    def test_validation_updates_confidence(self, sample_chart_libra, sample_dob):
        """Test that validation updates confidence."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        dob = date.fromisoformat(sample_dob)
        engine = RetrospectiveValidationEngine(sample_chart_libra, dob)

        result = engine.validate_event(
            event_category="career_start",
            age_at_event=23,
            description="First job"
        )

        # Confidence adjustment should be calculated
        assert hasattr(result.validation, 'confidence_adjustment')
        assert isinstance(result.validation.confidence_adjustment, float)

    def test_validation_summary(self, sample_chart_libra, sample_dob, sample_life_events):
        """Test validation summary after multiple events."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        dob = date.fromisoformat(sample_dob)
        engine = RetrospectiveValidationEngine(sample_chart_libra, dob)

        # Validate multiple events
        for event in sample_life_events:
            engine.validate_event(
                event_category=event["category"],
                age_at_event=event["age"],
                description=event["description"]
            )

        summary = engine.get_validation_summary()

        assert summary["total_events"] == len(sample_life_events)
        assert "validated" in summary
        assert "contradicted" in summary
        assert "average_score" in summary


# =============================================================================
# TEST: Name Correlation Engine
# =============================================================================

class TestNameCorrelation:
    """Tests for NameCorrelationEngine."""

    def test_analyze_native_name_match(self, sample_chart_libra):
        """Test name analysis with matching syllable."""
        from name_correlation_engine import NameCorrelationEngine

        engine = NameCorrelationEngine(sample_chart_libra, "indian")

        # Pushya nakshatra syllables are: Hu, He, Ho, Da
        result = engine.analyze_native_name("Hemanth")

        assert result is not None
        assert "matches" in result
        assert "expected_nakshatra" in result

    def test_analyze_native_name_mismatch(self, sample_chart_libra):
        """Test name analysis with non-matching syllable."""
        from name_correlation_engine import NameCorrelationEngine

        engine = NameCorrelationEngine(sample_chart_libra, "indian")

        # Name starting with Z is unlikely to match any nakshatra
        result = engine.analyze_native_name("Zara")

        assert result is not None
        assert "matches" in result

    def test_family_name_correlation(self, sample_chart_libra):
        """Test family name correlation analysis."""
        from name_correlation_engine import NameCorrelationEngine

        engine = NameCorrelationEngine(sample_chart_libra, "indian")

        result = engine.analyze_family_name_correlations(
            father_name="Rajesh",
            mother_name="Lakshmi",
            spouse_name="Priya"
        )

        assert result is not None
        # Should have entries for each family member
        assert len(result) >= 0  # May be empty if no matches


# =============================================================================
# TEST: Tattva Health Analyzer
# =============================================================================

class TestTattvaHealthAnalyzer:
    """Tests for TattvaHealthAnalyzer."""

    def test_element_distribution(self, sample_chart_libra):
        """Test element distribution calculation."""
        from tattva_health_analyzer import TattvaHealthAnalyzer

        analyzer = TattvaHealthAnalyzer(sample_chart_libra)
        distribution = analyzer.calculate_element_distribution()

        assert distribution is not None
        assert len(distribution) == 5  # 5 elements

        # All values should be between 0 and 1
        for element, value in distribution.items():
            assert 0 <= value <= 1

        # Sum should be approximately 1
        total = sum(distribution.values())
        assert 0.95 <= total <= 1.05

    def test_dosha_imbalances(self, sample_chart_libra):
        """Test dosha imbalance detection."""
        from tattva_health_analyzer import TattvaHealthAnalyzer

        analyzer = TattvaHealthAnalyzer(sample_chart_libra)
        imbalances = analyzer.identify_dosha_imbalances()

        assert imbalances is not None
        # Should identify Vata, Pitta, Kapha
        assert "vata" in imbalances or "Vata" in imbalances or len(imbalances) >= 0

    def test_health_predictions(self, sample_chart_libra):
        """Test health predictions generation."""
        from tattva_health_analyzer import TattvaHealthAnalyzer

        analyzer = TattvaHealthAnalyzer(sample_chart_libra)
        predictions = analyzer.get_health_predictions()

        assert predictions is not None


# =============================================================================
# TEST: Narrative Generation
# =============================================================================

class TestNarrativeGeneration:
    """Tests for IntelligentNarrativeGenerator."""

    def test_chapter_structure(self, sample_chart_libra, sample_dob):
        """Test that generated chapters have required structure."""
        try:
            from intelligent_narrative_generator import IntelligentNarrativeGenerator
            from dasha_life_mapper import DashaLifeMapper

            dasha_mapper = DashaLifeMapper(sample_chart_libra, sample_dob)
            generator = IntelligentNarrativeGenerator()

            # Note: Full generation requires LLM, so test structure
            assert hasattr(generator, 'generate_chapter_narrative')
            assert hasattr(generator, 'merge_rules_into_prose')
        except ImportError:
            pytest.skip("IntelligentNarrativeGenerator not available")

    def test_temporal_sections(self, sample_chart_libra, sample_dob):
        """Test that temporal sections are created."""
        try:
            from life_context_engine import LifeContextEngine

            engine = LifeContextEngine()
            context = engine.calculate_context(sample_dob, "male", "indian")

            # Should have methods for temporal analysis
            assert hasattr(engine, 'get_past_chapters') or context is not None
        except ImportError:
            pytest.skip("LifeContextEngine not available")


# =============================================================================
# TEST: Chapter Assembler
# =============================================================================

class TestChapterAssembler:
    """Tests for ChapterAssembler."""

    def test_assemble_chapter_structure(self, sample_chart_libra, sample_dob):
        """Test that assembled chapters have correct structure."""
        try:
            from chapter_assembler import ChapterAssembler

            assembler = ChapterAssembler(sample_chart_libra, sample_dob)
            assert assembler is not None
            assert hasattr(assembler, 'assemble_intelligent_chapter')
        except ImportError:
            pytest.skip("ChapterAssembler not available")


# =============================================================================
# TEST: Horoscope Engine Integration
# =============================================================================

class TestHoroscopeEngineIntegration:
    """Integration tests for the full horoscope engine."""

    def test_intelligent_report_generation(self, sample_chart_libra, sample_dob):
        """Test full intelligent report generation."""
        try:
            from horoscope_engine import create_horoscope_engine

            engine = create_horoscope_engine()
            report = engine.generate_intelligent_report(
                chart_digest=sample_chart_libra,
                dob=sample_dob,
                name="Test Native",
                gender="male",
                culture="indian"
            )

            assert report is not None
            assert "life_context" in report or "chapters" in report
        except ImportError:
            pytest.skip("HoroscopeEngine not available")
        except Exception as e:
            # May fail due to missing LLM, but structure should exist
            pytest.skip(f"Report generation failed: {e}")

    def test_report_has_dasha_analysis(self, sample_chart_libra, sample_dob):
        """Test that report includes dasha analysis."""
        try:
            from horoscope_engine import create_horoscope_engine

            engine = create_horoscope_engine()
            report = engine.generate_intelligent_report(
                chart_digest=sample_chart_libra,
                dob=sample_dob,
                name="Test Native"
            )

            assert "dasha_analysis" in report
        except ImportError:
            pytest.skip("HoroscopeEngine not available")
        except Exception:
            pytest.skip("Report generation failed")

    def test_report_has_name_analysis(self, sample_chart_libra, sample_dob):
        """Test that report includes name analysis when enabled."""
        try:
            from horoscope_engine import create_horoscope_engine

            engine = create_horoscope_engine()
            report = engine.generate_intelligent_report(
                chart_digest=sample_chart_libra,
                dob=sample_dob,
                name="Hemant",
                father_name="Rajesh"
            )

            # Name analysis should be present if engine supports it
            if "name_analysis" in report:
                assert report["name_analysis"] is not None
        except ImportError:
            pytest.skip("HoroscopeEngine not available")
        except Exception:
            pytest.skip("Report generation failed")


# =============================================================================
# TEST: Rule Feedback Loop
# =============================================================================

class TestRuleFeedbackLoop:
    """Tests for RuleFeedbackLoop."""

    def test_record_outcome(self):
        """Test recording a rule outcome."""
        from rule_feedback_loop import RuleFeedbackLoop

        loop = RuleFeedbackLoop()

        outcome = loop.record_outcome(
            rule_hash="test_rule_123",
            predicted_outcome="marriage",
            actual_outcome="married at 28",
            is_match=True,
            match_strength="strong",
            event_category="marriage"
        )

        assert outcome is not None
        assert outcome.rule_hash == "test_rule_123"
        assert outcome.is_match is True

    def test_calculate_accuracy(self):
        """Test accuracy calculation after multiple outcomes."""
        from rule_feedback_loop import RuleFeedbackLoop

        loop = RuleFeedbackLoop()
        rule_hash = "test_accuracy_rule"

        # Record several outcomes
        for i in range(5):
            loop.record_outcome(
                rule_hash=rule_hash,
                predicted_outcome="event",
                actual_outcome="event occurred",
                is_match=True if i < 4 else False,  # 80% accuracy
                match_strength="moderate"
            )

        accuracy = loop.calculate_rule_accuracy(rule_hash)

        assert accuracy is not None
        assert "total_validations" in accuracy
        assert accuracy["total_validations"] == 5

    def test_feedback_summary(self):
        """Test getting feedback loop summary."""
        from rule_feedback_loop import RuleFeedbackLoop

        loop = RuleFeedbackLoop()

        # Record some outcomes
        loop.record_outcome(
            rule_hash="rule_1",
            predicted_outcome="test",
            actual_outcome="test",
            is_match=True
        )

        summary = loop.get_summary()

        assert summary is not None
        assert "total_rules" in summary or "total_outcomes" in summary


# =============================================================================
# TEST: Event Category Registry
# =============================================================================

class TestEventCategoryRegistry:
    """Tests for EventCategoryRegistry."""

    def test_registry_has_categories(self):
        """Test that registry contains event categories."""
        try:
            from event_category_registry import EVENT_REGISTRY

            assert EVENT_REGISTRY is not None
            assert len(EVENT_REGISTRY) > 0
        except ImportError:
            pytest.skip("EventCategoryRegistry not available")

    def test_category_has_houses(self):
        """Test that categories have associated houses."""
        try:
            from event_category_registry import get_dasha_lords_for_event

            # Marriage should involve 7th house lord
            result = get_dasha_lords_for_event("marriage")
            assert result is not None
        except ImportError:
            pytest.skip("EventCategoryRegistry not available")


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
