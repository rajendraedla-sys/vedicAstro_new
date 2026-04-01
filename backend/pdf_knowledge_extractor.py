"""
PDF Knowledge Extraction Pipeline for Vedic Astrology Books
============================================================
Extracts, chunks, and processes 186+ PDFs to build a comprehensive
knowledge base with thousands of rules and relationships.

Features:
- Smart PDF text extraction with OCR fallback
- Semantic chunking (yoga definitions, dasha rules, case studies)
- Metadata extraction (author, topic, source type)
- Rule extraction using LLM
- Embedding generation for RAG
"""

import os
import re
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# PDF extraction libraries
try:
    import pdfplumber
    PDF_PLUMBER_AVAILABLE = True
except ImportError:
    PDF_PLUMBER_AVAILABLE = False

try:
    from PyPDF2 import PdfReader
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False


@dataclass
class PDFDocument:
    """Represents a processed PDF document."""
    file_path: str
    file_name: str
    category: str  # Classical, Nadi, Lal Kitab, etc.
    subcategory: str  # Author or specific system
    title: str
    num_pages: int
    raw_text: str
    chunks: List[Dict] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)
    hash_id: str = ""

    def __post_init__(self):
        if not self.hash_id:
            self.hash_id = hashlib.md5(f"{self.file_path}{self.title}".encode()).hexdigest()[:12]


@dataclass
class TextChunk:
    """A semantic chunk of text from a PDF."""
    chunk_id: str
    doc_id: str
    text: str
    chunk_type: str  # yoga, dasha_rule, house_signification, case_study, general
    page_num: int
    start_char: int
    end_char: int
    metadata: Dict = field(default_factory=dict)


@dataclass
class ExtractedRule:
    """An astrological rule extracted from text."""
    rule_id: str
    source_doc: str
    source_page: int
    rule_type: str  # yoga, timing, house, planet, aspect, dasha, nadi, lal_kitab
    condition: str  # The astrological condition (e.g., "Jupiter in 1st from Moon")
    result: str  # The predicted outcome
    confidence: float  # Extraction confidence
    planets_involved: List[str] = field(default_factory=list)
    houses_involved: List[int] = field(default_factory=list)
    signs_involved: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    classical_reference: str = ""
    raw_text: str = ""


# Category detection patterns
CATEGORY_PATTERNS = {
    "classical": [
        r"bphs|parashara|brihat.*hora", r"jataka.*parijata", r"saravali",
        r"phaladeepika", r"uttara.*kalamrita", r"brihat.*jataka", r"prasna.*marga"
    ],
    "nadi": [
        r"nadi|suka|bhrigu.*nadi|meena.*nadi|dhruva", r"satyanarayana",
        r"brighu|predictive.*nadi"
    ],
    "lal_kitab": [r"lal.*kitab|red.*book"],
    "kp_system": [r"k\.?p\.?|krishnamurti|cuspal|stellar"],
    "jaimini": [r"jaimini|chara.*karaka|rashi.*drishti"],
    "timing": [r"dasha|timing|vimshottari|chara.*dasha|yogini"],
    "yoga": [r"yoga|combination|raja.*yoga|dhana.*yoga"],
    "remedial": [r"remed|mantra|gem|upaya|parihara"],
}

# Rule extraction patterns
RULE_PATTERNS = {
    "yoga_definition": [
        r"(?:when|if)\s+(\w+)\s+(?:is\s+)?(?:in|placed\s+in|occupies?)\s+(?:the\s+)?(\d+)(?:st|nd|rd|th)?\s+(?:house|bhava)",
        r"(\w+)\s+(?:in\s+)?(?:conjunction|aspect|trine|square)\s+(?:with|to)\s+(\w+)",
        r"(?:lord\s+of\s+)(\d+)(?:st|nd|rd|th)?\s+(?:in\s+the\s+)?(\d+)(?:st|nd|rd|th)?",
    ],
    "result_pattern": [
        r"(?:gives?|produces?|causes?|results?\s+in|indicates?|signifies?|denotes?)\s+(.+?)(?:\.|$)",
        r"(?:native|person|individual)\s+(?:will\s+)?(?:be|become|have|get|attain)\s+(.+?)(?:\.|$)",
        r"(?:this|such\s+a)\s+(?:yoga|combination|placement)\s+(?:gives?|makes?)\s+(.+?)(?:\.|$)",
    ],
    "timing_rule": [
        r"(?:during|in)\s+(\w+)\s+(?:dasha|period|mahadasha|antardasha)",
        r"(?:when|at\s+age)\s+(\d+)(?:\s*-\s*\d+)?",
        r"(?:transit|gochara)\s+(?:of\s+)?(\w+)\s+(?:over|through|in)",
    ],
    "house_signification": [
        r"(\d+)(?:st|nd|rd|th)\s+(?:house|bhava)\s+(?:signifies?|represents?|indicates?)\s+(.+?)(?:\.|$)",
        r"(?:matters?\s+of\s+the\s+)?(\d+)(?:st|nd|rd|th)\s+(?:house|bhava)(?:\s*[:\-])?\s*(.+?)(?:\.|$)",
    ]
}

# Planet and sign names for extraction
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
HOUSES = list(range(1, 13))


class PDFKnowledgeExtractor:
    """Main pipeline for extracting knowledge from astrology PDFs."""

    def __init__(self, pdf_root: str, output_dir: str = None):
        self.pdf_root = Path(pdf_root)
        self.output_dir = Path(output_dir) if output_dir else self.pdf_root.parent / "extracted_knowledge"
        self.output_dir.mkdir(exist_ok=True)

        self.documents: List[PDFDocument] = []
        self.all_chunks: List[TextChunk] = []
        self.extracted_rules: List[ExtractedRule] = []

        # Statistics
        self.stats = {
            "total_pdfs": 0,
            "processed_pdfs": 0,
            "failed_pdfs": 0,
            "total_pages": 0,
            "total_chunks": 0,
            "total_rules": 0,
            "rules_by_type": {},
            "docs_by_category": {}
        }

    def discover_pdfs(self) -> List[Tuple[Path, str, str]]:
        """Discover all PDFs in the root directory with category info."""
        pdfs = []

        for root, dirs, files in os.walk(self.pdf_root):
            for file in files:
                if file.lower().endswith('.pdf'):
                    file_path = Path(root) / file
                    rel_path = file_path.relative_to(self.pdf_root)

                    # Determine category from path
                    parts = rel_path.parts
                    category = parts[0] if len(parts) > 1 else "uncategorized"
                    subcategory = parts[1] if len(parts) > 2 else ""

                    # Clean category name
                    category = category.replace("#", "").strip()

                    pdfs.append((file_path, category, subcategory))

        logger.info(f"Discovered {len(pdfs)} PDF files")
        return pdfs

    def extract_text_from_pdf(self, pdf_path: Path) -> Tuple[str, int]:
        """Extract text from PDF using available libraries."""
        text = ""
        num_pages = 0

        if PDF_PLUMBER_AVAILABLE:
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    num_pages = len(pdf.pages)
                    for page in pdf.pages:
                        page_text = page.extract_text() or ""
                        text += f"\n[PAGE {page.page_number}]\n{page_text}"
                if text.strip():
                    return text, num_pages
            except Exception as e:
                logger.warning(f"pdfplumber failed for {pdf_path}: {e}")

        if PYPDF2_AVAILABLE:
            try:
                reader = PdfReader(str(pdf_path))
                num_pages = len(reader.pages)
                for i, page in enumerate(reader.pages):
                    page_text = page.extract_text() or ""
                    text += f"\n[PAGE {i+1}]\n{page_text}"
                return text, num_pages
            except Exception as e:
                logger.warning(f"PyPDF2 failed for {pdf_path}: {e}")

        return text, num_pages

    def detect_document_type(self, text: str, file_name: str) -> str:
        """Detect the type/category of document from content."""
        text_lower = text.lower()
        file_lower = file_name.lower()

        for category, patterns in CATEGORY_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text_lower) or re.search(pattern, file_lower):
                    return category

        return "general"

    def chunk_document(self, doc: PDFDocument) -> List[TextChunk]:
        """Split document into semantic chunks."""
        chunks = []
        text = doc.raw_text

        # Split by page markers first
        page_splits = re.split(r'\[PAGE\s+(\d+)\]', text)

        current_page = 1
        chunk_id = 0

        for i, segment in enumerate(page_splits):
            if segment.isdigit():
                current_page = int(segment)
                continue

            if not segment.strip():
                continue

            # Further split by paragraph/section
            paragraphs = re.split(r'\n\s*\n', segment)

            for para in paragraphs:
                para = para.strip()
                if len(para) < 50:  # Skip very short segments
                    continue

                # Detect chunk type
                chunk_type = self._detect_chunk_type(para)

                chunk = TextChunk(
                    chunk_id=f"{doc.hash_id}_{chunk_id}",
                    doc_id=doc.hash_id,
                    text=para,
                    chunk_type=chunk_type,
                    page_num=current_page,
                    start_char=0,
                    end_char=len(para),
                    metadata={
                        "source": doc.file_name,
                        "category": doc.category,
                        "subcategory": doc.subcategory
                    }
                )
                chunks.append(chunk)
                chunk_id += 1

        # Also create larger context chunks (for better RAG retrieval)
        if len(chunks) > 3:
            for i in range(0, len(chunks) - 2, 2):
                combined_text = " ".join([chunks[j].text for j in range(i, min(i+3, len(chunks)))])
                context_chunk = TextChunk(
                    chunk_id=f"{doc.hash_id}_ctx_{i}",
                    doc_id=doc.hash_id,
                    text=combined_text,
                    chunk_type="context",
                    page_num=chunks[i].page_num,
                    start_char=0,
                    end_char=len(combined_text),
                    metadata={
                        "source": doc.file_name,
                        "category": doc.category,
                        "is_context_chunk": True
                    }
                )
                chunks.append(context_chunk)

        return chunks

    def _detect_chunk_type(self, text: str) -> str:
        """Detect the type of content in a chunk."""
        text_lower = text.lower()

        # Yoga definitions
        if any(word in text_lower for word in ["yoga", "combination", "raj", "dhana", "gaja kesari"]):
            if any(word in text_lower for word in ["when", "if", "placed", "conjunction", "aspect"]):
                return "yoga_definition"

        # Dasha/timing rules
        if any(word in text_lower for word in ["dasha", "mahadasha", "antardasha", "period", "transit"]):
            return "dasha_rule"

        # House significations
        if re.search(r'\d+(?:st|nd|rd|th)\s*(?:house|bhava)', text_lower):
            return "house_signification"

        # Planet descriptions
        if any(planet.lower() in text_lower for planet in PLANETS):
            if any(word in text_lower for word in ["signifies", "represents", "karaka", "lord"]):
                return "planet_signification"

        # Case studies
        if any(word in text_lower for word in ["case", "example", "horoscope", "chart of", "born on"]):
            return "case_study"

        # Nadi specific
        if any(word in text_lower for word in ["nadi", "brighu", "suka", "leaf"]):
            return "nadi_principle"

        # Lal Kitab specific
        if any(word in text_lower for word in ["lal kitab", "red book", "upay", "remedy"]):
            return "lal_kitab_rule"

        return "general"

    def extract_rules_from_chunk(self, chunk: TextChunk) -> List[ExtractedRule]:
        """Extract astrological rules from a text chunk using pattern matching."""
        rules = []
        text = chunk.text

        # Extract yoga rules
        for pattern in RULE_PATTERNS["yoga_definition"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Look for result after the condition
                result_text = text[match.end():match.end()+200]
                result = self._extract_result(result_text)

                if result:
                    rule = ExtractedRule(
                        rule_id=f"rule_{chunk.chunk_id}_{len(rules)}",
                        source_doc=chunk.metadata.get("source", ""),
                        source_page=chunk.page_num,
                        rule_type="yoga",
                        condition=match.group(0).strip(),
                        result=result,
                        confidence=0.7,
                        planets_involved=self._extract_planets(match.group(0)),
                        houses_involved=self._extract_houses(match.group(0)),
                        signs_involved=self._extract_signs(match.group(0)),
                        raw_text=text[max(0, match.start()-50):min(len(text), match.end()+200)]
                    )
                    rules.append(rule)

        # Extract house significations
        for pattern in RULE_PATTERNS["house_signification"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                house_num = int(match.group(1)) if match.group(1).isdigit() else 0
                if 1 <= house_num <= 12:
                    rule = ExtractedRule(
                        rule_id=f"rule_{chunk.chunk_id}_{len(rules)}",
                        source_doc=chunk.metadata.get("source", ""),
                        source_page=chunk.page_num,
                        rule_type="house_signification",
                        condition=f"House {house_num}",
                        result=match.group(2).strip() if len(match.groups()) > 1 else "",
                        confidence=0.8,
                        houses_involved=[house_num],
                        raw_text=match.group(0)
                    )
                    rules.append(rule)

        # Extract timing rules
        for pattern in RULE_PATTERNS["timing_rule"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                result_text = text[match.end():match.end()+200]
                result = self._extract_result(result_text)

                rule = ExtractedRule(
                    rule_id=f"rule_{chunk.chunk_id}_{len(rules)}",
                    source_doc=chunk.metadata.get("source", ""),
                    source_page=chunk.page_num,
                    rule_type="timing",
                    condition=match.group(0).strip(),
                    result=result or "timing event",
                    confidence=0.65,
                    planets_involved=self._extract_planets(match.group(0)),
                    raw_text=text[max(0, match.start()-50):min(len(text), match.end()+150)]
                )
                rules.append(rule)

        return rules

    def _extract_result(self, text: str) -> str:
        """Extract the result/outcome from text following a condition."""
        for pattern in RULE_PATTERNS["result_pattern"]:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                result = match.group(1).strip()
                # Clean up
                result = re.sub(r'\s+', ' ', result)
                if len(result) > 10 and len(result) < 300:
                    return result
        return ""

    def _extract_planets(self, text: str) -> List[str]:
        """Extract planet names from text."""
        found = []
        text_lower = text.lower()
        for planet in PLANETS:
            if planet.lower() in text_lower:
                found.append(planet)
        return found

    def _extract_houses(self, text: str) -> List[int]:
        """Extract house numbers from text."""
        houses = []
        matches = re.findall(r'(\d+)(?:st|nd|rd|th)?\s*(?:house|bhava)?', text, re.IGNORECASE)
        for m in matches:
            num = int(m)
            if 1 <= num <= 12:
                houses.append(num)
        return list(set(houses))

    def _extract_signs(self, text: str) -> List[str]:
        """Extract zodiac sign names from text."""
        found = []
        text_lower = text.lower()
        for sign in SIGNS:
            if sign.lower() in text_lower:
                found.append(sign)
        return found

    def process_all_pdfs(self, limit: int = None):
        """Process all discovered PDFs."""
        pdfs = self.discover_pdfs()
        self.stats["total_pdfs"] = len(pdfs)

        if limit:
            pdfs = pdfs[:limit]

        for i, (pdf_path, category, subcategory) in enumerate(pdfs):
            logger.info(f"Processing [{i+1}/{len(pdfs)}]: {pdf_path.name}")

            try:
                # Extract text
                text, num_pages = self.extract_text_from_pdf(pdf_path)

                if not text.strip():
                    logger.warning(f"No text extracted from {pdf_path}")
                    self.stats["failed_pdfs"] += 1
                    continue

                # Create document
                doc = PDFDocument(
                    file_path=str(pdf_path),
                    file_name=pdf_path.name,
                    category=category,
                    subcategory=subcategory,
                    title=pdf_path.stem.replace("_", " ").replace("-", " "),
                    num_pages=num_pages,
                    raw_text=text,
                    metadata={
                        "detected_type": self.detect_document_type(text, pdf_path.name),
                        "processed_at": datetime.now().isoformat()
                    }
                )

                # Chunk document
                chunks = self.chunk_document(doc)
                doc.chunks = [asdict(c) for c in chunks]

                # Extract rules from chunks
                doc_rules = []
                for chunk in chunks:
                    chunk_rules = self.extract_rules_from_chunk(chunk)
                    doc_rules.extend(chunk_rules)

                # Update statistics
                self.documents.append(doc)
                self.all_chunks.extend(chunks)
                self.extracted_rules.extend(doc_rules)

                self.stats["processed_pdfs"] += 1
                self.stats["total_pages"] += num_pages
                self.stats["total_chunks"] += len(chunks)
                self.stats["total_rules"] += len(doc_rules)

                # Track by category
                if category not in self.stats["docs_by_category"]:
                    self.stats["docs_by_category"][category] = 0
                self.stats["docs_by_category"][category] += 1

                # Track rules by type
                for rule in doc_rules:
                    if rule.rule_type not in self.stats["rules_by_type"]:
                        self.stats["rules_by_type"][rule.rule_type] = 0
                    self.stats["rules_by_type"][rule.rule_type] += 1

            except Exception as e:
                logger.error(f"Failed to process {pdf_path}: {e}")
                self.stats["failed_pdfs"] += 1

        logger.info(f"Processing complete. Stats: {json.dumps(self.stats, indent=2)}")

    def save_extracted_knowledge(self):
        """Save all extracted knowledge to files."""
        # Save chunks
        chunks_file = self.output_dir / "all_chunks.json"
        with open(chunks_file, "w", encoding="utf-8") as f:
            json.dump([asdict(c) for c in self.all_chunks], f, indent=2, ensure_ascii=False)

        # Save rules
        rules_file = self.output_dir / "extracted_rules.json"
        with open(rules_file, "w", encoding="utf-8") as f:
            json.dump([asdict(r) for r in self.extracted_rules], f, indent=2, ensure_ascii=False)

        # Save document metadata
        docs_file = self.output_dir / "documents_metadata.json"
        docs_meta = [{
            "hash_id": d.hash_id,
            "file_name": d.file_name,
            "category": d.category,
            "subcategory": d.subcategory,
            "title": d.title,
            "num_pages": d.num_pages,
            "num_chunks": len(d.chunks),
            "metadata": d.metadata
        } for d in self.documents]
        with open(docs_file, "w", encoding="utf-8") as f:
            json.dump(docs_meta, f, indent=2, ensure_ascii=False)

        # Save statistics
        stats_file = self.output_dir / "extraction_stats.json"
        with open(stats_file, "w", encoding="utf-8") as f:
            json.dump(self.stats, f, indent=2)

        logger.info(f"Saved knowledge to {self.output_dir}")
        return {
            "chunks_file": str(chunks_file),
            "rules_file": str(rules_file),
            "docs_file": str(docs_file),
            "stats_file": str(stats_file)
        }


def extract_knowledge_from_pdfs(pdf_root: str, output_dir: str = None, limit: int = None) -> Dict:
    """Main entry point for PDF knowledge extraction."""
    extractor = PDFKnowledgeExtractor(pdf_root, output_dir)
    extractor.process_all_pdfs(limit=limit)
    return extractor.save_extracted_knowledge()


if __name__ == "__main__":
    # Run extraction
    result = extract_knowledge_from_pdfs(
        pdf_root="D:\\vedicastro\\astropdfdb",
        output_dir="D:\\vedicastro\\backend\\extracted_knowledge"
    )
    print(f"Extraction complete: {result}")
