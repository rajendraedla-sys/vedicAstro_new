"""
Qdrant-backed RAG for JyotishAI.

Replaces the in-memory enhanced_rag with fast Qdrant vector search.
Searches across 'jyotish_rules' and 'jyotish_chunks' collections.

Usage:
    rag = QdrantRAG()
    results = rag.search("7th house lord in 12th house marriage")
    context = rag.build_chart_context(chart_digest, topics=["marriage", "career"])
"""

import os
import logging
from typing import List, Dict, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

QDRANT_HOST = os.environ.get("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.environ.get("QDRANT_PORT", "6333"))
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Lazy-loaded singletons
_embedder = None
_qdrant = None


def _get_embedder():
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        _embedder = SentenceTransformer(EMBEDDING_MODEL)
        logger.info("Loaded embedding model for RAG")
    return _embedder


def _get_qdrant():
    global _qdrant
    if _qdrant is None:
        from qdrant_client import QdrantClient
        _qdrant = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT, check_compatibility=False)
        logger.info(f"Connected to Qdrant at {QDRANT_HOST}:{QDRANT_PORT}")
    return _qdrant


@dataclass
class SearchResult:
    text: str
    score: float
    source: str
    result_type: str  # "rule" or "chunk"
    rule_type: str = ""
    domain: str = ""
    confidence: float = 0.0
    planets: List[str] = field(default_factory=list)
    houses: List[str] = field(default_factory=list)
    classical_reference: str = ""
    metadata: Dict = field(default_factory=dict)


class QdrantRAG:
    """Fast Qdrant-backed retrieval for astrological knowledge."""

    def __init__(self):
        self._available = False
        try:
            client = _get_qdrant()
            collections = [c.name for c in client.get_collections().collections]
            self._has_rules = "jyotish_rules" in collections
            self._has_chunks = "jyotish_chunks" in collections
            self._available = self._has_rules or self._has_chunks
            if self._available:
                logger.info(f"QdrantRAG ready: rules={self._has_rules}, chunks={self._has_chunks}")
            else:
                logger.warning("QdrantRAG: no collections found. Run: python knowledge_ingest.py")
        except Exception as e:
            logger.warning(f"QdrantRAG: Qdrant not available: {e}")

    @property
    def available(self) -> bool:
        return self._available

    def search_rules(
        self,
        query: str,
        top_k: int = 15,
        rule_types: List[str] = None,
        domains: List[str] = None,
        planets: List[str] = None,
        houses: List[str] = None,
        min_confidence: float = 0.0,
    ) -> List[SearchResult]:
        """Semantic search over rules with optional filters."""
        if not self._has_rules:
            return []

        from qdrant_client.models import Filter, FieldCondition, MatchValue, MatchAny

        embedder = _get_embedder()
        client = _get_qdrant()
        query_vec = embedder.encode([query])[0].tolist()

        # Build filters
        conditions = []
        if rule_types:
            conditions.append(FieldCondition(key="rule_type", match=MatchAny(any=rule_types)))
        if domains:
            conditions.append(FieldCondition(key="domain", match=MatchAny(any=domains)))
        if planets:
            for p in planets:
                conditions.append(FieldCondition(key="planets", match=MatchValue(value=p)))
        if houses:
            for h in houses:
                conditions.append(FieldCondition(key="houses", match=MatchValue(value=h)))

        query_filter = Filter(must=conditions) if conditions else None

        response = client.query_points(
            collection_name="jyotish_rules",
            query=query_vec,
            query_filter=query_filter,
            limit=top_k,
            score_threshold=0.25,
        )

        out = []
        for r in response.points:
            p = r.payload
            if p.get("confidence", 0) < min_confidence:
                continue
            out.append(SearchResult(
                text=p.get("text", ""),
                score=r.score,
                source=p.get("source", ""),
                result_type="rule",
                rule_type=p.get("rule_type", ""),
                domain=p.get("domain", ""),
                confidence=p.get("confidence", 0),
                planets=p.get("planets", []),
                houses=p.get("houses", []),
                classical_reference=p.get("classical_reference", ""),
            ))
        return out

    def search_chunks(self, query: str, top_k: int = 10) -> List[SearchResult]:
        """Semantic search over PDF text chunks."""
        if not self._has_chunks:
            return []

        embedder = _get_embedder()
        client = _get_qdrant()
        query_vec = embedder.encode([query])[0].tolist()

        response = client.query_points(
            collection_name="jyotish_chunks",
            query=query_vec,
            limit=top_k,
            score_threshold=0.3,
        )

        out = []
        for r in response.points:
            p = r.payload
            out.append(SearchResult(
                text=p.get("text", ""),
                score=r.score,
                source=p.get("doc_id", ""),
                result_type="chunk",
                metadata=p.get("metadata", {}),
            ))
        return out

    def search(self, query: str, top_k: int = 15, include_chunks: bool = True) -> List[SearchResult]:
        """Unified search across rules and chunks, ranked by score."""
        results = self.search_rules(query, top_k=top_k)
        if include_chunks:
            results.extend(self.search_chunks(query, top_k=max(5, top_k // 2)))
        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]

    def get_rules_for_planet(self, planet: str, top_k: int = 20) -> List[SearchResult]:
        """Get all rules involving a specific planet."""
        return self.search_rules(
            query=f"{planet} significations effects results",
            top_k=top_k,
            planets=[planet],
        )

    def get_rules_for_house(self, house: int, top_k: int = 20) -> List[SearchResult]:
        """Get all rules for a specific house."""
        return self.search_rules(
            query=f"house {house} bhava significations lord placement",
            top_k=top_k,
            houses=[str(house)],
        )

    def get_rules_for_topic(self, topic: str, top_k: int = 20) -> List[SearchResult]:
        """Get rules relevant to a life topic (marriage, career, etc.)."""
        topic_queries = {
            "marriage": "marriage 7th house Venus Upapada spouse partnership timing",
            "career": "career 10th house profession work Saturn Dashamsa occupation",
            "wealth": "wealth 2nd 11th house money income prosperity Dhana yoga",
            "health": "health 6th house disease Ayurveda dosha illness body",
            "children": "children 5th house Jupiter progeny Saptamsa fertility",
            "education": "education 4th 5th house Mercury learning degree studies",
            "travel": "foreign travel 9th 12th house Rahu abroad settlement",
            "spiritual": "spiritual 12th house Ketu moksha meditation enlightenment",
        }
        q = topic_queries.get(topic.lower(), f"{topic} astrology vedic jyotish")
        return self.search_rules(query=q, top_k=top_k, domains=[topic.lower()])

    def build_chart_context(
        self,
        chart_digest: dict,
        topics: List[str] = None,
        max_rules: int = 50,
    ) -> str:
        """
        Build RAG context string for an agent given a chart.
        Queries Qdrant for rules relevant to the chart's planets, houses, and lagna.
        """
        if not self._available:
            return ""

        context_parts = []
        seen_texts = set()

        def add_results(results: List[SearchResult], label: str):
            texts = []
            for r in results:
                if r.text not in seen_texts:
                    seen_texts.add(r.text)
                    texts.append(f"  - {r.text}")
            if texts:
                context_parts.append(f"\n### {label}\n" + "\n".join(texts[:10]))

        lagna = chart_digest.get("lagna", "")
        planets = chart_digest.get("planets", {})

        # 1. Lagna-specific rules
        if lagna:
            add_results(
                self.search_rules(f"{lagna} lagna ascendant rising sign", top_k=10),
                f"Lagna: {lagna}"
            )

        # 2. Planet placements
        for planet, info in planets.items():
            if isinstance(info, dict):
                sign = info.get("sign", "")
                house = info.get("house", "")
                dignity = info.get("dignity", "")
                q = f"{planet} in {sign} {house}th house {dignity}"
                add_results(
                    self.search_rules(q, top_k=5, planets=[planet]),
                    f"{planet} in {sign} (House {house})"
                )

        # 3. Topic-specific rules
        if topics:
            for topic in topics[:5]:
                add_results(self.get_rules_for_topic(topic, top_k=10), f"Topic: {topic.title()}")

        context = "\n".join(context_parts)
        # Truncate if too long
        if len(context) > 15000:
            context = context[:15000] + "\n... (truncated)"

        return context

    def get_stats(self) -> dict:
        """Return collection statistics."""
        if not self._available:
            return {"status": "unavailable"}
        client = _get_qdrant()
        stats = {}
        for name in ["jyotish_rules", "jyotish_chunks"]:
            try:
                info = client.get_collection(name)
                stats[name] = info.points_count
            except Exception:
                stats[name] = 0
        return stats


# ── Singleton ─────────────────────────────────────────────────────────────────

_instance: Optional[QdrantRAG] = None


def get_qdrant_rag() -> QdrantRAG:
    """Get or create the singleton QdrantRAG instance."""
    global _instance
    if _instance is None:
        _instance = QdrantRAG()
    return _instance
