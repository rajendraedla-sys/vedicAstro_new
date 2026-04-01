# Knowledge Extraction Pipeline Status

## Overview

The knowledge extraction pipeline processes sources from `astropdfdb/` to extract:
1. Birth chart data from .cht (Kala) and .jhd (Jhora) files
2. Astrological rules from classical PDF texts
3. Training data for Deep Matrix ML models

## Source Catalog (as of 2026-03-24)

| Type | Count |
|------|-------|
| CHT Charts (Kala) | 1,160 |
| JHD Charts (Jhora) | 69 |
| PDF Books | 98 |
| PDF Articles | 88 |
| TXT Documents | 33 |
| **Total** | **1,448** |

### By Category

| Category | Count |
|----------|-------|
| Birth Charts | 1,231 |
| Classical Texts | 57 |
| Articles | 91 |
| Nadi Jyotish | 33 |
| B.V. Raman Works | 3 |
| Jaimini Texts | 4 |
| K.N. Rao Works | 1 |
| Other | 28 |

## Extraction Progress

### Birth Charts
- **JHD Charts**: 69/69 extracted (100%) - High quality
- **CHT Charts**: 0/1,160 extracted (pending - binary format)

### PDF Books/Articles
- **Classics**: 0/57 pending
- **Articles**: 0/91 pending

### Rules Extracted
- Total rules: 0 (extraction pending)
- Target: 20,000+ rules from all sources

## Key Classical Sources

### Priority 1: Foundational Texts
1. BPHS-Santhanam-Vol-1.pdf (482 pages)
2. BPHS-Santhanam-Vol-2.pdf
3. the_brihat_jataka_of_varaha_mihira.pdf
4. Mantreswara_Phaladeepika.pdf
5. JaiminiSutrasCompleteEng.pdf

### Priority 2: Advanced Texts
6. Jataka-Parijata Vol 1-3
7. Kalyana Varmas Saravali.pdf
8. Sarvartha-Chintamani-JN-Bhasin.pdf
9. Uttara-kalamrita-kalidas.pdf

### Priority 3: Nadi & Specialized
10. Deva-keralam.pdf
11. Doctrines of Suka Nadi.pdf
12. Devakeralam-part-2-Chandrakala-nadi.pdf

## Pipeline Components

### 1. SourceCatalog (`source_catalog.py`)
- Tracks all sources and extraction status
- Categories: classics, bv_raman, kn_rao, pvr_narasimha, jaimini, nadi

### 2. ChartParser (`chart_parser.py`)
- CHTParser: Parses Kala software .cht files (UTF-16 LE)
- JHDParser: Parses Jhora .jhd files (ASCII, line-based)
- Extracts: name, date, time, place, coordinates

### 3. PDFRuleExtractor (`pdf_rule_extractor.py`)
- Reads PDFs using PyMuPDF or PyPDF2
- Chunks text intelligently (2500 chars with overlap)
- Pattern-based extraction for key rule types:
  - Conditional: "If X is in Y house..."
  - Placement: "X in Y house gives..."
  - Outcome: "The native will..."
  - Lord placement: "Lord of X in Y..."
  - Yoga: "X Yoga is formed when..."
  - Dasha: "During X Dasha..."
- LLM-enhanced extraction when available

### 4. ExtractionOrchestrator (`extraction_orchestrator.py`)
- Coordinates full pipeline
- Tracks sessions and progress
- Exports rules for training

## Usage

```python
from knowledge_extraction import ExtractionOrchestrator

orchestrator = ExtractionOrchestrator(
    astropdfdb_path="D:/vedicastro/astropdfdb",
    output_base_path="D:/vedicastro/backend/deep_matrix/extracted_knowledge"
)

# Run full extraction
results = orchestrator.run_full_extraction()
```

## Next Steps

1. **CHT Format Research**: Understand Kala binary format for chart extraction
2. **LLM Integration**: Connect to OpenAI for enhanced rule extraction
3. **Rule Validation**: Validate extracted rules against known charts
4. **Training Integration**: Feed validated rules to Deep Matrix models

## Model Performance (Current)

| Domain | CV R² | Test R² | Top Feature |
|--------|-------|---------|-------------|
| Career | 0.91 | 0.91 | house_10_lord_strength (12.2%) |
| Health | 0.89 | 0.90 | Jupiter_nakshatra_element (22.6%) |
| Wealth | 0.87 | 0.88 | house_2_lord_strength (9.2%) |
| Spiritual | 0.85 | 0.83 | yoga_hamsa (13.6%) |
| Marriage | 0.10 | 0.06 | (needs real outcome data) |

## Files

- `extracted_knowledge/source_catalog.json` - Source tracking
- `extracted_knowledge/jhd_charts.json` - Extracted JHD charts
- `extracted_knowledge/rules/all_rules.json` - Extracted rules
- `extracted_knowledge/training_rules.json` - Training-ready rules
