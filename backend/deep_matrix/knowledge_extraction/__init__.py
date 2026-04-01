"""
Knowledge Extraction Package

Methodical extraction of astrological rules from classical texts.
Processes sources CAREFULLY, line by line, with full provenance tracking.

Components:
- SourceCatalog: Tracks all sources and their extraction status
- ChartParser: Parses .cht (Kala) and .jhd (Jhora) birth chart files
- PDFRuleExtractor: Extracts rules from PDF books/articles
- ExtractionOrchestrator: Coordinates the entire pipeline
"""

from .source_catalog import (
    SourceCatalog,
    SourceType,
    SourceCategory,
    ExtractionStatus,
    SourceMetadata,
    ExtractedRule
)

from .chart_parser import (
    CHTParser,
    JHDParser,
    ChartDataExtractor,
    BirthData,
    PlanetaryPosition
)

from .pdf_rule_extractor import (
    PDFRuleExtractor,
    PDFReader,
    TextChunker,
    AstrologicalRule,
    RuleExtractionPrompts
)

from .extraction_orchestrator import (
    ExtractionOrchestrator,
    ExtractionSession
)

__all__ = [
    # Source catalog
    'SourceCatalog',
    'SourceType',
    'SourceCategory',
    'ExtractionStatus',
    'SourceMetadata',
    'ExtractedRule',

    # Chart parser
    'CHTParser',
    'JHDParser',
    'ChartDataExtractor',
    'BirthData',
    'PlanetaryPosition',

    # PDF extractor
    'PDFRuleExtractor',
    'PDFReader',
    'TextChunker',
    'AstrologicalRule',
    'RuleExtractionPrompts',

    # Orchestrator
    'ExtractionOrchestrator',
    'ExtractionSession',
]
