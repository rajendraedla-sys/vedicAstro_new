"""
Unified Knowledge Ingestion Pipeline for JyotishAI.

Merges all scattered knowledge sources into a unified schema,
generates embeddings, and loads into Qdrant for semantic search.

Collections created:
  - jyotish_rules: Validated astrological rules (structured)
  - jyotish_chunks: PDF text chunks (raw knowledge)
  - jyotish_cases: Case studies with chart data

Usage:
  python knowledge_ingest.py             # Full ingest
  python knowledge_ingest.py --rules     # Rules only
  python knowledge_ingest.py --chunks    # Chunks only
  python knowledge_ingest.py --stats     # Show stats only
"""

import json
import hashlib
import logging
import os
import sys
import time
from pathlib import Path
from typing import Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

EXTRACTED_DIR = Path(__file__).parent / "extracted_knowledge"
DM_EXTRACTED_DIR = Path(__file__).parent / "deep_matrix" / "extracted_knowledge"
QDRANT_HOST = os.environ.get("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.environ.get("QDRANT_PORT", "6333"))
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384
BATCH_SIZE = 64

# ── Unified Rule Schema ──────────────────────────────────────────────────────

def make_rule_id(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()[:12]


def normalize_rule(
    text: str,
    rule_type: str = "general",
    domain: str = "general",
    source: str = "unknown",
    source_page: int = 0,
    confidence: float = 0.5,
    planets: list = None,
    houses: list = None,
    signs: list = None,
    classical_ref: str = "",
    condition: str = "",
    result: str = "",
) -> dict:
    """Convert any rule format into unified schema."""
    return {
        "rule_id": make_rule_id(text),
        "text": text.strip(),
        "rule_type": rule_type.lower(),
        "domain": domain.lower(),
        "source": source,
        "source_page": source_page,
        "confidence": min(max(float(confidence), 0.0), 1.0),
        "planets": planets or [],
        "houses": houses or [],
        "signs": signs or [],
        "classical_reference": classical_ref,
        "condition": condition,
        "result": result,
    }


# ── Source Loaders ────────────────────────────────────────────────────────────

def load_refined_rules() -> list:
    """Load 1,389 LLM-validated rules (highest quality)."""
    path = EXTRACTED_DIR / "refined_rules_llm.json"
    if not path.exists():
        logger.warning(f"Not found: {path}")
        return []
    with open(path) as f:
        rules = json.load(f)
    out = []
    for r in rules:
        text = r.get("refined_text", "")
        if not text:
            cond = r.get("condition", {})
            res = r.get("result", {})
            text = f"{cond.get('description', '')} → {res.get('description', '')}"
        out.append(normalize_rule(
            text=text,
            rule_type=r.get("rule_type", "general"),
            domain=r.get("domain", "general"),
            source="refined_rules_llm",
            confidence=r.get("llm_confidence", 0.8),
            planets=r.get("condition", {}).get("planets", []),
            houses=r.get("condition", {}).get("houses", []),
            classical_ref=r.get("classical_reference", ""),
            condition=r.get("condition", {}).get("description", "") if isinstance(r.get("condition"), dict) else str(r.get("condition", "")),
            result=r.get("result", {}).get("description", "") if isinstance(r.get("result"), dict) else str(r.get("result", "")),
        ))
    logger.info(f"Loaded {len(out)} refined rules")
    return out


def load_mined_rules() -> list:
    """Load 2,362 mined pattern rules."""
    path = EXTRACTED_DIR / "mined_rules.json"
    if not path.exists():
        return []
    with open(path) as f:
        rules = json.load(f)
    out = []
    for r in rules:
        text = r.get("rule_text", r.get("raw_text", ""))
        if not text or len(text) < 20:
            continue
        out.append(normalize_rule(
            text=text,
            rule_type=r.get("rule_type", "general"),
            domain=r.get("category", "general"),
            source=r.get("source_document", "mined_rules"),
            source_page=r.get("source_page", 0),
            confidence=r.get("confidence", 0.5),
            planets=r.get("planets", []),
            houses=r.get("houses", []),
            signs=r.get("signs", []),
            condition=r.get("condition", ""),
            result=r.get("result", ""),
        ))
    logger.info(f"Loaded {len(out)} mined rules")
    return out


def load_extracted_rules() -> list:
    """Load 16,082 raw extracted rules (lower confidence)."""
    path = EXTRACTED_DIR / "extracted_rules.json"
    if not path.exists():
        return []
    with open(path) as f:
        rules = json.load(f)
    out = []
    for r in rules:
        text = r.get("raw_text", "")
        if not text or len(text) < 30:
            continue
        # Skip very low quality
        conf = r.get("confidence", 0.3)
        if conf < 0.2:
            continue
        out.append(normalize_rule(
            text=text,
            rule_type=r.get("rule_type", "general"),
            domain="general",
            source=r.get("source_doc", "extracted_rules"),
            source_page=r.get("source_page", 0),
            confidence=conf,
            planets=r.get("planets_involved", []),
            houses=r.get("houses_involved", []),
            signs=r.get("signs_involved", []),
            classical_ref=r.get("classical_reference", ""),
            condition=r.get("condition", ""),
            result=r.get("result", ""),
        ))
    logger.info(f"Loaded {len(out)} extracted rules (filtered)")
    return out


def load_event_dasha_rules() -> list:
    """Load structured event-dasha timing rules."""
    path = EXTRACTED_DIR / "event_dasha_rules.json"
    if not path.exists():
        return []
    with open(path) as f:
        data = json.load(f)
    out = []
    for category_key, rules in data.items():
        if category_key == "metadata" or not isinstance(rules, list):
            continue
        domain = category_key.replace("_rules", "").replace("_principles", "timing")
        for r in rules:
            text = f"{r.get('condition_description', '')} → {r.get('outcome_description', '')}"
            if len(text) < 20:
                continue
            planets = []
            if r.get("dasha_planet"):
                planets.append(r["dasha_planet"])
            if r.get("antardasha_planet"):
                planets.append(r["antardasha_planet"])
            planets.extend(r.get("planet_indicators", []))
            out.append(normalize_rule(
                text=text,
                rule_type="dasha",
                domain=domain,
                source="event_dasha_rules",
                confidence=r.get("confidence", 0.7),
                planets=planets,
                houses=r.get("house_indicators", []),
                classical_ref=r.get("classical_reference", ""),
                condition=r.get("condition_description", ""),
                result=r.get("outcome_description", ""),
            ))
    logger.info(f"Loaded {len(out)} event-dasha rules")
    return out


def load_dm_verified_rules() -> list:
    """Load Deep Matrix verified rules."""
    path = DM_EXTRACTED_DIR / "verified_rules.json"
    if not path.exists():
        return []
    with open(path) as f:
        data = json.load(f)
    rules = data.get("rules", []) if isinstance(data, dict) else data
    out = []
    for r in rules:
        text = r.get("original_text", r.get("rule_text", ""))
        if not text or len(text) < 20:
            continue
        out.append(normalize_rule(
            text=text,
            rule_type=r.get("rule_type", "general"),
            domain=r.get("domain", "general"),
            source=r.get("source_file", "dm_verified"),
            source_page=r.get("source_page", 0),
            confidence=r.get("validity_score", r.get("confidence", 0.6)),
            planets=r.get("planets", []),
            houses=r.get("houses", []),
            classical_ref=r.get("source_chapter", ""),
            condition=r.get("condition", ""),
            result=r.get("result", ""),
        ))
    logger.info(f"Loaded {len(out)} deep matrix verified rules")
    return out


def load_hardcoded_knowledge() -> list:
    """Extract rules from hardcoded knowledge_base.py structures."""
    out = []
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from knowledge_base import (
            RASI_ATTRIBUTES, PLANET_SIGNIFICATIONS, HOUSE_SIGNIFICATIONS,
            NAKSHATRA_DATA, YOGA_DEFINITIONS
        )

        # Rasi rules
        if isinstance(RASI_ATTRIBUTES, dict):
            for sign, attrs in RASI_ATTRIBUTES.items():
                if isinstance(attrs, dict):
                    text = f"{sign}: lord {attrs.get('lord', '?')}, element {attrs.get('element', '?')}, " \
                           f"significations: {', '.join(attrs.get('significations', attrs.get('keywords', []))[:5])}"
                    out.append(normalize_rule(text=text, rule_type="sign", domain="general",
                                              source="knowledge_base.py", confidence=1.0,
                                              signs=[sign]))

        # Planet significations
        if isinstance(PLANET_SIGNIFICATIONS, dict):
            for planet, attrs in PLANET_SIGNIFICATIONS.items():
                if isinstance(attrs, dict):
                    sigs = attrs.get("significations", attrs.get("keywords", []))
                    text = f"{planet}: {', '.join(sigs[:8]) if isinstance(sigs, list) else sigs}"
                    out.append(normalize_rule(text=text, rule_type="planet", domain="general",
                                              source="knowledge_base.py", confidence=1.0,
                                              planets=[planet]))

        # House significations
        if isinstance(HOUSE_SIGNIFICATIONS, dict):
            for house, attrs in HOUSE_SIGNIFICATIONS.items():
                if isinstance(attrs, dict):
                    matters = attrs.get("matters", attrs.get("significations", []))
                    text = f"House {house}: {', '.join(matters[:8]) if isinstance(matters, list) else matters}"
                    out.append(normalize_rule(text=text, rule_type="house_signification", domain="general",
                                              source="knowledge_base.py", confidence=1.0,
                                              houses=[house] if isinstance(house, int) else []))

        # Yoga definitions
        if isinstance(YOGA_DEFINITIONS, (dict, list)):
            yogas = YOGA_DEFINITIONS if isinstance(YOGA_DEFINITIONS, list) else list(YOGA_DEFINITIONS.values())
            for yoga in yogas:
                if isinstance(yoga, dict):
                    name = yoga.get("name", yoga.get("yoga_name", ""))
                    cond = yoga.get("condition", yoga.get("formation", ""))
                    result = yoga.get("result", yoga.get("effect", ""))
                    text = f"Yoga: {name}. Condition: {cond}. Result: {result}"
                    out.append(normalize_rule(text=text, rule_type="yoga", domain="general",
                                              source="knowledge_base.py", confidence=0.95,
                                              condition=str(cond), result=str(result)))

        logger.info(f"Loaded {len(out)} rules from hardcoded knowledge")
    except Exception as e:
        logger.warning(f"Could not load hardcoded knowledge: {e}")
    return out


# ── Deduplication ─────────────────────────────────────────────────────────────

def deduplicate_rules(rules: list) -> list:
    """Remove duplicates by rule_id (content hash), keeping highest confidence."""
    seen = {}
    for r in rules:
        rid = r["rule_id"]
        if rid not in seen or r["confidence"] > seen[rid]["confidence"]:
            seen[rid] = r
    deduped = list(seen.values())
    logger.info(f"Deduplicated {len(rules)} → {len(deduped)} rules")
    return deduped


# ── Embedding Generation ─────────────────────────────────────────────────────

def get_embedder():
    from sentence_transformers import SentenceTransformer
    logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")
    model = SentenceTransformer(EMBEDDING_MODEL)
    return model


def embed_batch(model, texts: list) -> list:
    embeddings = model.encode(texts, show_progress_bar=False, batch_size=BATCH_SIZE)
    return [e.tolist() for e in embeddings]


# ── Qdrant Loading ────────────────────────────────────────────────────────────

def get_qdrant_client():
    from qdrant_client import QdrantClient
    return QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT, check_compatibility=False)


def create_collection(client, name: str, dim: int = EMBEDDING_DIM):
    from qdrant_client.models import VectorParams, Distance
    collections = [c.name for c in client.get_collections().collections]
    if name in collections:
        logger.info(f"Dropping existing collection: {name}")
        client.delete_collection(name)
    client.create_collection(
        collection_name=name,
        vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
    )
    logger.info(f"Created collection: {name} (dim={dim})")


def upload_rules(client, model, rules: list):
    """Upload unified rules to Qdrant."""
    from qdrant_client.models import PointStruct

    collection = "jyotish_rules"
    create_collection(client, collection)

    total = len(rules)
    uploaded = 0

    for i in range(0, total, BATCH_SIZE):
        batch = rules[i:i + BATCH_SIZE]
        texts = [r["text"] for r in batch]
        embeddings = embed_batch(model, texts)

        points = []
        for j, (rule, emb) in enumerate(zip(batch, embeddings)):
            points.append(PointStruct(
                id=i + j,
                vector=emb,
                payload={
                    "rule_id": rule["rule_id"],
                    "text": rule["text"],
                    "rule_type": rule["rule_type"],
                    "domain": rule["domain"],
                    "source": rule["source"],
                    "confidence": rule["confidence"],
                    "planets": rule["planets"],
                    "houses": rule["houses"],
                    "signs": rule["signs"],
                    "classical_reference": rule["classical_reference"],
                    "condition": rule["condition"],
                    "result": rule["result"],
                },
            ))

        client.upsert(collection_name=collection, points=points)
        uploaded += len(batch)
        logger.info(f"  Rules: {uploaded}/{total}")

    logger.info(f"Uploaded {uploaded} rules to '{collection}'")


def upload_chunks(client, model, chunks: list):
    """Upload PDF text chunks to Qdrant."""
    from qdrant_client.models import PointStruct

    collection = "jyotish_chunks"
    create_collection(client, collection)

    total = len(chunks)
    uploaded = 0

    for i in range(0, total, BATCH_SIZE):
        batch = chunks[i:i + BATCH_SIZE]
        texts = [c["text"][:1000] for c in batch]  # Truncate for embedding
        embeddings = embed_batch(model, texts)

        points = []
        for j, (chunk, emb) in enumerate(zip(batch, embeddings)):
            points.append(PointStruct(
                id=i + j,
                vector=emb,
                payload={
                    "chunk_id": chunk.get("chunk_id", f"chunk_{i+j}"),
                    "doc_id": chunk.get("doc_id", ""),
                    "text": chunk["text"],
                    "chunk_type": chunk.get("chunk_type", "general"),
                    "page_num": chunk.get("page_num", 0),
                    "metadata": chunk.get("metadata", {}),
                },
            ))

        client.upsert(collection_name=collection, points=points)
        uploaded += len(batch)
        if uploaded % (BATCH_SIZE * 5) == 0 or uploaded == total:
            logger.info(f"  Chunks: {uploaded}/{total}")

    logger.info(f"Uploaded {uploaded} chunks to '{collection}'")


# ── Stats ─────────────────────────────────────────────────────────────────────

def show_stats(client=None):
    if client is None:
        client = get_qdrant_client()
    collections = client.get_collections().collections
    print("\n=== Qdrant Knowledge Base Stats ===\n")
    if not collections:
        print("  No collections found. Run: python knowledge_ingest.py")
        return
    for col in collections:
        info = client.get_collection(col.name)
        print(f"  {col.name}: {info.points_count} vectors")
    print()


# ── Main ──────────────────────────────────────────────────────────────────────

def ingest_rules():
    """Merge all rule sources, deduplicate, embed, upload to Qdrant."""
    logger.info("=== Loading all rule sources ===")

    all_rules = []
    all_rules.extend(load_refined_rules())        # 1,389 high quality
    all_rules.extend(load_mined_rules())           # 2,362 mined
    all_rules.extend(load_event_dasha_rules())     # ~72 dasha
    all_rules.extend(load_dm_verified_rules())     # ~500+ deep matrix
    all_rules.extend(load_hardcoded_knowledge())   # ~100+ from Python
    all_rules.extend(load_extracted_rules())       # 16,082 raw (filtered)

    # Deduplicate
    all_rules = deduplicate_rules(all_rules)

    # Sort by confidence (highest first)
    all_rules.sort(key=lambda r: r["confidence"], reverse=True)

    # Save unified rules
    unified_path = EXTRACTED_DIR / "unified_rules.json"
    with open(unified_path, "w") as f:
        json.dump(all_rules, f, indent=2)
    logger.info(f"Saved {len(all_rules)} unified rules to {unified_path}")

    # Embed and upload
    model = get_embedder()
    client = get_qdrant_client()
    upload_rules(client, model, all_rules)

    return len(all_rules)


def ingest_chunks():
    """Load PDF chunks, embed, upload to Qdrant."""
    path = EXTRACTED_DIR / "all_chunks.json"
    if not path.exists():
        logger.warning(f"No chunks file: {path}")
        return 0

    logger.info("=== Loading PDF chunks ===")
    with open(path) as f:
        chunks = json.load(f)

    # Filter out very short chunks
    chunks = [c for c in chunks if len(c.get("text", "")) >= 50]
    logger.info(f"Loaded {len(chunks)} chunks (filtered short ones)")

    model = get_embedder()
    client = get_qdrant_client()
    upload_chunks(client, model, chunks)

    return len(chunks)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="JyotishAI Knowledge Ingestion")
    parser.add_argument("--rules", action="store_true", help="Ingest rules only")
    parser.add_argument("--chunks", action="store_true", help="Ingest chunks only")
    parser.add_argument("--stats", action="store_true", help="Show stats only")
    args = parser.parse_args()

    if args.stats:
        show_stats()
        return

    start = time.time()

    if args.rules or (not args.rules and not args.chunks):
        n_rules = ingest_rules()
    if args.chunks or (not args.rules and not args.chunks):
        n_chunks = ingest_chunks()

    elapsed = time.time() - start
    logger.info(f"=== Ingestion complete in {elapsed:.1f}s ===")
    show_stats()


if __name__ == "__main__":
    main()
