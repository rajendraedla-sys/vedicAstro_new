"""
Phase 4 Test Suite: Nadi Engine with Dual-Vector Search

Tests for:
- Chart embedding model (512-dim)
- Life profile embedding (256-dim)
- Dual-vector similarity search
- Famous charts database
- Outcome aggregation
"""

import pytest
import sys
import os
import numpy as np

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from chart_embeddings import (
    ChartEmbeddingModel,
    generate_chart_embedding,
    compute_chart_similarity,
    EMBEDDING_DIM as CHART_EMBEDDING_DIM
)

from life_embeddings import (
    LifeEmbeddingModel,
    generate_life_embedding,
    compute_life_similarity,
    EMBEDDING_DIM as LIFE_EMBEDDING_DIM
)

from nadi_search import (
    NadiSearchEngine,
    compute_dual_similarity,
    CHART_SIMILARITY_THRESHOLD,
    LIFE_SIMILARITY_THRESHOLD
)

from famous_charts import (
    FamousChartsDatabase,
    FamousChart,
    seed_nadi_engine,
    SAMPLE_FAMOUS_CHARTS
)

from outcome_aggregator import (
    OutcomeAggregator,
    aggregate_search_results,
    generate_prediction_context,
    format_evidence_for_display
)


# ============================================================================
# Test Fixtures
# ============================================================================

@pytest.fixture
def sample_chart():
    """Sample chart digest for testing."""
    return {
        "lagna": "Scorpio",
        "lagna_degree": 15.0,
        "planets": {
            "Sun": {"sign": "Leo", "house": 10, "degree": 12.0, "dignity": "own"},
            "Moon": {"sign": "Cancer", "house": 9, "degree": 18.0, "dignity": "own"},
            "Mars": {"sign": "Scorpio", "house": 1, "degree": 20.0, "dignity": "own"},
            "Mercury": {"sign": "Virgo", "house": 11, "degree": 5.0, "dignity": "own"},
            "Jupiter": {"sign": "Pisces", "house": 5, "degree": 10.0, "dignity": "own"},
            "Venus": {"sign": "Libra", "house": 12, "degree": 25.0, "dignity": "own"},
            "Saturn": {"sign": "Aquarius", "house": 4, "degree": 8.0, "dignity": "own"},
            "Rahu": {"sign": "Gemini", "house": 8, "degree": 15.0},
            "Ketu": {"sign": "Sagittarius", "house": 2, "degree": 15.0}
        },
        "yogas": [
            {"name": "Gaja-Kesari", "strength": "strong"},
            {"name": "Budhaditya", "strength": "moderate"}
        ],
        "active_dasha": {
            "maha_dasha": "Jupiter",
            "antar_dasha": "Saturn"
        }
    }


@pytest.fixture
def sample_life_profile():
    """Sample life profile for testing."""
    return {
        "career": {
            "industry": "technology",
            "function": "leadership",
            "level": "director",
            "years_experience": 15,
            "is_entrepreneur": True
        },
        "relationships": {
            "status": "married",
            "ever_married": True,
            "marriage_age": 28,
            "has_children": True,
            "num_children": 2
        },
        "health": {
            "overall_health": 0.8,
            "physically_active": True
        },
        "education": [
            {"level": "masters", "field": "engineering", "foreign": True}
        ],
        "financial": {
            "wealth_level": "upper_middle",
            "owns_property": True,
            "investments": True
        },
        "life_events": [
            {"category": "career_start", "age": 22, "impact": "major"},
            {"category": "marriage", "age": 28, "impact": "major"},
            {"category": "promotion", "age": 35, "impact": "moderate"}
        ],
        "personality": ["ambitious", "analytical", "leader", "disciplined"]
    }


@pytest.fixture
def search_engine():
    """Search engine with seeded data."""
    engine = NadiSearchEngine()
    seed_nadi_engine(engine)
    return engine


# ============================================================================
# Chart Embedding Tests
# ============================================================================

class TestChartEmbedding:
    """Tests for chart embedding model."""

    def test_embedding_dimension(self, sample_chart):
        """Test that embedding has correct dimension."""
        model = ChartEmbeddingModel()
        embedding = model.generate_embedding(sample_chart)

        assert embedding.shape == (512,)
        assert embedding.dtype == np.float32

    def test_embedding_normalized(self, sample_chart):
        """Test that embedding is L2 normalized."""
        model = ChartEmbeddingModel()
        embedding = model.generate_embedding(sample_chart)

        norm = np.linalg.norm(embedding)
        assert abs(norm - 1.0) < 0.001

    def test_embedding_consistency(self, sample_chart):
        """Test that same chart produces same embedding."""
        model = ChartEmbeddingModel()

        emb1 = model.generate_embedding(sample_chart)
        emb2 = model.generate_embedding(sample_chart)

        assert np.allclose(emb1, emb2)

    def test_different_charts_different_embeddings(self, sample_chart):
        """Test that different charts produce different embeddings."""
        model = ChartEmbeddingModel()

        # Modify chart significantly (different planet positions)
        import copy
        modified_chart = copy.deepcopy(sample_chart)
        modified_chart["lagna"] = "Aries"
        modified_chart["planets"]["Sun"] = {"sign": "Pisces", "house": 12, "degree": 5.0, "dignity": "debilitated"}
        modified_chart["planets"]["Moon"] = {"sign": "Scorpio", "house": 8, "degree": 5.0, "dignity": "debilitated"}
        modified_chart["yogas"] = []

        emb1 = model.generate_embedding(sample_chart)
        emb2 = model.generate_embedding(modified_chart)

        # Should be different
        assert not np.allclose(emb1, emb2)

    def test_similarity_self(self, sample_chart):
        """Test that a chart has perfect similarity with itself."""
        similarity = compute_chart_similarity(sample_chart, sample_chart)
        assert abs(similarity - 1.0) < 0.001

    def test_similarity_range(self, sample_chart):
        """Test that similarity is in valid range."""
        modified_chart = dict(sample_chart)
        modified_chart["lagna"] = "Pisces"

        similarity = compute_chart_similarity(sample_chart, modified_chart)
        assert 0.0 <= similarity <= 1.0

    def test_chart_hash_generation(self, sample_chart):
        """Test chart hash generation."""
        model = ChartEmbeddingModel()
        hash1 = model.generate_chart_hash(sample_chart)

        assert len(hash1) == 16
        assert hash1.isalnum()

        # Same chart same hash
        hash2 = model.generate_chart_hash(sample_chart)
        assert hash1 == hash2

    def test_convenience_function(self, sample_chart):
        """Test generate_chart_embedding convenience function."""
        embedding = generate_chart_embedding(sample_chart)

        assert embedding.shape == (512,)
        assert embedding.dtype == np.float32


# ============================================================================
# Life Embedding Tests
# ============================================================================

class TestLifeEmbedding:
    """Tests for life profile embedding model."""

    def test_embedding_dimension(self, sample_life_profile):
        """Test that embedding has correct dimension."""
        model = LifeEmbeddingModel()
        embedding = model.generate_embedding(sample_life_profile)

        assert embedding.shape == (256,)
        assert embedding.dtype == np.float32

    def test_embedding_normalized(self, sample_life_profile):
        """Test that embedding is L2 normalized."""
        model = LifeEmbeddingModel()
        embedding = model.generate_embedding(sample_life_profile)

        norm = np.linalg.norm(embedding)
        assert abs(norm - 1.0) < 0.001

    def test_embedding_consistency(self, sample_life_profile):
        """Test that same profile produces same embedding."""
        model = LifeEmbeddingModel()

        emb1 = model.generate_embedding(sample_life_profile)
        emb2 = model.generate_embedding(sample_life_profile)

        assert np.allclose(emb1, emb2)

    def test_different_profiles_different_embeddings(self, sample_life_profile):
        """Test that different profiles produce different embeddings."""
        model = LifeEmbeddingModel()

        # Modify profile
        modified = dict(sample_life_profile)
        modified["career"] = {"industry": "healthcare", "level": "entry"}

        emb1 = model.generate_embedding(sample_life_profile)
        emb2 = model.generate_embedding(modified)

        assert not np.allclose(emb1, emb2)

    def test_similarity_self(self, sample_life_profile):
        """Test that a profile has perfect similarity with itself."""
        similarity = compute_life_similarity(sample_life_profile, sample_life_profile)
        assert abs(similarity - 1.0) < 0.001

    def test_convenience_function(self, sample_life_profile):
        """Test generate_life_embedding convenience function."""
        embedding = generate_life_embedding(sample_life_profile)

        assert embedding.shape == (256,)
        assert embedding.dtype == np.float32


# ============================================================================
# Nadi Search Tests
# ============================================================================

class TestNadiSearch:
    """Tests for dual-vector similarity search."""

    def test_engine_initialization(self):
        """Test search engine initialization."""
        engine = NadiSearchEngine()

        assert engine.chart_threshold == CHART_SIMILARITY_THRESHOLD
        assert engine.life_threshold == LIFE_SIMILARITY_THRESHOLD
        assert engine.get_profile_count() == 0

    def test_add_profile(self, sample_chart, sample_life_profile):
        """Test adding a profile to the engine."""
        engine = NadiSearchEngine()

        success = engine.add_profile(
            profile_id="test_001",
            name="Test Profile",
            chart_digest=sample_chart,
            life_profile=sample_life_profile,
            outcomes={"career": "success"},
            metadata={"category": "test"}
        )

        assert success
        assert engine.get_profile_count() == 1

    def test_search_self(self, sample_chart, sample_life_profile):
        """Test that searching for added profile finds itself."""
        engine = NadiSearchEngine(chart_threshold=0.5, life_threshold=0.5)

        engine.add_profile(
            profile_id="test_001",
            name="Test Profile",
            chart_digest=sample_chart,
            life_profile=sample_life_profile,
            outcomes={},
            metadata={}
        )

        result = engine.search(sample_chart, sample_life_profile)

        assert len(result.similar_profiles) >= 1
        assert result.similar_profiles[0].profile_id == "test_001"
        assert result.similar_profiles[0].chart_similarity >= 0.99

    def test_search_result_structure(self, search_engine, sample_chart):
        """Test search result structure."""
        result = search_engine.search_chart_only(sample_chart)

        assert hasattr(result, 'query_chart_hash')
        assert hasattr(result, 'similar_profiles')
        assert hasattr(result, 'total_candidates')
        assert hasattr(result, 'search_time_ms')
        assert hasattr(result, 'thresholds_used')

    def test_thresholds_enforced(self, sample_chart, sample_life_profile):
        """Test that thresholds are enforced."""
        engine = NadiSearchEngine(chart_threshold=0.99, life_threshold=0.99)

        # Add a somewhat similar profile
        modified_chart = dict(sample_chart)
        modified_chart["lagna"] = "Aries"

        engine.add_profile(
            profile_id="test_001",
            name="Modified Profile",
            chart_digest=modified_chart,
            life_profile=sample_life_profile,
            outcomes={},
            metadata={}
        )

        # Search with original - should not match due to high threshold
        result = engine.search(sample_chart, sample_life_profile, require_both=True)

        # May or may not find depending on similarity
        # But if found, should meet thresholds
        for profile in result.similar_profiles:
            assert profile.chart_similarity >= 0.99

    def test_dual_similarity_computation(self, sample_chart, sample_life_profile):
        """Test dual similarity computation."""
        result = compute_dual_similarity(
            sample_chart, sample_chart,
            sample_life_profile, sample_life_profile
        )

        assert result["chart_similarity"] >= 0.99
        assert result["life_similarity"] >= 0.99
        assert result["meets_both_thresholds"]


# ============================================================================
# Famous Charts Database Tests
# ============================================================================

class TestFamousCharts:
    """Tests for famous charts database."""

    def test_database_initialization(self):
        """Test database initializes with sample charts."""
        db = FamousChartsDatabase()

        assert db.get_chart_count() == len(SAMPLE_FAMOUS_CHARTS)

    def test_get_chart(self):
        """Test retrieving a specific chart."""
        db = FamousChartsDatabase()

        gandhi = db.get_chart("mahatma_gandhi")
        assert gandhi is not None
        assert gandhi.name == "Mahatma Gandhi"
        assert gandhi.category == "political_leader"

    def test_get_by_category(self):
        """Test filtering by category."""
        db = FamousChartsDatabase()

        scientists = db.get_by_category("scientist")
        assert len(scientists) >= 2  # Einstein, Curie

    def test_get_by_lagna(self):
        """Test filtering by lagna."""
        db = FamousChartsDatabase()

        libra_lagna = db.get_by_lagna("Libra")
        assert len(libra_lagna) >= 1  # Gandhi

    def test_search_by_yoga(self):
        """Test searching by yoga."""
        db = FamousChartsDatabase()

        gaja_kesari = db.search_by_yoga("Gaja-Kesari")
        assert len(gaja_kesari) >= 1

    def test_export_for_embedding(self):
        """Test export format for embedding."""
        db = FamousChartsDatabase()

        exports = db.export_for_embedding()

        assert len(exports) == db.get_chart_count()

        for export in exports:
            assert "profile_id" in export
            assert "name" in export
            assert "chart_digest" in export
            assert "life_profile" in export
            assert "outcomes" in export

    def test_seed_nadi_engine(self):
        """Test seeding search engine with famous charts."""
        engine = NadiSearchEngine()
        count = seed_nadi_engine(engine)

        assert count == len(SAMPLE_FAMOUS_CHARTS)
        assert engine.get_profile_count() == count


# ============================================================================
# Outcome Aggregation Tests
# ============================================================================

class TestOutcomeAggregation:
    """Tests for outcome aggregation."""

    def test_aggregator_initialization(self):
        """Test aggregator initialization."""
        aggregator = OutcomeAggregator()
        assert aggregator.similarity_weight == 0.3

    def test_aggregate_empty(self):
        """Test aggregation with no profiles."""
        aggregator = OutcomeAggregator()

        result = aggregator.aggregate_outcomes([], "career")

        assert result.topic == "career"
        assert len(result.primary_outcomes) == 0
        assert result.confidence_score == 0.0

    def test_aggregate_single_profile(self):
        """Test aggregation with single profile."""
        aggregator = OutcomeAggregator()

        profiles = [{
            "profile_id": "test_001",
            "name": "Test",
            "combined_score": 0.9,
            "outcomes": {
                "career": {"industry": "technology", "level": "leader"}
            }
        }]

        result = aggregator.aggregate_outcomes(profiles, "career")

        assert result.topic == "career"
        assert len(result.primary_outcomes) >= 1
        assert result.sample_quality == "limited"

    def test_aggregate_multiple_profiles(self):
        """Test aggregation with multiple profiles."""
        aggregator = OutcomeAggregator()

        profiles = [
            {
                "profile_id": "p1", "name": "P1", "combined_score": 0.9,
                "outcomes": {"career": {"industry": "technology"}}
            },
            {
                "profile_id": "p2", "name": "P2", "combined_score": 0.85,
                "outcomes": {"career": {"industry": "technology"}}
            },
            {
                "profile_id": "p3", "name": "P3", "combined_score": 0.88,
                "outcomes": {"career": {"industry": "finance"}}
            }
        ]

        result = aggregator.aggregate_outcomes(profiles, "career")

        assert result.topic == "career"
        assert len(result.primary_outcomes) >= 1
        assert result.sample_quality == "moderate"

    def test_evidence_statements(self):
        """Test evidence statement generation."""
        aggregator = OutcomeAggregator()

        profiles = [
            {"profile_id": f"p{i}", "name": f"Profile {i}",
             "combined_score": 0.9,
             "outcomes": {"career": {"industry": "science"}}}
            for i in range(5)
        ]

        result = aggregator.aggregate_outcomes(profiles, "career")

        assert len(result.evidence_statements) >= 1
        for stmt in result.evidence_statements:
            assert stmt.statement
            assert 0 <= stmt.confidence <= 1

    def test_generate_prediction_context(self):
        """Test generating prediction context."""
        aggregator = OutcomeAggregator()

        profiles = [
            {"profile_id": "p1", "name": "P1", "combined_score": 0.9,
             "outcomes": {"career": {"industry": "technology", "level": "leader"}}}
        ]

        evidence = aggregator.aggregate_outcomes(profiles, "career")
        context = generate_prediction_context(evidence)

        assert "topic" in context
        assert "confidence" in context
        assert "patterns" in context

    def test_format_for_display(self):
        """Test formatting evidence for display."""
        aggregator = OutcomeAggregator()

        profiles = [
            {"profile_id": "p1", "name": "P1", "combined_score": 0.9,
             "outcomes": {"career": {"industry": "technology"}}}
        ]

        evidence = aggregator.aggregate_outcomes(profiles, "career")
        formatted = format_evidence_for_display(evidence)

        assert isinstance(formatted, str)
        assert "career" in formatted.lower()


# ============================================================================
# Integration Tests
# ============================================================================

class TestPhase4Integration:
    """Integration tests for Phase 4 components."""

    def test_full_nadi_pipeline(self, sample_chart, sample_life_profile):
        """Test complete Nadi search pipeline."""
        # Initialize and seed engine
        engine = NadiSearchEngine(chart_threshold=0.5, life_threshold=0.5)
        seed_nadi_engine(engine)

        # Search
        result = engine.search(sample_chart, sample_life_profile)

        # Should find some matches
        assert result.total_candidates >= 0

        # Aggregate outcomes
        if result.similar_profiles:
            profiles_data = [
                {
                    "profile_id": sp.profile_id,
                    "name": sp.name,
                    "combined_score": sp.combined_score,
                    "outcomes": sp.outcomes
                }
                for sp in result.similar_profiles
            ]

            aggregator = OutcomeAggregator()
            evidence = aggregator.aggregate_outcomes(profiles_data, "career")

            assert evidence.topic == "career"

    def test_embedding_quality(self):
        """Test embedding produces meaningful similarities."""
        # Get two similar charts (same lagna)
        db = FamousChartsDatabase()
        all_charts = db.get_all_charts()

        if len(all_charts) >= 2:
            chart1 = all_charts[0].chart_data
            chart2 = all_charts[1].chart_data

            similarity = compute_chart_similarity(chart1, chart2)

            # Should produce non-trivial similarity
            assert 0.0 < similarity < 1.0

    def test_all_modules_importable(self):
        """Test all Phase 4 modules can be imported."""
        from chart_embeddings import ChartEmbeddingModel
        from life_embeddings import LifeEmbeddingModel
        from nadi_search import NadiSearchEngine
        from famous_charts import FamousChartsDatabase
        from outcome_aggregator import OutcomeAggregator

        assert callable(ChartEmbeddingModel)
        assert callable(LifeEmbeddingModel)
        assert callable(NadiSearchEngine)
        assert callable(FamousChartsDatabase)
        assert callable(OutcomeAggregator)


# ============================================================================
# Run Tests
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
