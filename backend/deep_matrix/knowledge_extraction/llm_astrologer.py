"""
LLM Astrologer - Intelligent rule analysis using local LLM

This module uses a local LLM to analyze astrological texts like a human astrologer:
1. Reads content carefully with deep understanding
2. Verifies rules against classical principles
3. Extracts structured conditions and outcomes
4. Rates confidence based on validity
5. Rejects invalid or misinterpreted rules

NOT blind importing - the LLM acts as an expert astrologer verifying each rule.
"""

import json
import requests
import hashlib
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import time
import re


@dataclass
class VerifiedRule:
    """A rule that has been verified by the LLM astrologer"""
    # Required fields first
    rule_id: str
    source_file: str
    source_page: int
    source_chapter: str
    source_verse: str
    original_text: str
    is_valid_rule: bool
    rule_type: str
    topic: str
    sub_topic: str
    classical_validity: float
    interpretation_confidence: float
    needs_human_review: bool

    # Optional fields with defaults
    conditions: List[Dict[str, Any]] = field(default_factory=list)
    positive_outcomes: List[str] = field(default_factory=list)
    negative_outcomes: List[str] = field(default_factory=list)
    timing_factors: List[str] = field(default_factory=list)
    review_reason: str = ""
    tradition: str = "Parashari"
    author: str = ""
    llm_analysis: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class LLMAstrologer:
    """
    An LLM-powered astrologer that analyzes and verifies rules
    """

    def __init__(self, base_url: str = "http://192.168.0.217:8080",
                 model: str = None):
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.session = requests.Session()

        # Classical knowledge for verification
        self.classical_principles = self._load_classical_principles()

        # Track analysis
        self.rules_analyzed = 0
        self.rules_validated = 0
        self.rules_rejected = 0

    def _load_classical_principles(self) -> Dict[str, List[str]]:
        """Load core classical principles for verification"""
        return {
            "house_significations": {
                1: ["self", "body", "personality", "health", "appearance"],
                2: ["wealth", "family", "speech", "food", "right eye"],
                3: ["siblings", "courage", "communication", "short travel"],
                4: ["mother", "home", "happiness", "vehicles", "education"],
                5: ["children", "intelligence", "romance", "creativity", "purva punya"],
                6: ["enemies", "disease", "debt", "service", "competition"],
                7: ["spouse", "marriage", "partnership", "business", "foreign travel"],
                8: ["longevity", "transformation", "occult", "inheritance", "secrets"],
                9: ["father", "guru", "dharma", "fortune", "higher learning", "pilgrimage"],
                10: ["career", "status", "karma", "government", "authority"],
                11: ["gains", "friends", "aspirations", "elder siblings", "income"],
                12: ["loss", "moksha", "foreign lands", "expenses", "sleep", "liberation"]
            },
            "planet_karakas": {
                "Sun": ["soul", "father", "authority", "government", "health"],
                "Moon": ["mind", "mother", "emotions", "public", "liquids"],
                "Mars": ["energy", "siblings", "property", "courage", "blood"],
                "Mercury": ["intellect", "speech", "business", "education", "skin"],
                "Jupiter": ["wisdom", "children", "guru", "fortune", "expansion"],
                "Venus": ["love", "spouse", "beauty", "arts", "luxury"],
                "Saturn": ["karma", "longevity", "delays", "servants", "discipline"],
                "Rahu": ["illusion", "foreign", "obsession", "unconventional"],
                "Ketu": ["spirituality", "detachment", "past life", "moksha"]
            },
            "valid_yogas": [
                "Hamsa", "Malavya", "Ruchaka", "Bhadra", "Sasa",  # Pancha Mahapurusha
                "Gajakesari", "Budhaditya", "Lakshmi", "Dhana", "Raja",
                "Kemadruma", "Daridra", "Viparita Raja", "Neecha Bhanga"
            ]
        }

    def _call_llm(self, messages: List[Dict], temperature: float = 0.1,
                  max_tokens: int = 2000) -> Optional[str]:
        """Call the local LLM"""
        try:
            response = self.session.post(
                f"{self.base_url}/v1/chat/completions",
                json={
                    "model": self.model or "qwen2.5-coder-32b-instruct-q3_k_m.gguf",
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "stream": False
                },
                timeout=120
            )
            response.raise_for_status()
            data = response.json()
            return data['choices'][0]['message']['content']
        except Exception as e:
            print(f"LLM call error: {e}")
            return None

    def analyze_text_chunk(self, text: str, source_info: Dict) -> List[VerifiedRule]:
        """
        Analyze a chunk of text like a human astrologer
        Extract and verify all astrological rules found
        """
        self.rules_analyzed += 1

        # Step 1: Ask LLM to identify potential rules in the text
        rules_found = self._identify_rules(text, source_info)

        if not rules_found:
            return []

        # Step 2: Verify and structure each rule
        verified_rules = []
        for rule_text in rules_found:
            verified = self._verify_and_structure_rule(rule_text, source_info)
            if verified:
                if verified.is_valid_rule:
                    self.rules_validated += 1
                else:
                    self.rules_rejected += 1
                verified_rules.append(verified)

        return verified_rules

    def _identify_rules(self, text: str, source_info: Dict) -> List[str]:
        """Ask LLM to identify astrological rules in text"""

        system_prompt = """You are an expert Vedic astrologer analyzing classical texts.
Your task is to identify ACTUAL astrological rules or principles in the given text.

A valid astrological rule typically includes:
- Planetary positions (planet in house/sign)
- Aspects or conjunctions
- House lord placements
- Yoga formations
- Dasha effects
- Resulting predictions or effects

NOT rules:
- General descriptions without predictive value
- Historical narratives
- Calculation instructions only
- Table of contents or chapter titles

For each rule found, extract the EXACT text that states the rule.
Return as JSON array of strings, each string being one rule's text.
If no valid rules found, return empty array []."""

        user_prompt = f"""Analyze this text from {source_info.get('source', 'classical text')}
(Page {source_info.get('page', '?')}, {source_info.get('chapter', 'Unknown chapter')}):

---
{text}
---

Identify all astrological rules. Return JSON array of rule texts."""

        response = self._call_llm([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ])

        if not response:
            return []

        # Parse JSON response
        try:
            # Find JSON array in response
            json_match = re.search(r'\[[\s\S]*?\]', response)
            if json_match:
                rules = json.loads(json_match.group())
                return [r for r in rules if isinstance(r, str) and len(r) > 20]
        except json.JSONDecodeError:
            pass

        return []

    def _verify_and_structure_rule(self, rule_text: str,
                                   source_info: Dict) -> Optional[VerifiedRule]:
        """Verify a rule and extract structured information"""

        system_prompt = """You are an expert Vedic astrologer verifying and structuring astrological rules.

For each rule, you must:
1. VERIFY: Is this a valid classical astrological principle?
   - Check against Parashari/Jaimini principles
   - Verify planet/house significations are correct
   - Check if the logic follows classical reasoning

2. CLASSIFY: What type of rule is this?
   - house_effect: Effects of planets in houses
   - yoga: Yoga formations and effects
   - dasha: Dasha/Antardasha effects
   - transit: Transit effects
   - aspect: Aspect effects
   - dignity: Exaltation/debilitation effects
   - house_lord: House lord placement effects

3. EXTRACT: Structure the rule
   - Conditions (what planetary configurations)
   - Outcomes (what results - positive/negative)
   - Timing (when effects manifest)

4. RATE: How confident are you?
   - classical_validity: 0-1 (alignment with classical principles)
   - interpretation_confidence: 0-1 (your understanding confidence)

Return as JSON object with these fields:
{
  "is_valid_rule": true/false,
  "rejection_reason": "if not valid, why",
  "rule_type": "house_effect/yoga/dasha/etc",
  "topic": "career/wealth/health/marriage/spiritual/longevity/general",
  "sub_topic": "specific area",
  "conditions": [
    {"type": "planet_in_house", "planet": "Jupiter", "house": 10},
    {"type": "aspect", "from": "Saturn", "to": "Jupiter"},
    {"type": "dignity", "planet": "Venus", "state": "exalted"}
  ],
  "positive_outcomes": ["career success", "..."],
  "negative_outcomes": ["..."],
  "timing_factors": ["during Jupiter dasha", "after age 30"],
  "classical_validity": 0.85,
  "interpretation_confidence": 0.9,
  "needs_human_review": false,
  "review_reason": "",
  "tradition": "Parashari",
  "analysis": "Brief explanation of the rule's meaning"
}"""

        user_prompt = f"""Verify and structure this astrological rule:

SOURCE: {source_info.get('source', 'Classical text')}
PAGE: {source_info.get('page', '?')}
CHAPTER: {source_info.get('chapter', '')}

RULE TEXT:
"{rule_text}"

Analyze as an expert astrologer. Be strict - reject if not a valid principle."""

        response = self._call_llm([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ], temperature=0.1, max_tokens=1500)

        if not response:
            return None

        # Parse response
        try:
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                data = json.loads(json_match.group())
            else:
                return None
        except json.JSONDecodeError:
            return None

        # Create VerifiedRule
        rule_id = hashlib.md5(f"{source_info.get('source', '')}:{rule_text[:50]}".encode()).hexdigest()[:12]

        return VerifiedRule(
            rule_id=rule_id,
            source_file=source_info.get('source', ''),
            source_page=source_info.get('page', 0),
            source_chapter=source_info.get('chapter', ''),
            source_verse=source_info.get('verse', ''),
            original_text=rule_text,
            is_valid_rule=data.get('is_valid_rule', False),
            rule_type=data.get('rule_type', 'unknown'),
            topic=data.get('topic', 'general'),
            sub_topic=data.get('sub_topic', ''),
            conditions=data.get('conditions', []),
            positive_outcomes=data.get('positive_outcomes', []),
            negative_outcomes=data.get('negative_outcomes', []),
            timing_factors=data.get('timing_factors', []),
            classical_validity=data.get('classical_validity', 0.5),
            interpretation_confidence=data.get('interpretation_confidence', 0.5),
            needs_human_review=data.get('needs_human_review', True),
            review_reason=data.get('review_reason', '') or data.get('rejection_reason', ''),
            tradition=data.get('tradition', 'Parashari'),
            author=source_info.get('author', ''),
            llm_analysis=data.get('analysis', '')
        )

    def verify_against_chart(self, rule: VerifiedRule,
                            chart_data: Dict) -> Tuple[bool, float, str]:
        """
        Verify a rule against actual chart data
        Returns: (applies, hit_rate, explanation)
        """
        system_prompt = """You are an expert Vedic astrologer verifying rules against actual birth charts.

Given a rule and chart data, determine:
1. Does this rule's conditions apply to this chart?
2. If yes, does the predicted outcome match reality (if known)?

Be precise in checking:
- Planet positions match conditions
- Aspects are actually formed
- House lords are correctly identified
- Yoga conditions are met"""

        user_prompt = f"""RULE:
{json.dumps(rule.to_dict(), indent=2)}

CHART DATA:
{json.dumps(chart_data, indent=2)}

Does this rule apply to this chart? Explain your reasoning.
Return JSON: {{"applies": true/false, "confidence": 0.0-1.0, "explanation": "..."}}"""

        response = self._call_llm([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ])

        if not response:
            return False, 0.0, "LLM error"

        try:
            json_match = re.search(r'\{[\s\S]*?\}', response)
            if json_match:
                data = json.loads(json_match.group())
                return (
                    data.get('applies', False),
                    data.get('confidence', 0.5),
                    data.get('explanation', '')
                )
        except:
            pass

        return False, 0.0, "Parse error"

    def build_rag_entry(self, rule: VerifiedRule) -> Dict[str, Any]:
        """Convert a verified rule into a RAG knowledge entry"""
        if not rule.is_valid_rule:
            return None

        # Create searchable text
        search_text = f"{rule.topic} {rule.sub_topic} "
        search_text += " ".join(str(c) for c in rule.conditions)
        search_text += " " + " ".join(rule.positive_outcomes + rule.negative_outcomes)

        return {
            "id": rule.rule_id,
            "type": "astrological_rule",
            "topic": rule.topic,
            "sub_topic": rule.sub_topic,
            "rule_type": rule.rule_type,
            "search_text": search_text,
            "content": {
                "original_text": rule.original_text,
                "conditions": rule.conditions,
                "positive_outcomes": rule.positive_outcomes,
                "negative_outcomes": rule.negative_outcomes,
                "timing": rule.timing_factors
            },
            "metadata": {
                "source": rule.source_file,
                "page": rule.source_page,
                "chapter": rule.source_chapter,
                "tradition": rule.tradition,
                "validity_score": rule.classical_validity,
                "confidence": rule.interpretation_confidence
            }
        }

    def get_statistics(self) -> Dict[str, Any]:
        """Get analysis statistics"""
        return {
            "rules_analyzed": self.rules_analyzed,
            "rules_validated": self.rules_validated,
            "rules_rejected": self.rules_rejected,
            "validation_rate": self.rules_validated / max(1, self.rules_analyzed)
        }


class IntelligentExtractor:
    """
    Coordinates intelligent extraction using LLM astrologer
    """

    def __init__(self, llm_base_url: str = "http://192.168.0.217:8080",
                 output_dir: str = "extracted_knowledge"):
        self.astrologer = LLMAstrologer(base_url=llm_base_url)
        self.output_dir = output_dir

        # Import PDF reader
        import sys
        import os
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from pdf_rule_extractor import PDFReader, TextChunker

        self.pdf_reader = PDFReader
        self.chunker = TextChunker(chunk_size=2000, overlap=150)

        self.all_rules: List[VerifiedRule] = []
        self.rag_entries: List[Dict] = []

    def extract_from_pdf(self, pdf_path: str, author: str = "",
                        tradition: str = "Parashari",
                        page_limit: int = None) -> List[VerifiedRule]:
        """Extract and verify rules from a PDF"""
        import os

        print(f"\n{'='*60}")
        print(f"INTELLIGENT EXTRACTION: {os.path.basename(pdf_path)}")
        print(f"Author: {author}, Tradition: {tradition}")
        print(f"Using LLM for human-like verification")
        print(f"{'='*60}\n")

        # Read PDF
        pages = self.pdf_reader.read_pdf(pdf_path)
        if page_limit:
            pages = pages[:page_limit]

        print(f"Processing {len(pages)} pages...")

        # Create chunks
        chunks = self.chunker.chunk_pages(pages, pdf_path)
        print(f"Created {len(chunks)} chunks")

        all_verified = []

        for i, chunk in enumerate(chunks):
            print(f"\nChunk {i+1}/{len(chunks)} (pages {chunk.page_start}-{chunk.page_end})")

            source_info = {
                'source': pdf_path,
                'page': chunk.page_start,
                'chapter': chunk.chapter,
                'author': author,
                'tradition': tradition
            }

            # Analyze with LLM astrologer
            verified_rules = self.astrologer.analyze_text_chunk(
                chunk.text, source_info
            )

            valid_count = sum(1 for r in verified_rules if r.is_valid_rule)
            print(f"  Found {len(verified_rules)} potential rules, {valid_count} validated")

            for rule in verified_rules:
                if rule.is_valid_rule:
                    self.all_rules.append(rule)
                    rag_entry = self.astrologer.build_rag_entry(rule)
                    if rag_entry:
                        self.rag_entries.append(rag_entry)

            all_verified.extend(verified_rules)

            # Brief pause to avoid overwhelming LLM
            time.sleep(0.5)

        # Save results
        self._save_results(pdf_path)

        stats = self.astrologer.get_statistics()
        print(f"\n{'='*60}")
        print(f"EXTRACTION COMPLETE")
        print(f"Rules analyzed: {stats['rules_analyzed']}")
        print(f"Rules validated: {stats['rules_validated']}")
        print(f"Rules rejected: {stats['rules_rejected']}")
        print(f"Validation rate: {stats['validation_rate']:.1%}")
        print(f"{'='*60}\n")

        return all_verified

    def _save_results(self, source_pdf: str):
        """Save extraction results"""
        import os

        os.makedirs(self.output_dir, exist_ok=True)

        # Save verified rules
        rules_file = os.path.join(self.output_dir, "verified_rules.json")
        with open(rules_file, 'w', encoding='utf-8') as f:
            json.dump({
                'rules': [r.to_dict() for r in self.all_rules],
                'count': len(self.all_rules),
                'statistics': self.astrologer.get_statistics(),
                'last_updated': datetime.now().isoformat()
            }, f, indent=2)

        # Save RAG entries
        rag_file = os.path.join(self.output_dir, "rag_knowledge.json")
        with open(rag_file, 'w', encoding='utf-8') as f:
            json.dump({
                'entries': self.rag_entries,
                'count': len(self.rag_entries),
                'last_updated': datetime.now().isoformat()
            }, f, indent=2)

        print(f"Saved {len(self.all_rules)} rules to {rules_file}")
        print(f"Saved {len(self.rag_entries)} RAG entries to {rag_file}")


def test_llm_connection():
    """Test connection to local LLM"""
    astrologer = LLMAstrologer()

    # Test with a simple rule
    test_text = """
    If Jupiter is placed in the 10th house in a benefic sign,
    the native will attain high position in career and enjoy
    success in government or administrative roles.
    """

    print("Testing LLM astrologer with sample rule...")
    rules = astrologer.analyze_text_chunk(test_text, {
        'source': 'test',
        'page': 1,
        'chapter': 'Test'
    })

    if rules:
        print(f"\nFound {len(rules)} rules:")
        for r in rules:
            print(f"  Valid: {r.is_valid_rule}")
            print(f"  Type: {r.rule_type}")
            print(f"  Topic: {r.topic}")
            print(f"  Conditions: {r.conditions}")
            print(f"  Validity: {r.classical_validity}")
            print(f"  Analysis: {r.llm_analysis}")
    else:
        print("No rules extracted - check LLM connection")

    return rules


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_llm_connection()
    else:
        # Run extraction on BPHS
        extractor = IntelligentExtractor(
            output_dir="D:/vedicastro/backend/deep_matrix/extracted_knowledge"
        )
        extractor.extract_from_pdf(
            "D:/vedicastro/astropdfdb/Classics books/BPHS-Santhanam-Vol-1.pdf",
            author="Maharishi Parasara",
            tradition="Parashari",
            page_limit=10  # Start with first 10 pages for testing
        )
