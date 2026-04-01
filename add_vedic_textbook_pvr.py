"""Rules from PVR Narasimha Rao's Vedic Astrology Textbook - read pp.1-515"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# ARUDHA PADA RULES (PVR pp.89-105)
# ══════════════════════════════════════════════════════════════════

ARUDHA = [
    ("arudha_lagna_perception", "Arudha Lagna (AL) shows how the native is PERCEIVED in the world, not actual reality",
     "Lagna = true self. AL = perceived self (maya). A timid person may be perceived as a strong leader — AL shows this. For MATERIAL success (career, wealth, fame), AL is MORE important than Lagna. For spiritual matters, Lagna matters more.", "mixed", "PVR Textbook pp.97-98"),
    ("arudha_material_matters", "For material predictions (wealth, career, fame), use Arudha system; for spiritual/health, use regular houses",
     "PVR: 'Perceptions matter more than reality for material life.' A politician needs public perception (AL). A spiritual seeker needs inner truth (Lagna). Astrologer must separate what is REAL from what is PERCEIVED.", "mixed", "PVR Textbook p.97"),
    ("arudha_a7_spouse_image", "A7 (Arudha of 7th house) shows spouse's social image and perception of marriage",
     "A7 shows how the marriage APPEARS to the world. Strong A7 = marriage seems successful publicly. Weak A7 = marriage appears troubled. A7 can differ from actual 7th house condition.", "mixed", "PVR Textbook"),
    ("arudha_a10_career_image", "A10 (Arudha of 10th house / Rajya Pada) shows career status and professional image",
     "A10 is the STATUS indicator. Planets in A10 or aspecting it determine how the native's career is PERCEIVED. Strong A10 = high status profession. Bill Gates had A10 in his Capricorn Narayana Dasa = phenomenal career rise.", "mixed", "PVR Textbook p.252"),
    ("arudha_upapada_marriage", "Upapada Lagna (UL = Arudha of 12th) is THE primary indicator for marriage in Jaimini system",
     "UL shows the SOCIAL REALITY of marriage. 2nd from UL = sustainer of marriage. Benefic in 2nd from UL = marriage lasts. Malefic in 2nd from UL = marriage breaks. This is MORE reliable than 7th house for marriage longevity.", "mixed", "PVR Textbook p.98"),

    # Arudha pada names for all 12 houses
    ("arudha_all_padas", "All 12 Arudha Padas and their significations",
     "A1/AL=self-image/status, A2=Dhana pada(wealth image), A3=Vikrama pada(courage image), A4=Sukha pada(happiness/property image), A5=Mantra pada(children/intellect image), A6=Roga/Shatru pada(disease/enemy image), A7=Daara pada(spouse image), A8=Mrityu pada(vulnerability image), A9=Bhagya/Dharma pada(fortune/father image), A10=Rajya pada(career/authority image), A11=Labha pada(gains image), A12/UL=Upapada(marriage image).", "mixed", "PVR Textbook p.100"),
]

for rh, cond, desc, nature, ref in ARUDHA:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'jaimini', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.92,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# NARAYANA DASA INTERPRETATION RULES (PVR pp.239-255)
# ══════════════════════════════════════════════════════════════════

NARAYANA_DASA = [
    ("narayana_dasa_lagna_lord", "Strength of lord of dasa lagna (dasa sign) is the KEY to interpreting that dasa",
     "Just as lagna lord strength determines natal chart quality, dasa lagna lord strength determines dasa quality. Exalted/own sign lord = excellent dasa. Debilitated lord = struggling dasa.", "mixed", "PVR Textbook p.239, BPHS"),
    ("narayana_malefic_3_6_dasa", "Natural malefics in 3rd and 6th from dasa lagna give SUCCESS in ventures",
     "COUNTER-INTUITIVE: malefics in 3rd (courage) and 6th (defeating enemies) from the dasa sign HELP during that dasa. Benefics in these houses give FAILURES. This is because 3rd and 6th are upachaya houses where malefics excel.", "benefic", "PVR Textbook p.239, Parasara"),
    ("narayana_benefic_trine_8_dasa", "Natural benefics in trines (1/5/9) and 8th from dasa lagna give happiness/success",
     "Benefics in dharma trines from dasa lagna = happiness during that period. Benefics in 8th = longevity protection during that dasa. Malefics in these = failures and obstructions.", "benefic", "PVR Textbook p.239"),
    ("narayana_11th_gains", "Any planet in 11th from dasa lagna ensures gains during that dasa",
     "Whether benefic or malefic, a planet in 11th from dasa sign gives gains. The NATURE of gains depends on the planet: Jupiter = wisdom/children gains, Venus = luxury/relationship, Saturn = career/property.", "benefic", "PVR Textbook p.239"),
    ("narayana_rahu_8_12_fear", "Rahu in 8th or 12th from dasa lagna gives constant fear during that dasa",
     "Rahu in these positions from the dasa sign creates anxiety, paranoia, and hidden threats throughout the dasa period. Microsoft faced antitrust lawsuits when Gates was in a dasa with Rahu in 12th from dasa lagna.", "malefic", "PVR Textbook p.253"),
    ("narayana_dusthana_lord_debil", "If lord of a dusthana (6/8/12) from dasa lagna is debilitated = GOOD results",
     "Debilitated dusthana lord = the bad house's negative energy is weakened = good for the native. This is similar to Viparita Raja Yoga logic applied to dasa interpretation.", "benefic", "PVR Textbook p.239"),
    ("narayana_raja_yoga_dasa", "Raja yogas and Dhana yogas formed W.R.T. dasa lagna bring success during that dasa",
     "Check if raja yogas exist from the dasa sign as temporary lagna. If kendra-trikona lords from dasa lagna are conjunct/exchange, raja yoga operates DURING that dasa even if not present from natal lagna.", "benefic", "PVR Textbook p.239"),
    ("narayana_7th_marriage_trouble", "If 7th from dasa lagna AND 7th from paaka rasi are both afflicted by malefics = marriage troubles during dasa",
     "Paaka rasi = sign containing dasa lord. Both 7th houses (from dasa sign and from its lord) must be checked for marriage timing and troubles.", "malefic", "PVR Textbook p.239"),
]

for rh, cond, desc, nature, ref in NARAYANA_DASA:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'timing', 'domain': 'timing',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.92,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# ADDITIONAL YOGAS FROM PVR TEXTBOOK (pp.139-155)
# ══════════════════════════════════════════════════════════════════

PVR_YOGAS = [
    ("pvr_khadga_yoga", "2nd lord in 9th + 9th lord in 2nd + lagna lord in kendra/trikona", "Khadga Yoga: native is valorous, handsome, protector of people, learned, wealthy. Exchange between 2nd and 9th creates wealth+fortune combination.", "benefic"),
    ("pvr_kusuma_yoga", "Fixed lagna + Venus in kendra + Moon in trine with benefic + Saturn in 10th", "Kusuma Yoga: native is a king or wealthy person, enjoys luxuries. Multiple strength conditions must be met simultaneously.", "benefic"),
    ("pvr_kalanidhi_yoga", "Jupiter in 2nd or 5th + joined/aspected by Mercury and Venus", "Kalanidhi Yoga: native honored by kings, enjoys all comforts. Jupiter's wisdom enhanced by Mercury (intellect) and Venus (luxury).", "benefic"),
    ("pvr_siva_yoga", "5th lord in 9th + 9th lord in 10th + 10th lord in 5th (triple exchange/rotation)", "Siva Yoga: native is respected as a saint, conqueror of enemies. Sacred trinity of 5th-9th-10th lords in circular placement.", "benefic"),
    ("pvr_chandika_yoga", "Fixed lagna aspected by 6th lord + Sun occupies 9th in Navamsa of a benefic", "Chandika Yoga: native is wealthy, beautiful, learned. 6th lord aspect on fixed lagna creates stability through overcoming enemies.", "benefic"),
    ("pvr_lakshmi_yoga_precise", "9th lord in own/exaltation sign that is a kendra from lagna + strong lagna lord", "Lakshmi Yoga (precise PVR definition): 9th lord must be in OWN or EXALTATION sign AND that sign must be a kendra (1/4/7/10) from lagna. Both conditions required.", "benefic"),
    ("pvr_saraswati_yoga_precise", "Mercury+Jupiter+Venus each in kendra/trikona/2nd (not necessarily together) + Jupiter in own/exalt/friend sign", "Saraswati Yoga (precise): ALL three must be in good houses AND Jupiter must have dignity. If Mercury is combust, yoga is significantly weakened.", "benefic"),
    ("pvr_devendra_yoga", "Fixed lagna + 2nd and 10th lords exchange + lagna and 11th lords exchange", "Devendra Yoga: DOUBLE exchange creates massive prosperity. Career (10th) feeds wealth (2nd) which feeds self (1st) which feeds gains (11th).", "benefic"),
    ("pvr_indra_yoga", "5th and 11th lords exchange + Moon in 5th house", "Indra Yoga: native is a supreme ruler. Children (5th) and gains (11th) mutually support through exchange while Moon provides public popularity from 5th.", "benefic"),
    ("pvr_ravi_yoga", "Sun in 10th + 10th lord in 3rd with Saturn", "Ravi Yoga: native is honored by government, father of a famous person. Sun (authority) in career house + 10th lord with Saturn (discipline) in 3rd (courage).", "benefic"),
    ("pvr_bhaskar_yoga", "Moon in 12th from Sun + Mercury in 2nd from Sun + Jupiter in 5th/9th from Moon", "Bhaskara Yoga: native is high official, wealthy. Specific geometric relationship between Sun-Moon-Mercury-Jupiter creates brilliance.", "benefic"),
    ("pvr_gandharva_yoga", "10th lord in trine from 7th + lagna lord aspected by Jupiter + Sun exalted + Moon in 3rd", "Gandharva Yoga: native is expert in music/arts, handsome, famous. Complex 4-condition yoga for artistic excellence.", "benefic"),
    ("pvr_go_yoga", "Jupiter strong in moolatrikona + 2nd lord with Jupiter + lagna lord exalted", "Go Yoga: native is famous for learning, king among family. Triple strength condition: Jupiter strong + wealth lord with Jupiter + self lord exalted.", "benefic"),

    # Special Lagnas significance
    ("pvr_hora_lagna", "Hora Lagna shows self from the point of view of MONEY and PROSPERITY",
     "For timing financial matters of a businessman, Hora Lagna is more important than regular Lagna. Dasa activating Hora Lagna = financial events. PVR's tool for wealth timing.", "mixed"),
    ("pvr_ghati_lagna", "Ghati Lagna shows self from the point of view of FAME, POWER, and AUTHORITY",
     "For timing career/political events, Ghati Lagna is more important. A politician's rise/fall is better timed through Ghati Lagna than regular Lagna. PVR's tool for power timing.", "mixed"),
    ("pvr_sree_lagna", "Sree Lagna is important for PROSPERITY and Lakshmi's blessings",
     "Sree Lagna (SL) is computed from Moon's nakshatra position. Planets aspecting SL and SL lord determine prosperity potential. Used in Sudasa (wealth dasa) for timing prosperity.", "mixed"),
]

for entry in PVR_YOGAS:
    if len(entry) == 4:
        rh, cond, desc, nature = entry
        ref = "PVR Textbook pp.139-155"
    else:
        rh, cond, desc = entry[:3]
        nature = "mixed"
        ref = "PVR Textbook"
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga' if 'yoga' in rh else 'jaimini' if 'lagna' in rh else 'timing',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.92,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# SAVE
merged = rules + new
with open(RULES_FILE, 'w', encoding='utf-8') as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

types = {}
for r in merged:
    t = r.get('rule_type','?')
    types[t] = types.get(t,0) + 1

print(f'Added {len(new)} rules from PVR Vedic Astrology Textbook')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nComplete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
