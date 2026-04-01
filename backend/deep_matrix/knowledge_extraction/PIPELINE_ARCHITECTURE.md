# Intelligent Knowledge Extraction & Training Pipeline

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        ASTROPDFDB SOURCES                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │ BPHS.pdf │  │ Jaimini  │  │  Nadi    │  │ JHD/CHT  │            │
│  │ 482 pages│  │ Sutras   │  │ Texts    │  │ Charts   │            │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘            │
└───────┼─────────────┼─────────────┼─────────────┼───────────────────┘
        │             │             │             │
        ▼             ▼             ▼             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    LLM ASTROLOGER (Qwen 32B)                        │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  1. READ: Parse PDFs page by page                           │   │
│  │  2. IDENTIFY: Find astrological rules in text               │   │
│  │  3. VERIFY: Check against classical principles              │   │
│  │  4. STRUCTURE: Extract conditions & outcomes                │   │
│  │  5. RATE: Assign validity & confidence scores               │   │
│  │  6. REJECT: Filter out invalid/unclear rules                │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  Like a human astrologer - NOT blind importing!                     │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     VERIFIED RULES DATABASE                          │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  {                                                           │   │
│  │    "rule_id": "abc123",                                     │   │
│  │    "is_valid_rule": true,                                   │   │
│  │    "classical_validity": 0.95,                              │   │
│  │    "topic": "career",                                       │   │
│  │    "conditions": [                                           │   │
│  │      {"type": "planet_in_house", "planet": "Jupiter",       │   │
│  │       "house": 10}                                          │   │
│  │    ],                                                        │   │
│  │    "positive_outcomes": ["career success", "high position"] │   │
│  │  }                                                           │   │
│  └─────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
┌─────────────────┐  ┌─────────────┐  ┌─────────────────┐
│   ML TRAINING   │  │     RAG     │  │  RULE ENGINE    │
│   (Deep Matrix) │  │  Knowledge  │  │   Validation    │
├─────────────────┤  ├─────────────┤  ├─────────────────┤
│ - Feature       │  │ - Semantic  │  │ - Chi-square    │
│   conditions    │  │   search    │  │   testing       │
│ - Label         │  │ - Context   │  │ - Hit rate      │
│   generation    │  │   retrieval │  │   tracking      │
│ - Model         │  │ - LLM       │  │ - Real chart    │
│   retraining    │  │   prompting │  │   validation    │
└─────────────────┘  └─────────────┘  └─────────────────┘
```

## Pipeline Components

### 1. Source Catalog (`source_catalog.py`)
- Scans astropdfdb folder
- Tracks 1,448 sources with metadata
- Categories: classics, bv_raman, nadi, jaimini, etc.

### 2. Chart Parser (`chart_parser.py`)
- Parses .jhd files (69 charts extracted)
- Parses .cht files (Kala binary format - pending)

### 3. LLM Astrologer (`llm_astrologer.py`)
- Uses local Qwen 32B model
- Two-pass analysis:
  1. **Identify**: Find potential rules in text
  2. **Verify**: Validate and structure each rule
- Rejects invalid rules (low confidence, unclear conditions)

### 4. Rule to Training (`rule_to_training.py`)
- Converts verified rules to ML features
- Generates labeling functions for Deep Matrix
- Builds RAG knowledge entries

## LLM Verification Process

```python
# Step 1: Identify rules in text
rules_found = llm.identify_rules(page_text)
# Returns: ["If Jupiter in 10th...", "Lord of 7th in 5th..."]

# Step 2: Verify each rule
for rule_text in rules_found:
    verified = llm.verify_rule(rule_text)

    if verified.is_valid_rule:
        # Check classical validity
        if verified.classical_validity >= 0.7:
            # High confidence - add to training
            training_rules.append(verified)
        else:
            # Medium confidence - needs review
            review_queue.append(verified)
    else:
        # Rejected - log reason
        rejected.append((rule_text, verified.review_reason))
```

## Quality Metrics

| Metric | Threshold | Purpose |
|--------|-----------|---------|
| `classical_validity` | ≥ 0.7 | Rule aligns with classical principles |
| `interpretation_confidence` | ≥ 0.8 | LLM understands the rule correctly |
| `needs_human_review` | False | Rule is clear enough for automatic use |

## Current Status

### Extracted
- ✅ 69 JHD birth charts (100%)
- ✅ Source catalog (1,448 sources)
- 🔄 BPHS rules extraction (in progress)

### Models (from previous training)
| Topic | Test R² | Status |
|-------|---------|--------|
| Career | 0.91 | Ready |
| Health | 0.90 | Ready |
| Wealth | 0.88 | Ready |
| Spiritual | 0.83 | Ready |
| Marriage | 0.06 | Needs real data |

## Usage

```bash
# 1. Test LLM connection
python llm_astrologer.py test

# 2. Extract from BPHS
python llm_astrologer.py

# 3. Convert to training format
python rule_to_training.py

# 4. Retrain models
python ../improved_trainer.py
```

## Key Design Principles

1. **No blind importing** - Every rule verified by LLM
2. **Classical validity** - Rules checked against Parashari/Jaimini principles
3. **Structured extraction** - Conditions and outcomes in machine-readable format
4. **Full provenance** - Book, chapter, page, verse tracked
5. **Confidence scoring** - Low-confidence rules flagged for review
