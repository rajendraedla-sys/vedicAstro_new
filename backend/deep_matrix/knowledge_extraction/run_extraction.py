#!/usr/bin/env python3
"""
Run Knowledge Extraction Pipeline

This script runs the careful, methodical extraction of astrological rules
from classical texts in astropdfdb.

Usage:
    python run_extraction.py --mode scan     # Just scan and catalog sources
    python run_extraction.py --mode charts   # Extract birth charts
    python run_extraction.py --mode rules    # Extract rules from PDFs
    python run_extraction.py --mode full     # Full extraction
    python run_extraction.py --mode status   # Show current status
"""

import argparse
import json
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from knowledge_extraction.source_catalog import SourceCatalog, SourceCategory
from knowledge_extraction.chart_parser import ChartDataExtractor
from knowledge_extraction.pdf_rule_extractor import PDFRuleExtractor
from knowledge_extraction.extraction_orchestrator import ExtractionOrchestrator


def show_status(astropdfdb_path: str, output_path: str):
    """Show current extraction status"""
    catalog = SourceCatalog(astropdfdb_path, f"{output_path}/source_catalog.json")
    stats = catalog.get_statistics()

    print("\n" + "="*60)
    print("KNOWLEDGE EXTRACTION STATUS")
    print("="*60)

    print(f"\nTotal sources: {stats['total_sources']}")

    print("\nBy Type:")
    for t, c in stats['by_type'].items():
        print(f"  {t}: {c}")

    print("\nBy Category:")
    for cat, c in stats['by_category'].items():
        print(f"  {cat}: {c}")

    print("\nBy Status:")
    for s, c in stats['by_status'].items():
        print(f"  {s}: {c}")

    print(f"\nTotal Rules Extracted: {stats['total_rules']}")
    if stats['rules_by_topic']:
        print("\nRules by Topic:")
        for topic, c in stats['rules_by_topic'].items():
            print(f"  {topic}: {c}")

    print("\n" + "="*60)


def scan_sources(astropdfdb_path: str, output_path: str):
    """Scan and catalog all sources"""
    print("\n" + "="*60)
    print("SCANNING SOURCES")
    print("="*60 + "\n")

    catalog = SourceCatalog(astropdfdb_path, f"{output_path}/source_catalog.json")
    stats = catalog.scan_sources()

    print(f"New sources found: {stats['new_sources']}")
    print(f"Existing sources: {stats['existing_sources']}")
    print(f"PDF Books: {stats['pdf_books']}")
    print(f"PDF Articles: {stats['pdf_articles']}")
    print(f"CHT Charts: {stats['cht_charts']}")
    print(f"JHD Charts: {stats['jhd_charts']}")


def extract_charts(astropdfdb_path: str, output_path: str):
    """Extract birth charts from .cht and .jhd files"""
    print("\n" + "="*60)
    print("EXTRACTING BIRTH CHARTS")
    print("="*60 + "\n")

    extractor = ChartDataExtractor()

    # Extract JHD files
    jhd_dir = os.path.join(astropdfdb_path, "Birth-detail-collections/Database jhora")
    if os.path.exists(jhd_dir):
        jhd_files = [os.path.join(jhd_dir, f) for f in os.listdir(jhd_dir) if f.endswith('.jhd')]
        print(f"Processing {len(jhd_files)} JHD files...")

        charts = []
        success = 0
        for f in jhd_files:
            try:
                chart = extractor.jhd_parser.parse_file(f)
                if chart and chart.parse_confidence >= 0.5:
                    charts.append(chart.to_dict())
                    success += 1
            except Exception as e:
                print(f"  Error: {f}: {e}")

        # Save
        os.makedirs(output_path, exist_ok=True)
        output_file = f"{output_path}/jhd_charts.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                'charts': charts,
                'count': len(charts),
            }, f, indent=2)

        print(f"Extracted {success}/{len(jhd_files)} JHD charts")
        print(f"Saved to: {output_file}")

    # Note about CHT files
    cht_count = sum(1 for root, dirs, files in os.walk(astropdfdb_path)
                    for f in files if f.endswith('.cht'))
    print(f"\nNote: {cht_count} CHT files detected (Kala format)")
    print("CHT extraction requires further format research.")


def extract_rules(astropdfdb_path: str, output_path: str,
                  category: str = None, limit: int = None):
    """Extract rules from PDF books"""
    print("\n" + "="*60)
    print("EXTRACTING RULES FROM PDFs")
    print("Careful mode: line by line extraction")
    print("="*60 + "\n")

    extractor = PDFRuleExtractor(f"{output_path}/rules")

    # Determine category
    if category:
        if category == "classics":
            pdf_dir = os.path.join(astropdfdb_path, "Classics books")
            author = "Classical"
            tradition = "Parashari"
        elif category == "nadi":
            pdf_dir = os.path.join(astropdfdb_path, "Nadi jyotish")
            author = "Nadi"
            tradition = "Nadi"
        else:
            pdf_dir = os.path.join(astropdfdb_path, category)
            author = "Unknown"
            tradition = "Vedic"
    else:
        # Default to classics
        pdf_dir = os.path.join(astropdfdb_path, "Classics books")
        author = "Classical"
        tradition = "Parashari"

    if not os.path.exists(pdf_dir):
        print(f"Directory not found: {pdf_dir}")
        return

    # Get PDF files
    pdf_files = [os.path.join(pdf_dir, f) for f in os.listdir(pdf_dir)
                 if f.lower().endswith('.pdf')]

    if limit:
        pdf_files = pdf_files[:limit]

    print(f"Found {len(pdf_files)} PDF files to process")

    total_rules = 0
    for pdf_file in pdf_files:
        print(f"\nProcessing: {os.path.basename(pdf_file)}")

        # Determine author from filename
        fname = os.path.basename(pdf_file).lower()
        if 'bphs' in fname or 'parasara' in fname:
            file_author = "Maharishi Parasara"
        elif 'jataka' in fname:
            file_author = "Varahamihira"
        elif 'jaimini' in fname:
            file_author = "Maharishi Jaimini"
            tradition = "Jaimini"
        else:
            file_author = author

        try:
            rules = extractor.extract_from_pdf(pdf_file, file_author, tradition)
            total_rules += len(rules)
            print(f"  Extracted {len(rules)} rules")
        except Exception as e:
            print(f"  Error: {e}")

    print(f"\nTotal rules extracted: {total_rules}")
    print(f"Rules saved to: {output_path}/rules/")


def full_extraction(astropdfdb_path: str, output_path: str):
    """Run full extraction pipeline"""
    orchestrator = ExtractionOrchestrator(
        astropdfdb_path=astropdfdb_path,
        output_base_path=output_path
    )

    results = orchestrator.run_full_extraction(
        chart_limit=100,
        pdf_limit_per_category=5
    )

    print("\n" + "="*60)
    print("EXTRACTION COMPLETE")
    print("="*60)
    print(json.dumps(results, indent=2, default=str))


def main():
    parser = argparse.ArgumentParser(description="Knowledge Extraction Pipeline")
    parser.add_argument('--mode', choices=['scan', 'charts', 'rules', 'full', 'status'],
                       default='status', help='Extraction mode')
    parser.add_argument('--astropdfdb', default='D:/vedicastro/astropdfdb',
                       help='Path to astropdfdb folder')
    parser.add_argument('--output', default='D:/vedicastro/backend/deep_matrix/extracted_knowledge',
                       help='Output directory')
    parser.add_argument('--category', help='PDF category to process (for rules mode)')
    parser.add_argument('--limit', type=int, help='Limit number of files to process')

    args = parser.parse_args()

    if args.mode == 'status':
        show_status(args.astropdfdb, args.output)
    elif args.mode == 'scan':
        scan_sources(args.astropdfdb, args.output)
    elif args.mode == 'charts':
        extract_charts(args.astropdfdb, args.output)
    elif args.mode == 'rules':
        extract_rules(args.astropdfdb, args.output, args.category, args.limit)
    elif args.mode == 'full':
        full_extraction(args.astropdfdb, args.output)


if __name__ == "__main__":
    main()
