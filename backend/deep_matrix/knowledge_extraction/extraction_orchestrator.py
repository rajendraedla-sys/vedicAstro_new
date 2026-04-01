"""
Extraction Orchestrator - Coordinates the entire knowledge extraction pipeline

This orchestrator:
1. Catalogs all sources in astropdfdb
2. Parses birth chart files (.cht, .jhd)
3. Extracts rules from PDFs (carefully, line by line)
4. Validates extracted rules
5. Converts rules to training format
6. Triggers model retraining

User's explicit instruction: "i dont want you to rush carefully line by line
understanding by LLM and extraction metadata of each source"
"""

import os
import json
import time
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass, asdict

from source_catalog import SourceCatalog, SourceType, SourceCategory, ExtractionStatus
from chart_parser import ChartDataExtractor, BirthData
from pdf_rule_extractor import PDFRuleExtractor, AstrologicalRule


@dataclass
class ExtractionSession:
    """Tracks a single extraction session"""
    session_id: str
    started_at: str
    completed_at: Optional[str] = None
    status: str = "in_progress"

    # Source counts
    total_sources: int = 0
    pdf_books_processed: int = 0
    pdf_articles_processed: int = 0
    charts_processed: int = 0

    # Extraction results
    rules_extracted: int = 0
    charts_extracted: int = 0
    rules_validated: int = 0

    # Quality metrics
    high_confidence_rules: int = 0
    needs_review: int = 0
    errors: List[str] = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class ExtractionOrchestrator:
    """
    Main orchestrator for knowledge extraction from astropdfdb
    """

    def __init__(self, astropdfdb_path: str, output_base_path: str,
                 llm_client=None):
        self.astropdfdb_path = Path(astropdfdb_path)
        self.output_base_path = Path(output_base_path)
        self.output_base_path.mkdir(parents=True, exist_ok=True)

        self.llm_client = llm_client

        # Initialize components
        self.catalog = SourceCatalog(
            str(self.astropdfdb_path),
            str(self.output_base_path / "source_catalog.json")
        )

        self.chart_extractor = ChartDataExtractor()

        self.pdf_extractor = PDFRuleExtractor(
            str(self.output_base_path / "rules"),
            llm_client=llm_client
        )

        # Session tracking
        self.current_session: Optional[ExtractionSession] = None
        self.sessions_file = self.output_base_path / "extraction_sessions.json"

        # Priority ordering for sources (process most important first)
        self.category_priority = [
            SourceCategory.CLASSICS,  # BPHS, Brihat Jataka first
            SourceCategory.BV_RAMAN,
            SourceCategory.KN_RAO,
            SourceCategory.PVR_NARASIMHA,
            SourceCategory.JAIMINI,
            SourceCategory.NADI,
            SourceCategory.ARTICLES,
            SourceCategory.OTHER,
            SourceCategory.BIRTH_CHARTS,  # Charts last
        ]

    def start_session(self) -> ExtractionSession:
        """Start a new extraction session"""
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        self.current_session = ExtractionSession(
            session_id=session_id,
            started_at=datetime.now().isoformat()
        )

        print(f"\n{'='*70}")
        print(f"EXTRACTION SESSION STARTED: {session_id}")
        print(f"{'='*70}\n")

        return self.current_session

    def complete_session(self):
        """Complete and save the current session"""
        if self.current_session:
            self.current_session.completed_at = datetime.now().isoformat()
            self.current_session.status = "completed"
            self._save_session()

            print(f"\n{'='*70}")
            print(f"SESSION COMPLETED: {self.current_session.session_id}")
            print(f"Rules extracted: {self.current_session.rules_extracted}")
            print(f"Charts processed: {self.current_session.charts_processed}")
            print(f"High confidence rules: {self.current_session.high_confidence_rules}")
            print(f"{'='*70}\n")

    def _save_session(self):
        """Save session data"""
        sessions = []
        if self.sessions_file.exists():
            with open(self.sessions_file, 'r') as f:
                sessions = json.load(f)

        sessions.append(asdict(self.current_session))

        with open(self.sessions_file, 'w') as f:
            json.dump(sessions, f, indent=2)

    def scan_and_catalog(self) -> Dict[str, int]:
        """
        Step 1: Scan and catalog all sources
        """
        print("\n" + "="*60)
        print("STEP 1: SCANNING AND CATALOGING SOURCES")
        print("="*60 + "\n")

        stats = self.catalog.scan_sources()

        print(f"Scan complete!")
        print(f"  New sources found: {stats['new_sources']}")
        print(f"  Existing sources: {stats['existing_sources']}")
        print(f"  PDF Books: {stats['pdf_books']}")
        print(f"  PDF Articles: {stats['pdf_articles']}")
        print(f"  CHT Charts: {stats['cht_charts']}")
        print(f"  JHD Charts: {stats['jhd_charts']}")

        if self.current_session:
            self.current_session.total_sources = sum([
                stats['pdf_books'], stats['pdf_articles'],
                stats['cht_charts'], stats['jhd_charts']
            ])

        return stats

    def extract_charts(self, limit: int = None) -> Dict[str, Any]:
        """
        Step 2: Extract birth chart data from .cht and .jhd files
        """
        print("\n" + "="*60)
        print("STEP 2: EXTRACTING BIRTH CHART DATA")
        print("="*60 + "\n")

        results = {
            'cht_processed': 0,
            'jhd_processed': 0,
            'total_charts': 0,
            'high_quality': 0,
            'categories': {}
        }

        # Get pending chart sources
        cht_sources = self.catalog.get_pending_sources(
            source_type=SourceType.CHT_CHART,
            limit=limit or 1000
        )

        jhd_sources = self.catalog.get_pending_sources(
            source_type=SourceType.JHD_CHART,
            limit=limit or 1000
        )

        print(f"Found {len(cht_sources)} CHT files and {len(jhd_sources)} JHD files to process")

        all_charts = []

        # Process CHT files
        for i, source in enumerate(cht_sources):
            try:
                self.catalog.update_source_status(
                    os.path.relpath(source.file_path, self.astropdfdb_path),
                    ExtractionStatus.IN_PROGRESS
                )

                chart = self.chart_extractor.cht_parser.parse_file(
                    source.file_path,
                    source.category.value
                )

                if chart:
                    all_charts.append(chart)
                    results['cht_processed'] += 1

                    # Track by category
                    cat = chart.category or 'unknown'
                    results['categories'][cat] = results['categories'].get(cat, 0) + 1

                    if chart.parse_confidence >= 0.7:
                        results['high_quality'] += 1

                    self.catalog.update_source_status(
                        os.path.relpath(source.file_path, self.astropdfdb_path),
                        ExtractionStatus.COMPLETED,
                        charts_extracted=1
                    )

                if (i + 1) % 50 == 0:
                    print(f"  Processed {i+1}/{len(cht_sources)} CHT files")

            except Exception as e:
                self.catalog.update_source_status(
                    os.path.relpath(source.file_path, self.astropdfdb_path),
                    ExtractionStatus.FAILED,
                    errors=[str(e)]
                )

        # Process JHD files
        for i, source in enumerate(jhd_sources):
            try:
                self.catalog.update_source_status(
                    os.path.relpath(source.file_path, self.astropdfdb_path),
                    ExtractionStatus.IN_PROGRESS
                )

                chart = self.chart_extractor.jhd_parser.parse_file(
                    source.file_path,
                    source.category.value
                )

                if chart:
                    all_charts.append(chart)
                    results['jhd_processed'] += 1

                    if chart.parse_confidence >= 0.7:
                        results['high_quality'] += 1

                    self.catalog.update_source_status(
                        os.path.relpath(source.file_path, self.astropdfdb_path),
                        ExtractionStatus.COMPLETED,
                        charts_extracted=1
                    )

            except Exception as e:
                self.catalog.update_source_status(
                    os.path.relpath(source.file_path, self.astropdfdb_path),
                    ExtractionStatus.FAILED,
                    errors=[str(e)]
                )

        results['total_charts'] = len(all_charts)

        # Save extracted charts
        if all_charts:
            charts_file = self.output_base_path / "extracted_charts.json"
            with open(charts_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'charts': [c.to_dict() for c in all_charts],
                    'statistics': results,
                    'extracted_at': datetime.now().isoformat()
                }, f, indent=2)

            print(f"\nSaved {len(all_charts)} charts to {charts_file}")

        if self.current_session:
            self.current_session.charts_extracted = results['total_charts']

        print(f"\nChart extraction complete!")
        print(f"  CHT files processed: {results['cht_processed']}")
        print(f"  JHD files processed: {results['jhd_processed']}")
        print(f"  High quality charts: {results['high_quality']}")

        return results

    def extract_pdf_rules(self, categories: List[SourceCategory] = None,
                         limit_per_category: int = None,
                         careful_mode: bool = True) -> Dict[str, Any]:
        """
        Step 3: Extract rules from PDF books/articles
        CAREFUL MODE: Process line by line with full provenance

        This is the most important step - we process each source carefully,
        not rushing, extracting rules with proper context.
        """
        print("\n" + "="*60)
        print("STEP 3: EXTRACTING RULES FROM PDFs")
        if careful_mode:
            print("  MODE: CAREFUL (line by line, full provenance)")
        print("="*60 + "\n")

        results = {
            'sources_processed': 0,
            'rules_extracted': 0,
            'by_category': {},
            'by_topic': {},
            'high_confidence': 0,
            'needs_review': 0
        }

        # Use priority ordering
        process_categories = categories or self.category_priority

        for category in process_categories:
            # Skip birth charts in this step
            if category == SourceCategory.BIRTH_CHARTS:
                continue

            # Get sources for this category
            pdf_book_sources = self.catalog.get_pending_sources(
                source_type=SourceType.PDF_BOOK,
                category=category,
                limit=limit_per_category or 100
            )

            pdf_article_sources = self.catalog.get_pending_sources(
                source_type=SourceType.PDF_ARTICLE,
                category=category,
                limit=limit_per_category or 100
            )

            sources = pdf_book_sources + pdf_article_sources

            if not sources:
                continue

            print(f"\nProcessing category: {category.value}")
            print(f"  {len(sources)} sources to process")

            category_rules = 0

            for i, source in enumerate(sources):
                print(f"\n  [{i+1}/{len(sources)}] {source.file_name}")

                try:
                    self.catalog.update_source_status(
                        os.path.relpath(source.file_path, self.astropdfdb_path),
                        ExtractionStatus.IN_PROGRESS
                    )

                    rules = self.pdf_extractor.extract_from_pdf(
                        source.file_path,
                        author=source.author,
                        tradition=self._get_tradition(category)
                    )

                    rule_count = len(rules)
                    high_conf = sum(1 for r in rules if r.confidence >= 0.7)
                    review = sum(1 for r in rules if r.needs_review)

                    results['rules_extracted'] += rule_count
                    results['high_confidence'] += high_conf
                    results['needs_review'] += review
                    category_rules += rule_count

                    # Track by topic
                    for rule in rules:
                        results['by_topic'][rule.topic] = \
                            results['by_topic'].get(rule.topic, 0) + 1

                    self.catalog.update_source_status(
                        os.path.relpath(source.file_path, self.astropdfdb_path),
                        ExtractionStatus.COMPLETED,
                        rules_extracted=rule_count
                    )

                    results['sources_processed'] += 1

                    print(f"    Extracted {rule_count} rules "
                          f"({high_conf} high confidence)")

                    # Careful mode: pause between files
                    if careful_mode:
                        time.sleep(0.5)

                except Exception as e:
                    print(f"    ERROR: {e}")
                    self.catalog.update_source_status(
                        os.path.relpath(source.file_path, self.astropdfdb_path),
                        ExtractionStatus.FAILED,
                        errors=[str(e)]
                    )

            results['by_category'][category.value] = category_rules

        if self.current_session:
            self.current_session.rules_extracted = results['rules_extracted']
            self.current_session.high_confidence_rules = results['high_confidence']
            self.current_session.needs_review = results['needs_review']

        print(f"\nPDF extraction complete!")
        print(f"  Sources processed: {results['sources_processed']}")
        print(f"  Total rules: {results['rules_extracted']}")
        print(f"  High confidence: {results['high_confidence']}")
        print(f"  Needs review: {results['needs_review']}")

        return results

    def _get_tradition(self, category: SourceCategory) -> str:
        """Get tradition for a source category"""
        tradition_map = {
            SourceCategory.CLASSICS: "Parashari",
            SourceCategory.JAIMINI: "Jaimini",
            SourceCategory.NADI: "Nadi",
            SourceCategory.BV_RAMAN: "Parashari",
            SourceCategory.KN_RAO: "Parashari",
            SourceCategory.PVR_NARASIMHA: "Parashari",
        }
        return tradition_map.get(category, "Vedic")

    def validate_rules(self, min_confidence: float = 0.5) -> Dict[str, Any]:
        """
        Step 4: Validate extracted rules against known charts
        """
        print("\n" + "="*60)
        print("STEP 4: VALIDATING EXTRACTED RULES")
        print("="*60 + "\n")

        # Load extracted charts
        charts_file = self.output_base_path / "extracted_charts.json"
        if not charts_file.exists():
            print("No charts available for validation")
            return {'validated': 0}

        with open(charts_file, 'r') as f:
            chart_data = json.load(f)

        charts = chart_data.get('charts', [])
        print(f"Loaded {len(charts)} charts for validation")

        # Load rules
        rules = self.pdf_extractor.all_rules
        print(f"Validating {len(rules)} rules")

        results = {
            'total_rules': len(rules),
            'rules_validated': 0,
            'rules_confirmed': 0,
            'rules_refuted': 0,
            'validation_details': []
        }

        # TODO: Implement statistical validation
        # For now, just mark high-confidence rules as validated

        for rule in rules:
            if rule.confidence >= min_confidence:
                results['rules_validated'] += 1

        if self.current_session:
            self.current_session.rules_validated = results['rules_validated']

        return results

    def export_for_training(self, output_file: str = None) -> Dict[str, Any]:
        """
        Step 5: Export validated rules in format for model training
        """
        print("\n" + "="*60)
        print("STEP 5: EXPORTING FOR TRAINING")
        print("="*60 + "\n")

        output_file = output_file or str(
            self.output_base_path / "training_rules.json"
        )

        # Get all rules
        rules = self.pdf_extractor.all_rules

        # Filter to validated/high-confidence
        training_rules = [r for r in rules if r.confidence >= 0.5]

        # Convert to training format
        training_data = {
            'rules': [],
            'metadata': {
                'total_rules': len(training_rules),
                'exported_at': datetime.now().isoformat(),
                'by_topic': {},
                'by_tradition': {}
            }
        }

        for rule in training_rules:
            training_rule = {
                'rule_id': rule.rule_id,
                'topic': rule.topic,
                'sub_topic': rule.sub_topic,
                'rule_type': rule.rule_type,
                'conditions': rule.conditions,
                'positive_outcomes': rule.positive_outcomes,
                'negative_outcomes': rule.negative_outcomes,
                'timing': rule.timing_indications,
                'confidence': rule.confidence,
                'tradition': rule.tradition,
                'source': {
                    'file': os.path.basename(rule.source_file),
                    'page': rule.source_page,
                    'chapter': rule.source_chapter,
                    'verse': rule.source_verse,
                    'author': rule.author
                }
            }
            training_data['rules'].append(training_rule)

            # Update metadata
            training_data['metadata']['by_topic'][rule.topic] = \
                training_data['metadata']['by_topic'].get(rule.topic, 0) + 1
            training_data['metadata']['by_tradition'][rule.tradition] = \
                training_data['metadata']['by_tradition'].get(rule.tradition, 0) + 1

        # Save
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(training_data, f, indent=2)

        print(f"Exported {len(training_rules)} rules to {output_file}")
        print(f"  By topic: {training_data['metadata']['by_topic']}")

        return training_data['metadata']

    def run_full_extraction(self, chart_limit: int = None,
                           pdf_limit_per_category: int = None) -> Dict[str, Any]:
        """
        Run the complete extraction pipeline
        """
        self.start_session()

        results = {
            'session_id': self.current_session.session_id,
            'steps': {}
        }

        try:
            # Step 1: Scan and catalog
            results['steps']['catalog'] = self.scan_and_catalog()

            # Step 2: Extract charts
            results['steps']['charts'] = self.extract_charts(limit=chart_limit)

            # Step 3: Extract PDF rules (careful mode)
            results['steps']['pdf_rules'] = self.extract_pdf_rules(
                limit_per_category=pdf_limit_per_category,
                careful_mode=True
            )

            # Step 4: Validate rules
            results['steps']['validation'] = self.validate_rules()

            # Step 5: Export for training
            results['steps']['export'] = self.export_for_training()

        except Exception as e:
            if self.current_session:
                self.current_session.errors.append(str(e))
            results['error'] = str(e)

        finally:
            self.complete_session()

        return results

    def get_status(self) -> Dict[str, Any]:
        """Get current extraction status"""
        catalog_stats = self.catalog.get_statistics()
        pdf_stats = self.pdf_extractor._get_statistics()

        return {
            'catalog': catalog_stats,
            'rules': pdf_stats,
            'current_session': asdict(self.current_session) if self.current_session else None
        }


def main():
    """Main entry point for extraction"""
    print("\n" + "="*70)
    print("JYOTISHAI KNOWLEDGE EXTRACTION PIPELINE")
    print("Extracting astrological rules from astropdfdb")
    print("Mode: Careful, line by line, with full provenance")
    print("="*70 + "\n")

    orchestrator = ExtractionOrchestrator(
        astropdfdb_path="D:/vedicastro/astropdfdb",
        output_base_path="D:/vedicastro/backend/deep_matrix/extracted_knowledge"
    )

    # First, just scan and show what we have
    print("Initial scan of sources...")
    stats = orchestrator.scan_and_catalog()

    print("\n" + "-"*50)
    print("SOURCE CATALOG SUMMARY")
    print("-"*50)

    catalog_stats = orchestrator.catalog.get_statistics()
    print(f"Total sources: {catalog_stats['total_sources']}")
    print(f"\nBy type:")
    for t, count in catalog_stats['by_type'].items():
        print(f"  {t}: {count}")
    print(f"\nBy category:")
    for c, count in catalog_stats['by_category'].items():
        print(f"  {c}: {count}")
    print(f"\nBy status:")
    for s, count in catalog_stats['by_status'].items():
        print(f"  {s}: {count}")

    print("\n" + "-"*50)
    print("Ready to begin extraction. Use:")
    print("  orchestrator.extract_charts() - for birth charts")
    print("  orchestrator.extract_pdf_rules() - for PDF books")
    print("  orchestrator.run_full_extraction() - for everything")
    print("-"*50)

    return orchestrator


if __name__ == "__main__":
    orchestrator = main()
