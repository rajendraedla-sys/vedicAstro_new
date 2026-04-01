"""
RAG Pipeline for Jyotish Research

Implements Retrieval-Augmented Generation for:
- Classical Jyotish texts (BPHS, Jataka Parijata, etc.)
- Yoga definitions and interpretations
- Dasha period meanings
- Nakshatra descriptions

Supports LlamaIndex when available, with fallback to simple search.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
import os

# Try to import LlamaIndex components
try:
    from llama_index.core import (
        VectorStoreIndex,
        SimpleDirectoryReader,
        Document,
        Settings,
        StorageContext,
        load_index_from_storage
    )
    from llama_index.core.node_parser import SentenceSplitter
    from llama_index.core.retrievers import VectorIndexRetriever
    from llama_index.core.query_engine import RetrieverQueryEngine
    LLAMAINDEX_AVAILABLE = True
except ImportError:
    LLAMAINDEX_AVAILABLE = False
    VectorStoreIndex = None
    Document = None

# Try to import embedding model
try:
    from llama_index.embeddings.openai import OpenAIEmbedding
    OPENAI_EMBEDDINGS_AVAILABLE = True
except ImportError:
    OPENAI_EMBEDDINGS_AVAILABLE = False


@dataclass
class RetrievedDocument:
    """A document retrieved from the knowledge base."""
    content: str
    source: str
    score: float
    metadata: Dict = field(default_factory=dict)


@dataclass
class RAGResult:
    """Result from RAG query."""
    query: str
    documents: List[RetrievedDocument]
    synthesized_answer: Optional[str]
    sources_used: List[str]
    confidence: float


class JyotishRAGPipeline:
    """
    RAG Pipeline for Jyotish knowledge retrieval.

    Uses LlamaIndex for vector search when available,
    falls back to keyword search otherwise.
    """

    def __init__(
        self,
        knowledge_base_path: Optional[str] = None,
        persist_dir: Optional[str] = None
    ):
        """
        Initialize RAG pipeline.

        Args:
            knowledge_base_path: Path to knowledge base documents
            persist_dir: Directory to persist vector index
        """
        self.knowledge_base_path = knowledge_base_path
        self.persist_dir = persist_dir or "./.rag_index"
        self.index = None
        self.documents: List[Dict] = []

        # Load or create index
        if LLAMAINDEX_AVAILABLE:
            self._init_llamaindex()
        else:
            self._init_fallback()

    def _init_llamaindex(self):
        """Initialize LlamaIndex-based pipeline."""
        # Check if persisted index exists
        if os.path.exists(self.persist_dir):
            try:
                storage_context = StorageContext.from_defaults(
                    persist_dir=self.persist_dir
                )
                self.index = load_index_from_storage(storage_context)
                return
            except Exception:
                pass

        # Create new index if knowledge base provided
        if self.knowledge_base_path and os.path.exists(self.knowledge_base_path):
            documents = SimpleDirectoryReader(
                self.knowledge_base_path
            ).load_data()

            self.index = VectorStoreIndex.from_documents(
                documents,
                show_progress=True
            )

            # Persist
            self.index.storage_context.persist(persist_dir=self.persist_dir)

    def _init_fallback(self):
        """Initialize fallback keyword-based search."""
        # Load documents from knowledge base if available
        if self.knowledge_base_path and os.path.exists(self.knowledge_base_path):
            self._load_documents_fallback()

    def _load_documents_fallback(self):
        """Load documents for fallback search."""
        kb_path = self.knowledge_base_path

        for filename in os.listdir(kb_path):
            filepath = os.path.join(kb_path, filename)

            if filename.endswith('.txt'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.documents.append({
                        'content': content,
                        'source': filename,
                        'metadata': {'type': 'text'}
                    })
            elif filename.endswith('.json'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for item in data:
                            self.documents.append({
                                'content': json.dumps(item),
                                'source': filename,
                                'metadata': item.get('metadata', {})
                            })

    def add_documents(self, documents: List[Dict]):
        """
        Add documents to the knowledge base.

        Args:
            documents: List of dicts with 'content', 'source', 'metadata'
        """
        if LLAMAINDEX_AVAILABLE and self.index:
            # Convert to LlamaIndex documents
            llama_docs = [
                Document(
                    text=doc['content'],
                    metadata={
                        'source': doc.get('source', 'unknown'),
                        **doc.get('metadata', {})
                    }
                )
                for doc in documents
            ]

            # Insert into index
            for doc in llama_docs:
                self.index.insert(doc)

            # Persist
            self.index.storage_context.persist(persist_dir=self.persist_dir)
        else:
            # Add to fallback storage
            self.documents.extend(documents)

    def query(
        self,
        query_text: str,
        top_k: int = 5,
        synthesize: bool = True
    ) -> RAGResult:
        """
        Query the knowledge base.

        Args:
            query_text: The query string
            top_k: Number of documents to retrieve
            synthesize: Whether to synthesize an answer

        Returns:
            RAGResult with retrieved documents and optional synthesis
        """
        if LLAMAINDEX_AVAILABLE and self.index:
            return self._query_llamaindex(query_text, top_k, synthesize)
        else:
            return self._query_fallback(query_text, top_k)

    def _query_llamaindex(
        self,
        query_text: str,
        top_k: int,
        synthesize: bool
    ) -> RAGResult:
        """Query using LlamaIndex."""
        retriever = VectorIndexRetriever(
            index=self.index,
            similarity_top_k=top_k
        )

        # Retrieve documents
        nodes = retriever.retrieve(query_text)

        documents = []
        sources = []

        for node in nodes:
            doc = RetrievedDocument(
                content=node.text,
                source=node.metadata.get('source', 'unknown'),
                score=node.score or 0.0,
                metadata=node.metadata
            )
            documents.append(doc)
            sources.append(doc.source)

        # Synthesize answer if requested
        synthesized = None
        if synthesize and documents:
            query_engine = self.index.as_query_engine()
            response = query_engine.query(query_text)
            synthesized = str(response)

        confidence = max(d.score for d in documents) if documents else 0.0

        return RAGResult(
            query=query_text,
            documents=documents,
            synthesized_answer=synthesized,
            sources_used=list(set(sources)),
            confidence=confidence
        )

    def _query_fallback(
        self,
        query_text: str,
        top_k: int
    ) -> RAGResult:
        """Query using keyword matching fallback."""
        query_terms = query_text.lower().split()

        scored_docs = []

        for doc in self.documents:
            content_lower = doc['content'].lower()

            # Simple scoring: count matching terms
            score = sum(
                1 for term in query_terms
                if term in content_lower
            ) / len(query_terms) if query_terms else 0

            if score > 0:
                scored_docs.append((doc, score))

        # Sort by score
        scored_docs.sort(key=lambda x: x[1], reverse=True)

        # Take top_k
        top_docs = scored_docs[:top_k]

        documents = []
        sources = []

        for doc, score in top_docs:
            retrieved = RetrievedDocument(
                content=doc['content'][:500],  # Truncate for display
                source=doc['source'],
                score=score,
                metadata=doc.get('metadata', {})
            )
            documents.append(retrieved)
            sources.append(doc['source'])

        confidence = max(d.score for d in documents) if documents else 0.0

        return RAGResult(
            query=query_text,
            documents=documents,
            synthesized_answer=None,  # No synthesis in fallback
            sources_used=list(set(sources)),
            confidence=confidence
        )

    def query_for_topic(
        self,
        topic: str,
        chart_context: Optional[Dict] = None
    ) -> RAGResult:
        """
        Query for a specific astrological topic with chart context.

        Args:
            topic: Topic like "career", "marriage", "health"
            chart_context: Optional chart data for context

        Returns:
            RAGResult with relevant information
        """
        # Build query with context
        query_parts = [f"Jyotish interpretation for {topic}"]

        if chart_context:
            lagna = chart_context.get("lagna", "")
            if lagna:
                query_parts.append(f"with {lagna} Lagna")

            # Add relevant planet positions
            planets = chart_context.get("planets", {})
            topic_planets = self._get_topic_planets(topic)

            for planet in topic_planets:
                if planet in planets:
                    sign = planets[planet].get("sign", "")
                    house = planets[planet].get("house", "")
                    if sign and house:
                        query_parts.append(f"{planet} in {sign} in house {house}")

        query_text = ", ".join(query_parts)

        return self.query(query_text, top_k=5, synthesize=True)

    def _get_topic_planets(self, topic: str) -> List[str]:
        """Get relevant planets for a topic."""
        topic_planets = {
            "career": ["Sun", "Saturn", "Mercury", "Jupiter"],
            "marriage": ["Venus", "Jupiter", "Moon", "Mars"],
            "wealth": ["Jupiter", "Venus", "Mercury", "Moon"],
            "health": ["Sun", "Moon", "Mars", "Saturn"],
            "children": ["Jupiter", "Moon", "Venus"],
            "education": ["Mercury", "Jupiter", "Moon"],
            "spiritual": ["Jupiter", "Ketu", "Moon", "Sun"]
        }
        return topic_planets.get(topic, ["Sun", "Moon"])


class SimpleKnowledgeBase:
    """
    Simple in-memory knowledge base for development.

    Stores documents as dicts and provides basic search.
    """

    def __init__(self):
        """Initialize empty knowledge base."""
        self.documents: Dict[str, Dict] = {}
        self.categories: Dict[str, List[str]] = {}

    def add_document(
        self,
        doc_id: str,
        content: str,
        category: str,
        metadata: Optional[Dict] = None
    ):
        """Add a document to the knowledge base."""
        self.documents[doc_id] = {
            'id': doc_id,
            'content': content,
            'category': category,
            'metadata': metadata or {},
            'created_at': datetime.now(timezone.utc).isoformat()
        }

        if category not in self.categories:
            self.categories[category] = []
        self.categories[category].append(doc_id)

    def search(
        self,
        query: str,
        category: Optional[str] = None,
        top_k: int = 5
    ) -> List[Dict]:
        """
        Search documents.

        Args:
            query: Search query
            category: Optional category filter
            top_k: Maximum results

        Returns:
            List of matching documents
        """
        query_terms = query.lower().split()

        # Filter by category if specified
        if category:
            doc_ids = self.categories.get(category, [])
            docs_to_search = [self.documents[id] for id in doc_ids]
        else:
            docs_to_search = list(self.documents.values())

        # Score documents
        scored = []
        for doc in docs_to_search:
            content_lower = doc['content'].lower()
            score = sum(
                1 for term in query_terms
                if term in content_lower
            ) / max(1, len(query_terms))

            if score > 0:
                scored.append((doc, score))

        # Sort and return
        scored.sort(key=lambda x: x[1], reverse=True)
        return [doc for doc, _ in scored[:top_k]]

    def get_by_category(self, category: str) -> List[Dict]:
        """Get all documents in a category."""
        doc_ids = self.categories.get(category, [])
        return [self.documents[id] for id in doc_ids]

    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get a specific document."""
        return self.documents.get(doc_id)


def create_rag_pipeline(
    knowledge_base_path: Optional[str] = None
) -> JyotishRAGPipeline:
    """
    Create a RAG pipeline instance.

    Args:
        knowledge_base_path: Path to knowledge base

    Returns:
        JyotishRAGPipeline instance
    """
    return JyotishRAGPipeline(knowledge_base_path)


def query_jyotish_knowledge(
    query: str,
    topic: Optional[str] = None,
    chart_context: Optional[Dict] = None
) -> RAGResult:
    """
    Convenience function to query Jyotish knowledge.

    Args:
        query: The query string
        topic: Optional topic for context
        chart_context: Optional chart data

    Returns:
        RAGResult
    """
    pipeline = JyotishRAGPipeline()

    if topic and chart_context:
        return pipeline.query_for_topic(topic, chart_context)
    else:
        return pipeline.query(query)
