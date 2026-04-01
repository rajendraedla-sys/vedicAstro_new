"""
Phase 2 Architecture Tests - Agent Orchestration

Tests for:
- SessionState TypedDict
- ChartDigestFilter
- LAGNA_VERIFY node
- State machine routing
- 6-Layer Timing Engine
"""

import pytest
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from session_state import (
    SessionState,
    create_initial_state,
    transition_state,
    check_prediction_gate,
    is_valid_transition,
    calculate_actual_confidence,
    VALID_TRANSITIONS
)

from chart_digest_filter import (
    ChartDigestFilter,
    filter_chart_for_agent
)

from nodes.lagna_verify import (
    get_lagna_physical_traits,
    generate_lagna_questions,
    LAGNA_PHYSICAL_TRAITS
)

from timing_engine import (
    TimingEngine,
    compute_timing_for_prediction,
    TOPIC_HOUSES,
    PLANET_SIGNIFICATIONS
)


# ============================================================================
# SESSION STATE TESTS
# ============================================================================

class TestSessionState:
    """Tests for SessionState management."""

    def test_create_initial_state(self):
        """Test initial state creation."""
        state = create_initial_state(
            session_id="test-123",
            user_id=1,
            birth_date="1990-04-15",
            birth_time="14:30",
            birth_place="Mumbai"
        )

        assert state["session_id"] == "test-123"
        assert state["user_id"] == 1
        assert state["current_state"] == "INIT"
        assert state["trust_score"] == 0.0
        assert state["lagna_confirmed"] == False

    def test_reliability_multiplier_birth_certificate(self):
        """Test reliability multiplier for birth certificate."""
        state = create_initial_state(
            session_id="test",
            user_id=1,
            birth_date="1990-01-01",
            birth_time="12:00",
            birth_place="Delhi",
            reliability_source="birth_certificate"
        )

        assert state["reliability_multiplier"] == 1.0

    def test_reliability_multiplier_mothers_memory(self):
        """Test reliability multiplier for mother's memory."""
        state = create_initial_state(
            session_id="test",
            user_id=1,
            birth_date="1990-01-01",
            birth_time="12:00",
            birth_place="Delhi",
            reliability_source="mothers_memory"
        )

        assert state["reliability_multiplier"] == 0.55

    def test_transition_state(self):
        """Test state transition."""
        state = create_initial_state(
            session_id="test",
            user_id=1,
            birth_date="1990-01-01",
            birth_time="12:00",
            birth_place="Delhi"
        )

        state = transition_state(state, "COMPUTING")

        assert state["current_state"] == "COMPUTING"
        assert state["previous_state"] == "INIT"
        assert "COMPUTING" in state["state_history"]

    def test_valid_transitions(self):
        """Test valid state transitions."""
        assert is_valid_transition("INIT", "COMPUTING") == True
        assert is_valid_transition("COMPUTING", "LAGNA_VERIFY") == True
        assert is_valid_transition("LAGNA_VERIFY", "OBSERVING") == True
        assert is_valid_transition("LAGNA_VERIFY", "RECTIFYING") == True

    def test_invalid_transitions(self):
        """Test invalid state transitions."""
        assert is_valid_transition("INIT", "PREDICTING") == False
        assert is_valid_transition("COMPUTING", "DELIVERED") == False
        assert is_valid_transition("LAGNA_VERIFY", "LEARNING") == False

    def test_calculate_actual_confidence(self):
        """Test actual confidence calculation."""
        state = create_initial_state(
            session_id="test",
            user_id=1,
            birth_date="1990-01-01",
            birth_time="12:00",
            birth_place="Delhi",
            reliability_source="birth_certificate"
        )
        state["trust_score"] = 80.0

        confidence = calculate_actual_confidence(state)
        assert confidence == 80.0  # 80 * 1.0

    def test_prediction_gate_not_met(self):
        """Test prediction gate with conditions not met."""
        state = create_initial_state(
            session_id="test",
            user_id=1,
            birth_date="1990-01-01",
            birth_time="12:00",
            birth_place="Delhi"
        )
        state["trust_score"] = 50.0  # Too low
        state["events_confirmed"] = 2  # Need 3
        state["lagna_confirmed"] = True

        assert check_prediction_gate(state) == False

    def test_prediction_gate_met(self):
        """Test prediction gate with all conditions met."""
        state = create_initial_state(
            session_id="test",
            user_id=1,
            birth_date="1990-01-01",
            birth_time="12:00",
            birth_place="Delhi",
            reliability_source="birth_certificate"
        )
        state["trust_score"] = 70.0
        state["events_confirmed"] = 3
        state["lagna_confirmed"] = True

        assert check_prediction_gate(state) == True


# ============================================================================
# CHART DIGEST FILTER TESTS
# ============================================================================

class TestChartDigestFilter:
    """Tests for ChartDigestFilter."""

    @pytest.fixture
    def sample_chart(self):
        """Sample chart digest for testing."""
        return {
            "lagna": "Scorpio",
            "lagna_degree": 15.5,
            "lagna_nakshatra": "Anuradha",
            "planets": {
                "Sun": {"sign": "Aries", "house": 6, "degree": 25.0},
                "Moon": {"sign": "Cancer", "house": 9, "degree": 12.0},
                "Mars": {"sign": "Capricorn", "house": 3, "degree": 28.0}
            },
            "houses": {1: {"sign": "Scorpio"}, 7: {"sign": "Taurus"}},
            "active_dasha": {"maha_dasha": "Saturn", "antar_dasha": "Mercury"},
            "yogas": [
                {"name": "Gaja-Kesari", "strength": "strong"},
                {"name": "Hamsa", "strength": "moderate"}
            ],
            "ashtakavarga": {"Sun": {"house_1": 5}},
            "reliability_score": 0.85
        }

    def test_filter_lagna_verify_view(self, sample_chart):
        """Test Lagna verification agent view."""
        filtered = ChartDigestFilter.filter(sample_chart, "lagna_verify")

        assert "lagna" in filtered
        assert "lagna_degree" in filtered
        assert "planets" in filtered
        assert "Moon" in filtered["planets"]
        # Should not include full houses
        assert "houses" not in filtered or filtered["houses"] == {}

    def test_filter_timing_view(self, sample_chart):
        """Test timing agent view."""
        filtered = ChartDigestFilter.filter(sample_chart, "timing")

        assert "active_dasha" in filtered
        assert "ashtakavarga" in filtered
        assert "planets" in filtered

    def test_filter_embedding_view(self, sample_chart):
        """Test embedding view returns all."""
        filtered = ChartDigestFilter.filter(sample_chart, "embedding")

        assert filtered == sample_chart

    def test_filter_nested_field(self, sample_chart):
        """Test nested field extraction."""
        filtered = ChartDigestFilter.filter(sample_chart, "lagna_verify")

        assert "planets" in filtered
        assert "Moon" in filtered["planets"]

    def test_filter_array_slice(self, sample_chart):
        """Test array slicing."""
        filtered = ChartDigestFilter.filter(sample_chart, "research")

        assert "yogas" in filtered
        assert len(filtered["yogas"]) <= 5

    def test_get_context_size(self, sample_chart):
        """Test context size estimation."""
        filtered = ChartDigestFilter.filter(sample_chart, "lagna_verify")
        size = ChartDigestFilter.get_context_size(filtered)

        assert size > 0
        assert isinstance(size, int)

    def test_validate_agent_view(self):
        """Test agent view validation."""
        assert ChartDigestFilter.validate_agent_view("timing") == True
        assert ChartDigestFilter.validate_agent_view("unknown_agent") == False

    def test_get_available_agents(self):
        """Test getting available agents."""
        agents = ChartDigestFilter.get_available_agents()

        assert "lagna_verify" in agents
        assert "timing" in agents
        assert "prediction" in agents

    def test_filter_for_embedding(self, sample_chart):
        """Test embedding-specific filter."""
        filtered = ChartDigestFilter.filter_for_embedding(sample_chart)

        assert "lagna" in filtered
        assert "planets" in filtered
        # Should simplify planets
        if "Sun" in filtered.get("planets", {}):
            assert "sign" in filtered["planets"]["Sun"]


# ============================================================================
# LAGNA VERIFY TESTS
# ============================================================================

class TestLagnaVerify:
    """Tests for LAGNA_VERIFY node."""

    def test_all_12_lagnas_have_traits(self):
        """Test that all 12 Lagnas have physical traits defined."""
        lagnas = [
            "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
            "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
        ]

        for lagna in lagnas:
            traits = get_lagna_physical_traits(lagna)
            assert "build" in traits
            assert "complexion" in traits
            assert "element" in traits
            assert "distinguishing_question" in traits

    def test_generate_questions_aries(self):
        """Test question generation for Aries Lagna."""
        questions = generate_lagna_questions("Aries")

        assert len(questions) >= 3
        assert questions[0]["id"] == "lagna_build"
        assert questions[1]["id"] == "lagna_complexion"
        assert "Fire" in questions[1]["question"]

    def test_generate_questions_scorpio(self):
        """Test question generation for Scorpio Lagna (has eye question)."""
        questions = generate_lagna_questions("Scorpio")

        # Scorpio should have eye question
        eye_questions = [q for q in questions if q["id"] == "lagna_eyes"]
        assert len(eye_questions) == 1
        # Scorpio eyes are described as deep-set, penetrating, hypnotic
        question_lower = eye_questions[0]["question"].lower()
        assert "penetrating" in question_lower or "deep-set" in question_lower or "hypnotic" in question_lower

    def test_question_weights(self):
        """Test that questions have proper weights."""
        questions = generate_lagna_questions("Leo")

        for q in questions:
            assert "weight" in q
            assert q["weight"] > 0
            assert q["weight"] <= 25

    def test_distinguishing_features(self):
        """Test distinguishing features are unique per sign."""
        features = set()
        for lagna, traits in LAGNA_PHYSICAL_TRAITS.items():
            feature = traits.get("distinguishing_feature", "")
            # Most should be unique
            if feature and feature != "not specified":
                features.add(feature)

        # Should have at least 10 unique features
        assert len(features) >= 10


# ============================================================================
# TIMING ENGINE TESTS
# ============================================================================

class TestTimingEngine:
    """Tests for 6-Layer Timing Engine."""

    @pytest.fixture
    def sample_chart(self):
        """Sample chart for timing tests."""
        return {
            "lagna": "Scorpio",
            "planets": {
                "Sun": {"sign": "Aries", "sign_num": 1, "house": 6, "degree": 15.0},
                "Moon": {"sign": "Cancer", "sign_num": 4, "house": 9, "degree": 12.0},
                "Mars": {"sign": "Capricorn", "sign_num": 10, "house": 3, "degree": 28.0},
                "Jupiter": {"sign": "Sagittarius", "sign_num": 9, "house": 2, "degree": 5.0},
                "Saturn": {"sign": "Aquarius", "sign_num": 11, "house": 4, "degree": 20.0},
                "Lagna": {"sign": "Scorpio", "sign_num": 8, "degree": 15.0}
            },
            "houses": {},
            "active_dasha": {
                "maha_dasha": "Saturn",
                "antar_dasha": "Mercury",
                "antar_start": "2024-01",
                "antar_end": "2026-06"
            },
            "ashtakavarga": {
                "Sun": {"house_10": 5, "house_6": 4},
                "Jupiter": {"house_10": 6, "house_2": 5}
            },
            "shadbala": {
                "Sun": 100,
                "Moon": 110,
                "Jupiter": 120
            },
            "gochara": {
                "current_gochara": {
                    "Jupiter": {"house_from_moon": 9, "is_favorable": True},
                    "Saturn": {"house_from_moon": 11, "is_favorable": True}
                },
                "sade_sati": {"is_active": False}
            }
        }

    def test_topic_houses_defined(self):
        """Test all topics have house mappings."""
        expected_topics = ["career", "marriage", "wealth", "children", "health"]

        for topic in expected_topics:
            assert topic in TOPIC_HOUSES
            assert len(TOPIC_HOUSES[topic]) >= 2

    def test_timing_engine_initialization(self, sample_chart):
        """Test timing engine initializes correctly."""
        engine = TimingEngine(sample_chart)

        assert engine.chart == sample_chart
        assert engine.active_dasha["maha_dasha"] == "Saturn"

    def test_compute_timing_windows_career(self, sample_chart):
        """Test computing timing windows for career."""
        engine = TimingEngine(sample_chart)
        windows = engine.compute_timing_windows("career", months_ahead=12)

        assert isinstance(windows, list)
        # Should find some windows
        if windows:
            assert windows[0].confidence > 0
            assert windows[0].layers_aligned >= 1

    def test_timing_windows_sorted_by_confidence(self, sample_chart):
        """Test that timing windows are sorted by confidence."""
        engine = TimingEngine(sample_chart)
        windows = engine.compute_timing_windows("career", months_ahead=12)

        if len(windows) >= 2:
            for i in range(len(windows) - 1):
                assert windows[i].confidence >= windows[i + 1].confidence

    def test_get_summary(self, sample_chart):
        """Test timing summary generation."""
        engine = TimingEngine(sample_chart)
        summary = engine.get_summary("career")

        assert "topic" in summary
        assert "status" in summary
        assert summary["topic"] == "career"

    def test_dasha_analysis(self, sample_chart):
        """Test dasha analysis layer."""
        engine = TimingEngine(sample_chart)
        # Access private method for testing
        dasha = engine._analyze_dasha([10, 6, 2])

        assert "maha_dasha" in dasha
        assert "alignment" in dasha
        assert dasha["maha_dasha"] == "Saturn"

    def test_convenience_function(self, sample_chart):
        """Test convenience function."""
        windows = compute_timing_for_prediction(sample_chart, "marriage")

        assert isinstance(windows, list)
        if windows:
            assert "period" in windows[0]
            assert "confidence" in windows[0]


# ============================================================================
# STATE MACHINE ROUTING TESTS
# ============================================================================

class TestStateMachineRouting:
    """Tests for state machine routing logic."""

    def test_lagna_mismatch_routes_to_rectify(self):
        """Test that Lagna mismatch routes to rectification."""
        from state_machine import route_after_lagna_verify

        state = {"lagna_mismatch": True, "lagna_confirmed": False}
        result = route_after_lagna_verify(state)

        assert result == "rectify"

    def test_lagna_confirmed_routes_to_observe(self):
        """Test that Lagna confirmation routes to observe."""
        from state_machine import route_after_lagna_verify

        state = {"lagna_mismatch": False, "lagna_confirmed": True}
        result = route_after_lagna_verify(state)

        assert result == "observe"

    def test_observation_complete_routes_to_validate(self):
        """Test observation completion routes to validate."""
        from state_machine import route_after_observe

        state = {
            "observable_profile": {"career_function": "Engineer"},
            "events_confirmed": 1
        }
        result = route_after_observe(state)

        assert result == "validate"

    def test_observation_incomplete_continues(self):
        """Test incomplete observation continues observing."""
        from state_machine import route_after_observe

        state = {
            "observable_profile": {},
            "events_confirmed": 0
        }
        result = route_after_observe(state)

        assert result == "continue"

    def test_validation_gate_met_routes_to_research(self):
        """Test validation gate met routes to research."""
        from state_machine import route_after_validate

        state = {
            "trust_score": 90,
            "reliability_multiplier": 0.8,  # 90 * 0.8 = 72 >= 65
            "events_confirmed": 3,
            "lagna_confirmed": True,
            "validation_mismatches": 0
        }
        result = route_after_validate(state)

        assert result == "research"

    def test_validation_gate_not_met_continues(self):
        """Test validation gate not met continues."""
        from state_machine import route_after_validate

        state = {
            "trust_score": 50,
            "reliability_multiplier": 0.8,  # 50 * 0.8 = 40 < 65
            "events_confirmed": 3,
            "lagna_confirmed": True,
            "validation_mismatches": 0
        }
        result = route_after_validate(state)

        assert result == "continue"

    def test_many_mismatches_routes_to_rectify(self):
        """Test many validation mismatches routes to rectify."""
        from state_machine import route_after_validate

        state = {
            "trust_score": 50,
            "reliability_multiplier": 0.8,
            "events_confirmed": 2,
            "lagna_confirmed": True,
            "validation_mismatches": 3
        }
        result = route_after_validate(state)

        assert result == "rectify"


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestPhase2Integration:
    """Integration tests for Phase 2 components."""

    def test_session_state_with_chart_filter(self):
        """Test SessionState works with ChartDigestFilter."""
        state = create_initial_state(
            session_id="test",
            user_id=1,
            birth_date="1990-01-01",
            birth_time="12:00",
            birth_place="Delhi"
        )

        # Simulate chart computation
        state["chart_digest"] = {
            "lagna": "Aries",
            "planets": {"Sun": {"sign": "Aries"}},
            "active_dasha": {"maha_dasha": "Sun"}
        }

        # Filter for agent
        filtered = ChartDigestFilter.filter(state["chart_digest"], "timing")

        assert "active_dasha" in filtered

    def test_timing_engine_with_real_chart_structure(self):
        """Test timing engine with realistic chart structure."""
        chart = {
            "lagna": "Taurus",
            "planets": {
                "Sun": {"sign": "Leo", "sign_num": 5, "house": 4, "degree": 10.0},
                "Moon": {"sign": "Cancer", "sign_num": 4, "house": 3, "degree": 15.0},
                "Lagna": {"sign": "Taurus", "sign_num": 2, "degree": 20.0}
            },
            "active_dasha": {
                "maha_dasha": "Venus",
                "antar_dasha": "Jupiter"
            },
            "ashtakavarga": {},
            "shadbala": {},
            "gochara": {"current_gochara": {}}
        }

        engine = TimingEngine(chart)
        summary = engine.get_summary("wealth")

        assert summary["topic"] == "wealth"

    def test_all_modules_importable(self):
        """Test all Phase 2 modules import correctly."""
        from session_state import SessionState, create_initial_state
        from chart_digest_filter import ChartDigestFilter
        from nodes.lagna_verify import lagna_verify_node
        from timing_engine import TimingEngine

        assert callable(create_initial_state)
        assert callable(ChartDigestFilter.filter)
        assert callable(lagna_verify_node)
        assert TimingEngine is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
