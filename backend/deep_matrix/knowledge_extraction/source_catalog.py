"""
Source Catalog - Metadata tracking for all astropdfdb sources
Maintains provenance, extraction status, and quality metrics for each source
"""

import json
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Dict, Optional, Any
from enum import Enum
from pathlib import Path


class SourceType(Enum):
    PDF_BOOK = "pdf_book"
    PDF_ARTICLE = "pdf_article"
    CHT_CHART = "cht_chart"  # Kala format
    JHD_CHART = "jhd_chart"  # Jhora format
    TXT_DOCUMENT = "txt_document"


class ExtractionStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    NEEDS_REVIEW = "needs_review"


class SourceCategory(Enum):
    CLASSICS = "classics"  # BPHS, Brihat Jataka, etc.
    BV_RAMAN = "bv_raman"
    KN_RAO = "kn_rao"
    PVR_NARASIMHA = "pvr_narasimha"
    JAIMINI = "jaimini"
    NADI = "nadi"
    ARTICLES = "articles"
    BIRTH_CHARTS = "birth_charts"
    OTHER = "other"


@dataclass
class SourceMetadata:
    """Metadata for a single source file"""
    file_path: str
    file_name: str
    source_type: SourceType
    category: SourceCategory

    # Extraction tracking
    status: ExtractionStatus = ExtractionStatus.PENDING
    extraction_started: Optional[str] = None
    extraction_completed: Optional[str] = None

    # Content metrics
    file_size_bytes: int = 0
    page_count: int = 0
    total_lines: int = 0
    lines_processed: int = 0

    # Quality metrics
    rules_extracted: int = 0
    charts_extracted: int = 0
    confidence_score: float = 0.0

    # Provenance
    author: str = "Unknown"
    publication_year: Optional[int] = None
    tradition: str = "Vedic"  # Vedic, Jaimini, Nadi, etc.

    # Processing notes
    notes: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d['source_type'] = self.source_type.value
        d['category'] = self.category.value
        d['status'] = self.status.value
        return d

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> 'SourceMetadata':
        d['source_type'] = SourceType(d['source_type'])
        d['category'] = SourceCategory(d['category'])
        d['status'] = ExtractionStatus(d['status'])
        return cls(**d)


@dataclass
class ExtractedRule:
    """A single astrological rule extracted from a source"""
    rule_id: str
    source_file: str
    source_page: int
    source_line: int

    # Rule content
    rule_text: str  # Original text from source
    rule_normalized: str  # Standardized format

    # Classification
    topic: str  # career, wealth, health, marriage, spiritual, etc.
    sub_topic: str  # e.g., "10th lord placement" under career

    # Conditions
    conditions: List[Dict[str, Any]] = field(default_factory=list)
    # e.g., [{"planet": "Jupiter", "house": 10, "dignity": "exalted"}]

    # Outcomes
    outcomes: List[str] = field(default_factory=list)
    # e.g., ["career success", "government position"]

    # Quality
    confidence: float = 0.0
    tradition: str = "Vedic"
    classical_reference: str = ""  # e.g., "BPHS 34.5"

    # Validation
    validated: bool = False
    validation_hit_rate: float = 0.0
    validation_sample_size: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SourceCatalog:
    """
    Manages the catalog of all astropdfdb sources and their extraction status
    """

    def __init__(self, astropdfdb_path: str, catalog_file: str = None):
        self.astropdfdb_path = Path(astropdfdb_path)
        self.catalog_file = catalog_file or str(self.astropdfdb_path / "source_catalog.json")
        self.sources: Dict[str, SourceMetadata] = {}
        self.rules: List[ExtractedRule] = []

        # Author/category mappings
        self.author_patterns = {
            "bv raman": SourceCategory.BV_RAMAN,
            "b.v. raman": SourceCategory.BV_RAMAN,
            "b v raman": SourceCategory.BV_RAMAN,
            "kn rao": SourceCategory.KN_RAO,
            "k.n. rao": SourceCategory.KN_RAO,
            "k n rao": SourceCategory.KN_RAO,
            "pvr narasimha": SourceCategory.PVR_NARASIMHA,
            "p.v.r. narasimha": SourceCategory.PVR_NARASIMHA,
            "jaimini": SourceCategory.JAIMINI,
            "nadi": SourceCategory.NADI,
            "bphs": SourceCategory.CLASSICS,
            "brihat": SourceCategory.CLASSICS,
            "parasara": SourceCategory.CLASSICS,
            "hora": SourceCategory.CLASSICS,
        }

        self._load_catalog()

    def _load_catalog(self):
        """Load existing catalog from file"""
        if os.path.exists(self.catalog_file):
            try:
                with open(self.catalog_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for key, value in data.get('sources', {}).items():
                        self.sources[key] = SourceMetadata.from_dict(value)
                    self.rules = [ExtractedRule(**r) for r in data.get('rules', [])]
            except Exception as e:
                print(f"Error loading catalog: {e}")

    def save_catalog(self):
        """Save catalog to file"""
        data = {
            'sources': {k: v.to_dict() for k, v in self.sources.items()},
            'rules': [r.to_dict() for r in self.rules],
            'last_updated': datetime.now().isoformat(),
            'statistics': self.get_statistics()
        }
        os.makedirs(os.path.dirname(self.catalog_file), exist_ok=True)
        with open(self.catalog_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    def scan_sources(self) -> Dict[str, int]:
        """Scan astropdfdb folder and catalog all sources"""
        stats = {
            'pdf_books': 0,
            'pdf_articles': 0,
            'cht_charts': 0,
            'jhd_charts': 0,
            'txt_documents': 0,
            'new_sources': 0,
            'existing_sources': 0
        }

        for root, dirs, files in os.walk(self.astropdfdb_path):
            for file in files:
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, self.astropdfdb_path)

                # Skip catalog files
                if file.endswith('.json') or file.startswith('.'):
                    continue

                # Determine source type
                ext = file.lower().split('.')[-1] if '.' in file else ''

                if ext == 'pdf':
                    if 'articles' in rel_path.lower():
                        source_type = SourceType.PDF_ARTICLE
                        stats['pdf_articles'] += 1
                    else:
                        source_type = SourceType.PDF_BOOK
                        stats['pdf_books'] += 1
                elif ext == 'cht':
                    source_type = SourceType.CHT_CHART
                    stats['cht_charts'] += 1
                elif ext == 'jhd':
                    source_type = SourceType.JHD_CHART
                    stats['jhd_charts'] += 1
                elif ext in ['txt', 'doc', 'docx']:
                    source_type = SourceType.TXT_DOCUMENT
                    stats['txt_documents'] += 1
                else:
                    continue

                # Check if already cataloged
                if rel_path in self.sources:
                    stats['existing_sources'] += 1
                    continue

                # Determine category
                category = self._determine_category(rel_path, file)

                # Create metadata
                metadata = SourceMetadata(
                    file_path=file_path,
                    file_name=file,
                    source_type=source_type,
                    category=category,
                    file_size_bytes=os.path.getsize(file_path),
                    author=self._extract_author(file, rel_path)
                )

                self.sources[rel_path] = metadata
                stats['new_sources'] += 1

        self.save_catalog()
        return stats

    def _determine_category(self, rel_path: str, file_name: str) -> SourceCategory:
        """Determine the category of a source file"""
        path_lower = rel_path.lower()
        name_lower = file_name.lower()

        # Check path patterns
        if 'classic' in path_lower:
            return SourceCategory.CLASSICS
        if 'nadi' in path_lower:
            return SourceCategory.NADI
        if 'article' in path_lower:
            return SourceCategory.ARTICLES
        if 'chart' in path_lower or 'kala' in path_lower or 'jhora' in path_lower:
            return SourceCategory.BIRTH_CHARTS

        # Check author patterns in filename
        for pattern, category in self.author_patterns.items():
            if pattern in name_lower:
                return category

        return SourceCategory.OTHER

    def _extract_author(self, file_name: str, rel_path: str) -> str:
        """Extract author from filename or path"""
        combined = f"{file_name} {rel_path}".lower()

        if 'bv raman' in combined or 'b.v. raman' in combined or 'b v raman' in combined:
            return "B.V. Raman"
        if 'kn rao' in combined or 'k.n. rao' in combined or 'k n rao' in combined:
            return "K.N. Rao"
        if 'pvr' in combined or 'narasimha' in combined:
            return "PVR Narasimha Rao"
        if 'parasara' in combined or 'bphs' in combined:
            return "Maharishi Parasara"
        if 'jaimini' in combined:
            return "Maharishi Jaimini"
        if 'varahamihira' in combined or 'brihat' in combined:
            return "Varahamihira"

        return "Unknown"

    def get_pending_sources(self, source_type: Optional[SourceType] = None,
                           category: Optional[SourceCategory] = None,
                           limit: int = 10) -> List[SourceMetadata]:
        """Get sources pending extraction"""
        pending = []
        for source in self.sources.values():
            if source.status != ExtractionStatus.PENDING:
                continue
            if source_type and source.source_type != source_type:
                continue
            if category and source.category != category:
                continue
            pending.append(source)
            if len(pending) >= limit:
                break
        return pending

    def update_source_status(self, rel_path: str, status: ExtractionStatus,
                            rules_extracted: int = 0, charts_extracted: int = 0,
                            notes: List[str] = None, errors: List[str] = None):
        """Update the extraction status of a source"""
        if rel_path not in self.sources:
            return

        source = self.sources[rel_path]
        source.status = status

        if status == ExtractionStatus.IN_PROGRESS:
            source.extraction_started = datetime.now().isoformat()
        elif status in [ExtractionStatus.COMPLETED, ExtractionStatus.FAILED]:
            source.extraction_completed = datetime.now().isoformat()

        source.rules_extracted = rules_extracted
        source.charts_extracted = charts_extracted

        if notes:
            source.notes.extend(notes)
        if errors:
            source.errors.extend(errors)

        self.save_catalog()

    def add_rules(self, rules: List[ExtractedRule]):
        """Add extracted rules to the catalog"""
        self.rules.extend(rules)
        self.save_catalog()

    def get_rules_by_topic(self, topic: str) -> List[ExtractedRule]:
        """Get all rules for a specific topic"""
        return [r for r in self.rules if r.topic.lower() == topic.lower()]

    def get_statistics(self) -> Dict[str, Any]:
        """Get extraction statistics"""
        stats = {
            'total_sources': len(self.sources),
            'by_type': {},
            'by_category': {},
            'by_status': {},
            'total_rules': len(self.rules),
            'rules_by_topic': {},
            'rules_by_tradition': {},
            'validated_rules': sum(1 for r in self.rules if r.validated),
        }

        for source in self.sources.values():
            # By type
            type_key = source.source_type.value
            stats['by_type'][type_key] = stats['by_type'].get(type_key, 0) + 1

            # By category
            cat_key = source.category.value
            stats['by_category'][cat_key] = stats['by_category'].get(cat_key, 0) + 1

            # By status
            status_key = source.status.value
            stats['by_status'][status_key] = stats['by_status'].get(status_key, 0) + 1

        for rule in self.rules:
            # By topic
            stats['rules_by_topic'][rule.topic] = stats['rules_by_topic'].get(rule.topic, 0) + 1

            # By tradition
            stats['rules_by_tradition'][rule.tradition] = stats['rules_by_tradition'].get(rule.tradition, 0) + 1

        return stats

    def export_rules_for_training(self, output_file: str, topics: List[str] = None):
        """Export rules in format suitable for training"""
        rules_to_export = self.rules
        if topics:
            rules_to_export = [r for r in self.rules if r.topic in topics]

        export_data = {
            'rules': [r.to_dict() for r in rules_to_export],
            'metadata': {
                'exported_at': datetime.now().isoformat(),
                'total_rules': len(rules_to_export),
                'topics': list(set(r.topic for r in rules_to_export)),
                'sources': list(set(r.source_file for r in rules_to_export))
            }
        }

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2)

        return len(rules_to_export)


if __name__ == "__main__":
    # Test the catalog
    catalog = SourceCatalog("D:/vedicastro/astropdfdb")
    stats = catalog.scan_sources()
    print(f"Scan results: {json.dumps(stats, indent=2)}")
    print(f"\nOverall statistics: {json.dumps(catalog.get_statistics(), indent=2)}")
