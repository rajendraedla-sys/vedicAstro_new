"""
Enhanced RAG Pipeline for Astrological Knowledge
=================================================
Combines PDF extraction, rule mining, knowledge graph, and vector search
into a unified retrieval-augmented generation system.

Features:
- Hybrid search (keyword + vector + graph)
- Source attribution with citations
- Confidence-weighted retrieval
- Cross-reference discovery
- Chart-aware contextualization
"""

import json
import re
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field, asdict
from pathlib import Path
import hashlib
import logging

logger = logging.getLogger(__name__)

# Import our modules
try:
    from knowledge_graph import AstroKnowledgeGraph
    GRAPH_AVAILABLE = True
except ImportError:
    GRAPH_AVAILABLE = False

# Try embeddings
try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    np = None  # type: ignore
    EMBEDDINGS_AVAILABLE = False

# Try LlamaIndex
try:
    from llama_index.core import VectorStoreIndex, Document, Settings
    from llama_index.embeddings.huggingface import HuggingFaceEmbedding
    LLAMA_INDEX_AVAILABLE = True
except ImportError:
    LLAMA_INDEX_AVAILABLE = False


@dataclass
class RetrievalResult:
    """A single retrieval result."""
    content: str
    source: str
    page: int
    score: float
    result_type: str  # chunk, rule, graph_node
    metadata: Dict = field(default_factory=dict)


@dataclass
class RAGResponse:
    """Response from the RAG system."""
    query: str
    answer: str
    sources: List[RetrievalResult]
    confidence: float
    related_concepts: List[str] = field(default_factory=list)
    cross_references: List[Dict] = field(default_factory=list)


class EnhancedAstroRAG:
    """Enhanced RAG system for astrological knowledge retrieval."""

    def __init__(self, knowledge_dir: str):
        self.knowledge_dir = Path(knowledge_dir)

        # Load knowledge components
        self.chunks: List[Dict] = []
        self.rules: List[Dict] = []
        self.patterns: List[Dict] = []
        self.graph: Optional[AstroKnowledgeGraph] = None

        # Embeddings
        self.embedding_model = None
        self.chunk_embeddings: Optional[np.ndarray] = None
        self.rule_embeddings: Optional[np.ndarray] = None

        # Load all knowledge
        self._load_knowledge()

    def _load_knowledge(self):
        """Load all knowledge files."""
        # Load chunks
        chunks_file = self.knowledge_dir / "all_chunks.json"
        if chunks_file.exists():
            with open(chunks_file, "r", encoding="utf-8") as f:
                self.chunks = json.load(f)
            logger.info(f"Loaded {len(self.chunks)} chunks")

        # Load rules
        rules_file = self.knowledge_dir / "mined_rules.json"
        if rules_file.exists():
            with open(rules_file, "r", encoding="utf-8") as f:
                self.rules = json.load(f)
            logger.info(f"Loaded {len(self.rules)} rules")

        # Load patterns
        patterns_file = self.knowledge_dir / "discovered_patterns.json"
        if patterns_file.exists():
            with open(patterns_file, "r", encoding="utf-8") as f:
                patterns_data = json.load(f)
                self.patterns = patterns_data.get("patterns", [])
            logger.info(f"Loaded {len(self.patterns)} patterns")

        # Load knowledge graph
        if GRAPH_AVAILABLE:
            graph_file = self.knowledge_dir / "knowledge_graph.json"
            if graph_file.exists():
                self.graph = AstroKnowledgeGraph(str(self.knowledge_dir))
                self.graph.load(str(graph_file))
                logger.info(f"Loaded knowledge graph")

        # Initialize embeddings
        self._initialize_embeddings()

    def _initialize_embeddings(self):
        """Initialize embedding model and compute embeddings."""
        if not EMBEDDINGS_AVAILABLE:
            logger.warning("Sentence transformers not available, using keyword search only")
            return

        try:
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

            # Compute chunk embeddings
            if self.chunks:
                chunk_texts = [c.get("text", "")[:512] for c in self.chunks]
                self.chunk_embeddings = self.embedding_model.encode(
                    chunk_texts, show_progress_bar=True, convert_to_numpy=True
                )
                logger.info(f"Computed embeddings for {len(self.chunks)} chunks")

            # Compute rule embeddings
            if self.rules:
                rule_texts = [
                    f"{r.get('condition', '')} {r.get('result', '')}"[:256]
                    for r in self.rules
                ]
                self.rule_embeddings = self.embedding_model.encode(
                    rule_texts, show_progress_bar=True, convert_to_numpy=True
                )
                logger.info(f"Computed embeddings for {len(self.rules)} rules")

        except Exception as e:
            logger.error(f"Failed to initialize embeddings: {e}")

    def _vector_search(self, query: str, embeddings: Any,
                       items: List[Dict], top_k: int = 10) -> List[Tuple[Dict, float]]:
        """Perform vector similarity search."""
        if self.embedding_model is None or embeddings is None:
            return []

        query_embedding = self.embedding_model.encode([query], convert_to_numpy=True)[0]

        # Cosine similarity
        similarities = np.dot(embeddings, query_embedding) / (
            np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query_embedding) + 1e-8
        )

        # Get top results
        top_indices = np.argsort(similarities)[-top_k:][::-1]

        results = []
        for idx in top_indices:
            if similarities[idx] > 0.3:  # Minimum similarity threshold
                results.append((items[idx], float(similarities[idx])))

        return results

    def _keyword_search(self, query: str, items: List[Dict],
                        text_key: str, top_k: int = 10) -> List[Tuple[Dict, float]]:
        """Simple keyword-based search."""
        query_terms = set(query.lower().split())

        # Astrological terms to boost
        astro_terms = {
            "sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu",
            "aries", "taurus", "gemini", "cancer", "leo", "virgo", "libra", "scorpio",
            "sagittarius", "capricorn", "aquarius", "pisces",
            "yoga", "dasha", "house", "bhava", "aspect", "conjunction", "lord", "karaka"
        }
        query_astro_terms = query_terms & astro_terms

        results = []
        for item in items:
            text = item.get(text_key, "").lower()

            # Count matching terms
            matches = sum(1 for term in query_terms if term in text)

            # Boost for astrological terms
            astro_matches = sum(2 for term in query_astro_terms if term in text)

            total_score = matches + astro_matches
            if total_score > 0:
                normalized_score = total_score / (len(query_terms) + len(query_astro_terms))
                results.append((item, normalized_score))

        results.sort(key=lambda x: -x[1])
        return results[:top_k]

    def _graph_search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search knowledge graph for related concepts."""
        if not self.graph:
            return []

        results = []

        # Extract entities from query
        query_lower = query.lower()

        # Check for planets
        planets = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
        for planet in planets:
            if planet in query_lower:
                entity_id = f"planet_{planet}"
                if entity_id in self.graph.nodes:
                    context = self.graph.get_entity_context(entity_id)
                    results.append({
                        "entity": planet.capitalize(),
                        "type": "planet",
                        "context": context,
                        "related_rules": len(context.get("related_rules", []))
                    })

        # Check for houses
        for i in range(1, 13):
            patterns = [f"{i}th house", f"{i}st house", f"{i}nd house", f"{i}rd house",
                       f"house {i}", f"bhava {i}"]
            for pattern in patterns:
                if pattern in query_lower:
                    entity_id = f"house_{i}"
                    if entity_id in self.graph.nodes:
                        context = self.graph.get_entity_context(entity_id)
                        results.append({
                            "entity": f"House {i}",
                            "type": "house",
                            "context": context,
                            "significations": self.graph.nodes[entity_id].attributes.get("significations", [])
                        })
                    break

        return results[:top_k]

    def search(self, query: str, top_k: int = 10,
               include_chunks: bool = True,
               include_rules: bool = True,
               include_graph: bool = True) -> List[RetrievalResult]:
        """Unified search across all knowledge sources."""
        results = []

        # Vector search on chunks
        if include_chunks and self.chunks:
            if EMBEDDINGS_AVAILABLE and self.chunk_embeddings is not None:
                chunk_results = self._vector_search(query, self.chunk_embeddings, self.chunks, top_k)
            else:
                chunk_results = self._keyword_search(query, self.chunks, "text", top_k)

            for chunk, score in chunk_results:
                results.append(RetrievalResult(
                    content=chunk.get("text", "")[:1000],
                    source=chunk.get("metadata", {}).get("source", "unknown"),
                    page=chunk.get("page_num", 0),
                    score=score,
                    result_type="chunk",
                    metadata=chunk.get("metadata", {})
                ))

        # Search rules
        if include_rules and self.rules:
            if EMBEDDINGS_AVAILABLE and self.rule_embeddings is not None:
                rule_results = self._vector_search(
                    query, self.rule_embeddings,
                    self.rules, top_k
                )
            else:
                # Create combined text for keyword search
                for rule in self.rules:
                    rule["_search_text"] = f"{rule.get('condition', '')} {rule.get('result', '')}"
                rule_results = self._keyword_search(query, self.rules, "_search_text", top_k)

            for rule, score in rule_results:
                results.append(RetrievalResult(
                    content=f"RULE: {rule.get('condition', '')} → {rule.get('result', '')}",
                    source=rule.get("source_document", "unknown"),
                    page=rule.get("source_page", 0),
                    score=score * 1.2,  # Boost rules slightly
                    result_type="rule",
                    metadata={
                        "rule_type": rule.get("rule_type", ""),
                        "planets": rule.get("planets", []),
                        "houses": rule.get("houses", []),
                        "confidence": rule.get("confidence", 0.5)
                    }
                ))

        # Graph search
        if include_graph and self.graph:
            graph_results = self._graph_search(query, top_k // 2)
            for gr in graph_results:
                results.append(RetrievalResult(
                    content=f"CONCEPT: {gr['entity']} ({gr['type']}) - {gr.get('significations', gr.get('related_rules', 0))} related items",
                    source="Knowledge Graph",
                    page=0,
                    score=0.7,
                    result_type="graph_node",
                    metadata=gr
                ))

        # Sort by score and deduplicate
        results.sort(key=lambda x: -x.score)
        return results[:top_k]

    def query(self, question: str, chart_context: Dict = None) -> RAGResponse:
        """Answer a question using RAG."""
        # Augment query with chart context if provided
        augmented_query = question
        if chart_context:
            lagna = chart_context.get("lagna", "")
            planets = chart_context.get("planets", {})
            if lagna:
                augmented_query += f" (Lagna: {lagna})"
            if planets:
                planet_str = ", ".join([f"{k} in {v.get('sign', '')}" for k, v in list(planets.items())[:3]])
                augmented_query += f" ({planet_str})"

        # Search for relevant content
        search_results = self.search(augmented_query, top_k=15)

        if not search_results:
            return RAGResponse(
                query=question,
                answer="I couldn't find relevant information in the knowledge base.",
                sources=[],
                confidence=0.0
            )

        # Build context from results
        context_parts = []
        for result in search_results[:10]:
            context_parts.append(f"[{result.source}, p.{result.page}]: {result.content}")

        context = "\n\n".join(context_parts)

        # For now, return a structured response
        # In production, this would call an LLM to synthesize an answer
        answer = self._synthesize_answer(question, search_results)

        # Calculate confidence
        avg_score = sum(r.score for r in search_results[:5]) / min(5, len(search_results))

        # Find related concepts
        related = self._find_related_concepts(question, search_results)

        return RAGResponse(
            query=question,
            answer=answer,
            sources=search_results[:10],
            confidence=min(avg_score, 1.0),
            related_concepts=related
        )

    def _synthesize_answer(self, question: str, results: List[RetrievalResult]) -> str:
        """Synthesize an answer from search results."""
        if not results:
            return "No relevant information found."

        # Group by type
        rules = [r for r in results if r.result_type == "rule"]
        chunks = [r for r in results if r.result_type == "chunk"]
        graph_nodes = [r for r in results if r.result_type == "graph_node"]

        answer_parts = []

        # Include top rules
        if rules:
            answer_parts.append("**Relevant Rules:**")
            for rule in rules[:3]:
                answer_parts.append(f"• {rule.content}")
                answer_parts.append(f"  (Source: {rule.source}, confidence: {rule.metadata.get('confidence', 0.5):.0%})")

        # Include relevant text passages
        if chunks:
            answer_parts.append("\n**From Classical Texts:**")
            for chunk in chunks[:3]:
                text = chunk.content[:300] + "..." if len(chunk.content) > 300 else chunk.content
                answer_parts.append(f"• {text}")
                answer_parts.append(f"  (Source: {chunk.source}, p.{chunk.page})")

        # Include graph context
        if graph_nodes:
            answer_parts.append("\n**Related Concepts:**")
            for node in graph_nodes[:2]:
                answer_parts.append(f"• {node.content}")

        if not answer_parts:
            return "Found some related content but couldn't synthesize a clear answer."

        return "\n".join(answer_parts)

    def _find_related_concepts(self, question: str, results: List[RetrievalResult]) -> List[str]:
        """Find related astrological concepts."""
        concepts = set()

        for result in results:
            # Extract planets
            for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
                if planet.lower() in result.content.lower():
                    concepts.add(planet)

            # Extract from metadata
            if result.metadata:
                concepts.update(result.metadata.get("planets", []))

        return list(concepts)[:10]

    def get_rules_for_planet(self, planet: str) -> List[Dict]:
        """Get all rules involving a specific planet."""
        planet_lower = planet.lower()
        matching_rules = []

        for rule in self.rules:
            planets = [p.lower() for p in rule.get("planets", [])]
            if planet_lower in planets:
                matching_rules.append(rule)

        return matching_rules

    def get_rules_for_house(self, house: int) -> List[Dict]:
        """Get all rules involving a specific house."""
        matching_rules = []

        for rule in self.rules:
            houses = rule.get("houses", [])
            if house in houses:
                matching_rules.append(rule)

        return matching_rules

    def get_stats(self) -> Dict:
        """Get statistics about the knowledge base."""
        return {
            "total_chunks": len(self.chunks),
            "total_rules": len(self.rules),
            "total_patterns": len(self.patterns),
            "graph_nodes": len(self.graph.nodes) if self.graph else 0,
            "graph_edges": len(self.graph.edges) if self.graph else 0,
            "embeddings_available": EMBEDDINGS_AVAILABLE and self.embedding_model is not None,
            "graph_available": self.graph is not None
        }


def create_enhanced_rag(knowledge_dir: str) -> EnhancedAstroRAG:
    """Create and initialize the enhanced RAG system."""
    return EnhancedAstroRAG(knowledge_dir)


# API integration
def query_knowledge_base(question: str, chart_context: Dict = None, knowledge_dir: str = None) -> Dict:
    """Query the knowledge base and return structured response."""
    if knowledge_dir is None:
        knowledge_dir = "D:\\vedicastro\\backend\\extracted_knowledge"

    rag = EnhancedAstroRAG(knowledge_dir)
    response = rag.query(question, chart_context)

    return {
        "query": response.query,
        "answer": response.answer,
        "confidence": response.confidence,
        "sources": [asdict(s) for s in response.sources],
        "related_concepts": response.related_concepts
    }


if __name__ == "__main__":
    # Test the RAG system
    rag = EnhancedAstroRAG("D:\\vedicastro\\backend\\extracted_knowledge")

    print("Stats:", json.dumps(rag.get_stats(), indent=2))

    # Test query
    result = rag.query("What happens when Jupiter is in the 7th house?")
    print("\nQuery:", result.query)
    print("Answer:", result.answer)
    print("Confidence:", result.confidence)
    print("Sources:", len(result.sources))
