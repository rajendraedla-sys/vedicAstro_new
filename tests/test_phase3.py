"""
Phase 3 Test Suite: 6-Layer Timing Engine Complete Implementation

Tests for:
- Full Ashtakavarga computation
- Complete Shadbala calculation
- Degree-level precision
- Timing window combination
- Prediction agent integration
"""

import pytest
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from ashtakavarga import (
    compute_bhinnashtakavarga,
    compute_sarvashtakavarga,
    compute_full_ashtakavarga,
    get_transit_bindu_gate,
    get_house_strength_assessment
)

from shadbala import (
    compute_uchcha_bala,
    compute_dig_bala,
    compute_sthana_bala,
    compute_kala_bala,
    compute_full_shadbala,
    get_shadbala_for_timing
)

from degree_precision import (
    is_vargottama,
    is_pushkara_navamsa,
    is_pushkara_degree,
    is_gandanta,
    compute_combustion,
    compute_aspect_strength,
    compute_full_degree_analysis,
    analyze_planet_degree
)

from timing_window_combiner import (
    compute_layer_score,
    detect_triple_alignment,
    calculate_combined_confidence,
    combine_timing_windows,
    compute_probability_distribution,
    rank_windows,
    TimingLayer, CombinedWindow, WindowPriority
)

from timing_engine_v2 import (
    EnhancedTimingEngine,
    compute_enhanced_timing,
    get_timing_for_prediction_agent
)


# ============================================================================
# Test Fixtures
# ============================================================================

@pytest.fixture
def sample_planets():
    """Sample planetary positions for testing."""
    return {
        "Sun": {"sign": "Aries", "longitude": 15.5, "house": 1, "dignity": "exalted"},
        "Moon": {"sign": "Taurus", "longitude": 45.0, "house": 2, "dignity": "exalted"},
        "Mars": {"sign": "Capricorn", "longitude": 288.5, "house": 10, "dignity": "exalted"},
        "Mercury": {"sign": "Pisces", "longitude": 350.0, "house": 12, "dignity": "debilitated"},
        "Jupiter": {"sign": "Cancer", "longitude": 95.0, "house": 4, "dignity": "exalted"},
        "Venus": {"sign": "Pisces", "longitude": 345.0, "house": 12, "dignity": "exalted"},
        "Saturn": {"sign": "Libra", "longitude": 200.0, "house": 7, "dignity": "exalted"}
    }


@pytest.fixture
def sample_chart_digest(sample_planets):
    """Sample chart digest for testing."""
    return {
        "lagna": "Aries",
        "planets": sample_planets,
        "active_dasha": {
            "maha_dasha": "Jupiter",
            "antar_dasha": "Venus",
            "antar_start": "2024-01",
            "antar_end": "2027-05"
        },
        "gochara": {
            "current_gochara": {
                "Jupiter": {"house_from_moon": 5, "is_favorable": True},
                "Saturn": {"house_from_moon": 10, "is_favorable": False}
            },
            "sade_sati": {"is_active": False}
        },
        "varshaphala": {
            "year_lord": {"year_lord": "Venus"},
            "muntha": {"muntha_house": 10},
            "summary": {"overall_assessment": "favorable"}
        }
    }


# ============================================================================
# Ashtakavarga Tests
# ============================================================================

class TestAshtakavarga:
    """Tests for Ashtakavarga computation."""

    def test_compute_bhinnashtakavarga(self, sample_planets):
        """Test Bhinnashtakavarga computation."""
        bav = compute_bhinnashtakavarga(sample_planets, "Aries")

        # Should have 7 planets
        assert len(bav) == 7

        # Each planet should have 12 houses
        for planet, houses in bav.items():
            assert len(houses) == 12
            assert all(h in houses for h in range(1, 13))

        # Bindus should be non-negative
        for planet, houses in bav.items():
            for house, bindus in houses.items():
                assert bindus >= 0

    def test_compute_sarvashtakavarga(self, sample_planets):
        """Test Sarvashtakavarga computation."""
        bav = compute_bhinnashtakavarga(sample_planets, "Aries")
        sav = compute_sarvashtakavarga(bav)

        # Should have 12 houses
        assert len(sav) == 12

        # Total should be reasonable (typical range 200-400)
        total = sum(sav.values())
        assert 150 <= total <= 450

    def test_compute_full_ashtakavarga(self, sample_planets):
        """Test full Ashtakavarga analysis."""
        av = compute_full_ashtakavarga(sample_planets, "Aries")

        assert "bhinnashtakavarga" in av
        assert "sarvashtakavarga" in av
        assert "house_strength" in av
        assert "total_bindus" in av
        assert "strongest_house" in av
        assert "weakest_house" in av
        assert "summary" in av

    def test_transit_bindu_gate(self, sample_planets):
        """Test transit bindu gate calculation."""
        bav = compute_bhinnashtakavarga(sample_planets, "Aries")

        # Test gate classifications
        gate, bindus = get_transit_bindu_gate(bav, "Jupiter", 1)
        assert gate in ["excellent", "open", "partial", "blocked"]
        assert bindus >= 0

    def test_house_strength_assessment(self, sample_planets):
        """Test house strength assessment."""
        bav = compute_bhinnashtakavarga(sample_planets, "Aries")
        sav = compute_sarvashtakavarga(bav)
        assessment = get_house_strength_assessment(sav)

        assert len(assessment) == 12
        for house, strength in assessment.items():
            assert strength in ["excellent", "strong", "average", "weak", "afflicted"]


# ============================================================================
# Shadbala Tests
# ============================================================================

class TestShadbala:
    """Tests for Shadbala computation."""

    def test_uchcha_bala(self):
        """Test exaltation strength calculation."""
        # Sun exalted at Aries 10°
        sun_exalt = compute_uchcha_bala("Sun", 10.0)
        assert sun_exalt == 60  # Maximum at exact exaltation

        # Sun debilitated at Libra 10° (190°)
        sun_debil = compute_uchcha_bala("Sun", 190.0)
        assert sun_debil < 10  # Near minimum at debilitation

    def test_dig_bala(self):
        """Test directional strength calculation."""
        # Sun strong in 10th house
        sun_10 = compute_dig_bala("Sun", 10)
        assert sun_10 == 60

        # Sun weak in 4th house (opposite)
        sun_4 = compute_dig_bala("Sun", 4)
        assert sun_4 == 0

        # Jupiter strong in 1st house
        jupiter_1 = compute_dig_bala("Jupiter", 1)
        assert jupiter_1 == 60

    def test_sthana_bala(self):
        """Test positional strength calculation."""
        sthana = compute_sthana_bala("Sun", 10.0, 10, "exalted", 1)

        assert "uchcha_bala" in sthana
        assert "kendradi_bala" in sthana
        assert "total" in sthana
        assert sthana["total"] > 0

    def test_kala_bala(self):
        """Test temporal strength calculation."""
        kala = compute_kala_bala(
            planet="Sun",
            is_day_birth=True,
            moon_phase_day=8,
            weekday=0  # Sunday
        )

        assert "nathonnatha_bala" in kala
        assert "vara_bala" in kala
        assert "total" in kala

        # Sun should have Vara Bala on Sunday
        assert kala["vara_bala"] == 45

    def test_full_shadbala(self, sample_planets):
        """Test complete Shadbala calculation."""
        shadbala = compute_full_shadbala(sample_planets, "Aries", None, True)

        assert "planets" in shadbala
        assert "summary" in shadbala

        # Check all planets have Shadbala
        for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
            assert planet in shadbala["planets"]
            assert "total_rupas" in shadbala["planets"][planet]
            assert "is_adequate" in shadbala["planets"][planet]

    def test_shadbala_for_timing(self, sample_planets):
        """Test Shadbala extraction for timing."""
        shadbala = compute_full_shadbala(sample_planets, "Aries")

        result = get_shadbala_for_timing(
            shadbala,
            topic_houses=[10, 6, 2],
            planet_significations={
                "Sun": [1, 9, 10],
                "Saturn": [6, 8, 10, 12]
            }
        )

        assert "planets" in result
        assert "overall_modifier" in result
        assert 0.7 <= result["overall_modifier"] <= 1.3


# ============================================================================
# Degree Precision Tests
# ============================================================================

class TestDegreePrecision:
    """Tests for degree-level precision analysis."""

    def test_vargottama_detection(self):
        """Test Vargottama detection."""
        # Aries 0-3.33° is Vargottama (Aries navamsa in Aries rashi)
        assert is_vargottama(1.0) == True
        assert is_vargottama(3.0) == True

        # Aries 10° is not Vargottama
        assert is_vargottama(10.0) == False

        # Taurus 13.33-16.67° is Vargottama
        assert is_vargottama(45.0) == True  # 15° Taurus

    def test_pushkara_navamsa(self):
        """Test Pushkara Navamsa detection."""
        # Aries 7th navamsa (20-23.33°) is Pushkara
        assert is_pushkara_navamsa(21.0) == True

        # Cancer 1st navamsa is Pushkara
        assert is_pushkara_navamsa(91.0) == True

    def test_pushkara_degree(self):
        """Test Pushkara degree detection."""
        # Aries 21° is Pushkara
        assert is_pushkara_degree(21.0, tolerance=1.0) == True

        # Aries 15° is not Pushkara
        assert is_pushkara_degree(15.0, tolerance=1.0) == False

    def test_gandanta_detection(self):
        """Test Gandanta zone detection."""
        # End of Cancer (26.67-30°) is Gandanta
        is_gand, gand_type = is_gandanta(118.0)  # ~28° Cancer
        assert is_gand == True
        assert gand_type == "ending"

        # Start of Leo (0-3.33°) is Gandanta
        is_gand, gand_type = is_gandanta(121.0)  # ~1° Leo
        assert is_gand == True
        assert gand_type == "beginning"

        # Middle of Cancer is not Gandanta
        is_gand, _ = is_gandanta(105.0)  # 15° Cancer
        assert is_gand == False

    def test_combustion_calculation(self):
        """Test combustion calculation."""
        # Mercury at 14° from Sun (combust)
        sun_lon = 10.0
        mercury_lon = 24.0

        result = compute_combustion("Mercury", mercury_lon, sun_lon)
        assert result["is_combust"] == True

        # Mercury at 20° from Sun (not combust)
        mercury_lon = 30.0
        result = compute_combustion("Mercury", mercury_lon, sun_lon)
        assert result["is_combust"] == False

    def test_aspect_strength(self):
        """Test aspect calculation."""
        # Conjunction (0°)
        result = compute_aspect_strength(10.0, 10.5)
        assert result["aspect"] == "conjunction"
        assert result["is_exact"] == True

        # Opposition (180°)
        result = compute_aspect_strength(10.0, 190.0)
        assert result["aspect"] == "opposition"

        # Trine (120°)
        result = compute_aspect_strength(10.0, 130.0)
        assert result["aspect"] == "trine"

    def test_full_degree_analysis(self, sample_planets):
        """Test complete degree analysis."""
        analysis = compute_full_degree_analysis(sample_planets)

        assert "planets" in analysis
        assert "aspects" in analysis
        assert "summary" in analysis

        # Check each planet has required fields
        for planet, data in analysis["planets"].items():
            assert "vargottama" in data
            assert "pushkara_navamsa" in data
            assert "combustion" in data
            assert "confidence_modifier" in data


# ============================================================================
# Timing Window Combiner Tests
# ============================================================================

class TestTimingWindowCombiner:
    """Tests for timing window combination."""

    def test_compute_layer_score_dasha(self):
        """Test dasha layer score computation."""
        dasha_data = {"alignment": "strong", "maha_dasha": "Jupiter", "antar_dasha": "Venus"}
        layer = compute_layer_score(dasha_data, "dasha")

        assert layer.name == "dasha"
        assert layer.score == 90
        assert layer.active == True

    def test_compute_layer_score_gochara(self):
        """Test gochara layer score computation."""
        gochara_data = {
            "available": True,
            "planets": {
                "Jupiter": {"favorable": True, "in_topic_house": True},
                "Saturn": {"favorable": False, "in_topic_house": False}
            },
            "sade_sati_active": False
        }
        layer = compute_layer_score(gochara_data, "gochara")

        assert layer.name == "gochara"
        assert layer.score >= 60
        assert layer.active == True

    def test_detect_triple_alignment(self):
        """Test triple alignment detection."""
        layers = {
            "dasha": TimingLayer("dasha", 80, 0.3, True, {}),
            "gochara": TimingLayer("gochara", 75, 0.2, True, {}),
            "tajaka": TimingLayer("tajaka", 70, 0.15, True, {})
        }

        assert detect_triple_alignment(layers) == True

        # Remove one active
        layers["tajaka"] = TimingLayer("tajaka", 40, 0.15, False, {})
        assert detect_triple_alignment(layers) == False

    def test_calculate_combined_confidence(self):
        """Test combined confidence calculation."""
        layers = {
            "dasha": TimingLayer("dasha", 80, 0.3, True, {}),
            "gochara": TimingLayer("gochara", 70, 0.2, True, {}),
            "ashtakavarga": TimingLayer("ashtakavarga", 60, 0.15, True, {})
        }

        confidence = calculate_combined_confidence(layers, triple_aligned=False)
        assert 50 <= confidence <= 100

        # With triple alignment should be higher
        confidence_triple = calculate_combined_confidence(layers, triple_aligned=True)
        assert confidence_triple > confidence

    def test_combine_timing_windows(self):
        """Test window combination."""
        windows = combine_timing_windows(
            topic="career",
            dasha_analysis={"alignment": "strong"},
            gochara_analysis={"available": True, "planets": {}},
            ashtakavarga_analysis={"available": True, "overall_gate": "open"},
            tajaka_analysis={"available": True, "overall": "favorable", "muntha_supports_topic": True},
            degree_analysis={"factors": [], "total_confidence_modifier": 5},
            shadbala_analysis={"available": True, "overall_gate": "pass"},
            months_ahead=12
        )

        assert len(windows) > 0
        assert all(isinstance(w, CombinedWindow) for w in windows)

        # Windows should be sorted by confidence
        confidences = [w.confidence for w in windows]
        assert confidences == sorted(confidences, reverse=True)

    def test_rank_windows(self):
        """Test window ranking."""
        windows = [
            CombinedWindow(
                period="2024-06", start_date="2024-06-01", end_date="2024-06-30",
                confidence=85, priority=WindowPriority.PRIMARY, layers_aligned=5,
                triple_aligned=True, layer_breakdown={}, primary_factor="dasha",
                supporting_factors=["gochara"], quarterly_position="Q2",
                probability=0.85, description="Test"
            ),
            CombinedWindow(
                period="2024-07", start_date="2024-07-01", end_date="2024-07-30",
                confidence=65, priority=WindowPriority.SECONDARY, layers_aligned=3,
                triple_aligned=False, layer_breakdown={}, primary_factor="gochara",
                supporting_factors=[], quarterly_position="Q3",
                probability=0.65, description="Test"
            )
        ]

        ranked = rank_windows(windows)

        assert "primary_windows" in ranked
        assert "secondary_windows" in ranked
        assert "summary" in ranked

    def test_probability_distribution(self):
        """Test probability distribution computation."""
        windows = combine_timing_windows(
            topic="marriage",
            dasha_analysis={"alignment": "moderate"},
            gochara_analysis={"available": False},
            ashtakavarga_analysis={"available": False},
            tajaka_analysis={"available": False},
            degree_analysis={"factors": []},
            shadbala_analysis={"available": False},
            months_ahead=24
        )

        dist = compute_probability_distribution(windows, years=2)

        assert "yearly_distribution" in dist
        assert "quarterly_distribution" in dist
        assert "best_single_period" in dist


# ============================================================================
# Enhanced Timing Engine Tests
# ============================================================================

class TestEnhancedTimingEngine:
    """Tests for the enhanced timing engine."""

    def test_engine_initialization(self, sample_chart_digest):
        """Test engine initialization."""
        engine = EnhancedTimingEngine(sample_chart_digest)

        assert engine.planets is not None
        assert engine.ashtakavarga is not None
        assert engine.shadbala is not None
        assert engine.degree_analysis is not None

    def test_analyze_timing(self, sample_chart_digest):
        """Test timing analysis."""
        engine = EnhancedTimingEngine(sample_chart_digest)
        analysis = engine.analyze_timing("career", months_ahead=12)

        assert analysis.topic == "career"
        assert len(analysis.windows) > 0
        assert analysis.probability_distribution is not None
        assert analysis.ranked_windows is not None
        assert analysis.recommendation is not None
        assert analysis.confidence_modifiers is not None

    def test_get_timing_for_prediction(self, sample_chart_digest):
        """Test timing for prediction agent."""
        engine = EnhancedTimingEngine(sample_chart_digest)
        result = engine.get_timing_for_prediction("career")

        assert "topic" in result
        assert "primary_windows" in result
        assert "recommendation" in result
        assert "timing_confidence_factor" in result
        assert 0.5 <= result["timing_confidence_factor"] <= 1.5

    def test_convenience_functions(self, sample_chart_digest):
        """Test convenience functions."""
        # compute_enhanced_timing
        result = compute_enhanced_timing(sample_chart_digest, "wealth")
        assert "topic" in result
        assert "windows" in result

        # get_timing_for_prediction_agent
        result = get_timing_for_prediction_agent(sample_chart_digest, "marriage")
        assert "primary_windows" in result
        assert "timing_confidence_factor" in result


# ============================================================================
# Integration Tests
# ============================================================================

class TestPhase3Integration:
    """Integration tests for Phase 3 components."""

    def test_full_timing_pipeline(self, sample_chart_digest):
        """Test complete timing pipeline."""
        # Initialize engine
        engine = EnhancedTimingEngine(sample_chart_digest)

        # Analyze multiple topics
        for topic in ["career", "marriage", "wealth"]:
            analysis = engine.analyze_timing(topic, months_ahead=6)

            # Verify all components present
            assert len(analysis.windows) > 0
            assert analysis.layer_analysis is not None
            assert all(layer in analysis.layer_analysis
                       for layer in ["dasha", "gochara", "ashtakavarga",
                                     "tajaka", "degree", "shadbala"])

    def test_ashtakavarga_integration(self, sample_planets):
        """Test Ashtakavarga integrates with timing."""
        av = compute_full_ashtakavarga(sample_planets, "Aries")

        # Should be usable in timing analysis
        assert av["total_bindus"] > 0
        assert av["summary"]["overall_strength"] in ["strong", "average", "weak"]

    def test_shadbala_integration(self, sample_planets):
        """Test Shadbala integrates with timing."""
        shadbala = compute_full_shadbala(sample_planets, "Aries")

        # Should provide strength data for all planets
        assert len(shadbala["planets"]) == 7
        assert shadbala["summary"]["overall_assessment"] in ["excellent", "good", "average", "weak"]

    def test_degree_integration(self, sample_planets):
        """Test degree precision integrates with timing."""
        analysis = compute_full_degree_analysis(sample_planets)

        # Should provide modifiers
        assert "summary" in analysis
        assert isinstance(analysis["summary"]["total_confidence_modifier"], (int, float))

    def test_all_modules_importable(self):
        """Test all Phase 3 modules can be imported."""
        from ashtakavarga import compute_full_ashtakavarga
        from shadbala import compute_full_shadbala
        from degree_precision import compute_full_degree_analysis
        from timing_window_combiner import combine_timing_windows
        from timing_engine_v2 import EnhancedTimingEngine

        assert callable(compute_full_ashtakavarga)
        assert callable(compute_full_shadbala)
        assert callable(compute_full_degree_analysis)
        assert callable(combine_timing_windows)
        assert callable(EnhancedTimingEngine)


# ============================================================================
# Run Tests
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
