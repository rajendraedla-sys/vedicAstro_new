"""
PDF Rule Extractor - Methodical extraction of astrological rules from PDFs

This module reads classical Vedic astrology texts CAREFULLY LINE BY LINE,
using LLM comprehension to extract structured rules with proper metadata.

Key principles:
1. Never rush - process each page thoroughly
2. Maintain source provenance (book, chapter, page, verse)
3. Extract rules in standardized format for training
4. Validate extracted rules against classical principles
"""

import os
import json
import re
import hashlib
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Dict, Optional, Any, Generator, Tuple
from pathlib import Path
import time


# PDF reading - try multiple libraries
try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False

try:
    from PyPDF2 import PdfReader
    HAS_PYPDF2 = True
except ImportError:
    HAS_PYPDF2 = False


@dataclass
class PageContent:
    """Content from a single PDF page"""
    page_number: int
    text: str
    word_count: int
    has_tables: bool = False
    has_charts: bool = False
    chapter: str = ""
    section: str = ""


@dataclass
class ExtractedChunk:
    """A meaningful chunk of text for rule extraction"""
    chunk_id: str
    source_file: str
    page_start: int
    page_end: int
    chapter: str
    section: str
    text: str
    word_count: int
    extraction_timestamp: str


@dataclass
class AstrologicalRule:
    """A single astrological rule extracted from text"""
    rule_id: str
    source_file: str
    source_page: int
    source_chapter: str
    source_verse: str  # e.g., "BPHS 34.5"

    # Rule content
    original_text: str
    rule_type: str  # principle, yoga, dasha_effect, transit, etc.

    # Classification
    topic: str  # career, wealth, health, marriage, spiritual, longevity
    sub_topic: str

    # Structured conditions
    conditions: List[Dict[str, Any]] = field(default_factory=list)
    # Example: [
    #   {"type": "planet_in_house", "planet": "Jupiter", "house": 10},
    #   {"type": "aspect", "from": "Saturn", "to": "Jupiter", "type": "square"},
    #   {"type": "dignity", "planet": "Venus", "state": "exalted"}
    # ]

    # Structured outcomes
    positive_outcomes: List[str] = field(default_factory=list)
    negative_outcomes: List[str] = field(default_factory=list)
    timing_indications: List[str] = field(default_factory=list)

    # Quality and confidence
    confidence: float = 0.0
    tradition: str = "Parashari"  # Parashari, Jaimini, Nadi, etc.
    author: str = ""

    # LLM extraction metadata
    extraction_model: str = ""
    extraction_prompt_version: str = ""
    needs_review: bool = False
    review_notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class PDFReader:
    """
    PDF reading utilities with fallback support
    """

    @staticmethod
    def read_pdf(file_path: str) -> List[PageContent]:
        """Read all pages from a PDF file"""
        if HAS_PYMUPDF:
            return PDFReader._read_with_pymupdf(file_path)
        elif HAS_PYPDF2:
            return PDFReader._read_with_pypdf2(file_path)
        else:
            raise ImportError("No PDF library available. Install PyMuPDF or PyPDF2")

    @staticmethod
    def _read_with_pymupdf(file_path: str) -> List[PageContent]:
        """Read PDF using PyMuPDF (higher quality extraction)"""
        pages = []
        doc = fitz.open(file_path)

        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()

            pages.append(PageContent(
                page_number=page_num + 1,
                text=text,
                word_count=len(text.split()),
                has_tables='|' in text or '\t' in text,
                has_charts=bool(page.get_images())
            ))

        doc.close()
        return pages

    @staticmethod
    def _read_with_pypdf2(file_path: str) -> List[PageContent]:
        """Read PDF using PyPDF2 (fallback)"""
        pages = []
        reader = PdfReader(file_path)

        for page_num, page in enumerate(reader.pages):
            text = page.extract_text() or ""

            pages.append(PageContent(
                page_number=page_num + 1,
                text=text,
                word_count=len(text.split()),
                has_tables='|' in text or '\t' in text
            ))

        return pages


class TextChunker:
    """
    Intelligent chunking of PDF text for rule extraction
    Respects logical boundaries (chapters, sections, verses)
    """

    def __init__(self, chunk_size: int = 2000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap

        # Chapter/section detection patterns
        self.chapter_patterns = [
            r'^CHAPTER\s+(\d+|[IVXLC]+)',
            r'^Chapter\s+(\d+|[IVXLC]+)',
            r'^ADHYAYA\s+(\d+)',
            r'^Part\s+(\d+|[IVXLC]+)',
            r'^\d+\.\s+[A-Z][A-Z\s]+$',  # "1. NATURE OF PLANETS"
        ]

        self.section_patterns = [
            r'^Section\s+\d+',
            r'^\d+\.\d+\s+',  # 1.1, 2.3, etc.
            r'^Sloka\s+\d+',
            r'^Verse\s+\d+',
            r'^Stanza\s+\d+',
        ]

    def chunk_pages(self, pages: List[PageContent], source_file: str) -> List[ExtractedChunk]:
        """Create meaningful chunks from pages"""
        chunks = []
        current_chapter = ""
        current_section = ""

        # First pass: identify chapters/sections
        for page in pages:
            lines = page.text.split('\n')
            for line in lines:
                line = line.strip()

                # Check for chapter
                for pattern in self.chapter_patterns:
                    if re.match(pattern, line, re.IGNORECASE):
                        current_chapter = line
                        break

                # Check for section
                for pattern in self.section_patterns:
                    if re.match(pattern, line, re.IGNORECASE):
                        current_section = line
                        break

            page.chapter = current_chapter
            page.section = current_section

        # Second pass: create chunks
        all_text = ""
        page_map = []  # (start_char, end_char, page_num, chapter, section)

        for page in pages:
            start_pos = len(all_text)
            all_text += page.text + "\n\n"
            end_pos = len(all_text)
            page_map.append((start_pos, end_pos, page.page_number, page.chapter, page.section))

        # Create chunks respecting boundaries
        pos = 0
        chunk_num = 0

        while pos < len(all_text):
            # Find chunk end
            end_pos = min(pos + self.chunk_size, len(all_text))

            # Try to end at a natural boundary
            if end_pos < len(all_text):
                # Look for paragraph break
                para_break = all_text.rfind('\n\n', pos, end_pos)
                if para_break > pos + self.chunk_size // 2:
                    end_pos = para_break

                # Or sentence break
                elif all_text.rfind('. ', pos, end_pos) > pos + self.chunk_size // 2:
                    end_pos = all_text.rfind('. ', pos, end_pos) + 1

            chunk_text = all_text[pos:end_pos].strip()

            if chunk_text:
                # Determine page range and metadata
                page_start = 1
                page_end = 1
                chapter = ""
                section = ""

                for start, end, page_num, ch, sec in page_map:
                    if start <= pos < end:
                        page_start = page_num
                        chapter = ch
                        section = sec
                    if start < end_pos <= end:
                        page_end = page_num
                        break

                chunk_id = hashlib.md5(f"{source_file}:{chunk_num}".encode()).hexdigest()[:12]

                chunks.append(ExtractedChunk(
                    chunk_id=chunk_id,
                    source_file=source_file,
                    page_start=page_start,
                    page_end=page_end,
                    chapter=chapter,
                    section=section,
                    text=chunk_text,
                    word_count=len(chunk_text.split()),
                    extraction_timestamp=datetime.now().isoformat()
                ))

                chunk_num += 1

            pos = end_pos - self.overlap

        return chunks


class RuleExtractionPrompts:
    """
    Carefully crafted prompts for rule extraction
    Multiple prompt versions for different types of content
    """

    VERSION = "1.0"

    SYSTEM_PROMPT = """You are an expert Vedic astrologer and scholar. Your task is to carefully read classical astrological texts and extract structured rules.

When extracting rules:
1. Be PRECISE - only extract rules explicitly stated in the text
2. Preserve the original language/verse reference when available
3. Distinguish between Parashari and Jaimini traditions
4. Note any conditions or exceptions mentioned
5. Extract both positive and negative outcomes
6. Identify timing factors (dasha, transit, age) when mentioned

Format each rule as a JSON object with these fields:
- rule_type: "principle", "yoga", "dasha_effect", "transit_effect", "house_lord", "planet_dignity", "aspect_combination", "nakshatra_effect"
- topic: "career", "wealth", "health", "marriage", "spiritual", "longevity", "education", "children", "general"
- sub_topic: more specific categorization
- conditions: array of condition objects
- positive_outcomes: array of positive results
- negative_outcomes: array of negative results
- timing_indications: when effects manifest
- original_text: the exact text being interpreted
- confidence: 0.0-1.0 based on clarity of the text
- tradition: "Parashari", "Jaimini", "Nadi", "BV_Raman", "KN_Rao"
"""

    EXTRACTION_PROMPT_TEMPLATE = """Carefully read the following text from "{source}" (pages {page_start}-{page_end}, {chapter}).

Extract ALL astrological rules found in this text. For each rule, provide:
1. The exact original text being interpreted
2. The structured conditions and outcomes
3. Your confidence level (1.0 = very clear, 0.5 = implied, 0.2 = speculative)

TEXT:
{text}

Extract rules as a JSON array. If no rules are found, return an empty array [].
Each rule should follow this structure:
{{
  "rule_type": "...",
  "topic": "...",
  "sub_topic": "...",
  "original_text": "exact quote from text",
  "conditions": [
    {{"type": "planet_in_house", "planet": "Jupiter", "house": 10}},
    {{"type": "dignity", "planet": "Venus", "state": "exalted"}}
  ],
  "positive_outcomes": ["career success", "..."],
  "negative_outcomes": [],
  "timing_indications": ["during Jupiter dasha"],
  "confidence": 0.85,
  "tradition": "Parashari",
  "verse_reference": "BPHS 34.5" or ""
}}

JSON RULES:"""

    @classmethod
    def get_extraction_prompt(cls, chunk: ExtractedChunk) -> str:
        """Generate extraction prompt for a chunk"""
        return cls.EXTRACTION_PROMPT_TEMPLATE.format(
            source=os.path.basename(chunk.source_file),
            page_start=chunk.page_start,
            page_end=chunk.page_end,
            chapter=chunk.chapter or "Unknown Chapter",
            text=chunk.text
        )


class PDFRuleExtractor:
    """
    Main class for extracting astrological rules from PDF books
    Processes carefully, line by line, with full provenance tracking
    """

    def __init__(self, output_dir: str, llm_client=None):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.llm_client = llm_client
        self.chunker = TextChunker(chunk_size=2500, overlap=200)

        # Tracking
        self.processed_files: Dict[str, Dict] = {}
        self.all_rules: List[AstrologicalRule] = []

        # Load existing progress
        self._load_progress()

    def _load_progress(self):
        """Load existing extraction progress"""
        progress_file = self.output_dir / "extraction_progress.json"
        if progress_file.exists():
            with open(progress_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.processed_files = data.get('processed_files', {})

        rules_file = self.output_dir / "all_rules.json"
        if rules_file.exists():
            with open(rules_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.all_rules = [AstrologicalRule(**r) for r in data.get('rules', [])]

    def _save_progress(self):
        """Save extraction progress"""
        progress_file = self.output_dir / "extraction_progress.json"
        with open(progress_file, 'w', encoding='utf-8') as f:
            json.dump({
                'processed_files': self.processed_files,
                'last_updated': datetime.now().isoformat(),
                'total_rules': len(self.all_rules)
            }, f, indent=2)

        rules_file = self.output_dir / "all_rules.json"
        with open(rules_file, 'w', encoding='utf-8') as f:
            json.dump({
                'rules': [r.to_dict() for r in self.all_rules],
                'statistics': self._get_statistics(),
                'last_updated': datetime.now().isoformat()
            }, f, indent=2)

    def _get_statistics(self) -> Dict[str, Any]:
        """Get extraction statistics"""
        stats = {
            'total_rules': len(self.all_rules),
            'by_topic': {},
            'by_type': {},
            'by_tradition': {},
            'by_source': {},
            'average_confidence': 0.0,
            'needs_review': sum(1 for r in self.all_rules if r.needs_review)
        }

        if self.all_rules:
            for rule in self.all_rules:
                stats['by_topic'][rule.topic] = stats['by_topic'].get(rule.topic, 0) + 1
                stats['by_type'][rule.rule_type] = stats['by_type'].get(rule.rule_type, 0) + 1
                stats['by_tradition'][rule.tradition] = stats['by_tradition'].get(rule.tradition, 0) + 1

                source = os.path.basename(rule.source_file)
                stats['by_source'][source] = stats['by_source'].get(source, 0) + 1

            stats['average_confidence'] = sum(r.confidence for r in self.all_rules) / len(self.all_rules)

        return stats

    def extract_from_pdf(self, pdf_path: str, author: str = "",
                        tradition: str = "Parashari",
                        force_reprocess: bool = False) -> List[AstrologicalRule]:
        """
        Extract rules from a single PDF file
        Processes CAREFULLY, page by page, chunk by chunk
        """
        file_key = os.path.basename(pdf_path)

        # Check if already processed
        if file_key in self.processed_files and not force_reprocess:
            print(f"Skipping {file_key} - already processed")
            return []

        print(f"\n{'='*60}")
        print(f"Processing: {file_key}")
        print(f"Author: {author}, Tradition: {tradition}")
        print(f"{'='*60}\n")

        # Read PDF
        try:
            pages = PDFReader.read_pdf(pdf_path)
            print(f"Read {len(pages)} pages, total {sum(p.word_count for p in pages)} words")
        except Exception as e:
            print(f"Error reading PDF: {e}")
            self.processed_files[file_key] = {
                'status': 'failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
            self._save_progress()
            return []

        # Create chunks
        chunks = self.chunker.chunk_pages(pages, pdf_path)
        print(f"Created {len(chunks)} chunks for extraction")

        # Process each chunk
        extracted_rules = []
        for i, chunk in enumerate(chunks):
            print(f"\nProcessing chunk {i+1}/{len(chunks)} "
                  f"(pages {chunk.page_start}-{chunk.page_end})")

            chunk_rules = self._extract_rules_from_chunk(chunk, author, tradition)
            extracted_rules.extend(chunk_rules)

            print(f"  Extracted {len(chunk_rules)} rules from this chunk")

            # Save progress periodically
            if (i + 1) % 10 == 0:
                self._save_progress()

            # Small delay to avoid rate limits if using API
            time.sleep(0.1)

        # Update tracking
        self.processed_files[file_key] = {
            'status': 'completed',
            'pages': len(pages),
            'chunks': len(chunks),
            'rules_extracted': len(extracted_rules),
            'timestamp': datetime.now().isoformat()
        }

        self.all_rules.extend(extracted_rules)
        self._save_progress()

        print(f"\n{'='*60}")
        print(f"Completed: {file_key}")
        print(f"Total rules extracted: {len(extracted_rules)}")
        print(f"{'='*60}\n")

        return extracted_rules

    def _extract_rules_from_chunk(self, chunk: ExtractedChunk,
                                  author: str, tradition: str) -> List[AstrologicalRule]:
        """Extract rules from a single chunk using LLM"""
        rules = []

        # If no LLM client, use pattern-based extraction
        if self.llm_client is None:
            return self._pattern_extract_rules(chunk, author, tradition)

        # Use LLM for extraction
        prompt = RuleExtractionPrompts.get_extraction_prompt(chunk)

        try:
            response = self.llm_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": RuleExtractionPrompts.SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=4000
            )

            response_text = response.choices[0].message.content

            # Parse JSON response
            try:
                # Find JSON array in response
                json_match = re.search(r'\[[\s\S]*\]', response_text)
                if json_match:
                    rule_data = json.loads(json_match.group())
                    for rd in rule_data:
                        rule = self._create_rule_from_dict(rd, chunk, author, tradition)
                        rules.append(rule)
            except json.JSONDecodeError as e:
                print(f"  JSON parse error: {e}")

        except Exception as e:
            print(f"  LLM extraction error: {e}")
            # Fallback to pattern extraction
            rules = self._pattern_extract_rules(chunk, author, tradition)

        return rules

    def _create_rule_from_dict(self, rd: Dict, chunk: ExtractedChunk,
                               author: str, tradition: str) -> AstrologicalRule:
        """Create AstrologicalRule from extracted dict"""
        rule_id = hashlib.md5(
            f"{chunk.chunk_id}:{rd.get('original_text', '')[:100]}".encode()
        ).hexdigest()[:12]

        return AstrologicalRule(
            rule_id=rule_id,
            source_file=chunk.source_file,
            source_page=chunk.page_start,
            source_chapter=chunk.chapter,
            source_verse=rd.get('verse_reference', ''),
            original_text=rd.get('original_text', ''),
            rule_type=rd.get('rule_type', 'principle'),
            topic=rd.get('topic', 'general'),
            sub_topic=rd.get('sub_topic', ''),
            conditions=rd.get('conditions', []),
            positive_outcomes=rd.get('positive_outcomes', []),
            negative_outcomes=rd.get('negative_outcomes', []),
            timing_indications=rd.get('timing_indications', []),
            confidence=rd.get('confidence', 0.5),
            tradition=rd.get('tradition', tradition),
            author=author,
            extraction_model="gpt-4",
            extraction_prompt_version=RuleExtractionPrompts.VERSION,
            needs_review=rd.get('confidence', 0.5) < 0.7
        )

    def _pattern_extract_rules(self, chunk: ExtractedChunk,
                               author: str, tradition: str) -> List[AstrologicalRule]:
        """
        Fallback pattern-based rule extraction when LLM is not available
        Uses regex patterns to identify common astrological statements
        """
        rules = []
        text = chunk.text

        # Pattern definitions for common rule structures
        patterns = {
            # "If X is in Y house, then Z"
            'conditional': r'(?:If|When|Whenever)\s+([A-Za-z]+)\s+(?:is\s+)?(?:in|placed\s+in|posited\s+in)\s+(?:the\s+)?(\d+(?:st|nd|rd|th)?|[A-Za-z]+)\s+(?:house|bhava),?\s+(?:then\s+)?(.+?)(?:\.|$)',

            # "X in Y house gives/indicates Z"
            'placement': r'([A-Za-z]+)\s+(?:in|placed\s+in)\s+(?:the\s+)?(\d+(?:st|nd|rd|th)?|[A-Za-z]+)\s+(?:house|bhava)\s+(?:gives|indicates|produces|causes|shows)\s+(.+?)(?:\.|$)',

            # "The native will be/have X"
            'outcome': r'(?:The\s+)?(?:native|person|individual)\s+(?:will\s+)?(?:be|have|become|enjoy|experience|suffer)\s+(.+?)(?:\.|$)',

            # "Lord of X in Y"
            'lord_placement': r'(?:The\s+)?[Ll]ord\s+of\s+(?:the\s+)?(\d+(?:st|nd|rd|th)?|[A-Za-z]+)\s+(?:house|bhava)\s+(?:in|placed\s+in)\s+(?:the\s+)?(\d+(?:st|nd|rd|th)?|[A-Za-z]+)\s+(?:house|bhava)',

            # Yoga definitions
            'yoga': r'([A-Za-z]+\s+Yoga)\s+(?:is\s+formed|occurs|arises)\s+(?:when|if)\s+(.+?)(?:\.|$)',

            # Dasha effects
            'dasha': r'(?:During|In)\s+(?:the\s+)?([A-Za-z]+)\s+(?:Dasha|Mahadasha|period),?\s+(.+?)(?:\.|$)',
        }

        planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
        topics_map = {
            'wealth': ['wealth', 'money', 'fortune', 'prosperity', 'rich', 'gains', 'income'],
            'career': ['career', 'profession', 'job', 'occupation', 'work', 'business', 'success'],
            'marriage': ['marriage', 'spouse', 'wife', 'husband', 'partner', 'wedding'],
            'health': ['health', 'disease', 'illness', 'longevity', 'body', 'medical'],
            'spiritual': ['spiritual', 'moksha', 'liberation', 'meditation', 'religious'],
            'education': ['education', 'learning', 'knowledge', 'study', 'wisdom'],
            'children': ['children', 'son', 'daughter', 'progeny', 'offspring'],
        }

        for pattern_name, pattern in patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE)

            for match in matches:
                original_text = match.group(0).strip()

                # Determine topic
                topic = 'general'
                for t, keywords in topics_map.items():
                    if any(kw in original_text.lower() for kw in keywords):
                        topic = t
                        break

                # Build conditions
                conditions = []
                if pattern_name == 'placement' or pattern_name == 'conditional':
                    planet = match.group(1)
                    house = match.group(2)
                    if planet in planets:
                        conditions.append({
                            'type': 'planet_in_house',
                            'planet': planet,
                            'house': house
                        })

                elif pattern_name == 'lord_placement':
                    conditions.append({
                        'type': 'lord_placement',
                        'lord_of': match.group(1),
                        'in_house': match.group(2)
                    })

                rule_id = hashlib.md5(
                    f"{chunk.chunk_id}:{original_text[:50]}".encode()
                ).hexdigest()[:12]

                rule = AstrologicalRule(
                    rule_id=rule_id,
                    source_file=chunk.source_file,
                    source_page=chunk.page_start,
                    source_chapter=chunk.chapter,
                    source_verse='',
                    original_text=original_text,
                    rule_type=pattern_name,
                    topic=topic,
                    sub_topic='',
                    conditions=conditions,
                    positive_outcomes=[],
                    negative_outcomes=[],
                    timing_indications=[],
                    confidence=0.4,  # Lower confidence for pattern extraction
                    tradition=tradition,
                    author=author,
                    extraction_model='pattern_v1',
                    extraction_prompt_version='pattern',
                    needs_review=True
                )

                rules.append(rule)

        return rules

    def process_directory(self, pdf_dir: str, category: str = "",
                         limit: int = None) -> Dict[str, Any]:
        """
        Process all PDFs in a directory
        """
        results = {
            'processed': 0,
            'skipped': 0,
            'failed': 0,
            'total_rules': 0,
            'files': []
        }

        pdf_files = []
        for root, dirs, files in os.walk(pdf_dir):
            for file in files:
                if file.lower().endswith('.pdf'):
                    pdf_files.append(os.path.join(root, file))

        if limit:
            pdf_files = pdf_files[:limit]

        print(f"Found {len(pdf_files)} PDF files to process")

        for pdf_path in pdf_files:
            # Determine author/tradition from path/filename
            file_lower = pdf_path.lower()
            author = "Unknown"
            tradition = "Parashari"

            if 'bv raman' in file_lower or 'b.v. raman' in file_lower:
                author = "B.V. Raman"
            elif 'kn rao' in file_lower or 'k.n. rao' in file_lower:
                author = "K.N. Rao"
            elif 'pvr' in file_lower or 'narasimha' in file_lower:
                author = "PVR Narasimha Rao"
            elif 'parasara' in file_lower or 'bphs' in file_lower:
                author = "Maharishi Parasara"
                tradition = "Parashari"
            elif 'jaimini' in file_lower:
                author = "Maharishi Jaimini"
                tradition = "Jaimini"
            elif 'nadi' in file_lower:
                tradition = "Nadi"

            try:
                rules = self.extract_from_pdf(pdf_path, author, tradition)
                results['processed'] += 1
                results['total_rules'] += len(rules)
                results['files'].append({
                    'file': os.path.basename(pdf_path),
                    'rules': len(rules),
                    'status': 'success'
                })
            except Exception as e:
                results['failed'] += 1
                results['files'].append({
                    'file': os.path.basename(pdf_path),
                    'error': str(e),
                    'status': 'failed'
                })

        # Save final results
        self._save_progress()

        return results


if __name__ == "__main__":
    import sys

    # Test extraction
    extractor = PDFRuleExtractor(
        output_dir="D:/vedicastro/backend/deep_matrix/extracted_knowledge"
    )

    if len(sys.argv) > 1:
        # Process specific file
        results = extractor.extract_from_pdf(sys.argv[1])
        print(f"Extracted {len(results)} rules")
    else:
        # Process classics folder
        results = extractor.process_directory(
            "D:/vedicastro/astropdfdb/Classics books",
            limit=3
        )
        print(json.dumps(results, indent=2))
