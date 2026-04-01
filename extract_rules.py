"""
Astrological Rule Extraction Pipeline
======================================
Reads PDFs from astropdfdb, extracts astrological rules,
and saves them as structured JSON files.

Rules are extracted in this format:
{
    "rule_id": "bphs_001",
    "source": "BPHS Vol 1",
    "chapter": "Effects of 1st House",
    "page": 135,
    "condition": "1st lord in 1st house",
    "result": "The native will be healthy, long-lived and happy",
    "category": "bhava_prediction",
    "planets": [""],
    "houses": [1],
    "signs": [],
    "tags": ["health", "longevity"]
}
"""

import fitz
import json
import re
import sys
import os
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

OUTPUT_DIR = Path("D:/vedicastro/extracted_rules")
PDF_DIR = Path("D:/vedicastro/astropdfdb")

# ═══════════════════════════════════════════════════════════════
# RULE PATTERNS - regex patterns to identify astrological rules
# ═══════════════════════════════════════════════════════════════

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu",
           "Surya", "Chandra", "Kuja", "Budha", "Guru", "Shukra", "Sani", "Mangal"]
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio",
         "Sagittarius", "Capricorn", "Aquarius", "Pisces",
         "Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
         "Tula", "Vrischika", "Dhanu", "Makara", "Kumbha", "Meena"]
HOUSES = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th",
          "ascendant", "kendra", "trikona", "trine", "angle", "dusthana", "upachaya"]

CONDITION_PATTERNS = [
    r"[Ii]f\s+(?:the\s+)?(?:lord\s+of\s+the\s+)?\d+(?:st|nd|rd|th)\s+(?:house\s+)?(?:is\s+)?(?:in|placed|posited|occupies)",
    r"[Ww]hen\s+(?:\w+\s+)?(?:is\s+)?(?:in|placed|posited|occupies|conjunct|aspects)",
    r"[Ss]hould\s+(?:the\s+)?\w+\s+(?:be\s+)?(?:in|placed|posited)",
    r"(?:Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\s+(?:in|placed|posited|occupying)\s+(?:the\s+)?\d+",
    r"[Tt]he\s+(?:lord|native|person)\s+(?:of|will|shall|becomes)",
    r"(?:exalted|debilitated|own\s+sign|retrograde)\s+(?:in|planet)",
    r"\d+(?:st|nd|rd|th)\s+lord\s+(?:in|placed|posited|occupying)",
]

RESULT_PATTERNS = [
    r"(?:the\s+native|one|he|she|person)\s+will\s+(?:be|have|get|become|enjoy|suffer|gain|lose)",
    r"(?:gives?|produces?|causes?|indicates?|denotes?|confers?|bestows?|results?\s+in)",
    r"(?:wealth|poverty|happiness|sorrow|marriage|divorce|children|disease|health|career|fame)",
    r"(?:auspicious|inauspicious|beneficial|malefic|favorable|unfavorable)",
]

CATEGORY_KEYWORDS = {
    "yoga": ["yoga", "combination", "raja yoga", "dhana yoga", "pancha mahapurusha"],
    "bhava_prediction": ["house", "bhava", "lord of the", "effects of the"],
    "planet_in_sign": ["planet in", "sun in", "moon in", "mars in", "mercury in",
                       "jupiter in", "venus in", "saturn in", "rahu in", "ketu in"],
    "planet_in_house": ["in the 1st", "in the 2nd", "in the 3rd", "in the 4th",
                        "in the 5th", "in the 6th", "in the 7th", "in the 8th",
                        "in the 9th", "in the 10th", "in the 11th", "in the 12th"],
    "dasha": ["dasha", "mahadasha", "antardasha", "bhukti", "period"],
    "transit": ["transit", "gochara", "movement"],
    "aspect": ["aspect", "drishti", "aspects the"],
    "dignity": ["exalted", "debilitated", "own sign", "moolatrikona", "friend", "enemy"],
    "dosha": ["dosha", "manglik", "kuja dosha", "sade sati", "kaal sarp"],
    "marriage": ["marriage", "spouse", "wife", "husband", "7th house", "upapada"],
    "career": ["career", "profession", "10th house", "karma", "job"],
    "health": ["health", "disease", "illness", "6th house", "8th house"],
    "wealth": ["wealth", "money", "finance", "2nd house", "11th house", "dhana"],
    "children": ["children", "progeny", "5th house", "putra"],
    "remedies": ["remedy", "remedies", "mantra", "gemstone", "pooja", "donation"],
    "nakshatra": ["nakshatra", "star", "asterism", "pada"],
    "timing": ["timing", "when", "period", "window"],
    "nadi": ["nadi", "bhrigu", "sukra nadi", "dhruva nadi"],
}


def categorize_rule(text):
    """Determine the category of a rule based on keywords."""
    text_lower = text.lower()
    scores = {}
    for cat, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > 0:
            scores[cat] = score
    if scores:
        return max(scores, key=scores.get)
    return "general"


def extract_planets(text):
    """Extract planet names mentioned in text."""
    found = []
    text_lower = text.lower()
    planet_map = {
        "sun": "Sun", "surya": "Sun",
        "moon": "Moon", "chandra": "Moon",
        "mars": "Mars", "kuja": "Mars", "mangal": "Mars",
        "mercury": "Mercury", "budha": "Mercury",
        "jupiter": "Jupiter", "guru": "Jupiter",
        "venus": "Venus", "shukra": "Venus",
        "saturn": "Saturn", "sani": "Saturn",
        "rahu": "Rahu",
        "ketu": "Ketu",
    }
    for key, val in planet_map.items():
        if key in text_lower and val not in found:
            found.append(val)
    return found


def extract_houses(text):
    """Extract house numbers mentioned in text."""
    houses = []
    for m in re.finditer(r'(\d+)(?:st|nd|rd|th)\s*(?:house|bhava)?', text, re.IGNORECASE):
        h = int(m.group(1))
        if 1 <= h <= 12 and h not in houses:
            houses.append(h)
    return sorted(houses)


def extract_signs(text):
    """Extract zodiac signs mentioned."""
    found = []
    sign_map = {
        "aries": "Aries", "mesha": "Aries",
        "taurus": "Taurus", "vrishabha": "Taurus",
        "gemini": "Gemini", "mithuna": "Gemini",
        "cancer": "Cancer", "karka": "Cancer",
        "leo": "Leo", "simha": "Leo",
        "virgo": "Virgo", "kanya": "Virgo",
        "libra": "Libra", "tula": "Libra",
        "scorpio": "Scorpio", "vrischika": "Scorpio",
        "sagittarius": "Sagittarius", "dhanu": "Sagittarius",
        "capricorn": "Capricorn", "makara": "Capricorn",
        "aquarius": "Aquarius", "kumbha": "Aquarius",
        "pisces": "Pisces", "meena": "Pisces",
    }
    text_lower = text.lower()
    for key, val in sign_map.items():
        if key in text_lower and val not in found:
            found.append(val)
    return found


def extract_tags(text):
    """Extract topic tags."""
    tags = []
    tag_keywords = {
        "health": ["health", "disease", "illness", "surgery", "body"],
        "wealth": ["wealth", "money", "rich", "poverty", "financial"],
        "marriage": ["marriage", "wife", "husband", "spouse", "partner"],
        "career": ["career", "profession", "king", "authority", "fame", "position"],
        "children": ["children", "son", "daughter", "progeny", "offspring"],
        "education": ["education", "learning", "knowledge", "scholar"],
        "longevity": ["longevity", "death", "long-lived", "short life"],
        "travel": ["travel", "foreign", "abroad", "pilgrimage"],
        "spirituality": ["spiritual", "moksha", "liberation", "devotion"],
        "enemies": ["enemies", "litigation", "defeat", "victory"],
        "property": ["property", "vehicle", "house", "land"],
        "happiness": ["happiness", "comfort", "luxury", "pleasure"],
    }
    text_lower = text.lower()
    for tag, keywords in tag_keywords.items():
        if any(kw in text_lower for kw in keywords):
            tags.append(tag)
    return tags


def split_into_rules(text, page_num):
    """Split a page's text into individual rule candidates."""
    rules = []

    # Split on numbered items (1. 2. 3. etc.) or sloka markers
    sentences = re.split(r'\n(?=\d+[\.\)]\s)', text)

    for sent in sentences:
        sent = sent.strip()
        if len(sent) < 30 or len(sent) > 1500:
            continue

        # Check if it contains rule-like content
        has_condition = any(re.search(p, sent) for p in CONDITION_PATTERNS)
        has_result = any(re.search(p, sent, re.IGNORECASE) for p in RESULT_PATTERNS)
        has_planet = any(p.lower() in sent.lower() for p in PLANETS)
        has_house = any(h in sent.lower() for h in ["house", "bhava", "lord"])

        if (has_condition or has_planet or has_house) and (has_result or has_condition):
            # Clean up Sanskrit characters and extra whitespace
            clean = re.sub(r'[^\x00-\x7F]+', '', sent)
            clean = re.sub(r'\s+', ' ', clean).strip()
            if len(clean) > 20:
                rules.append(clean)

    return rules


def extract_rules_from_pdf(pdf_path, source_name, rule_prefix):
    """Extract all rules from a single PDF."""
    try:
        doc = fitz.open(str(pdf_path))
    except Exception as e:
        print(f"  ERROR opening {pdf_path.name}: {e}")
        return []

    all_rules = []
    rule_id = 0
    current_chapter = ""

    for page_num in range(len(doc)):
        try:
            text = doc[page_num].get_text()
        except:
            continue

        # Detect chapter headings
        chapter_match = re.search(r'(?:Chapter|Ch\.?)\s*(\d+)[:\s]*([^\n]+)', text, re.IGNORECASE)
        if chapter_match:
            current_chapter = f"Ch.{chapter_match.group(1)}: {chapter_match.group(2).strip()[:80]}"

        # Also detect "Effects of the Xth House" style headings
        effects_match = re.search(r'Effects?\s+[Oo]f\s+[Tt]he\s+(\d+)(?:st|nd|rd|th)\s+House', text)
        if effects_match:
            current_chapter = f"Effects of {effects_match.group(1)}th House"

        # Extract rules from this page
        page_rules = split_into_rules(text, page_num)

        for rule_text in page_rules:
            rule_id += 1
            condition = ""
            result = ""

            # Try to split into condition and result
            # Look for patterns like "If X, then Y" or "X will Y"
            if_match = re.search(r'(If\s+.+?),?\s*(the\s+native\s+will|one\s+will|gives?|produces?|results?)', rule_text, re.IGNORECASE)
            if if_match:
                condition = rule_text[:if_match.start(2)].strip().rstrip(',')
                result = rule_text[if_match.start(2):].strip()
            elif "will" in rule_text.lower():
                parts = rule_text.split("will", 1)
                if len(parts) == 2:
                    condition = parts[0].strip()
                    result = "will " + parts[1].strip()
            else:
                condition = rule_text
                result = ""

            rule = {
                "rule_id": f"{rule_prefix}_{rule_id:04d}",
                "source": source_name,
                "chapter": current_chapter,
                "page": page_num + 1,
                "raw_text": rule_text[:500],
                "condition": condition[:300],
                "result": result[:300],
                "category": categorize_rule(rule_text),
                "planets": extract_planets(rule_text),
                "houses": extract_houses(rule_text),
                "signs": extract_signs(rule_text),
                "tags": extract_tags(rule_text),
            }
            all_rules.append(rule)

    doc.close()
    return all_rules


def save_rules(rules, filename):
    """Save rules to JSON file."""
    output_path = OUTPUT_DIR / filename
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            "extracted_at": datetime.now().isoformat(),
            "total_rules": len(rules),
            "rules": rules
        }, f, ensure_ascii=False, indent=2)
    print(f"  → Saved {len(rules)} rules to {filename}")
    return len(rules)


# ═══════════════════════════════════════════════════════════════
# EXTRACTION PIPELINE
# ═══════════════════════════════════════════════════════════════

PDF_BATCHES = [
    # Batch 1: Classical Texts (Highest priority)
    {
        "name": "classics",
        "files": [
            ("Classics books/BPHS-Santhanam-Vol-1.pdf", "BPHS Vol 1", "bphs1"),
            ("Classics books/BPHS-Santhanam-Vol-2.pdf", "BPHS Vol 2", "bphs2"),
            ("Classics books/Mantreswara_Phaladeeplka.pdf", "Phaladeepika", "phala"),
            ("Classics books/Kalyana Varmas Saravali.pdf", "Saravali", "sarav"),
            ("Classics books/Jataka-Parijata-Vol-1.pdf", "Jataka Parijata Vol 1", "jp1"),
            ("Classics books/Jataka-Parijata-Vol-2.pdf", "Jataka Parijata Vol 2", "jp2"),
            ("Classics books/Jataka-Parijata-Vol-3.pdf", "Jataka Parijata Vol 3", "jp3"),
            ("Classics books/Uttara-kalamrita-kalidas.pdf", "Uttara Kalamrita", "uk"),
            ("Classics books/Sarvartha-Chintamani-JN-Bhasin_compressed.pdf", "Sarvartha Chintamani", "sc"),
            ("Classics books/the_brihat_jataka_of_varaha_mihira.pdf", "Brihat Jataka", "bj"),
            ("Classics books/Satya Jataka.pdf", "Satya Jataka", "sj"),
            ("Classics books/Deva-keralam.pdf", "Deva Keralam", "dk"),
            ("Classics books/Devakeralam-part-2-By-Santhanam-Chandrakala-nadi.pdf", "Chandrakala Nadi", "ckn"),
            ("Classics books/Doctrines of Suka Nadi(1).pdf", "Suka Nadi", "suka"),
            ("Classics books/JaiminiSutrasCompleteEng.pdf", "Jaimini Sutras", "jaim"),
            ("Classics books/brihatsamhita.pdf", "Brihat Samhita", "bs"),
        ]
    },
    # Batch 2: BV Raman (Very rule-dense)
    {
        "name": "bv_raman",
        "files": [
            ("Books by Authors/BV Raman/300 Important Combinations.pdf", "300 Important Combinations", "300c"),
            ("Books by Authors/BV Raman/How to judge horoscope  1.pdf", "How to Judge Horoscope 1", "htjh1"),
            ("Books by Authors/BV Raman/How to judge horoscope 2.pdf", "How to Judge Horoscope 2", "htjh2"),
            ("Books by Authors/BV Raman/Bhavartha Ratnakara by B V Raman.pdf", "Bhavartha Ratnakara", "brat"),
            ("Books by Authors/BV Raman/BV Raman Notable Horoscopes.pdf", "Notable Horoscopes", "nh"),
            ("Books by Authors/BV Raman/Bhava and Graha Balas 1996.pdf", "Bhava Graha Balas", "bgb"),
        ]
    },
    # Batch 3: Bhrigu & Nadi
    {
        "name": "nadi",
        "files": [
            ("Books by Authors/Bhrigu/Bhrigu Nandi Nadi rules.pdf", "Bhrigu Nandi Nadi Rules", "bnn"),
            ("Books by Authors/Bhrigu/Bhrigu Saral Paddhati (BSP) RULES.pdf", "Bhrigu Saral Paddhati", "bsp"),
            ("Books by Authors/Bhrigu/Essence of Nadi Astrology Rao R.G..pdf", "Essence of Nadi", "eona"),
            ("Books by Authors/Bhrigu/Book. Bhrigu Samhita T.M.Rao.pdf", "Bhrigu Samhita", "bsam"),
            ("Nadi jyotish/Bhrigu Nandi Nadi.pdf", "Bhrigu Nandi Nadi Full", "bnnf"),
            ("Nadi jyotish/Core of nadi astrology.pdf", "Core of Nadi", "cona"),
            ("Nadi jyotish/bhrigu-nadi-principles.pdf", "Bhrigu Nadi Principles", "bnp"),
            ("Nadi jyotish/secrets of nadi jyotish s ravi.pdf", "Secrets of Nadi", "son"),
            ("Nadi jyotish/Prediction secrets naadi astrology.pdf", "Prediction Secrets Nadi", "psna"),
            ("Nadi jyotish/Satyajatakam Dhruva Nadi.pdf", "Dhruva Nadi", "dhruva"),
            ("Nadi jyotish/MEENA-NADI-PART-1.pdf", "Meena Nadi", "meena"),
        ]
    },
    # Batch 4: KN Rao & Other Authors
    {
        "name": "authors",
        "files": [
            ("Books by Authors/KN rao/KN-RAO-S-Astrology-Lessons.pdf", "KN Rao Astrology Lessons", "knr"),
            ("Books by Authors/KN rao/Learn Successful Predictive Techniques of Hindu Astrology.pdf", "Learn Predictive Techniques", "lpt"),
            ("Books by Authors/KN rao/kupdf.net_kn-rao-astrology-and-timing-of-marriage-2008.pdf", "KN Rao Timing of Marriage", "kntm"),
            ("Books by Authors/KN rao/PAC DARES kn rao.pdf", "PAC DARES KN Rao", "pacd"),
            ("Books by Authors/Jaimini/A Manual of Jaimini Astrology_Iranganti Rangacharya 2009.pdf", "Manual of Jaimini", "mj"),
            ("Books by Authors/Jaimini/The Significance of Jaimni Karakas.pdf", "Jaimini Karakas", "jk"),
            ("Books by Authors/b Suryanarayan rao/Sarvartha-Cintamani.pdf", "Sarvartha Cintamani (Rao)", "scr"),
        ]
    },
    # Batch 5: Articles (Many small but rule-dense)
    {
        "name": "articles",
        "files": [
            ("#Articles/12-houses-of-zodiac-from-bphs.html.pdf", "12 Houses from BPHS", "art12h"),
            ("#Articles/aspects-in-vedic-astrology.pdf", "Aspects in Vedic Astrology", "artasp"),
            ("#Articles/AuspiciousYogaByOPPaliwalBW.pdf", "Auspicious Yogas", "artayg"),
            ("#Articles/NeechaBhangaRajayoga-ANewLook.pdf", "Neecha Bhanga Raja Yoga", "artnbr"),
            ("#Articles/parivartana-yoga.pdf", "Parivartana Yoga", "artpar"),
            ("#Articles/Cancellation of Manglik Dosh.pdf", "Manglik Dosha Cancellation", "artmng"),
            ("#Articles/foreign-travel.html.pdf", "Foreign Travel Rules", "artft"),
            ("#Articles/Significance-of-nakshatras.pdf", "Significance of Nakshatras", "artnak"),
            ("#Articles/arudha-pada.pdf", "Arudha Pada", "artap"),
            ("#Articles/RareYogasOfJyotishSangraha-1BW.pdf", "Rare Yogas", "artry"),
            ("#Articles/new-techniques-of-prediction.pdf", "New Techniques of Prediction", "artntp"),
            ("#Articles/Dasha_lagna_key_accurate_predictions.pdf", "Dasha Lagna Key", "artdlk"),
            ("#Articles/saptavarga-phala-in-astrology.pdf", "Saptavarga Phala", "artsv"),
            ("#Articles/BhrighuChakraPadathi-1.pdf", "Bhrigu Chakra Paddhati", "artbcp"),
            ("#Articles/drekkanna.pdf", "Drekkana", "artdrk"),
            ("#Articles/DivisionalCharts-hank.pdf", "Divisional Charts", "artdiv"),
            ("#Articles/role-of-saturn-in-career-and-profession.action.pdf", "Saturn Career", "artsat"),
            ("#Articles/4 Step Theory.pdf", "4 Step Theory", "art4st"),
        ]
    },
    # Batch 6: Good Books
    {
        "name": "good_books",
        "files": [
            ("Good books/(I)Timing-of-EventsCrux-of-Vedic-Astrology-1 .pdf", "Timing of Events I", "toe1"),
            ("Good books/(II)Timing of Events-Crux-of-Vedic-Astrology-Timing-of-Events.pdf", "Timing of Events II", "toe2"),
            ("Good books/Predictive Jyotish by m-n-kedaar.pdf", "Predictive Jyotish Kedaar", "pjk"),
            ("Good books/vedic_astro_textbook.pdf", "Vedic Astro Textbook", "vatb"),
            ("Good books/vimsottari-and-udu-dasas.pdf", "Vimsottari Udu Dasas", "vud"),
        ]
    },
]


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    grand_total = 0
    all_combined_rules = []

    for batch in PDF_BATCHES:
        batch_name = batch["name"]
        batch_rules = []
        print(f"\n{'='*60}")
        print(f"BATCH: {batch_name.upper()}")
        print(f"{'='*60}")

        for rel_path, source_name, prefix in batch["files"]:
            pdf_path = PDF_DIR / rel_path
            if not pdf_path.exists():
                print(f"  SKIP (not found): {rel_path}")
                continue

            print(f"\n  Processing: {source_name} ({pdf_path.name})")
            try:
                rules = extract_rules_from_pdf(pdf_path, source_name, prefix)
                print(f"  → Extracted {len(rules)} rules")
                batch_rules.extend(rules)
            except Exception as e:
                print(f"  ERROR: {e}")

        if batch_rules:
            count = save_rules(batch_rules, f"rules_{batch_name}.json")
            grand_total += count
            all_combined_rules.extend(batch_rules)

    # Save combined file
    if all_combined_rules:
        save_rules(all_combined_rules, "rules_ALL_COMBINED.json")

    # Save summary
    summary = {
        "extracted_at": datetime.now().isoformat(),
        "total_rules": grand_total,
        "batches": {b["name"]: len(b["files"]) for b in PDF_BATCHES},
        "categories": {}
    }
    for rule in all_combined_rules:
        cat = rule["category"]
        summary["categories"][cat] = summary["categories"].get(cat, 0) + 1

    with open(OUTPUT_DIR / "extraction_summary.json", 'w') as f:
        json.dump(summary, f, indent=2)

    print(f"\n{'='*60}")
    print(f"TOTAL RULES EXTRACTED: {grand_total}")
    print(f"{'='*60}")
    print(f"\nCategory breakdown:")
    for cat, count in sorted(summary["categories"].items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count}")


if __name__ == "__main__":
    main()
