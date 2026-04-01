"""
Phase 9 Tests: Full Integration & Demo

Tests for:
- Configuration management
- Main application (JyotishAI)
- CLI interface
- End-to-end pipeline
- Integration across all phases
"""

import pytest
from datetime import datetime
from typing import Dict


# =============================================================================
# Configuration Tests
# =============================================================================

class TestEnvironment:
    """Tests for Environment enum."""

    def test_environment_values(self):
        """Test environment enum values."""
        from config import Environment

        assert Environment.DEVELOPMENT.value == "development"
        assert Environment.TESTING.value == "testing"
        assert Environment.PRODUCTION.value == "production"


class TestLLMConfigPhase9:
    """Tests for LLMConfig."""

    def test_default_config(self):
        """Test default LLM configuration."""
        from config import LLMConfig, LLMProviderType

        config = LLMConfig()

        assert config.provider == LLMProviderType.MOCK
        assert config.model == "gpt-4"
        assert config.temperature == 0.7

    def test_config_from_env(self):
        """Test loading config from environment."""
        from config import LLMConfig

        config = LLMConfig.from_env()

        assert config is not None


class TestAPIConfigPhase9:
    """Tests for APIConfig."""

    def test_default_config(self):
        """Test default API configuration."""
        from config import APIConfig

        config = APIConfig()

        assert config.host == "0.0.0.0"
        assert config.port == 8000
        assert config.debug is False

    def test_config_from_env(self):
        """Test loading config from environment."""
        from config import APIConfig

        config = APIConfig.from_env()

        assert config.host is not None


class TestCacheConfig:
    """Tests for CacheConfig."""

    def test_default_config(self):
        """Test default cache configuration."""
        from config import CacheConfig

        config = CacheConfig()

        assert config.enabled is True
        assert config.ttl_seconds == 3600
        assert config.backend == "memory"


class TestResearchConfig:
    """Tests for ResearchConfig."""

    def test_default_config(self):
        """Test default research configuration."""
        from config import ResearchConfig

        config = ResearchConfig()

        assert config.classical_texts_enabled is True
        assert config.famous_charts_enabled is True


class TestFeatureFlags:
    """Tests for FeatureFlags."""

    def test_default_flags(self):
        """Test default feature flags."""
        from config import FeatureFlags

        flags = FeatureFlags()

        assert flags.enable_streaming is True
        assert flags.enable_yoga_analysis is True
        assert flags.enable_divisional_charts is True


class TestJyotishAIConfig:
    """Tests for JyotishAIConfig."""

    def test_default_config(self):
        """Test default main configuration."""
        from config import JyotishAIConfig, Environment

        config = JyotishAIConfig()

        assert config.environment == Environment.DEVELOPMENT
        assert config.llm is not None
        assert config.api is not None

    def test_config_from_env(self):
        """Test loading config from environment."""
        from config import JyotishAIConfig

        config = JyotishAIConfig.from_env()

        assert config is not None

    def test_config_to_dict(self):
        """Test converting config to dict."""
        from config import JyotishAIConfig

        config = JyotishAIConfig()
        data = config.to_dict()

        assert "environment" in data
        assert "llm" in data
        assert "api" in data

    def test_is_production(self):
        """Test production check."""
        from config import JyotishAIConfig, Environment

        config = JyotishAIConfig(environment=Environment.PRODUCTION)

        assert config.is_production() is True
        assert config.is_development() is False

    def test_is_development(self):
        """Test development check."""
        from config import JyotishAIConfig, Environment

        config = JyotishAIConfig(environment=Environment.DEVELOPMENT)

        assert config.is_development() is True
        assert config.is_production() is False


class TestConfigGlobals:
    """Tests for global config functions."""

    def test_get_config(self):
        """Test getting global config."""
        from config import get_config, reset_config

        reset_config()
        config = get_config()

        assert config is not None

    def test_set_config(self):
        """Test setting global config."""
        from config import get_config, set_config, reset_config, JyotishAIConfig

        reset_config()
        custom_config = JyotishAIConfig()
        set_config(custom_config)

        assert get_config() is custom_config


# =============================================================================
# BirthData Tests
# =============================================================================

class TestBirthData:
    """Tests for BirthData dataclass."""

    def test_birth_data_creation(self):
        """Test creating birth data."""
        from jyotishai import BirthData

        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            latitude=28.6139,
            longitude=77.209,
            timezone=5.5,
            name="Test Person"
        )

        assert bd.year == 1990
        assert bd.month == 6
        assert bd.name == "Test Person"

    def test_birth_data_to_date_string(self):
        """Test converting to date string."""
        from jyotishai import BirthData

        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30
        )

        date_str = bd.to_date_string()

        assert date_str == "1990-06-15"

    def test_birth_data_to_time_string(self):
        """Test converting to time string."""
        from jyotishai import BirthData

        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30
        )

        time_str = bd.to_time_string()

        assert time_str == "10:30"


# =============================================================================
# JyotishAI Application Tests
# =============================================================================

class TestJyotishAI:
    """Tests for JyotishAI main application."""

    def test_app_creation(self):
        """Test creating JyotishAI app."""
        from jyotishai import JyotishAI

        app = JyotishAI()

        assert app is not None
        assert app.config is not None

    def test_app_with_custom_config(self):
        """Test creating app with custom config."""
        from jyotishai import JyotishAI
        from config import JyotishAIConfig

        config = JyotishAIConfig()
        app = JyotishAI(config)

        assert app.config is config

    def test_calculate_chart(self):
        """Test chart calculation."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        chart = app.calculate_chart(bd)

        assert chart is not None
        assert chart.lagna is not None

    def test_get_chart_data(self):
        """Test getting chart as dictionary."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        data = app.get_chart_data(bd)

        assert isinstance(data, dict)
        assert "lagna" in data

    def test_analyze(self):
        """Test complete analysis."""
        from jyotishai import JyotishAI, BirthData, AnalysisResult

        app = JyotishAI()
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi",
            name="Test"
        )

        result = app.analyze(bd)

        assert isinstance(result, AnalysisResult)
        assert result.chart is not None

    def test_analyze_with_topics(self):
        """Test analysis with specific topics."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        result = app.analyze(bd, topics=["career", "relationship"])

        assert "career" in result.predictions
        assert "relationship" in result.predictions

    def test_start_session(self):
        """Test starting a session."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30
        )

        session_id = app.start_session(bd)

        assert session_id is not None
        assert isinstance(session_id, str)

    def test_chat(self):
        """Test chat functionality."""
        from jyotishai import JyotishAI

        app = JyotishAI()

        response = app.chat("What is Raja Yoga?")

        assert response is not None
        assert isinstance(response, str)

    def test_ask(self):
        """Test ask functionality."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        response = app.ask("Tell me about my career", bd)

        assert response is not None

    def test_search_classical_texts(self):
        """Test classical text search."""
        from jyotishai import JyotishAI

        app = JyotishAI()

        results = app.search_classical_texts("yoga")

        assert isinstance(results, list)

    def test_format_analysis(self):
        """Test formatting analysis result."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        result = app.analyze(bd)
        formatted = app.format_analysis(result, "markdown")

        assert isinstance(formatted, str)

    def test_get_stats(self):
        """Test getting app statistics."""
        from jyotishai import JyotishAI

        app = JyotishAI()

        stats = app.get_stats()

        assert "environment" in stats
        assert "llm_provider" in stats


class TestJyotishAIConvenienceFunctions:
    """Tests for convenience functions."""

    def test_create_app(self):
        """Test create_app function."""
        from jyotishai import create_app, JyotishAI

        app = create_app()

        assert isinstance(app, JyotishAI)

    def test_quick_analysis(self):
        """Test quick_analysis function."""
        from jyotishai import quick_analysis, AnalysisResult

        result = quick_analysis(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        assert isinstance(result, AnalysisResult)

    def test_quick_question(self):
        """Test quick_question function."""
        from jyotishai import quick_question

        response = quick_question("What is Vimshottari Dasha?")

        assert isinstance(response, str)


# =============================================================================
# Pipeline Tests
# =============================================================================

class TestPipelineStage:
    """Tests for PipelineStage enum."""

    def test_stage_values(self):
        """Test stage enum values."""
        from pipeline import PipelineStage

        assert PipelineStage.CHART_CALCULATION.value == "chart_calculation"
        assert PipelineStage.YOGA_DETECTION.value == "yoga_detection"


class TestPipelineConfig:
    """Tests for PipelineConfig."""

    def test_default_config(self):
        """Test default pipeline configuration."""
        from pipeline import PipelineConfig

        config = PipelineConfig()

        assert config.skip_divisional is False
        assert config.topics == ["general"]
        assert config.output_format == "markdown"


class TestStageResult:
    """Tests for StageResult."""

    def test_stage_result_creation(self):
        """Test creating stage result."""
        from pipeline import StageResult, PipelineStage

        result = StageResult(
            stage=PipelineStage.CHART_CALCULATION,
            success=True,
            data={"lagna": "Aries"},
            duration_ms=100.5
        )

        assert result.success is True
        assert result.duration_ms == 100.5


class TestPipelineResult:
    """Tests for PipelineResult."""

    def test_pipeline_result_creation(self):
        """Test creating pipeline result."""
        from pipeline import PipelineResult

        result = PipelineResult(
            success=True,
            stages=[],
            total_duration_ms=500.0
        )

        assert result.success is True
        assert result.total_duration_ms == 500.0

    def test_failed_stages(self):
        """Test getting failed stages."""
        from pipeline import PipelineResult, StageResult, PipelineStage

        stages = [
            StageResult(PipelineStage.CHART_CALCULATION, True, {}),
            StageResult(PipelineStage.YOGA_DETECTION, False, None, "Error"),
            StageResult(PipelineStage.DASHA_CALCULATION, True, {})
        ]

        result = PipelineResult(success=False, stages=stages)

        failed = result.failed_stages
        assert len(failed) == 1
        assert failed[0].stage == PipelineStage.YOGA_DETECTION

    def test_stage_timings(self):
        """Test getting stage timings."""
        from pipeline import PipelineResult, StageResult, PipelineStage

        stages = [
            StageResult(PipelineStage.CHART_CALCULATION, True, {}, duration_ms=100),
            StageResult(PipelineStage.YOGA_DETECTION, True, {}, duration_ms=50)
        ]

        result = PipelineResult(success=True, stages=stages)

        timings = result.stage_timings
        assert timings["chart_calculation"] == 100
        assert timings["yoga_detection"] == 50


class TestJyotishPipeline:
    """Tests for JyotishPipeline."""

    def test_pipeline_creation(self):
        """Test creating pipeline."""
        from pipeline import JyotishPipeline

        pipeline = JyotishPipeline()

        assert pipeline is not None

    def test_pipeline_run(self):
        """Test running pipeline."""
        from pipeline import JyotishPipeline, PipelineConfig
        from jyotishai import BirthData

        pipeline = JyotishPipeline()
        config = PipelineConfig(
            skip_divisional=True,
            skip_ashtakavarga=True,
            skip_research=True
        )
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        result = pipeline.run(bd, config)

        assert result is not None
        assert len(result.stages) > 0

    def test_pipeline_with_validation_error(self):
        """Test pipeline with invalid input."""
        from pipeline import JyotishPipeline
        from jyotishai import BirthData

        pipeline = JyotishPipeline()
        bd = BirthData(
            year=1990,
            month=13,  # Invalid month
            day=15,
            hour=10,
            minute=30
        )

        result = pipeline.run(bd)

        assert result.success is False

    def test_pipeline_hooks(self):
        """Test pipeline hooks."""
        from pipeline import JyotishPipeline, PipelineConfig, PipelineStage
        from jyotishai import BirthData

        pipeline = JyotishPipeline()
        started_stages = []

        @pipeline.hooks.on_stage_start
        def on_start(stage):
            started_stages.append(stage)

        config = PipelineConfig(
            skip_divisional=True,
            skip_ashtakavarga=True,
            skip_research=True
        )
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        pipeline.run(bd, config)

        assert len(started_stages) > 0
        assert PipelineStage.INPUT_VALIDATION in started_stages


class TestBatchPipeline:
    """Tests for BatchPipeline."""

    def test_batch_pipeline_creation(self):
        """Test creating batch pipeline."""
        from pipeline import BatchPipeline

        batch = BatchPipeline()

        assert batch is not None

    def test_process_batch(self):
        """Test processing batch."""
        from pipeline import BatchPipeline, PipelineConfig
        from jyotishai import BirthData

        batch = BatchPipeline()
        config = PipelineConfig(
            skip_divisional=True,
            skip_ashtakavarga=True,
            skip_research=True
        )

        birth_data_list = [
            BirthData(year=1990, month=1, day=1, hour=12, minute=0, place="Delhi"),
            BirthData(year=1991, month=2, day=2, hour=14, minute=30, place="Mumbai")
        ]

        results = batch.process_batch(birth_data_list, config)

        assert len(results) == 2

    def test_process_batch_summary(self):
        """Test batch processing summary."""
        from pipeline import BatchPipeline, PipelineConfig
        from jyotishai import BirthData

        batch = BatchPipeline()
        config = PipelineConfig(
            skip_divisional=True,
            skip_ashtakavarga=True,
            skip_research=True
        )

        birth_data_list = [
            BirthData(year=1990, month=1, day=1, hour=12, minute=0, place="Delhi")
        ]

        summary = batch.process_batch_summary(birth_data_list, config)

        assert "total_processed" in summary
        assert "successful" in summary
        assert "success_rate" in summary


class TestPipelineConvenienceFunctions:
    """Tests for pipeline convenience functions."""

    def test_create_pipeline(self):
        """Test create_pipeline function."""
        from pipeline import create_pipeline, JyotishPipeline

        pipeline = create_pipeline()

        assert isinstance(pipeline, JyotishPipeline)

    def test_run_pipeline(self):
        """Test run_pipeline function."""
        from pipeline import run_pipeline, PipelineResult

        result = run_pipeline(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30
        )

        assert isinstance(result, PipelineResult)


# =============================================================================
# End-to-End Integration Tests
# =============================================================================

class TestEndToEndIntegration:
    """End-to-end integration tests."""

    def test_full_analysis_flow(self):
        """Test complete analysis flow."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        bd = BirthData(
            year=1869,
            month=10,
            day=2,
            hour=7,
            minute=12,
            place="Porbandar",
            name="Mahatma Gandhi"
        )

        # Calculate chart
        chart = app.calculate_chart(bd)
        assert chart.lagna is not None

        # Run full analysis
        result = app.analyze(bd, topics=["career", "general"])
        assert result.chart is not None
        assert "career" in result.predictions

    def test_conversation_flow(self):
        """Test conversation flow."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        # Start session
        session_id = app.start_session(bd)
        assert session_id is not None

        # Chat in session
        r1 = app.chat("What is my lagna?", session_id=session_id)
        assert r1 is not None

        r2 = app.chat("Tell me about career", session_id=session_id)
        assert r2 is not None

    def test_pipeline_integration(self):
        """Test pipeline integration with app."""
        from pipeline import JyotishPipeline, PipelineConfig
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        pipeline = JyotishPipeline(app=app)

        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        config = PipelineConfig(
            topics=["career", "relationship"],
            skip_research=True
        )

        result = pipeline.run(bd, config)

        assert result.success is True
        assert result.final_output is not None

    def test_research_integration(self):
        """Test research functionality integration."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()

        # Search classical texts
        results = app.search_classical_texts("Jupiter")
        assert isinstance(results, list)

    def test_output_formatting_integration(self):
        """Test output formatting across formats."""
        from jyotishai import JyotishAI, BirthData

        app = JyotishAI()
        bd = BirthData(
            year=1990,
            month=6,
            day=15,
            hour=10,
            minute=30,
            place="Delhi"
        )

        result = app.analyze(bd)

        # Test different formats
        formats = ["markdown", "json", "plain"]
        for fmt in formats:
            output = app.format_analysis(result, fmt)
            assert isinstance(output, str)
            assert len(output) > 0


# =============================================================================
# Error Handling Tests
# =============================================================================

class TestErrorHandling:
    """Tests for error handling."""

    def test_invalid_birth_data(self):
        """Test handling invalid birth data."""
        from pipeline import JyotishPipeline
        from jyotishai import BirthData

        pipeline = JyotishPipeline()
        bd = BirthData(
            year=1990,
            month=13,  # Invalid
            day=32,    # Invalid
            hour=25,   # Invalid
            minute=70  # Invalid
        )

        result = pipeline.run(bd)

        assert result.success is False
        assert len(result.failed_stages) > 0

    def test_missing_config_graceful(self):
        """Test graceful handling of missing config."""
        from jyotishai import JyotishAI

        # Should work with defaults
        app = JyotishAI()
        assert app is not None

    def test_chat_without_chart(self):
        """Test chat works without chart context."""
        from jyotishai import JyotishAI

        app = JyotishAI()

        response = app.chat("What is astrology?")

        assert response is not None
        assert isinstance(response, str)
