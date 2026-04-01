#!/usr/bin/env python3
"""
Full Knowledge Extraction Pipeline

Processes all classical texts from astropdfdb using LLM astrologer
for intelligent rule verification and training data generation.

Usage:
    python full_extraction.py --classics      # Extract from classical texts
    python full_extraction.py --nadi          # Extract from Nadi texts
    python full_extraction.py --all           # Extract from all sources
    python full_extraction.py --status        # Show extraction status
"""

import argparse
import json
import os
import sys
from datetime import datetime
from typing import List, Dict, Any

# Add paths
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from llm_astrologer import LLMAstrologer, IntelligentExtractor, VerifiedRule
from pdf_rule_extractor import PDFReader
from rule_to_training import RuleToTrainingConverter
from source_catalog import SourceCatalog, SourceCategory


class FullExtractionPipeline:
    """
    Orchestrates full extraction from all sources
    """

    def __init__(self, astropdfdb_path: str, output_path: str,
                 llm_url: str = "http://192.168.0.217:8080"):
        self.astropdfdb_path = astropdfdb_path
        self.output_path = output_path
        self.llm_url = llm_url

        os.makedirs(output_path, exist_ok=True)

        # Initialize components
        self.catalog = SourceCatalog(astropdfdb_path,
                                     f"{output_path}/source_catalog.json")
        self.extractor = IntelligentExtractor(llm_url, output_path)
        self.converter = RuleToTrainingConverter()

        # Track progress
        self.progress_file = f"{output_path}/extraction_progress.json"
        self.progress = self._load_progress()

    def _load_progress(self) -> Dict:
        """Load extraction progress"""
        if os.path.exists(self.progress_file):
            with open(self.progress_file, 'r') as f:
                return json.load(f)
        return {
            'processed_files': [],
            'total_rules': 0,
            'valid_rules': 0,
            'rejected_rules': 0,
            'last_updated': None
        }

    def _save_progress(self):
        """Save extraction progress"""
        self.progress['last_updated'] = datetime.now().isoformat()
        with open(self.progress_file, 'w') as f:
            json.dump(self.progress, f, indent=2)

    def extract_classics(self, page_limit_per_book: int = None):
        """Extract from classical texts (BPHS, Jaimini, etc.)"""
        classics_dir = os.path.join(self.astropdfdb_path, "Classics books")

        # Priority order for classics
        priority_books = [
            "BPHS-Santhanam-Vol-1.pdf",
            "BPHS-Santhanam-Vol-2.pdf",
            "the_brihat_jataka_of_varaha_mihira.pdf",
            "JaiminiSutrasCompleteEng.pdf",
            "Mantreswara_Phaladeepika.pdf",
            "Jataka-Parijata-Vol-1.pdf",
            "Kalyana Varmas Saravali.pdf",
        ]

        return self._extract_from_directory(
            classics_dir, priority_books,
            tradition="Parashari",
            page_limit=page_limit_per_book
        )

    def extract_nadi(self, page_limit_per_book: int = None):
        """Extract from Nadi Jyotish texts"""
        nadi_dir = os.path.join(self.astropdfdb_path, "Nadi jyotish")

        return self._extract_from_directory(
            nadi_dir, [],
            tradition="Nadi",
            page_limit=page_limit_per_book
        )

    def _extract_from_directory(self, directory: str,
                                 priority_files: List[str],
                                 tradition: str,
                                 page_limit: int = None) -> Dict:
        """Extract rules from all PDFs in a directory"""
        results = {
            'files_processed': 0,
            'total_rules': 0,
            'valid_rules': 0,
            'rejected_rules': 0,
            'files': []
        }

        if not os.path.exists(directory):
            print(f"Directory not found: {directory}")
            return results

        # Get PDF files
        pdf_files = [f for f in os.listdir(directory) if f.lower().endswith('.pdf')]

        # Sort by priority
        def sort_key(f):
            if f in priority_files:
                return priority_files.index(f)
            return 999

        pdf_files.sort(key=sort_key)

        print(f"\n{'='*60}")
        print(f"EXTRACTING FROM {os.path.basename(directory)}")
        print(f"Found {len(pdf_files)} PDF files")
        print(f"{'='*60}\n")

        for pdf_file in pdf_files:
            # Skip if already processed
            if pdf_file in self.progress['processed_files']:
                print(f"Skipping {pdf_file} (already processed)")
                continue

            pdf_path = os.path.join(directory, pdf_file)
            print(f"\n{'='*40}")
            print(f"Processing: {pdf_file}")
            print(f"{'='*40}")

            # Determine author
            author = self._get_author(pdf_file)

            try:
                rules = self.extractor.extract_from_pdf(
                    pdf_path,
                    author=author,
                    tradition=tradition,
                    page_limit=page_limit
                )

                valid = [r for r in rules if r.is_valid_rule]
                rejected = [r for r in rules if not r.is_valid_rule]

                file_result = {
                    'file': pdf_file,
                    'total_rules': len(rules),
                    'valid_rules': len(valid),
                    'rejected_rules': len(rejected),
                    'status': 'success'
                }

                results['files_processed'] += 1
                results['total_rules'] += len(rules)
                results['valid_rules'] += len(valid)
                results['rejected_rules'] += len(rejected)
                results['files'].append(file_result)

                # Update progress
                self.progress['processed_files'].append(pdf_file)
                self.progress['total_rules'] += len(rules)
                self.progress['valid_rules'] += len(valid)
                self.progress['rejected_rules'] += len(rejected)
                self._save_progress()

                print(f"  Rules: {len(rules)} total, {len(valid)} valid")

            except Exception as e:
                print(f"  ERROR: {e}")
                results['files'].append({
                    'file': pdf_file,
                    'status': 'error',
                    'error': str(e)
                })

        return results

    def _get_author(self, filename: str) -> str:
        """Determine author from filename"""
        fname = filename.lower()
        if 'bphs' in fname or 'parasara' in fname:
            return "Maharishi Parasara"
        elif 'jaimini' in fname:
            return "Maharishi Jaimini"
        elif 'brihat' in fname or 'varaha' in fname:
            return "Varahamihira"
        elif 'phala' in fname or 'mantreswara' in fname:
            return "Mantreswara"
        elif 'nadi' in fname:
            return "Nadi Tradition"
        elif 'bv raman' in fname or 'b.v. raman' in fname:
            return "B.V. Raman"
        else:
            return "Classical"

    def convert_to_training(self):
        """Convert all verified rules to training format"""
        print("\n" + "="*60)
        print("CONVERTING TO TRAINING FORMAT")
        print("="*60 + "\n")

        # Load all verified rules
        rules_file = f"{self.output_path}/verified_rules.json"
        if not os.path.exists(rules_file):
            print("No verified rules found. Run extraction first.")
            return

        self.converter = RuleToTrainingConverter(rules_file)
        rules = self.converter.load_verified_rules()

        print(f"Loaded {len(rules)} rules")

        # Convert
        training_rules = self.converter.convert_all(rules)
        rag_entries = self.converter.build_rag_knowledge(rules)

        print(f"Created {len(training_rules)} training rules")
        print(f"Created {len(rag_entries)} RAG entries")

        # Export
        result = self.converter.export_for_deep_matrix(self.output_path)

        return result

    def get_status(self) -> Dict:
        """Get current extraction status"""
        return {
            'progress': self.progress,
            'catalog': self.catalog.get_statistics()
        }


def main():
    parser = argparse.ArgumentParser(description="Full Knowledge Extraction")
    parser.add_argument('--classics', action='store_true',
                       help='Extract from classical texts')
    parser.add_argument('--nadi', action='store_true',
                       help='Extract from Nadi texts')
    parser.add_argument('--all', action='store_true',
                       help='Extract from all sources')
    parser.add_argument('--convert', action='store_true',
                       help='Convert to training format')
    parser.add_argument('--status', action='store_true',
                       help='Show extraction status')
    parser.add_argument('--page-limit', type=int, default=50,
                       help='Limit pages per book (default: 50)')

    args = parser.parse_args()

    pipeline = FullExtractionPipeline(
        astropdfdb_path="D:/vedicastro/astropdfdb",
        output_path="D:/vedicastro/backend/deep_matrix/extracted_knowledge"
    )

    if args.status:
        status = pipeline.get_status()
        print("\n" + "="*60)
        print("EXTRACTION STATUS")
        print("="*60)
        print(f"\nProcessed files: {len(status['progress']['processed_files'])}")
        print(f"Total rules: {status['progress']['total_rules']}")
        print(f"Valid rules: {status['progress']['valid_rules']}")
        print(f"Rejected rules: {status['progress']['rejected_rules']}")
        if status['progress']['total_rules'] > 0:
            rate = status['progress']['valid_rules'] / status['progress']['total_rules']
            print(f"Validation rate: {rate:.1%}")
        print(f"\nLast updated: {status['progress']['last_updated']}")
        return

    if args.classics or args.all:
        results = pipeline.extract_classics(page_limit_per_book=args.page_limit)
        print(f"\nClassics extraction: {results['valid_rules']} valid rules")

    if args.nadi or args.all:
        results = pipeline.extract_nadi(page_limit_per_book=args.page_limit)
        print(f"\nNadi extraction: {results['valid_rules']} valid rules")

    if args.convert or args.classics or args.nadi or args.all:
        pipeline.convert_to_training()

    # Show final status
    status = pipeline.get_status()
    print("\n" + "="*60)
    print("FINAL STATUS")
    print("="*60)
    print(f"Total valid rules: {status['progress']['valid_rules']}")
    print(f"Validation rate: {status['progress']['valid_rules']/max(1,status['progress']['total_rules']):.1%}")


if __name__ == "__main__":
    main()
