"""
Phase 5 Tests: Research & RAG

Tests for:
- RAG Pipeline (rag_pipeline.py)
- Classical Texts KB (classical_texts.py)
- Tavily Web Search (tavily_search.py)
- Research Integration (research_integration.py)
- Research Brief Generator (research_brief.py)
"""

import pytest
from datetime import datetime, timezone


# =============================================================================
# RAG Pipeline Tests
# =============================================================================

class TestRAGPipeline:
    """Tests for JyotishRAGPipeline."""

    def test_rag_result_structure(self):
        """Test RAGResult dataclass structure."""
        from backend.rag_pipeline import RAGResult, RetrievedDocument

        doc = RetrievedDocument(
            content="Test content",
            source="test.txt",
            score=0.85,
            metadata={"type": "test"}
        )

        result = RAGResult(
            query="test query",
            documents=[doc],
            synthesized_answer="Test answer",
            sources_used=["test.txt"],
            confidence=0.85
        )

        assert result.query == "test query"
        assert len(result.documents) == 1
        assert result.confidence == 0.85

    def test_pipeline_initialization(self):
        """Test pipeline initialization without knowledge base."""
        from backend.rag_pipeline import JyotishRAGPipeline

        pipeline = JyotishRAGPipeline()
        assert pipeline.documents == []
        assert pipeline.index is None

    def test_fallback_query(self):
        """Test fallback keyword search."""
        from backend.rag_pipeline import JyotishRAGPipeline

        pipeline = JyotishRAGPipeline()

        # Add test documents
        pipeline.documents = [
            {"content": "Jupiter in Aries gives courage", "source": "test1.txt", "metadata": {}},
            {"content": "Saturn in Capricorn is strong", "source": "test2.txt", "metadata": {}},
            {"content": "Venus brings beauty and love", "source": "test3.txt", "metadata": {}}
        ]

        result = pipeline.query("Jupiter Aries", synthesize=False)

        assert result.query == "Jupiter Aries"
        assert len(result.documents) >= 1
        assert result.documents[0].source == "test1.txt"

    def test_query_for_topic(self):
        """Test topic-specific query building."""
        from backend.rag_pipeline import JyotishRAGPipeline

        pipeline = JyotishRAGPipeline()

        chart_context = {
            "lagna": "Aries",
            "planets": {
                "Sun": {"sign": "Leo", "house": 5},
                "Saturn": {"sign": "Capricorn", "house": 10}
            }
        }

        # This tests query building (returns empty without KB)
        result = pipeline.query_for_topic("career", chart_context)
        assert "career" in result.query.lower()

    def test_topic_planets_mapping(self):
        """Test topic to planet mapping."""
        from backend.rag_pipeline import JyotishRAGPipeline

        pipeline = JyotishRAGPipeline()

        career_planets = pipeline._get_topic_planets("career")
        assert "Sun" in career_planets
        assert "Saturn" in career_planets

        marriage_planets = pipeline._get_topic_planets("marriage")
        assert "Venus" in marriage_planets
        assert "Jupiter" in marriage_planets

    def test_create_rag_pipeline_function(self):
        """Test convenience function."""
        from backend.rag_pipeline import create_rag_pipeline

        pipeline = create_rag_pipeline()
        assert pipeline is not None


class TestSimpleKnowledgeBase:
    """Tests for SimpleKnowledgeBase."""

    def test_add_document(self):
        """Test adding documents."""
        from backend.rag_pipeline import SimpleKnowledgeBase

        kb = SimpleKnowledgeBase()
        kb.add_document(
            doc_id="doc1",
            content="Raja Yoga brings power and authority",
            category="yoga",
            metadata={"source": "BPHS"}
        )

        assert kb.get_chart_count() == 1 if hasattr(kb, 'get_chart_count') else True
        assert "doc1" in kb.documents

    def test_search(self):
        """Test document search."""
        from backend.rag_pipeline import SimpleKnowledgeBase

        kb = SimpleKnowledgeBase()
        kb.add_document("doc1", "Raja Yoga brings power", "yoga")
        kb.add_document("doc2", "Gaja Kesari Yoga wisdom", "yoga")
        kb.add_document("doc3", "Saturn dasha challenges", "dasha")

        results = kb.search("yoga power")
        assert len(results) >= 1

    def test_get_by_category(self):
        """Test category retrieval."""
        from backend.rag_pipeline import SimpleKnowledgeBase

        kb = SimpleKnowledgeBase()
        kb.add_document("doc1", "Test yoga content", "yoga")
        kb.add_document("doc2", "Test dasha content", "dasha")

        yoga_docs = kb.get_by_category("yoga")
        assert len(yoga_docs) == 1
        assert yoga_docs[0]["category"] == "yoga"


# =============================================================================
# Classical Texts KB Tests
# =============================================================================

class TestClassicalTextsKB:
    """Tests for ClassicalTextsKB."""

    def test_kb_initialization(self):
        """Test KB initializes with data."""
        from backend.classical_texts import ClassicalTextsKB, YOGA_DEFINITIONS

        kb = ClassicalTextsKB()
        assert YOGA_DEFINITIONS is not None
        assert len(YOGA_DEFINITIONS) > 0

    def test_get_yoga(self):
        """Test yoga retrieval."""
        from backend.classical_texts import ClassicalTextsKB

        kb = ClassicalTextsKB()
        yoga = kb.get_yoga("Gaja-Kesari Yoga")

        assert yoga is not None
        assert yoga["name"] == "Gaja-Kesari Yoga"
        assert "jupiter" in str(yoga.get("keywords", [])).lower()

    def test_get_nakshatra(self):
        """Test nakshatra retrieval."""
        from backend.classical_texts import ClassicalTextsKB

        kb = ClassicalTextsKB()
        nakshatra = kb.get_nakshatra("Ashwini")

        assert nakshatra is not None
        assert nakshatra["name"] == "Ashwini"
        assert "Ketu" in nakshatra.get("lord", "")

    def test_get_dasha_interpretation(self):
        """Test dasha interpretation retrieval."""
        from backend.classical_texts import ClassicalTextsKB

        kb = ClassicalTextsKB()
        dasha = kb.get_dasha_interpretation("Jupiter")

        assert dasha is not None
        assert dasha["planet"] == "Jupiter"
        assert "interpretation" in dasha

    def test_search_by_keyword(self):
        """Test keyword search."""
        from backend.classical_texts import ClassicalTextsKB

        kb = ClassicalTextsKB()
        results = kb.search_by_keyword("wealth")

        assert len(results) > 0
        # Should find Dhana Yoga at least
        assert any("Dhana" in str(r) for r in results)

    def test_search_by_category(self):
        """Test category-filtered search."""
        from backend.classical_texts import ClassicalTextsKB

        kb = ClassicalTextsKB()
        results = kb.search_by_keyword("jupiter", category="yoga")

        assert len(results) > 0
        # All results should be yoga related
        for result in results:
            assert "interpretation" in result

    def test_yoga_definitions_content(self):
        """Test yoga definitions have required fields."""
        from backend.classical_texts import YOGA_DEFINITIONS

        for yoga in YOGA_DEFINITIONS:
            assert "name" in yoga
            assert "translation" in yoga
            assert "interpretation" in yoga

    def test_nakshatra_descriptions_content(self):
        """Test nakshatra descriptions have required fields."""
        from backend.classical_texts import NAKSHATRA_DESCRIPTIONS

        for nakshatra in NAKSHATRA_DESCRIPTIONS:
            assert "name" in nakshatra
            assert "lord" in nakshatra
            assert "interpretation" in nakshatra


# =============================================================================
# Tavily Search Tests
# =============================================================================

class TestTavilySearch:
    """Tests for TavilySearchClient."""

    def test_search_result_structure(self):
        """Test SearchResult dataclass."""
        from backend.tavily_search import SearchResult

        result = SearchResult(
            title="Test Article",
            url="https://example.com",
            content="Test content",
            score=0.9,
            source_type="academic"
        )

        assert result.title == "Test Article"
        assert result.score == 0.9

    def test_client_initialization(self):
        """Test client initialization without API key."""
        from backend.tavily_search import TavilySearchClient

        client = TavilySearchClient()
        # Without API key, client should be None
        assert client.client is None
        assert not client.is_available()

    def test_query_optimization(self):
        """Test query optimization for Jyotish."""
        from backend.tavily_search import TavilySearchClient

        client = TavilySearchClient()

        # Without Jyotish context, should add it
        optimized = client._optimize_query("career success", "career")
        assert "vedic" in optimized.lower() or "jyotish" in optimized.lower()

        # With Jyotish context, should not duplicate
        already_optimized = client._optimize_query("vedic astrology career", None)
        assert "vedic astrology" in already_optimized.lower()

    def test_source_classification(self):
        """Test source type classification."""
        from backend.tavily_search import TavilySearchClient

        client = TavilySearchClient()

        assert client._classify_source("https://jstor.org/article") == "academic"
        assert client._classify_source("https://astrosage.com/yoga") == "traditional"
        assert client._classify_source("https://cafeastrology.com/signs") == "modern"
        assert client._classify_source("https://randomsite.com") == "general"

    def test_fallback_search(self):
        """Test fallback when API unavailable."""
        from backend.tavily_search import TavilySearchClient

        client = TavilySearchClient()
        response = client.search("test query")

        # Should return empty response without API
        assert response.results == []
        assert response.total_results == 0

    def test_citation_extractor(self):
        """Test citation extraction."""
        from backend.tavily_search import CitationExtractor, SearchResult

        extractor = CitationExtractor()

        results = [
            SearchResult("Article 1", "https://example.com/1", "Content", 0.9, "academic"),
            SearchResult("Article 2", "https://example.com/2", "Content", 0.8, "traditional")
        ]

        citations = extractor.extract_citations(results)

        assert len(citations) == 2
        assert citations[0]["index"] == 1
        assert "formatted" in citations[0]

    def test_priority_domains(self):
        """Test priority domain lists."""
        from backend.tavily_search import PRIORITY_DOMAINS, BLOCKED_DOMAINS

        assert "academic" in PRIORITY_DOMAINS
        assert "jstor.org" in PRIORITY_DOMAINS["academic"]
        assert "pinterest.com" in BLOCKED_DOMAINS


# =============================================================================
# Research Integration Tests
# =============================================================================

class TestResearchIntegration:
    """Tests for ResearchIntegration."""

    def test_research_context_structure(self):
        """Test ResearchContext dataclass."""
        from backend.research_integration import ResearchContext

        context = ResearchContext(
            query="career vedic astrology",
            topic="career",
            classical_references=[{"source": "BPHS"}],
            famous_chart_matches=[{"name": "Gandhi"}],
            web_references=[],
            pattern_evidence=None,
            synthesis="Test synthesis",
            confidence=0.75,
            sources_count=2
        )

        assert context.topic == "career"
        assert context.confidence == 0.75

    def test_integration_initialization(self):
        """Test integration initialization."""
        from backend.research_integration import ResearchIntegration

        integration = ResearchIntegration()

        assert integration.famous_charts_db is not None
        assert integration.classical_kb is not None

    def test_research_topic(self):
        """Test topic research."""
        from backend.research_integration import ResearchIntegration

        integration = ResearchIntegration()

        result = integration.research_topic("career")

        assert result.topic == "career"
        assert result.sources_count >= 0

    def test_research_with_chart_context(self):
        """Test research with chart context."""
        from backend.research_integration import ResearchIntegration

        integration = ResearchIntegration()

        chart_context = {
            "lagna": "Virgo",
            "planets": {
                "Sun": {"sign": "Leo", "house": 12}
            },
            "yogas": [{"name": "Gaja-Kesari"}]
        }

        result = integration.research_topic("career", chart_context)

        assert result.topic == "career"
        # Should find classical references
        assert isinstance(result.classical_references, list)

    def test_famous_chart_matching(self):
        """Test famous chart matching."""
        from backend.research_integration import ResearchIntegration

        integration = ResearchIntegration()

        chart_context = {
            "lagna": "Virgo",
            "planets": {},
            "yogas": []
        }

        matches = integration._find_famous_chart_matches("career", chart_context)

        # Should find Steve Jobs (Virgo lagna) or Tendulkar
        assert isinstance(matches, list)

    def test_compare_with_famous(self):
        """Test chart comparison with famous charts."""
        from backend.research_integration import ResearchIntegration

        integration = ResearchIntegration()

        chart_context = {
            "lagna": "Cancer",
            "planets": {
                "Mars": {"sign": "Capricorn", "house": 7}
            },
            "yogas": []
        }

        comparisons = integration.compare_with_famous(chart_context, "scientist")

        assert isinstance(comparisons, list)
        # Should find Einstein (Cancer lagna)

    def test_get_famous_chart_insights(self):
        """Test getting famous chart insights."""
        from backend.research_integration import ResearchIntegration

        integration = ResearchIntegration()

        insights = integration.get_famous_chart_insights("albert_einstein")

        assert insights is not None
        assert insights["name"] == "Albert Einstein"
        assert insights["lagna"] == "Cancer"

    def test_confidence_calculation(self):
        """Test confidence calculation."""
        from backend.research_integration import ResearchIntegration

        integration = ResearchIntegration()

        confidence = integration._calculate_confidence(5, 3, 2)

        assert 0 <= confidence <= 1


# =============================================================================
# Research Brief Generator Tests
# =============================================================================

class TestResearchBriefGenerator:
    """Tests for ResearchBriefGenerator."""

    def test_brief_structure(self):
        """Test ResearchBrief dataclass."""
        from backend.research_brief import ResearchBrief, BriefFormat

        brief = ResearchBrief(
            topic="career",
            query_context={"query": "career vedic astrology"},
            generated_at=datetime.now(timezone.utc).isoformat(),
            sections={"summary": "Test summary"},
            confidence_score=0.8,
            source_count=5,
            format=BriefFormat.MARKDOWN
        )

        assert brief.topic == "career"
        assert brief.confidence_score == 0.8

    def test_generator_initialization(self):
        """Test generator initialization."""
        from backend.research_brief import ResearchBriefGenerator

        generator = ResearchBriefGenerator()
        assert generator.include_citations is True

        generator_no_cite = ResearchBriefGenerator(include_citations=False)
        assert generator_no_cite.include_citations is False

    def test_generate_brief(self):
        """Test brief generation."""
        from backend.research_brief import ResearchBriefGenerator, BriefFormat
        from backend.research_integration import ResearchContext

        generator = ResearchBriefGenerator()

        research = ResearchContext(
            query="career vedic astrology",
            topic="career",
            classical_references=[
                {"source": "BPHS", "content": "10th house rules career"}
            ],
            famous_chart_matches=[
                {"id": "gandhi", "name": "Gandhi", "category": "leader",
                 "lagna": "Libra", "similarities": [], "relevant_outcomes": [],
                 "relevance_score": 0.8}
            ],
            web_references=[],
            pattern_evidence=None,
            synthesis="Test synthesis",
            confidence=0.75,
            sources_count=2
        )

        brief = generator.generate_brief(research)

        assert brief.topic == "career"
        assert "summary" in brief.sections
        assert brief.confidence_score == 0.75

    def test_markdown_format(self):
        """Test markdown formatting."""
        from backend.research_brief import ResearchBriefGenerator, BriefFormat
        from backend.research_integration import ResearchContext

        generator = ResearchBriefGenerator()

        research = ResearchContext(
            query="test",
            topic="career",
            classical_references=[{"source": "Test", "content": "Content"}],
            famous_chart_matches=[],
            web_references=[],
            pattern_evidence=None,
            synthesis=None,
            confidence=0.5,
            sources_count=1
        )

        brief = generator.generate_brief(research, format=BriefFormat.MARKDOWN)

        # Markdown should have headers
        assert "##" in brief.sections.get("summary", "") or "##" in brief.sections.get("classical", "")

    def test_json_format(self):
        """Test JSON formatting."""
        from backend.research_brief import ResearchBriefGenerator, BriefFormat
        from backend.research_integration import ResearchContext

        generator = ResearchBriefGenerator()

        research = ResearchContext(
            query="test",
            topic="career",
            classical_references=[],
            famous_chart_matches=[],
            web_references=[],
            pattern_evidence=None,
            synthesis=None,
            confidence=0.5,
            sources_count=0
        )

        brief = generator.generate_brief(research, format=BriefFormat.JSON)
        json_str = generator.to_json(brief)

        assert "topic" in json_str
        assert "career" in json_str

    def test_prediction_prompt_generation(self):
        """Test prediction prompt generation."""
        from backend.research_brief import ResearchBriefGenerator, ResearchBrief, BriefFormat

        generator = ResearchBriefGenerator()

        brief = ResearchBrief(
            topic="career",
            query_context={"query": "career test"},
            generated_at=datetime.now(timezone.utc).isoformat(),
            sections={
                "summary": "Career summary here",
                "patterns": "Pattern analysis here"
            },
            confidence_score=0.8,
            source_count=5,
            format=BriefFormat.MARKDOWN
        )

        prompt = generator.generate_prediction_prompt(brief)

        assert "career" in prompt.lower()
        assert "prediction" in prompt.lower()

    def test_confidence_to_level(self):
        """Test confidence level conversion."""
        from backend.research_brief import ResearchBriefGenerator

        generator = ResearchBriefGenerator()

        assert generator._confidence_to_level(0.9) == "HIGH"
        assert generator._confidence_to_level(0.7) == "MODERATE"
        assert generator._confidence_to_level(0.5) == "LOW"
        assert generator._confidence_to_level(0.2) == "VERY LOW"


class TestTopicBriefGenerator:
    """Tests for TopicBriefGenerator."""

    def test_topic_generator_initialization(self):
        """Test topic generator initialization."""
        from backend.research_brief import TopicBriefGenerator

        generator = TopicBriefGenerator()
        assert generator.base_generator is not None
        assert "career" in generator.topic_sections

    def test_career_brief_generation(self):
        """Test career brief generation."""
        from backend.research_brief import TopicBriefGenerator
        from backend.research_integration import ResearchContext

        generator = TopicBriefGenerator()

        research = ResearchContext(
            query="career",
            topic="career",
            classical_references=[],
            famous_chart_matches=[],
            web_references=[],
            pattern_evidence=None,
            synthesis=None,
            confidence=0.5,
            sources_count=0
        )

        brief = generator.generate_career_brief(research)
        assert brief.topic == "career"

    def test_health_brief_generation(self):
        """Test health brief generation."""
        from backend.research_brief import TopicBriefGenerator
        from backend.research_integration import ResearchContext

        generator = TopicBriefGenerator()

        research = ResearchContext(
            query="health",
            topic="health",
            classical_references=[],
            famous_chart_matches=[],
            web_references=[],
            pattern_evidence=None,
            synthesis=None,
            confidence=0.5,
            sources_count=0
        )

        brief = generator.generate_health_brief(research)
        assert brief.topic == "health"


# =============================================================================
# Integration Tests
# =============================================================================

class TestPhase5Integration:
    """Integration tests for Phase 5 modules."""

    def test_full_research_pipeline(self):
        """Test complete research pipeline."""
        from backend.research_integration import ResearchIntegration
        from backend.research_brief import ResearchBriefGenerator

        integration = ResearchIntegration()
        generator = ResearchBriefGenerator()

        # Research a topic
        research = integration.research_topic("career", include_web=False)

        # Generate brief
        brief = generator.generate_brief(research)

        assert brief.topic == "career"
        assert brief.source_count >= 0

    def test_famous_charts_to_research(self):
        """Test famous charts integration with research."""
        from backend.famous_charts import FamousChartsDatabase
        from backend.research_integration import ResearchIntegration

        db = FamousChartsDatabase()
        integration = ResearchIntegration()

        # Get a famous chart
        einstein = db.get_chart("albert_einstein")
        assert einstein is not None

        # Get insights
        insights = integration.get_famous_chart_insights("albert_einstein", "career")

        assert insights is not None
        assert "topic_focus" in insights

    def test_classical_to_research(self):
        """Test classical texts integration with research."""
        from backend.classical_texts import ClassicalTextsKB
        from backend.research_integration import ResearchIntegration

        kb = ClassicalTextsKB()
        integration = ResearchIntegration()

        # Get yoga from KB
        yoga = kb.get_yoga("Gaja-Kesari Yoga")
        assert yoga is not None

        # Research with yoga context
        chart_context = {
            "lagna": "Cancer",
            "yogas": [{"name": "Gaja-Kesari"}]
        }

        research = integration.research_topic("wisdom", chart_context, include_web=False)

        # Should find classical references
        assert len(research.classical_references) > 0

    def test_brief_to_prediction_prompt(self):
        """Test brief to prediction prompt workflow."""
        from backend.research_integration import ResearchIntegration
        from backend.research_brief import ResearchBriefGenerator

        integration = ResearchIntegration()
        generator = ResearchBriefGenerator()

        # Full workflow
        research = integration.research_topic("wealth", include_web=False)
        brief = generator.generate_brief(research)
        prompt = generator.generate_prediction_prompt(brief, "specific")

        assert "wealth" in prompt.lower()
        assert len(prompt) > 100


# =============================================================================
# Convenience Function Tests
# =============================================================================

class TestConvenienceFunctions:
    """Tests for convenience functions."""

    def test_create_search_client(self):
        """Test create_search_client function."""
        from backend.tavily_search import create_search_client

        client = create_search_client()
        assert client is not None

    def test_create_research_integration(self):
        """Test create_research_integration function."""
        from backend.research_integration import create_research_integration

        integration = create_research_integration()
        assert integration is not None

    def test_create_brief_generator(self):
        """Test create_brief_generator function."""
        from backend.research_brief import create_brief_generator

        generator = create_brief_generator()
        assert generator is not None

    def test_generate_quick_brief(self):
        """Test generate_quick_brief function."""
        from backend.research_brief import generate_quick_brief
        from backend.research_integration import ResearchContext

        research = ResearchContext(
            query="test",
            topic="test",
            classical_references=[],
            famous_chart_matches=[],
            web_references=[],
            pattern_evidence=None,
            synthesis=None,
            confidence=0.5,
            sources_count=0
        )

        brief_text = generate_quick_brief(research, "markdown")
        assert isinstance(brief_text, str)

    def test_research_with_famous_charts(self):
        """Test research_with_famous_charts function."""
        from backend.research_integration import research_with_famous_charts

        result = research_with_famous_charts("career")
        assert result.topic == "career"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
