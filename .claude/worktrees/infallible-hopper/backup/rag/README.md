# JyotishAI — RAG Knowledge Base Backup

## Overview

The RAG (Retrieval-Augmented Generation) system in JyotishAI is **code-based, not vector-database-based**.
All knowledge extracted from the three P.V.R. Narasimha Rao textbooks is compiled into structured Python
dictionaries and loaded in-memory at runtime. There is no ChromaDB, FAISS, Pinecone, or other external
vector store.

---

## Source Books (3 PDFs)

| File | Book | Size |
|------|------|------|
| `pvr_book1_lessons_vol1.pdf`         | Lessons in Vedic Astrology — Vol. I     | 1.1 MB |
| `pvr_book2_lessons_vol2.pdf`         | Lessons in Vedic Astrology — Vol. II    | 1.7 MB |
| `pvr_book3_integrated_approach.pdf`  | Vedic Astrology: An Integrated Approach | 3.1 MB |

Author: **P.V.R. Narasimha Rao**

---

## Compiled Knowledge Files

### `knowledge_base_TIMESTAMP.py`
The primary RAG data file (`backend/knowledge_base.py` in the repo). Contains 24 structured tables:

| Table | Entries | Description |
|-------|---------|-------------|
| `RASI_ATTRIBUTES` | 12 | Sign symbols, lords, elements, modalities, keywords, significations |
| `RASI_ORDER` | 12 | Canonical ordering of the 12 signs |
| `PLANET_DIGNITIES` | 9 | Own signs, exaltation/debilitation degrees, moolatrikona for each graha |
| `PLANET_SIGNIFICATIONS` | 9 | Body parts, tastes, colors, deities, cabinet roles, keywords per planet |
| `NATURAL_RELATIONSHIPS` | 7 | Naisargika mitra/shatru tables between planets |
| `HOUSE_SIGNIFICATIONS` | 12 | Bhava meanings, trikona/kendra/dusthana/upachaya flags |
| `HOUSE_REFERENCES` | 8 | 7 reference lagnas (Chandra, Ravi, AL, Paaka, Karakamsa, GL, HL) |
| `NAKSHATRAS` | 27 | Lunar mansion names, lords, spans, deities, keywords |
| `NAKSHATRA_LORDS_SEQUENCE` | 9 | Vimsottari dasha lord order |
| `VIMSHOTTARI_SEQUENCE` | 9 | Standard dasha ordering |
| `VIMSHOTTARI_PERIODS` | 9 | Mahadasha period lengths in years |
| `DASHA_RESULTS_OVERVIEW` | 9 | General results expected under each mahadasha |
| `CHANDRA_YOGAS` | 5 | Moon-based yogas (Kesari, Gaja-Kesari, etc.) |
| `RAVI_YOGAS` | 3 | Sun-based yogas |
| `RAJA_YOGAS` | 4 | Raja yoga formation rules |
| `PANCHA_MAHAPURUSHA_YOGAS` | 5 | Ruchaka, Bhadra, Hamsa, Malavya, Sasa |
| `DIVISIONAL_CHARTS` | 14 | Varga chart (D-1 to D-60) descriptions and purposes |
| `SPECIAL_LAGNAS` | 4 | AL, GL, HL, BL computation rules |
| `CHARA_KARAKA_ORDER` | 8 | Jaimini chara karaka assignment rules |
| `NAISARGIKA_KARAKAS` | 9 | Fixed natural significators per planet |
| `ASHTAKAVARGA` | 2 | Ashtakavarga scoring tables |
| `MOOD_AVASTHAS` | 9 | Planet mood states (Deepta, Mudita, etc.) |
| `AVASTHA_AGE` | 2 | Age-based avastha (Bala, Kumara, etc.) |
| `AVASTHA_ALERTNESS` | 3 | Alertness avasthas (Jaagrat, Swapna, Sushupti) |

### `pvr_case_studies_TIMESTAMP.py`
Case study data file (`backend/pvr_case_studies.py` in the repo). Contains:
- **15 anonymised natal chart case studies** used by PVR Narasimha Rao in his teaching
- Each case study has: chart data, observed life events, dasha timings, yoga identifications, reasoning chains
- Helper functions: `get_case_studies_for_domain()`, `get_pvr_reasoning_for_event()`, `build_case_study_context()`, `get_dasha_event_reasoning()`

---

## JSON Export

### `knowledge_base_export.json` (67.5 KB)
A single JSON file containing all 24 knowledge tables + all 15 case studies in a flat,
portable format. Use this to:
- Inspect or query the knowledge base without a Python environment
- Seed a vector database (embed each entry as a chunk)
- Import into any other system

Structure:
```json
{
  "metadata": { "source": "...", "books": [...], "exported_at": "..." },
  "RASI_ATTRIBUTES": { "Aries": { ... }, ... },
  "PLANET_DIGNITIES": { "Sun": { ... }, ... },
  "NAKSHATRAS": [ { "index": 1, "name": "Ashwini", ... }, ... ],
  "CASE_STUDIES": [ { "id": "CS001", ... }, ... ],
  ...
}
```

---

## How the RAG Works at Runtime

1. **Context builder** — `build_chart_context_for_agent(chart_data)` in `knowledge_base.py`
   assembles a text block with the native's lagna, planets, dignity annotations, dasha period,
   active yogas, and nakshatra placements.

2. **Agent prompt injection** — Each backend agent function (in `agents.py`) calls
   `build_chart_context_for_agent()` and injects the result into the OpenAI system prompt
   before querying.

3. **Case study context** — `build_case_study_context(chart_data, query_domain)` in
   `pvr_case_studies.py` finds similar historical charts and appends PVR's published
   reasoning chains as few-shot examples.

4. **No embeddings or vector search** — The full context fits in a single prompt. The three
   textbooks were hand-compiled into structured tables rather than embedded as raw text,
   ensuring deterministic, authoritative retrieval.

---

## Restore / Rebuild Instructions

### Restore to the same Replit project
```bash
cp backup/rag/knowledge_base_TIMESTAMP.py    backend/knowledge_base.py
cp backup/rag/pvr_case_studies_TIMESTAMP.py  backend/pvr_case_studies.py
# Restart the Backend API workflow
```

### Seed a vector database from the JSON export
```python
import json

with open("knowledge_base_export.json") as f:
    data = json.load(f)

# Flatten each table into embeddable text chunks
chunks = []
for sign, attrs in data["RASI_ATTRIBUTES"].items():
    chunks.append({"id": f"rasi_{sign}", "text": f"{sign}: {attrs['keywords']}. {attrs['significations']}"})
for planet, sigs in data["PLANET_SIGNIFICATIONS"].items():
    chunks.append({"id": f"planet_{planet}", "text": f"{planet}: {sigs['governs']}. {sigs['keywords']}"})
# ... embed chunks and upsert to your vector store
```

### Re-extract from PDFs
The PDFs are in `pvr_book1_lessons_vol1.pdf`, `pvr_book2_lessons_vol2.pdf`, and
`pvr_book3_integrated_approach.pdf`. Use `pdfplumber` or `PyMuPDF` to extract text,
then re-compile the structured tables.

---

*Backup generated: 2026-03-22*
