"""
Phase 7 Tests: API & Integration Layer

Tests for:
- FastAPI Application (api/app.py)
- API Models (api/models.py)
- Prediction Endpoints (api/routes/predictions.py)
- Research Endpoints (api/routes/research.py)
- Caching Layer (api/cache.py)
"""

import pytest
from datetime import datetime, timezone
import json

# Test client setup
try:
    from fastapi.testclient import TestClient
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    TestClient = None


# Sample chart data for API testing
SAMPLE_CHART_API = {
    "lagna": "Aries",
    "lagna_degree": 15.0,
    "planets": {
        "Sun": {"sign": "Leo", "house": 5, "degree": 12.0, "dignity": "own"},
        "Moon": {"sign": "Cancer", "house": 4, "degree": 18.0, "dignity": "own"},
        "Mars": {"sign": "Aries", "house": 1, "degree": 22.0, "dignity": "own"},
        "Mercury": {"sign": "Virgo", "house": 6, "degree": 8.0, "dignity": "own"},
        "Jupiter": {"sign": "Sagittarius", "house": 9, "degree": 15.0, "dignity": "own"},
        "Venus": {"sign": "Taurus", "house": 2, "degree": 10.0, "dignity": "own"},
        "Saturn": {"sign": "Capricorn", "house": 10, "degree": 5.0, "dignity": "own"}
    },
    "yogas": [
        {"name": "Raja Yoga", "planets": ["Jupiter", "Saturn"], "strength": "strong"}
    ],
    "nakshatra": "Bharani",
    "dasha": {
        "current_mahadasha": "Jupiter",
        "current_antardasha": "Saturn"
    }
}


# =============================================================================
# Configuration Tests
# =============================================================================

class TestAPIConfig:
    """Tests for API configuration."""

    def test_config_dataclass(self):
        """Test APIConfig dataclass."""
        from api.config import APIConfig

        config = APIConfig()

        assert config.host == "0.0.0.0"
        assert config.port == 8000
        assert config.api_version == "v1"

    def test_config_from_env(self):
        """Test config loading from environment."""
        import os
        from api.config import APIConfig

        # Set test env vars
        original_port = os.environ.get("API_PORT")
        os.environ["API_PORT"] = "9000"

        try:
            config = APIConfig.from_env()
            assert config.port == 9000
        finally:
            # Restore
            if original_port:
                os.environ["API_PORT"] = original_port
            else:
                os.environ.pop("API_PORT", None)

    def test_get_config(self):
        """Test get_config function."""
        from api.config import get_config

        config = get_config()
        assert config is not None


# =============================================================================
# Model Tests
# =============================================================================

class TestAPIModels:
    """Tests for Pydantic API models."""

    def test_planet_position_model(self):
        """Test PlanetPosition model."""
        from api.models import PlanetPosition

        pos = PlanetPosition(
            sign="Leo",
            house=5,
            degree=12.0,
            dignity="own"
        )

        assert pos.sign == "Leo"
        assert pos.house == 5
        assert pos.degree == 12.0

    def test_planet_position_validation(self):
        """Test PlanetPosition validation."""
        from api.models import PlanetPosition
        from pydantic import ValidationError

        # Invalid house
        with pytest.raises(ValidationError):
            PlanetPosition(sign="Leo", house=13, degree=12.0)

        # Invalid degree
        with pytest.raises(ValidationError):
            PlanetPosition(sign="Leo", house=5, degree=35.0)

    def test_chart_data_model(self):
        """Test ChartData model."""
        from api.models import ChartData, PlanetPosition

        chart = ChartData(
            lagna="Aries",
            planets={
                "Sun": PlanetPosition(sign="Leo", house=5, degree=12.0)
            }
        )

        assert chart.lagna == "Aries"
        assert "Sun" in chart.planets

    def test_chart_data_lagna_validation(self):
        """Test ChartData lagna validation."""
        from api.models import ChartData, PlanetPosition
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            ChartData(
                lagna="InvalidSign",
                planets={"Sun": PlanetPosition(sign="Leo", house=5, degree=12.0)}
            )

    def test_prediction_request_model(self):
        """Test PredictionRequest model."""
        from api.models import PredictionRequest, ChartData, PlanetPosition, PredictionTopicEnum

        request = PredictionRequest(
            chart_data=ChartData(
                lagna="Aries",
                planets={"Sun": PlanetPosition(sign="Leo", house=5, degree=12.0)}
            ),
            topic=PredictionTopicEnum.CAREER
        )

        assert request.topic == PredictionTopicEnum.CAREER
        assert request.include_timing is True

    def test_multi_prediction_request(self):
        """Test MultiPredictionRequest model."""
        from api.models import MultiPredictionRequest, ChartData, PlanetPosition, PredictionTopicEnum

        request = MultiPredictionRequest(
            chart_data=ChartData(
                lagna="Aries",
                planets={"Sun": PlanetPosition(sign="Leo", house=5, degree=12.0)}
            ),
            topics=[PredictionTopicEnum.CAREER, PredictionTopicEnum.WEALTH]
        )

        assert len(request.topics) == 2

    def test_research_request_model(self):
        """Test ResearchRequest model."""
        from api.models import ResearchRequest

        request = ResearchRequest(
            topic="career success",
            include_web=False
        )

        assert request.topic == "career success"
        assert request.include_web is False

    def test_enums(self):
        """Test enum values."""
        from api.models import (
            PredictionTopicEnum,
            TimeframeEnum,
            OutputFormatEnum,
            DetailLevelEnum
        )

        assert PredictionTopicEnum.CAREER.value == "career"
        assert TimeframeEnum.MEDIUM_TERM.value == "medium_term"
        assert OutputFormatEnum.JSON.value == "json"
        assert DetailLevelEnum.STANDARD.value == "standard"


# =============================================================================
# Cache Tests
# =============================================================================

class TestInMemoryCache:
    """Tests for InMemoryCache."""

    def test_cache_set_get(self):
        """Test basic set and get operations."""
        from api.cache import InMemoryCache

        cache = InMemoryCache(max_size=100)

        cache.set("key1", "value1")
        result = cache.get("key1")

        assert result == "value1"

    def test_cache_miss(self):
        """Test cache miss."""
        from api.cache import InMemoryCache

        cache = InMemoryCache()

        result = cache.get("nonexistent")
        assert result is None

    def test_cache_expiration(self):
        """Test cache expiration."""
        from api.cache import InMemoryCache
        import time

        cache = InMemoryCache(default_ttl_seconds=1)

        cache.set("key1", "value1")
        assert cache.get("key1") == "value1"

        # Wait for expiration
        time.sleep(1.1)

        result = cache.get("key1")
        assert result is None

    def test_cache_lru_eviction(self):
        """Test LRU eviction when cache is full."""
        from api.cache import InMemoryCache

        cache = InMemoryCache(max_size=3)

        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")

        # Access key1 to make it recently used
        cache.get("key1")

        # Add key4, should evict key2 (least recently used)
        cache.set("key4", "value4")

        assert cache.get("key1") == "value1"
        assert cache.get("key2") is None  # Evicted
        assert cache.get("key4") == "value4"

    def test_cache_delete(self):
        """Test cache delete."""
        from api.cache import InMemoryCache

        cache = InMemoryCache()

        cache.set("key1", "value1")
        cache.delete("key1")

        assert cache.get("key1") is None

    def test_cache_clear(self):
        """Test cache clear."""
        from api.cache import InMemoryCache

        cache = InMemoryCache()

        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.clear()

        assert cache.get("key1") is None
        assert cache.get("key2") is None

    def test_cache_stats(self):
        """Test cache statistics."""
        from api.cache import InMemoryCache

        cache = InMemoryCache(max_size=100)

        cache.set("key1", "value1")
        cache.get("key1")  # Hit
        cache.get("key1")  # Hit
        cache.get("missing")  # Miss

        stats = cache.get_stats()

        assert stats.hits == 2
        assert stats.misses == 1
        assert stats.size == 1


class TestPredictionCache:
    """Tests for PredictionCache."""

    def test_key_generation(self):
        """Test cache key generation."""
        from api.cache import PredictionCache

        cache = PredictionCache()

        key1 = cache.generate_key(
            chart_data={"lagna": "Aries", "planets": {}},
            topic="career"
        )

        key2 = cache.generate_key(
            chart_data={"lagna": "Aries", "planets": {}},
            topic="career"
        )

        # Same input should generate same key
        assert key1 == key2

    def test_different_topics_different_keys(self):
        """Test different topics generate different keys."""
        from api.cache import PredictionCache

        cache = PredictionCache()

        key1 = cache.generate_key(
            chart_data={"lagna": "Aries", "planets": {}},
            topic="career"
        )

        key2 = cache.generate_key(
            chart_data={"lagna": "Aries", "planets": {}},
            topic="wealth"
        )

        assert key1 != key2

    def test_prediction_caching(self):
        """Test prediction caching."""
        from api.cache import PredictionCache

        cache = PredictionCache()

        chart_data = {"lagna": "Aries", "planets": {}}
        prediction = {"result": "test prediction"}

        cache.set_prediction(chart_data, "career", prediction)
        result = cache.get_prediction(chart_data, "career")

        assert result == prediction

    def test_cache_stats_dict(self):
        """Test cache stats as dict."""
        from api.cache import PredictionCache

        cache = PredictionCache()

        stats = cache.get_stats()

        assert "hits" in stats
        assert "misses" in stats
        assert "hit_rate" in stats


class TestCacheDecorator:
    """Tests for CacheDecorator."""

    def test_decorator_caches_result(self):
        """Test that decorator caches function results."""
        from api.cache import InMemoryCache, CacheDecorator

        cache = InMemoryCache()
        decorator = CacheDecorator(cache)

        call_count = 0

        @decorator
        def expensive_function(x):
            nonlocal call_count
            call_count += 1
            return x * 2

        # First call
        result1 = expensive_function(5)
        assert result1 == 10
        assert call_count == 1

        # Second call (should be cached)
        result2 = expensive_function(5)
        assert result2 == 10
        assert call_count == 1  # Not called again


# =============================================================================
# API Application Tests
# =============================================================================

@pytest.mark.skipif(not FASTAPI_AVAILABLE, reason="FastAPI not installed")
class TestFastAPIApplication:
    """Tests for FastAPI application."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        from api.app import create_app
        app = create_app()
        return TestClient(app)

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert data["name"] == "JyotishAI API"

    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data

    def test_info_endpoint(self, client):
        """Test info endpoint."""
        response = client.get("/info")

        assert response.status_code == 200
        data = response.json()
        assert "capabilities" in data
        assert "endpoints" in data

    def test_topics_endpoint(self, client):
        """Test topics endpoint."""
        response = client.get("/api/v1/topics")

        assert response.status_code == 200
        data = response.json()
        assert "topics" in data
        assert len(data["topics"]) > 0


@pytest.mark.skipif(not FASTAPI_AVAILABLE, reason="FastAPI not installed")
class TestPredictionEndpoints:
    """Tests for prediction API endpoints."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        from api.app import create_app
        app = create_app()
        return TestClient(app)

    def test_predict_endpoint(self, client):
        """Test single prediction endpoint."""
        request_data = {
            "chart_data": SAMPLE_CHART_API,
            "topic": "career"
        }

        response = client.post("/api/v1/predict", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["predictions"]) == 1
        assert data["predictions"][0]["topic"] == "career"

    def test_predict_multi_endpoint(self, client):
        """Test multi-topic prediction endpoint."""
        request_data = {
            "chart_data": SAMPLE_CHART_API,
            "topics": ["career", "wealth", "health"]
        }

        response = client.post("/api/v1/predict/multi", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["predictions"]) == 3

    def test_chart_analyze_endpoint(self, client):
        """Test chart analysis endpoint."""
        request_data = {
            "chart_data": SAMPLE_CHART_API,
            "include_yogas": True,
            "include_strengths": True,
            "include_houses": True
        }

        response = client.post("/api/v1/chart/analyze", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "chart_analysis" in data

    def test_predict_invalid_topic(self, client):
        """Test prediction with invalid topic."""
        request_data = {
            "chart_data": SAMPLE_CHART_API,
            "topic": "invalid_topic"
        }

        response = client.post("/api/v1/predict", json=request_data)

        assert response.status_code == 422  # Validation error

    def test_predict_invalid_lagna(self, client):
        """Test prediction with invalid lagna."""
        invalid_chart = SAMPLE_CHART_API.copy()
        invalid_chart["lagna"] = "InvalidSign"

        request_data = {
            "chart_data": invalid_chart,
            "topic": "career"
        }

        response = client.post("/api/v1/predict", json=request_data)

        assert response.status_code == 422  # Validation error

    def test_get_topics(self, client):
        """Test get prediction topics."""
        response = client.get("/api/v1/predict/topics")

        assert response.status_code == 200
        data = response.json()
        assert "topics" in data

    def test_get_timeframes(self, client):
        """Test get timeframes."""
        response = client.get("/api/v1/predict/timeframes")

        assert response.status_code == 200
        data = response.json()
        assert "timeframes" in data


@pytest.mark.skipif(not FASTAPI_AVAILABLE, reason="FastAPI not installed")
class TestResearchEndpoints:
    """Tests for research API endpoints."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        from api.app import create_app
        app = create_app()
        return TestClient(app)

    def test_research_endpoint(self, client):
        """Test research endpoint."""
        request_data = {
            "topic": "career success",
            "include_web": False,
            "include_classical": True,
            "include_famous_charts": True
        }

        response = client.post("/api/v1/research", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert "topic" in data

    def test_famous_charts_list(self, client):
        """Test famous charts list endpoint."""
        response = client.get("/api/v1/famous-charts")

        assert response.status_code == 200
        data = response.json()
        assert "charts" in data
        assert "total" in data

    def test_famous_charts_by_category(self, client):
        """Test famous charts filter by category."""
        response = client.get("/api/v1/famous-charts?category=scientist")

        assert response.status_code == 200
        data = response.json()
        assert "charts" in data

    def test_famous_chart_detail(self, client):
        """Test famous chart detail endpoint."""
        response = client.get("/api/v1/famous-charts/albert_einstein")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "chart" in data

    def test_famous_chart_not_found(self, client):
        """Test famous chart not found."""
        response = client.get("/api/v1/famous-charts/nonexistent_chart")

        assert response.status_code == 404

    def test_classical_search(self, client):
        """Test classical texts search endpoint."""
        request_data = {
            "query": "wealth yoga",
            "max_results": 5
        }

        response = client.post("/api/v1/classical-texts/search", json=request_data)

        assert response.status_code == 200
        # Returns list
        assert isinstance(response.json(), list)

    def test_yogas_list(self, client):
        """Test yogas list endpoint."""
        response = client.get("/api/v1/classical-texts/yogas")

        assert response.status_code == 200
        data = response.json()
        assert "yogas" in data

    def test_nakshatras_list(self, client):
        """Test nakshatras list endpoint."""
        response = client.get("/api/v1/classical-texts/nakshatras")

        assert response.status_code == 200
        data = response.json()
        assert "nakshatras" in data

    def test_dasha_interpretation(self, client):
        """Test dasha interpretation endpoint."""
        response = client.get("/api/v1/classical-texts/dashas/Jupiter")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


# =============================================================================
# Integration Tests
# =============================================================================

@pytest.mark.skipif(not FASTAPI_AVAILABLE, reason="FastAPI not installed")
class TestAPIIntegration:
    """Integration tests for API."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        from api.app import create_app
        app = create_app()
        return TestClient(app)

    def test_full_prediction_workflow(self, client):
        """Test complete prediction workflow."""
        # 1. Get available topics
        topics_response = client.get("/api/v1/predict/topics")
        assert topics_response.status_code == 200

        # 2. Make prediction
        predict_response = client.post("/api/v1/predict", json={
            "chart_data": SAMPLE_CHART_API,
            "topic": "career",
            "detail_level": "detailed"
        })
        assert predict_response.status_code == 200

        data = predict_response.json()
        assert data["success"] is True
        assert len(data["predictions"]) == 1

        # Verify prediction structure
        prediction = data["predictions"][0]
        assert "summary" in prediction
        assert "confidence" in prediction
        assert "factors" in prediction

    def test_research_to_prediction_workflow(self, client):
        """Test research then prediction workflow."""
        # 1. Research topic
        research_response = client.post("/api/v1/research", json={
            "topic": "career advancement",
            "include_famous_charts": True
        })
        assert research_response.status_code == 200

        # 2. Get famous chart for comparison
        charts_response = client.get("/api/v1/famous-charts?limit=5")
        assert charts_response.status_code == 200

        # 3. Make prediction
        predict_response = client.post("/api/v1/predict", json={
            "chart_data": SAMPLE_CHART_API,
            "topic": "career"
        })
        assert predict_response.status_code == 200


# =============================================================================
# Error Handling Tests
# =============================================================================

@pytest.mark.skipif(not FASTAPI_AVAILABLE, reason="FastAPI not installed")
class TestErrorHandling:
    """Tests for API error handling."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        from api.app import create_app
        app = create_app()
        return TestClient(app)

    def test_invalid_json(self, client):
        """Test handling of invalid JSON."""
        response = client.post(
            "/api/v1/predict",
            content="not valid json",
            headers={"Content-Type": "application/json"}
        )

        assert response.status_code == 422

    def test_missing_required_field(self, client):
        """Test handling of missing required field."""
        response = client.post("/api/v1/predict", json={
            "topic": "career"
            # Missing chart_data
        })

        assert response.status_code == 422

    def test_empty_planets(self, client):
        """Test handling of empty planets dict."""
        response = client.post("/api/v1/predict", json={
            "chart_data": {
                "lagna": "Aries",
                "planets": {}
            },
            "topic": "career"
        })

        # Should still work with empty planets
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
