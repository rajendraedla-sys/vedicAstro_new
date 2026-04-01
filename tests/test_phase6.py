"""
Phase 6 Tests: Prediction Agent Layer

Tests for:
- Prediction Engine (prediction_engine.py)
- Topic Predictors (topic_predictors.py)
- Explanation Generator (explanation_generator.py)
- Response Formatter (response_formatter.py)
"""

import pytest
from datetime import datetime, timezone


# Sample chart data for testing
SAMPLE_CHART = {
    "lagna": "Aries",
    "lagna_degree": 15.0,
    "planets": {
        "Sun": {"sign": "Leo", "house": 5, "degree": 12.0, "dignity": "own"},
        "Moon": {"sign": "Cancer", "house": 4, "degree": 18.0, "dignity": "own"},
        "Mars": {"sign": "Aries", "house": 1, "degree": 22.0, "dignity": "own"},
        "Mercury": {"sign": "Virgo", "house": 6, "degree": 8.0, "dignity": "own"},
        "Jupiter": {"sign": "Sagittarius", "house": 9, "degree": 15.0, "dignity": "own"},
        "Venus": {"sign": "Taurus", "house": 2, "degree": 10.0, "dignity": "own"},
        "Saturn": {"sign": "Capricorn", "house": 10, "degree": 5.0, "dignity": "own"},
        "Rahu": {"sign": "Gemini", "house": 3, "degree": 12.0},
        "Ketu": {"sign": "Sagittarius", "house": 9, "degree": 12.0}
    },
    "yogas": [
        {"name": "Raja Yoga", "planets": ["Jupiter", "Saturn"], "strength": "strong"},
        {"name": "Gaja-Kesari Yoga", "planets": ["Jupiter", "Moon"], "strength": "moderate"}
    ],
    "nakshatra": "Bharani",
    "dasha": {
        "current_mahadasha": "Jupiter",
        "current_antardasha": "Saturn"
    }
}


# =============================================================================
# Prediction Engine Tests
# =============================================================================

class TestPredictionEngine:
    """Tests for PredictionEngine."""

    def test_prediction_request_structure(self):
        """Test PredictionRequest dataclass."""
        from backend.prediction_engine import PredictionRequest, PredictionTopic

        request = PredictionRequest(
            chart_data=SAMPLE_CHART,
            topic=PredictionTopic.CAREER
        )

        assert request.topic == PredictionTopic.CAREER
        assert request.current_date is not None

    def test_prediction_response_structure(self):
        """Test PredictionResponse dataclass."""
        from backend.prediction_engine import (
            PredictionResponse, PredictionResult, ConfidenceLevel
        )

        result = PredictionResult(
            topic="career",
            summary="Test summary",
            detailed_analysis="Test analysis",
            factors=[],
            timing_windows=[],
            confidence=0.75,
            confidence_level=ConfidenceLevel.HIGH,
            warnings=[],
            suggestions=[]
        )

        response = PredictionResponse(
            request_id="test_123",
            generated_at=datetime.now(timezone.utc).isoformat(),
            chart_summary={"lagna": "Aries"},
            predictions=[result],
            overall_confidence=0.75,
            sources_used=["Chart Analysis"]
        )

        assert response.request_id == "test_123"
        assert len(response.predictions) == 1

    def test_engine_initialization(self):
        """Test engine initialization."""
        from backend.prediction_engine import PredictionEngine

        engine = PredictionEngine()
        assert engine.chart_analyzer is not None
        assert engine.confidence_calculator is not None

    def test_single_topic_prediction(self):
        """Test single topic prediction."""
        from backend.prediction_engine import (
            PredictionEngine, PredictionRequest, PredictionTopic
        )

        engine = PredictionEngine()
        request = PredictionRequest(
            chart_data=SAMPLE_CHART,
            topic=PredictionTopic.CAREER
        )

        response = engine.predict(request)

        assert response is not None
        assert len(response.predictions) == 1
        assert response.predictions[0].topic == "career"
        assert 0 <= response.overall_confidence <= 1

    def test_multi_topic_prediction(self):
        """Test multi-topic prediction."""
        from backend.prediction_engine import (
            PredictionEngine, PredictionTopic
        )

        engine = PredictionEngine()
        topics = [PredictionTopic.CAREER, PredictionTopic.WEALTH, PredictionTopic.HEALTH]

        response = engine.predict_multiple(SAMPLE_CHART, topics)

        assert len(response.predictions) == 3
        assert response.predictions[0].topic == "career"
        assert response.predictions[1].topic == "wealth"
        assert response.predictions[2].topic == "health"

    def test_confidence_calculation(self):
        """Test confidence calculation."""
        from backend.prediction_engine import ConfidenceCalculator, ConfidenceLevel

        calculator = ConfidenceCalculator()

        evidence = {
            "classical_text": 0.8,
            "yoga_pattern": 0.7,
            "dasha_transit": 0.6
        }

        confidence, level = calculator.calculate(evidence, sample_size=5)

        assert 0 <= confidence <= 1
        assert level in ConfidenceLevel

    def test_chart_analyzer_for_topic(self):
        """Test chart analyzer for topic."""
        from backend.prediction_engine import ChartAnalyzer, PredictionTopic

        analyzer = ChartAnalyzer()
        factors = analyzer.analyze_for_topic(SAMPLE_CHART, PredictionTopic.CAREER)

        assert len(factors) > 0
        assert all(hasattr(f, 'name') for f in factors)
        assert all(hasattr(f, 'strength') for f in factors)

    def test_create_prediction_engine(self):
        """Test convenience function."""
        from backend.prediction_engine import create_prediction_engine

        engine = create_prediction_engine()
        assert engine is not None

    def test_predict_for_chart_function(self):
        """Test convenience prediction function."""
        from backend.prediction_engine import predict_for_chart

        response = predict_for_chart(SAMPLE_CHART, "career")

        assert response is not None
        assert len(response.predictions) == 1


# =============================================================================
# Topic Predictors Tests
# =============================================================================

class TestTopicPredictors:
    """Tests for topic-specific predictors."""

    def test_topic_analysis_structure(self):
        """Test TopicAnalysis dataclass."""
        from backend.topic_predictors import TopicAnalysis, PredictionTopic

        analysis = TopicAnalysis(
            topic=PredictionTopic.CAREER,
            primary_factors=[],
            secondary_factors=[],
            timing_indicators=[],
            strength_score=0.7,
            key_insights=["Test insight"],
            cautions=[]
        )

        assert analysis.topic == PredictionTopic.CAREER
        assert analysis.strength_score == 0.7

    def test_career_predictor(self):
        """Test CareerPredictor."""
        from backend.topic_predictors import CareerPredictor

        predictor = CareerPredictor()

        assert predictor.get_key_houses() == [1, 2, 6, 10, 11]
        assert "Sun" in predictor.get_key_planets()
        assert "Saturn" in predictor.get_key_planets()

        analysis = predictor.analyze(SAMPLE_CHART)

        assert analysis.topic.value == "career"
        assert len(analysis.primary_factors) > 0
        assert 0 <= analysis.strength_score <= 1

    def test_relationship_predictor(self):
        """Test RelationshipPredictor."""
        from backend.topic_predictors import RelationshipPredictor

        predictor = RelationshipPredictor()

        assert 7 in predictor.get_key_houses()
        assert "Venus" in predictor.get_key_planets()

        analysis = predictor.analyze(SAMPLE_CHART)

        assert analysis.topic.value == "relationship"

    def test_wealth_predictor(self):
        """Test WealthPredictor."""
        from backend.topic_predictors import WealthPredictor

        predictor = WealthPredictor()

        assert 2 in predictor.get_key_houses()
        assert 11 in predictor.get_key_houses()
        assert "Jupiter" in predictor.get_key_planets()

        analysis = predictor.analyze(SAMPLE_CHART)

        assert analysis.topic.value == "wealth"

    def test_health_predictor(self):
        """Test HealthPredictor."""
        from backend.topic_predictors import HealthPredictor

        predictor = HealthPredictor()

        assert 1 in predictor.get_key_houses()
        assert 6 in predictor.get_key_houses()
        assert "Sun" in predictor.get_key_planets()

        analysis = predictor.analyze(SAMPLE_CHART)

        assert analysis.topic.value == "health"

    def test_timing_predictor(self):
        """Test TimingPredictor."""
        from backend.topic_predictors import TimingPredictor

        predictor = TimingPredictor()

        analysis = predictor.analyze(SAMPLE_CHART)

        assert analysis.topic.value == "timing"
        assert len(analysis.timing_indicators) > 0

    def test_predictor_factory(self):
        """Test TopicPredictorFactory."""
        from backend.topic_predictors import (
            TopicPredictorFactory, PredictionTopic,
            CareerPredictor, WealthPredictor
        )

        career = TopicPredictorFactory.get_predictor(PredictionTopic.CAREER)
        assert isinstance(career, CareerPredictor)

        wealth = TopicPredictorFactory.get_predictor(PredictionTopic.WEALTH)
        assert isinstance(wealth, WealthPredictor)

    def test_analyze_topic_function(self):
        """Test convenience function."""
        from backend.topic_predictors import analyze_topic

        analysis = analyze_topic(SAMPLE_CHART, "career")

        assert analysis is not None
        assert analysis.topic.value == "career"

    def test_house_lord_calculation(self):
        """Test house lord calculation."""
        from backend.topic_predictors import CareerPredictor

        predictor = CareerPredictor()

        # Aries lagna, 10th house is Capricorn, lord is Saturn
        lord = predictor._get_house_lord(10, "Aries")
        assert lord == "Saturn"

        # Taurus lagna, 7th house is Scorpio, lord is Mars
        lord = predictor._get_house_lord(7, "Taurus")
        assert lord == "Mars"

    def test_planet_strength_assessment(self):
        """Test planet strength assessment."""
        from backend.topic_predictors import CareerPredictor

        predictor = CareerPredictor()

        # Exalted planet
        strength = predictor._assess_planet_strength({"dignity": "exalted", "degree": 15.0})
        assert strength >= 0.9

        # Debilitated planet
        strength = predictor._assess_planet_strength({"dignity": "debilitated", "degree": 15.0})
        assert strength <= 0.3


# =============================================================================
# Explanation Generator Tests
# =============================================================================

class TestExplanationGenerator:
    """Tests for ExplanationGenerator."""

    def test_explanation_structure(self):
        """Test Explanation dataclass."""
        from backend.explanation_generator import (
            Explanation, ExplanationLevel, ExplanationStyle
        )

        explanation = Explanation(
            summary="Test summary",
            main_body="Test body",
            key_factors=["Factor 1"],
            evidence_citations=["Source 1"],
            confidence_explanation="Test confidence",
            caveats=["Caveat 1"],
            level=ExplanationLevel.STANDARD,
            style=ExplanationStyle.NARRATIVE
        )

        assert explanation.summary == "Test summary"
        assert len(explanation.key_factors) == 1

    def test_generator_initialization(self):
        """Test generator initialization."""
        from backend.explanation_generator import (
            ExplanationGenerator, ExplanationLevel, ExplanationStyle
        )

        generator = ExplanationGenerator()
        assert generator.default_level == ExplanationLevel.STANDARD
        assert generator.default_style == ExplanationStyle.NARRATIVE

    def test_generate_explanation(self):
        """Test explanation generation."""
        from backend.explanation_generator import ExplanationGenerator
        from backend.prediction_engine import (
            PredictionResult, PredictionFactor, ConfidenceLevel
        )

        generator = ExplanationGenerator()

        factors = [
            PredictionFactor(
                name="Sun Position",
                category="planetary",
                influence="positive",
                strength=0.8,
                description="Sun in Leo",
                source="Chart Analysis"
            )
        ]

        prediction = PredictionResult(
            topic="career",
            summary="Career looks favorable",
            detailed_analysis="Detailed analysis here",
            factors=factors,
            timing_windows=[],
            confidence=0.75,
            confidence_level=ConfidenceLevel.HIGH,
            warnings=[],
            suggestions=["Focus on leadership"]
        )

        explanation = generator.generate_explanation(prediction)

        assert explanation.summary is not None
        assert explanation.main_body is not None
        assert len(explanation.key_factors) > 0

    def test_brief_level_explanation(self):
        """Test brief level explanation."""
        from backend.explanation_generator import (
            ExplanationGenerator, ExplanationLevel
        )
        from backend.prediction_engine import (
            PredictionResult, ConfidenceLevel
        )

        generator = ExplanationGenerator()

        prediction = PredictionResult(
            topic="career",
            summary="Test",
            detailed_analysis="Test",
            factors=[],
            timing_windows=[],
            confidence=0.6,
            confidence_level=ConfidenceLevel.MODERATE,
            warnings=[],
            suggestions=[]
        )

        explanation = generator.generate_explanation(
            prediction,
            level=ExplanationLevel.BRIEF
        )

        # Brief should be concise
        assert len(explanation.summary) < 500

    def test_detailed_level_explanation(self):
        """Test detailed level explanation."""
        from backend.explanation_generator import (
            ExplanationGenerator, ExplanationLevel
        )
        from backend.prediction_engine import (
            PredictionResult, PredictionFactor, ConfidenceLevel
        )

        generator = ExplanationGenerator()

        factors = [
            PredictionFactor("Sun", "planetary", "positive", 0.8, "Sun strong", "Analysis"),
            PredictionFactor("Saturn", "planetary", "negative", 0.6, "Saturn weak", "Analysis")
        ]

        prediction = PredictionResult(
            topic="career",
            summary="Test",
            detailed_analysis="Test",
            factors=factors,
            timing_windows=[],
            confidence=0.7,
            confidence_level=ConfidenceLevel.HIGH,
            warnings=["Test warning"],
            suggestions=[]
        )

        explanation = generator.generate_explanation(
            prediction,
            level=ExplanationLevel.DETAILED
        )

        # Detailed should include more content
        assert len(explanation.main_body) > 0

    def test_structured_style(self):
        """Test structured style explanation."""
        from backend.explanation_generator import (
            ExplanationGenerator, ExplanationStyle
        )
        from backend.prediction_engine import (
            PredictionResult, PredictionFactor, ConfidenceLevel
        )

        generator = ExplanationGenerator()

        factors = [
            PredictionFactor("Test", "planetary", "positive", 0.8, "Test", "Source")
        ]

        prediction = PredictionResult(
            topic="career",
            summary="Test",
            detailed_analysis="Test",
            factors=factors,
            timing_windows=[],
            confidence=0.7,
            confidence_level=ConfidenceLevel.HIGH,
            warnings=[],
            suggestions=["Test suggestion"]
        )

        explanation = generator.generate_explanation(
            prediction,
            style=ExplanationStyle.STRUCTURED
        )

        # Structured should have bullet points
        assert "**" in explanation.main_body or "-" in explanation.main_body

    def test_confidence_explanation(self):
        """Test confidence level explanations."""
        from backend.explanation_generator import ExplanationGenerator
        from backend.prediction_engine import ConfidenceLevel

        generator = ExplanationGenerator()

        for level in ConfidenceLevel:
            explanation = generator._explain_confidence(0.75, level)
            assert len(explanation) > 0

    def test_factor_explanation(self):
        """Test factor explanation."""
        from backend.explanation_generator import ExplanationGenerator
        from backend.prediction_engine import PredictionFactor

        generator = ExplanationGenerator()

        factor = PredictionFactor(
            name="Jupiter Position",
            category="planetary",
            influence="positive",
            strength=0.85,
            description="Jupiter in Sagittarius",
            source="Chart Analysis"
        )

        factor_explanation = generator.explain_factor(factor)

        assert factor_explanation.factor_name == "Jupiter Position"
        assert len(factor_explanation.plain_english) > 0

    def test_format_for_display(self):
        """Test display formatting."""
        from backend.explanation_generator import (
            ExplanationGenerator, Explanation, ExplanationLevel, ExplanationStyle
        )

        generator = ExplanationGenerator()

        explanation = Explanation(
            summary="Test summary",
            main_body="Test body",
            key_factors=["Factor 1"],
            evidence_citations=["Source 1"],
            confidence_explanation="High confidence",
            caveats=["Caveat 1"],
            level=ExplanationLevel.STANDARD,
            style=ExplanationStyle.NARRATIVE
        )

        formatted = generator.format_for_display(explanation)

        assert "## Summary" in formatted
        assert "## Analysis" in formatted

    def test_create_explanation_generator(self):
        """Test convenience function."""
        from backend.explanation_generator import create_explanation_generator

        generator = create_explanation_generator("detailed", "structured")
        assert generator is not None

    def test_explain_prediction_function(self):
        """Test convenience function."""
        from backend.explanation_generator import explain_prediction
        from backend.prediction_engine import PredictionResult, ConfidenceLevel

        prediction = PredictionResult(
            topic="career",
            summary="Test",
            detailed_analysis="Test",
            factors=[],
            timing_windows=[],
            confidence=0.7,
            confidence_level=ConfidenceLevel.HIGH,
            warnings=[],
            suggestions=[]
        )

        result = explain_prediction(prediction)
        assert isinstance(result, str)


# =============================================================================
# Response Formatter Tests
# =============================================================================

class TestResponseFormatter:
    """Tests for ResponseFormatter."""

    def test_formatted_response_structure(self):
        """Test FormattedResponse dataclass."""
        from backend.response_formatter import (
            FormattedResponse, ResponseStatus, OutputFormat
        )

        response = FormattedResponse(
            status=ResponseStatus.SUCCESS,
            format=OutputFormat.JSON,
            content='{"test": true}',
            metadata={},
            errors=[]
        )

        assert response.status == ResponseStatus.SUCCESS
        assert response.format == OutputFormat.JSON

    def test_formatter_initialization(self):
        """Test formatter initialization."""
        from backend.response_formatter import ResponseFormatter

        formatter = ResponseFormatter()
        assert formatter.include_metadata is True

        formatter_no_meta = ResponseFormatter(include_metadata=False)
        assert formatter_no_meta.include_metadata is False

    def test_json_format(self):
        """Test JSON formatting."""
        from backend.response_formatter import ResponseFormatter, OutputFormat
        from backend.prediction_engine import PredictionEngine, PredictionRequest, PredictionTopic

        engine = PredictionEngine()
        request = PredictionRequest(chart_data=SAMPLE_CHART, topic=PredictionTopic.CAREER)
        prediction_response = engine.predict(request)

        formatter = ResponseFormatter()
        result = formatter.format(prediction_response, OutputFormat.JSON)

        assert result.status.value == "success"
        assert result.format == OutputFormat.JSON
        assert len(result.content) > 0

        # Should be valid JSON
        import json
        parsed = json.loads(result.content)
        assert "predictions" in parsed

    def test_markdown_format(self):
        """Test Markdown formatting."""
        from backend.response_formatter import ResponseFormatter, OutputFormat
        from backend.prediction_engine import PredictionEngine, PredictionRequest, PredictionTopic

        engine = PredictionEngine()
        request = PredictionRequest(chart_data=SAMPLE_CHART, topic=PredictionTopic.CAREER)
        prediction_response = engine.predict(request)

        formatter = ResponseFormatter()
        result = formatter.format(prediction_response, OutputFormat.MARKDOWN)

        assert result.format == OutputFormat.MARKDOWN
        assert "# Astrological Prediction Report" in result.content
        assert "## Chart Summary" in result.content

    def test_html_format(self):
        """Test HTML formatting."""
        from backend.response_formatter import ResponseFormatter, OutputFormat
        from backend.prediction_engine import PredictionEngine, PredictionRequest, PredictionTopic

        engine = PredictionEngine()
        request = PredictionRequest(chart_data=SAMPLE_CHART, topic=PredictionTopic.CAREER)
        prediction_response = engine.predict(request)

        formatter = ResponseFormatter()
        result = formatter.format(prediction_response, OutputFormat.HTML)

        assert result.format == OutputFormat.HTML
        assert "<html>" in result.content
        assert "</html>" in result.content

    def test_plain_format(self):
        """Test plain text formatting."""
        from backend.response_formatter import ResponseFormatter, OutputFormat
        from backend.prediction_engine import PredictionEngine, PredictionRequest, PredictionTopic

        engine = PredictionEngine()
        request = PredictionRequest(chart_data=SAMPLE_CHART, topic=PredictionTopic.CAREER)
        prediction_response = engine.predict(request)

        formatter = ResponseFormatter()
        result = formatter.format(prediction_response, OutputFormat.PLAIN)

        assert result.format == OutputFormat.PLAIN
        assert "ASTROLOGICAL PREDICTION REPORT" in result.content

    def test_streaming_response(self):
        """Test streaming response generation."""
        from backend.response_formatter import ResponseFormatter
        from backend.prediction_engine import PredictionEngine, PredictionRequest, PredictionTopic

        engine = PredictionEngine()
        request = PredictionRequest(chart_data=SAMPLE_CHART, topic=PredictionTopic.CAREER)
        prediction_response = engine.predict(request)

        formatter = ResponseFormatter()
        chunks = list(formatter.stream_response(prediction_response))

        assert len(chunks) > 0
        assert chunks[-1].is_final is True
        assert all(hasattr(c, 'chunk_id') for c in chunks)

    def test_error_formatting(self):
        """Test error response formatting."""
        from backend.response_formatter import ResponseFormatter, ResponseStatus

        formatter = ResponseFormatter()
        error = ValueError("Test error")

        result = formatter.format_error(error, request_id="test_123")

        assert result.status == ResponseStatus.ERROR
        assert "Test error" in result.content
        assert len(result.errors) > 0

    def test_partial_response(self):
        """Test partial response formatting."""
        from backend.response_formatter import ResponseFormatter, ResponseStatus
        from backend.prediction_engine import PredictionEngine, PredictionRequest, PredictionTopic

        engine = PredictionEngine()
        request = PredictionRequest(chart_data=SAMPLE_CHART, topic=PredictionTopic.CAREER)
        prediction_response = engine.predict(request)

        formatter = ResponseFormatter()
        result = formatter.format_partial(
            prediction_response,
            completed_topics=["career"],
            pending_topics=["wealth", "health"]
        )

        assert result.status == ResponseStatus.PARTIAL
        assert "partial_status" in result.content

    def test_api_response_builder(self):
        """Test APIResponseBuilder."""
        from backend.response_formatter import APIResponseBuilder

        builder = APIResponseBuilder()

        success = builder.build_success({"test": "data"})
        assert success["success"] is True
        assert success["data"] == {"test": "data"}

        error = builder.build_error("Test error", code=400)
        assert error["success"] is False
        assert error["error"]["code"] == 400

    def test_create_formatter(self):
        """Test convenience function."""
        from backend.response_formatter import create_formatter

        formatter = create_formatter()
        assert formatter is not None

    def test_format_prediction_function(self):
        """Test convenience function."""
        from backend.response_formatter import format_prediction
        from backend.prediction_engine import PredictionEngine, PredictionRequest, PredictionTopic

        engine = PredictionEngine()
        request = PredictionRequest(chart_data=SAMPLE_CHART, topic=PredictionTopic.CAREER)
        prediction_response = engine.predict(request)

        result = format_prediction(prediction_response, "json")
        assert isinstance(result, str)


# =============================================================================
# Integration Tests
# =============================================================================

class TestPhase6Integration:
    """Integration tests for Phase 6."""

    def test_full_prediction_pipeline(self):
        """Test complete prediction pipeline."""
        from backend.prediction_engine import PredictionEngine, PredictionRequest, PredictionTopic
        from backend.explanation_generator import ExplanationGenerator
        from backend.response_formatter import ResponseFormatter, OutputFormat

        # Generate prediction
        engine = PredictionEngine()
        request = PredictionRequest(
            chart_data=SAMPLE_CHART,
            topic=PredictionTopic.CAREER,
            detail_level="detailed"
        )
        prediction_response = engine.predict(request)

        # Generate explanation
        explanation_generator = ExplanationGenerator()
        explanation = explanation_generator.generate_explanation(
            prediction_response.predictions[0]
        )

        # Format response
        formatter = ResponseFormatter()
        formatted = formatter.format(prediction_response, OutputFormat.MARKDOWN)

        assert prediction_response.overall_confidence > 0
        assert len(explanation.summary) > 0
        assert len(formatted.content) > 0

    def test_multi_topic_with_formatting(self):
        """Test multi-topic prediction with formatting."""
        from backend.prediction_engine import PredictionEngine, PredictionTopic
        from backend.response_formatter import ResponseFormatter, OutputFormat

        engine = PredictionEngine()
        topics = [
            PredictionTopic.CAREER,
            PredictionTopic.WEALTH,
            PredictionTopic.RELATIONSHIP
        ]

        response = engine.predict_multiple(SAMPLE_CHART, topics)

        formatter = ResponseFormatter()
        json_result = formatter.format(response, OutputFormat.JSON)
        md_result = formatter.format(response, OutputFormat.MARKDOWN)

        assert len(response.predictions) == 3
        assert json_result.status.value == "success"
        assert "Career" in md_result.content
        assert "Wealth" in md_result.content

    def test_topic_predictor_to_explanation(self):
        """Test topic predictor to explanation flow."""
        from backend.topic_predictors import CareerPredictor
        from backend.explanation_generator import ExplanationGenerator
        from backend.prediction_engine import (
            PredictionResult, ConfidenceLevel
        )

        # Run topic predictor
        predictor = CareerPredictor()
        analysis = predictor.analyze(SAMPLE_CHART)

        # Convert to prediction result
        prediction = PredictionResult(
            topic="career",
            summary="Career analysis based on chart",
            detailed_analysis="Detailed analysis",
            factors=analysis.primary_factors + analysis.secondary_factors,
            timing_windows=[],
            confidence=analysis.strength_score,
            confidence_level=ConfidenceLevel.HIGH if analysis.strength_score >= 0.7 else ConfidenceLevel.MODERATE,
            warnings=analysis.cautions,
            suggestions=[]
        )

        # Generate explanation
        generator = ExplanationGenerator()
        explanation = generator.generate_explanation(prediction)

        assert len(explanation.key_factors) > 0

    def test_error_handling_pipeline(self):
        """Test error handling in pipeline."""
        from backend.response_formatter import ResponseFormatter

        formatter = ResponseFormatter()

        # Simulate error
        error = ValueError("Invalid chart data")
        result = formatter.format_error(error, "test_request")

        assert result.status.value == "error"
        assert "Invalid chart data" in result.content


# =============================================================================
# Edge Case Tests
# =============================================================================

class TestEdgeCases:
    """Edge case tests."""

    def test_empty_chart_data(self):
        """Test with minimal chart data."""
        from backend.prediction_engine import PredictionEngine, PredictionRequest, PredictionTopic

        minimal_chart = {
            "lagna": "Aries",
            "planets": {}
        }

        engine = PredictionEngine()
        request = PredictionRequest(
            chart_data=minimal_chart,
            topic=PredictionTopic.CAREER
        )

        # Should not crash
        response = engine.predict(request)
        assert response is not None

    def test_missing_dasha_data(self):
        """Test with missing dasha data."""
        from backend.topic_predictors import TimingPredictor

        chart_no_dasha = {
            "lagna": "Aries",
            "planets": {
                "Sun": {"sign": "Leo", "house": 5, "degree": 12.0}
            }
        }

        predictor = TimingPredictor()
        analysis = predictor.analyze(chart_no_dasha)

        # Should handle gracefully
        assert analysis is not None

    def test_all_confidence_levels(self):
        """Test all confidence levels."""
        from backend.prediction_engine import ConfidenceCalculator, ConfidenceLevel

        calculator = ConfidenceCalculator()

        # Very high confidence
        conf, level = calculator.calculate({"test": 0.95}, sample_size=20)
        assert level in ConfidenceLevel

        # Very low confidence
        conf, level = calculator.calculate({"test": 0.1}, sample_size=1)
        assert level in ConfidenceLevel


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
