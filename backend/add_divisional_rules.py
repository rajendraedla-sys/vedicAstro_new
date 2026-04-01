"""Add divisional chart rules to the refined rules database."""

import json

# Load existing rules
with open('backend/extracted_knowledge/refined_rules_llm.json', 'r', encoding='utf-8') as f:
    rules = json.load(f)

print(f'Current rules count: {len(rules)}')

# Add divisional chart rules
divisional_rules = [
    # D9 - Navamsa Rules
    {
        "rule_hash": "d9_vargottama",
        "rule_type": "divisional",
        "domain": "general",
        "divisional_chart": "D9",
        "condition": {"description": "Planet in same sign in D1 and D9 (Vargottama)"},
        "result": {"description": "Planet becomes very powerful, gives excellent results of its significations, stable and lasting outcomes", "nature": "benefic"},
        "llm_confidence": 0.95,
        "refined_text": "Vargottama planet (same sign in D1 and D9) is extremely powerful and gives lasting results.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d9_lagna_strong",
        "rule_type": "divisional",
        "domain": "marriage",
        "divisional_chart": "D9",
        "condition": {"description": "D9 Lagna lord strong and well-placed"},
        "result": {"description": "Strong character of spouse, good marriage prospects, dharmic partner, spiritual marriage", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "Strong D9 Lagna lord indicates good character spouse and harmonious marriage.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d9_7th_lord",
        "rule_type": "divisional",
        "domain": "marriage",
        "divisional_chart": "D9",
        "condition": {"description": "7th lord of D9 well-placed"},
        "result": {"description": "Happy married life, understanding spouse, gains through marriage, marital harmony", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "Well-placed 7th lord in D9 ensures happy married life and compatible spouse.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d9_venus_strong",
        "rule_type": "divisional",
        "domain": "marriage",
        "divisional_chart": "D9",
        "condition": {"planets": ["Venus"], "description": "Venus strong in D9"},
        "result": {"description": "Beautiful spouse, romantic marriage, marital happiness, artistic spouse", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Strong Venus in D9 gives beautiful, artistic spouse and romantic marriage.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d9_pushkara_navamsa",
        "rule_type": "divisional",
        "domain": "general",
        "divisional_chart": "D9",
        "condition": {"description": "Planet in Pushkara Navamsa (auspicious D9 portions)"},
        "result": {"description": "Planet gives excellent results, protected, nourished outcomes, success in its significations", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Planet in Pushkara Navamsa gives protected and excellent results.",
        "classical_reference": "Jataka Parijata"
    },
    # D10 - Dashamsa Rules
    {
        "rule_hash": "d10_lagna_lord",
        "rule_type": "divisional",
        "domain": "career",
        "divisional_chart": "D10",
        "condition": {"description": "D10 Lagna lord strong and well-placed"},
        "result": {"description": "Strong career, professional success, recognition in work, authority in profession", "nature": "benefic"},
        "llm_confidence": 0.92,
        "refined_text": "Strong D10 Lagna lord ensures professional success and career recognition.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d10_10th_lord",
        "rule_type": "divisional",
        "domain": "career",
        "divisional_chart": "D10",
        "condition": {"description": "10th lord of D10 strong"},
        "result": {"description": "Peak career achievements, fame in profession, authority, lasting professional legacy", "nature": "benefic"},
        "llm_confidence": 0.92,
        "refined_text": "Strong 10th lord in D10 brings peak career success and professional fame.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d10_sun_strong",
        "rule_type": "divisional",
        "domain": "career",
        "divisional_chart": "D10",
        "condition": {"planets": ["Sun"], "description": "Sun strong in D10"},
        "result": {"description": "Government career, authority, leadership position, recognition from superiors", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "Strong Sun in D10 gives government career, authority, and leadership.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d10_saturn_strong",
        "rule_type": "divisional",
        "domain": "career",
        "divisional_chart": "D10",
        "condition": {"planets": ["Saturn"], "description": "Saturn strong in D10"},
        "result": {"description": "Career in service, administration, labor, construction, slow but steady rise", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Strong Saturn in D10 gives career in administration, service, or construction.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d10_mercury_strong",
        "rule_type": "divisional",
        "domain": "career",
        "divisional_chart": "D10",
        "condition": {"planets": ["Mercury"], "description": "Mercury strong in D10"},
        "result": {"description": "Career in business, communication, teaching, writing, multiple professions possible", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Strong Mercury in D10 gives career in business, communication, or teaching.",
        "classical_reference": "BPHS"
    },
    # D7 - Saptamsa Rules
    {
        "rule_hash": "d7_lagna_lord",
        "rule_type": "divisional",
        "domain": "children",
        "divisional_chart": "D7",
        "condition": {"description": "D7 Lagna lord strong and well-placed"},
        "result": {"description": "Good progeny, healthy children, happiness from children", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "Strong D7 Lagna lord ensures healthy children and happiness from progeny.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d7_5th_lord",
        "rule_type": "divisional",
        "domain": "children",
        "divisional_chart": "D7",
        "condition": {"description": "5th lord of D7 strong"},
        "result": {"description": "Multiple children, intelligent progeny, children bring fortune", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "Strong 5th lord in D7 gives multiple intelligent children who bring fortune.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d7_jupiter_strong",
        "rule_type": "divisional",
        "domain": "children",
        "divisional_chart": "D7",
        "condition": {"planets": ["Jupiter"], "description": "Jupiter strong in D7"},
        "result": {"description": "Sons, wise children, children in advisory/teaching roles, progeny brings honor", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "Strong Jupiter in D7 blesses with wise sons and honorable progeny.",
        "classical_reference": "BPHS - Jupiter as Putra Karaka"
    },
    # D4 - Chaturthamsa Rules
    {
        "rule_hash": "d4_lagna_lord",
        "rule_type": "divisional",
        "domain": "wealth",
        "divisional_chart": "D4",
        "condition": {"description": "D4 Lagna lord strong and well-placed"},
        "result": {"description": "Property ownership, landed assets, fixed assets, real estate gains", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Strong D4 Lagna lord ensures property ownership and real estate gains.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d4_4th_lord",
        "rule_type": "divisional",
        "domain": "wealth",
        "divisional_chart": "D4",
        "condition": {"description": "4th lord of D4 strong"},
        "result": {"description": "Multiple properties, vehicles, domestic comforts, ancestral property", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Strong 4th lord in D4 gives multiple properties and domestic comforts.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d4_mars_strong",
        "rule_type": "divisional",
        "domain": "wealth",
        "divisional_chart": "D4",
        "condition": {"planets": ["Mars"], "description": "Mars strong in D4"},
        "result": {"description": "Land ownership, property through effort, real estate business success", "nature": "benefic"},
        "llm_confidence": 0.85,
        "refined_text": "Strong Mars in D4 gives land ownership and property through personal effort.",
        "classical_reference": "BPHS - Mars as Bhoomi Karaka"
    },
    # D12 - Dwadashamsa Rules
    {
        "rule_hash": "d12_lagna_lord",
        "rule_type": "divisional",
        "domain": "general",
        "divisional_chart": "D12",
        "condition": {"description": "D12 Lagna lord strong"},
        "result": {"description": "Strong parents, good family lineage, parental blessings, ancestral support", "nature": "benefic"},
        "llm_confidence": 0.85,
        "refined_text": "Strong D12 Lagna lord indicates strong parental support and good lineage.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d12_sun_strong",
        "rule_type": "divisional",
        "domain": "general",
        "divisional_chart": "D12",
        "condition": {"planets": ["Sun"], "description": "Sun strong in D12"},
        "result": {"description": "Good father, paternal blessings, father wealthy/authoritative", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Strong Sun in D12 indicates blessed father and paternal support.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d12_moon_strong",
        "rule_type": "divisional",
        "domain": "general",
        "divisional_chart": "D12",
        "condition": {"planets": ["Moon"], "description": "Moon strong in D12"},
        "result": {"description": "Good mother, maternal blessings, mother nurturing and supportive", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Strong Moon in D12 indicates blessed mother and maternal support.",
        "classical_reference": "BPHS"
    },
    # D24 - Chaturvimshamsa Rules
    {
        "rule_hash": "d24_lagna_lord",
        "rule_type": "divisional",
        "domain": "education",
        "divisional_chart": "D24",
        "condition": {"description": "D24 Lagna lord strong"},
        "result": {"description": "Higher education success, academic achievements, learning abilities", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Strong D24 Lagna lord ensures higher education success.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d24_jupiter_strong",
        "rule_type": "divisional",
        "domain": "education",
        "divisional_chart": "D24",
        "condition": {"planets": ["Jupiter"], "description": "Jupiter strong in D24"},
        "result": {"description": "Wisdom, traditional learning, religious education, teaching abilities", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "Strong Jupiter in D24 gives wisdom and teaching abilities.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "d24_mercury_strong",
        "rule_type": "divisional",
        "domain": "education",
        "divisional_chart": "D24",
        "condition": {"planets": ["Mercury"], "description": "Mercury strong in D24"},
        "result": {"description": "Technical education, scientific learning, writing skills, analytical abilities", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Strong Mercury in D24 gives technical education and analytical abilities.",
        "classical_reference": "BPHS"
    },
    # D60 - Shashtiamsa Rules
    {
        "rule_hash": "d60_benefic",
        "rule_type": "divisional",
        "domain": "general",
        "divisional_chart": "D60",
        "condition": {"description": "Planet in benefic D60 division"},
        "result": {"description": "Past life good karma, protected, blessed outcomes for that planet significations", "nature": "benefic"},
        "llm_confidence": 0.85,
        "refined_text": "Planet in benefic D60 division indicates good past life karma.",
        "classical_reference": "BPHS - Shashtiamsa"
    },
    {
        "rule_hash": "d60_malefic",
        "rule_type": "divisional",
        "domain": "general",
        "divisional_chart": "D60",
        "condition": {"description": "Planet in malefic D60 division"},
        "result": {"description": "Past life karmic debts, obstacles, need for remedies for that planet", "nature": "malefic"},
        "llm_confidence": 0.85,
        "refined_text": "Planet in malefic D60 division indicates past life karmic debts.",
        "classical_reference": "BPHS - Shashtiamsa"
    },
    # Dasha Rules
    {
        "rule_hash": "dasha_lord_placement",
        "rule_type": "dasha",
        "domain": "general",
        "condition": {"description": "Dasha lord placed in kendra or trikona"},
        "result": {"description": "Favorable dasha period, success and growth during this time", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "Dasha lord in kendra or trikona gives favorable results during its period.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "dasha_lord_dusthana",
        "rule_type": "dasha",
        "domain": "general",
        "condition": {"description": "Dasha lord placed in 6th, 8th, or 12th house"},
        "result": {"description": "Challenging dasha period, obstacles, health or financial issues possible", "nature": "malefic"},
        "llm_confidence": 0.88,
        "refined_text": "Dasha lord in dusthana causes challenges during its period.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "dasha_lord_exalted",
        "rule_type": "dasha",
        "domain": "general",
        "condition": {"description": "Dasha lord in exaltation"},
        "result": {"description": "Highly favorable dasha, peak results, success and recognition", "nature": "benefic"},
        "llm_confidence": 0.92,
        "refined_text": "Exalted dasha lord gives peak results and success during its period.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "dasha_lord_debilitated",
        "rule_type": "dasha",
        "domain": "general",
        "condition": {"description": "Dasha lord in debilitation"},
        "result": {"description": "Difficult dasha unless neecha bhanga, struggles, setbacks", "nature": "malefic"},
        "llm_confidence": 0.88,
        "refined_text": "Debilitated dasha lord brings struggles unless cancellation exists.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "antardasha_connection",
        "rule_type": "dasha",
        "domain": "general",
        "condition": {"description": "Antardasha lord connected to Mahadasha lord (conjunction, aspect, or exchange)"},
        "result": {"description": "Harmonious sub-period, combined results of both planets manifest", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "Antardasha lord connected to Mahadasha lord gives harmonious sub-period.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "dasha_sandhya",
        "rule_type": "dasha",
        "domain": "general",
        "condition": {"description": "Transition between two Mahadashas (sandhya period)"},
        "result": {"description": "Uncertain period, mixed results, time of change and adjustment", "nature": "mixed"},
        "llm_confidence": 0.85,
        "refined_text": "Dasha sandhya (transition) period brings uncertainty and change.",
        "classical_reference": "BPHS"
    },
    # Aspect Rules
    {
        "rule_hash": "jupiter_aspect_5_9",
        "rule_type": "aspect",
        "domain": "general",
        "condition": {"planets": ["Jupiter"], "description": "Jupiter aspects 5th and 9th houses"},
        "result": {"description": "Blessings to houses aspected, wisdom, protection, growth", "nature": "benefic"},
        "llm_confidence": 0.92,
        "refined_text": "Jupiter special aspects (5th and 9th) bring wisdom and protection to those houses.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "saturn_aspect_3_10",
        "rule_type": "aspect",
        "domain": "general",
        "condition": {"planets": ["Saturn"], "description": "Saturn aspects 3rd and 10th houses"},
        "result": {"description": "Discipline and delays to houses aspected, eventual success through effort", "nature": "mixed"},
        "llm_confidence": 0.90,
        "refined_text": "Saturn special aspects (3rd and 10th) bring discipline and delayed success to those houses.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "mars_aspect_4_8",
        "rule_type": "aspect",
        "domain": "general",
        "condition": {"planets": ["Mars"], "description": "Mars aspects 4th and 8th houses"},
        "result": {"description": "Energy and aggression to houses aspected, courage but potential conflicts", "nature": "mixed"},
        "llm_confidence": 0.88,
        "refined_text": "Mars special aspects (4th and 8th) bring energy and potential conflicts to those houses.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "rahu_ketu_aspect",
        "rule_type": "aspect",
        "domain": "general",
        "condition": {"planets": ["Rahu", "Ketu"], "description": "Rahu/Ketu aspect 5th and 9th houses"},
        "result": {"description": "Unconventional influence on houses aspected, karmic lessons, foreign connections", "nature": "mixed"},
        "llm_confidence": 0.85,
        "refined_text": "Rahu/Ketu special aspects bring unconventional and karmic influences to houses aspected.",
        "classical_reference": "BPHS"
    },
    # House Lord Rules
    {
        "rule_hash": "1st_lord_in_1st",
        "rule_type": "house_lord",
        "domain": "general",
        "condition": {"description": "1st lord in 1st house"},
        "result": {"description": "Strong personality, good health, self-made success, independent nature", "nature": "benefic"},
        "llm_confidence": 0.92,
        "refined_text": "1st lord in 1st house gives strong personality and self-made success.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "1st_lord_in_10th",
        "rule_type": "house_lord",
        "domain": "career",
        "condition": {"description": "1st lord in 10th house"},
        "result": {"description": "Career-oriented personality, public recognition, professional success", "nature": "benefic"},
        "llm_confidence": 0.92,
        "refined_text": "1st lord in 10th house gives career focus and professional recognition.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "7th_lord_in_1st",
        "rule_type": "house_lord",
        "domain": "marriage",
        "condition": {"description": "7th lord in 1st house"},
        "result": {"description": "Spouse influences personality, gains through marriage, partnerships define life", "nature": "benefic"},
        "llm_confidence": 0.88,
        "refined_text": "7th lord in 1st house shows spouse influencing personality and life direction.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "10th_lord_in_9th",
        "rule_type": "house_lord",
        "domain": "career",
        "condition": {"description": "10th lord in 9th house"},
        "result": {"description": "Fortunate career, dharmic profession, success through higher education or travel", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "10th lord in 9th house gives fortunate career connected to dharma or higher learning.",
        "classical_reference": "BPHS"
    },
    {
        "rule_hash": "5th_lord_in_9th",
        "rule_type": "house_lord",
        "domain": "spiritual",
        "condition": {"description": "5th lord in 9th house"},
        "result": {"description": "Intelligent and fortunate, children bring luck, spiritual intelligence", "nature": "benefic"},
        "llm_confidence": 0.90,
        "refined_text": "5th lord in 9th house combines intelligence with fortune and spiritual wisdom.",
        "classical_reference": "BPHS"
    }
]

# Add the divisional rules
rules.extend(divisional_rules)

# Save
with open('backend/extracted_knowledge/refined_rules_llm.json', 'w', encoding='utf-8') as f:
    json.dump(rules, f, indent=2, ensure_ascii=False)

print(f'Added {len(divisional_rules)} additional rules')
print(f'Total rules now: {len(rules)}')
