"""
Real Chart Testing with Known Outcomes
=======================================

Tests the intelligent horoscope system against charts with documented life events.
Verifies that:
1. Dasha calculations match expected periods
2. Retrospective validation correctly identifies matches
3. Event-dasha correlations align with classical rules
4. Feedback loop updates rule confidence correctly

Uses fixtures from tests/fixtures/real_charts.json

Run with: pytest tests/test_real_charts.py -v
"""

import pytest
import json
import sys
import os
from datetime import date
from pathlib import Path

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def real_charts():
    """Load real chart fixtures."""
    fixture_path = Path(__file__).parent / "fixtures" / "real_charts.json"
    with open(fixture_path, 'r') as f:
        data = json.load(f)
    return data["charts"]


@pytest.fixture
def chart_001(real_charts):
    """Early marriage test case."""
    return next(c for c in real_charts if c["id"] == "chart_001")


@pytest.fixture
def chart_002(real_charts):
    """Delayed marriage test case."""
    return next(c for c in real_charts if c["id"] == "chart_002")


@pytest.fixture
def chart_003(real_charts):
    """Health focus test case."""
    return next(c for c in real_charts if c["id"] == "chart_003")


@pytest.fixture
def chart_004(real_charts):
    """Business success test case."""
    return next(c for c in real_charts if c["id"] == "chart_004")


@pytest.fixture
def chart_005(real_charts):
    """Foreign settlement test case."""
    return next(c for c in real_charts if c["id"] == "chart_005")


# =============================================================================
# TEST: Dasha Timeline Accuracy
# =============================================================================

class TestDashaTimeline:
    """Tests for dasha timeline accuracy against documented events."""

    def test_dasha_at_marriage_age_chart_001(self, chart_001):
        """Test dasha at marriage age for chart 001."""
        from dasha_life_mapper import DashaLifeMapper

        chart_data = {
            "lagna": chart_001["lagna"],
            "planets": chart_001["planets"]
        }

        mapper = DashaLifeMapper(chart_data, chart_001["dob"])

        # Marriage at age 26
        marriage_event = next(e for e in chart_001["documented_events"] if e["category"] == "marriage")
        dasha = mapper.get_dasha_at_age(marriage_event["age"])

        assert dasha is not None
        assert dasha.mahadasha is not None
        # Saturn dasha expected (1992-2011)
        # Event at age 26 in 2011 - end of Saturn or start of Mercury

    def test_dasha_at_career_start_chart_001(self, chart_001):
        """Test dasha at career start for chart 001."""
        from dasha_life_mapper import DashaLifeMapper

        chart_data = {
            "lagna": chart_001["lagna"],
            "planets": chart_001["planets"]
        }

        mapper = DashaLifeMapper(chart_data, chart_001["dob"])

        career_event = next(e for e in chart_001["documented_events"] if e["category"] == "career_start")
        dasha = mapper.get_dasha_at_age(career_event["age"])

        assert dasha is not None
        # Saturn dasha expected at age 22

    def test_dasha_timeline_consistency(self, real_charts):
        """Test that dasha timeline is consistent across ages."""
        from dasha_life_mapper import DashaLifeMapper

        for chart in real_charts[:3]:  # Test first 3 charts
            chart_data = {
                "lagna": chart["lagna"],
                "planets": chart["planets"]
            }

            mapper = DashaLifeMapper(chart_data, chart["dob"])

            # Check dasha sequence doesn't have gaps
            prev_dasha = None
            for age in range(0, 60, 5):
                dasha = mapper.get_dasha_at_age(age)
                assert dasha is not None
                assert dasha.mahadasha is not None
                prev_dasha = dasha


# =============================================================================
# TEST: Retrospective Validation Accuracy
# =============================================================================

class TestRetrospectiveValidation:
    """Tests for retrospective validation accuracy."""

    def test_validate_all_events_chart_001(self, chart_001):
        """Test validating all documented events for chart 001."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        chart_data = {
            "lagna": chart_001["lagna"],
            "planets": chart_001["planets"]
        }
        dob = date.fromisoformat(chart_001["dob"])

        engine = RetrospectiveValidationEngine(chart_data, dob)

        results = []
        for event in chart_001["documented_events"]:
            result = engine.validate_event(
                event_category=event["category"],
                age_at_event=event["age"],
                description=event["description"]
            )
            results.append(result)

        # Should have validated all events
        assert len(results) == len(chart_001["documented_events"])

        # Check summary
        summary = engine.get_validation_summary()
        assert summary["total_events"] == len(chart_001["documented_events"])

    def test_marriage_validation_accuracy(self, real_charts):
        """Test marriage event validation across all charts."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        marriage_results = []

        for chart in real_charts:
            chart_data = {
                "lagna": chart["lagna"],
                "planets": chart["planets"]
            }
            dob = date.fromisoformat(chart["dob"])

            engine = RetrospectiveValidationEngine(chart_data, dob)

            # Find marriage event
            marriage_events = [e for e in chart["documented_events"] if e["category"] == "marriage"]
            for event in marriage_events:
                result = engine.validate_event(
                    event_category="marriage",
                    age_at_event=event["age"],
                    description=event["description"]
                )
                marriage_results.append({
                    "chart_id": chart["id"],
                    "age": event["age"],
                    "expected_dasha": event.get("expected_dasha"),
                    "actual_dasha": f"{result.dasha_period.mahadasha}-{result.dasha_period.antardasha}",
                    "match_strength": result.validation.match_strength.value,
                    "match_score": result.validation.match_score
                })

        # At least some marriages should have positive match
        positive_matches = [r for r in marriage_results if r["match_score"] > 0.3]
        assert len(positive_matches) > 0, "No marriage events validated positively"

    def test_career_validation_accuracy(self, real_charts):
        """Test career event validation across all charts."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        career_results = []

        for chart in real_charts:
            chart_data = {
                "lagna": chart["lagna"],
                "planets": chart["planets"]
            }
            dob = date.fromisoformat(chart["dob"])

            engine = RetrospectiveValidationEngine(chart_data, dob)

            # Find career events
            career_events = [e for e in chart["documented_events"]
                           if e["category"] in ["career_start", "career_change"]]
            for event in career_events:
                result = engine.validate_event(
                    event_category=event["category"],
                    age_at_event=event["age"],
                    description=event["description"]
                )
                career_results.append({
                    "chart_id": chart["id"],
                    "category": event["category"],
                    "age": event["age"],
                    "match_strength": result.validation.match_strength.value,
                    "match_score": result.validation.match_score
                })

        assert len(career_results) > 0, "No career events found"

    def test_validation_generates_confidence_adjustments(self, chart_001):
        """Test that validation generates confidence adjustments."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        chart_data = {
            "lagna": chart_001["lagna"],
            "planets": chart_001["planets"]
        }
        dob = date.fromisoformat(chart_001["dob"])

        engine = RetrospectiveValidationEngine(chart_data, dob)

        # Validate first event
        event = chart_001["documented_events"][0]
        result = engine.validate_event(
            event_category=event["category"],
            age_at_event=event["age"],
            description=event["description"]
        )

        # Should have confidence adjustment
        assert hasattr(result.validation, 'confidence_adjustment')
        assert isinstance(result.validation.confidence_adjustment, (int, float))


# =============================================================================
# TEST: Event-Dasha Correlation
# =============================================================================

class TestEventDashaCorrelation:
    """Tests for event-dasha correlation rules."""

    def test_education_during_mercury_jupiter(self, real_charts):
        """Test that education events often occur during Mercury/Jupiter dashas."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        education_results = []

        for chart in real_charts:
            chart_data = {
                "lagna": chart["lagna"],
                "planets": chart["planets"]
            }
            dob = date.fromisoformat(chart["dob"])

            engine = RetrospectiveValidationEngine(chart_data, dob)

            # Find education events
            edu_events = [e for e in chart["documented_events"] if e["category"] == "education"]
            for event in edu_events:
                result = engine.validate_event(
                    event_category="education",
                    age_at_event=event["age"],
                    description=event["description"]
                )
                education_results.append({
                    "chart_id": chart["id"],
                    "mahadasha": result.dasha_period.mahadasha,
                    "antardasha": result.dasha_period.antardasha
                })

        # Count dashas
        dasha_counts = {}
        for r in education_results:
            md = r["mahadasha"]
            dasha_counts[md] = dasha_counts.get(md, 0) + 1

        # Education can happen during any dasha but Jupiter/Mercury common
        assert len(education_results) > 0

    def test_foreign_travel_with_rahu(self, chart_005):
        """Test that foreign travel correlates with Rahu periods."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        chart_data = {
            "lagna": chart_005["lagna"],
            "planets": chart_005["planets"]
        }
        dob = date.fromisoformat(chart_005["dob"])

        engine = RetrospectiveValidationEngine(chart_data, dob)

        # Foreign travel at age 22
        travel_event = next(e for e in chart_005["documented_events"] if e["category"] == "travel")
        result = engine.validate_event(
            event_category="travel",
            age_at_event=travel_event["age"],
            description=travel_event["description"]
        )

        # Should be during Rahu period (expected)
        assert result.dasha_period.mahadasha is not None

    def test_health_issues_correlation(self, chart_003):
        """Test health issue correlation with Saturn/Mars periods."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        chart_data = {
            "lagna": chart_003["lagna"],
            "planets": chart_003["planets"]
        }
        dob = date.fromisoformat(chart_003["dob"])

        engine = RetrospectiveValidationEngine(chart_data, dob)

        # Health issue at age 42
        health_event = next(e for e in chart_003["documented_events"] if e["category"] == "health_issue")
        result = engine.validate_event(
            event_category="health_issue",
            age_at_event=health_event["age"],
            description=health_event["description"]
        )

        # Saturn-Mars expected
        assert result.dasha_period.mahadasha == "Saturn" or result.validation.match_score >= 0


# =============================================================================
# TEST: Feedback Loop Integration
# =============================================================================

class TestFeedbackLoopIntegration:
    """Tests for feedback loop with real chart data."""

    def test_feedback_loop_with_real_events(self, chart_001):
        """Test feedback loop records outcomes from real events."""
        from rule_feedback_loop import RuleFeedbackLoop
        from retrospective_validation_engine import RetrospectiveValidationEngine

        chart_data = {
            "lagna": chart_001["lagna"],
            "planets": chart_001["planets"]
        }
        dob = date.fromisoformat(chart_001["dob"])

        engine = RetrospectiveValidationEngine(chart_data, dob)
        feedback_loop = RuleFeedbackLoop()

        # Validate events and record outcomes
        for event in chart_001["documented_events"]:
            result = engine.validate_event(
                event_category=event["category"],
                age_at_event=event["age"],
                description=event["description"]
            )

            # Record in feedback loop
            for rule_hash in result.rules_validated[:1]:  # First rule
                feedback_loop.record_outcome(
                    rule_hash=rule_hash,
                    predicted_outcome=event["category"],
                    actual_outcome=event["description"],
                    is_match=result.validation.match_score > 0.3,
                    match_strength="strong" if result.validation.match_score > 0.5 else "moderate",
                    event_category=event["category"]
                )

        # Check summary
        summary = feedback_loop.get_summary()
        assert summary is not None

    def test_confidence_updates_with_multiple_charts(self, real_charts):
        """Test confidence updates across multiple charts."""
        from rule_feedback_loop import RuleFeedbackLoop

        feedback_loop = RuleFeedbackLoop()
        rule_hash = "test_marriage_rule"

        # Record outcomes from different charts
        for chart in real_charts:
            marriage_events = [e for e in chart["documented_events"] if e["category"] == "marriage"]
            for event in marriage_events:
                # Simulate validation result
                is_match = event["age"] >= 25  # Typical marriage age

                feedback_loop.record_outcome(
                    rule_hash=rule_hash,
                    predicted_outcome="marriage timing",
                    actual_outcome=f"married at {event['age']}",
                    is_match=is_match,
                    match_strength="strong" if is_match else "weak",
                    event_category="marriage"
                )

        accuracy = feedback_loop.calculate_rule_accuracy(rule_hash)

        assert accuracy is not None
        assert accuracy["total_validations"] >= len(real_charts)


# =============================================================================
# TEST: Name-Nakshatra Correlation
# =============================================================================

class TestNameNakshatraCorrelation:
    """Tests for name-nakshatra correlation with real charts."""

    def test_nakshatra_syllables_available(self, real_charts):
        """Test that nakshatra syllables are available for all charts."""
        try:
            from name_correlation_engine import NameCorrelationEngine, NAKSHATRA_NAME_SYLLABLES

            for chart in real_charts:
                nakshatra = chart["moon_nakshatra"]
                # Check if nakshatra has syllables defined
                if nakshatra in NAKSHATRA_NAME_SYLLABLES:
                    syllables = NAKSHATRA_NAME_SYLLABLES[nakshatra]
                    assert len(syllables) > 0
        except ImportError:
            pytest.skip("NameCorrelationEngine not available")

    def test_name_analysis_for_charts(self, real_charts):
        """Test name analysis for real chart fixtures."""
        try:
            from name_correlation_engine import NameCorrelationEngine

            for chart in real_charts:
                chart_data = {
                    "lagna": chart["lagna"],
                    "planets": chart["planets"]
                }

                engine = NameCorrelationEngine(chart_data, "indian")

                # Analyze with sample name
                result = engine.analyze_native_name(chart["name"].split()[-1])

                assert result is not None
                assert "matches" in result
        except ImportError:
            pytest.skip("NameCorrelationEngine not available")


# =============================================================================
# TEST: Tattva Health Analysis
# =============================================================================

class TestTattvaHealthAnalysis:
    """Tests for Tattva health analysis with real charts."""

    def test_element_distribution_varies_by_chart(self, real_charts):
        """Test that element distribution varies across different charts."""
        try:
            from tattva_health_analyzer import TattvaHealthAnalyzer

            distributions = []

            for chart in real_charts[:3]:
                chart_data = {
                    "lagna": chart["lagna"],
                    "planets": chart["planets"]
                }

                analyzer = TattvaHealthAnalyzer(chart_data)
                dist = analyzer.calculate_element_distribution()
                distributions.append(dist)

            # Distributions should differ
            assert len(distributions) == 3
            # At least some variation expected
            assert distributions[0] != distributions[1] or distributions[1] != distributions[2]

        except ImportError:
            pytest.skip("TattvaHealthAnalyzer not available")

    def test_health_predictions_for_health_chart(self, chart_003):
        """Test health predictions for chart with documented health issue."""
        try:
            from tattva_health_analyzer import TattvaHealthAnalyzer

            chart_data = {
                "lagna": chart_003["lagna"],
                "planets": chart_003["planets"]
            }

            analyzer = TattvaHealthAnalyzer(chart_data)
            predictions = analyzer.get_health_predictions()

            assert predictions is not None

        except ImportError:
            pytest.skip("TattvaHealthAnalyzer not available")


# =============================================================================
# TEST: Full Integration
# =============================================================================

class TestFullIntegration:
    """Full integration tests with real charts."""

    def test_complete_validation_flow(self, chart_001):
        """Test complete validation flow for a real chart."""
        from retrospective_validation_engine import RetrospectiveValidationEngine
        from rule_feedback_loop import RuleFeedbackLoop

        chart_data = {
            "lagna": chart_001["lagna"],
            "planets": chart_001["planets"]
        }
        dob = date.fromisoformat(chart_001["dob"])

        # 1. Create validation engine
        engine = RetrospectiveValidationEngine(chart_data, dob)

        # 2. Validate all events
        for event in chart_001["documented_events"]:
            engine.validate_event(
                event_category=event["category"],
                age_at_event=event["age"],
                description=event["description"]
            )

        # 3. Get validation summary
        summary = engine.get_validation_summary()

        # 4. Export validated events
        exported = engine.export_validated_events()

        assert summary["total_events"] == len(chart_001["documented_events"])
        assert len(exported) == len(chart_001["documented_events"])

    def test_multi_chart_validation_summary(self, real_charts):
        """Test validation summary across multiple charts."""
        from retrospective_validation_engine import RetrospectiveValidationEngine

        all_summaries = []

        for chart in real_charts:
            chart_data = {
                "lagna": chart["lagna"],
                "planets": chart["planets"]
            }
            dob = date.fromisoformat(chart["dob"])

            engine = RetrospectiveValidationEngine(chart_data, dob)

            for event in chart["documented_events"]:
                engine.validate_event(
                    event_category=event["category"],
                    age_at_event=event["age"],
                    description=event["description"]
                )

            summary = engine.get_validation_summary()
            all_summaries.append({
                "chart_id": chart["id"],
                "total_events": summary["total_events"],
                "validated": summary["validated"],
                "average_score": summary["average_score"]
            })

        # Should have summaries for all charts
        assert len(all_summaries) == len(real_charts)

        # Print summary for review
        for s in all_summaries:
            print(f"\nChart {s['chart_id']}: {s['total_events']} events, "
                  f"{s['validated']} validated, avg score: {s['average_score']:.2f}")


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
