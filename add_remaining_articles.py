"""Remaining article rules - D10, D60, BCP, Cancer, Dharma-Karma, etc."""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# DASHAMSHA (D10) CAREER RULES (from article, 11 pages)
# ══════════════════════════════════════════════════════════════════

D10 = [
    ("d10_lagna_benefic", "D10 Lagna aspected by benefics = career on good base", "Strong D10 lagna with benefic aspects indicates solid career foundation. Necessary condition for professional success.", "benefic"),
    ("d10_kendra_milestone", "Planets in kendra of D10 = career milestones during their dasha", "Periods of planets in D10 kendras are career milestone periods — promotions, major projects, recognition.", "benefic"),
    ("d10_strong_lagna", "Strong D10 lagna assures a profession/vocation", "Without strong D10 lagna, native may struggle to find direction in career. Strong lagna = clear professional identity.", "benefic"),
    ("d10_10th_strong", "Strong 10th house and 10th lord in D10 = expert in work", "D10 10th house strength determines level of professional expertise and authority in chosen field.", "benefic"),
    ("d10_promotion", "Strong 10th house + 10th lord in their dasha + lagna lord dasha = promotion", "Promotions are timed through D10: when 10th lord or D10 lagna lord dasha runs with supporting transit.", "benefic"),
    ("d10_4th_comfort", "D10 4th house = overall comfort and happiness in career", "D10 4th house shows workplace environment satisfaction. Benefics here = comfortable work environment.", "benefic"),
    ("d10_8th_problems", "D10 8th house = problems in career, concealed activities", "D10 8th house indicates career crises, hidden workplace politics, sudden career changes.", "malefic"),
    ("d10_10th_lord_trik", "D10 10th lord in 6th/8th/12th = career problems during its dasha", "D10 10th lord in dusthana indicates career struggles, job loss, or career dead-end during its period.", "malefic"),
    ("d10_lagna_signs_career", "D10 lagna sign determines career nature: Fire=leadership, Earth=practical, Air=intellectual, Water=healing", "Aries D10=fire/military, Taurus=practical/finance, Gemini=communication, Cancer=nurturing/medicine, Leo=authority, Virgo=analytical, Libra=law/arts, Scorpio=research/transformation, Sagittarius=teaching/law, Capricorn=administration, Aquarius=technology/service, Pisces=spiritual/water.", "mixed"),
]

for rh, cond, desc, nature in D10:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'divisional', 'domain': 'career',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'D10 Dashamsha article + PVR Narasimha Rao'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# CANCER (DISEASE) ASTROLOGICAL INDICATORS (from article, 17 pages)
# ══════════════════════════════════════════════════════════════════

CANCER_RULES = [
    ("cancer_saturn_rahu_key", "In ALL cases of cancer ailments, Saturn and Rahu play key role",
     "Saturn (chronic disease) + Rahu (mysterious/malignant) combination is THE primary cancer indicator. Their conjunction, mutual aspect, or combined influence on 6th/8th house = cancer risk. Confirmed across 60 studied horoscopes.", "malefic"),
    ("cancer_brain_mars_aries", "Brain cancer: Mars (head ruler) afflicted + Aries (Kalapurusha head) afflicted + Saturn/Rahu involvement",
     "Brain tumor: Mars (head karaka) debilitated or afflicted + Aries sign (natural head) under malefic influence + Saturn/Rahu completing the cancer triangle. Diagnosed in Sun dasha often.", "malefic"),
    ("cancer_breast_moon_cancer", "Breast cancer: Moon (breast karaka) afflicted + Cancer sign (4th Kalapurusha) afflicted + Saturn/Rahu",
     "Breast cancer: Moon = natural karaka for breast. Cancer sign = 4th house of Kalapurusha (chest). Moon afflicted by Saturn+Rahu with connection to 4th house = breast cancer indicator.", "malefic"),
    ("cancer_bone_sun_saturn", "Bone cancer: Sun (bone karaka) debilitated + Saturn (skeleton/chronic) + Rahu in connected houses",
     "Bone cancer: Sun rules bones. Sun debilitated or weak + Saturn (chronic skeleton disease) + Rahu (malignant) = bone cancer combination. Often diagnosed in Rahu dasha.", "malefic"),
    ("cancer_6th_8th_affliction", "6th lord + 8th lord + lagna lord all under Saturn-Rahu influence = cancer risk",
     "Triple affliction: 6th (disease) + 8th (chronic/death) + lagna (body) lords all connected to Saturn-Rahu axis. The specific body part affected = determined by the sign/house involved.", "malefic"),
    ("cancer_timing_rahu_dasha", "Cancer typically diagnosed during Rahu dasha or Saturn dasha when both afflict health houses",
     "Timing: Rahu dasha with Saturn antardasha, or Saturn dasha with Rahu antardasha, or dasha of planet connected to Saturn-Rahu axis. Transit of Saturn/Rahu over 6th/8th from Moon triggers diagnosis.", "malefic"),
]

for rh, cond, desc, nature in CANCER_RULES:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'medical', 'domain': 'health',
            'condition': {'planets': ['Saturn', 'Rahu'], 'houses': [6, 8], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Cancer Diagnosis Through Medical Astrology article (60 horoscopes studied)'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# BHRIGU CHAKRA PADDHATI (BCP) — from article, 11 pages
# ══════════════════════════════════════════════════════════════════

BCP = [
    ("bcp_principle", "Bhrigu Chakra Paddhati: progress 1 sign per year from natal chart starting from lagna = age 1",
     "BCP timing: Lagna sign = age 1. Next sign = age 2. And so on through all 12 signs. After 12 years, cycle repeats: 13th year = lagna sign again. The planets in each sign and their transits determine events for that age.", "mixed"),
    ("bcp_transit_activation", "When the BCP-progressed sign matches a sign containing significant natal planets, events manifest",
     "At age 25 (25 mod 12 = 1, so lagna sign): events related to lagna planets occur. At age 31 (31 mod 12 = 7, so 7th sign): marriage/partnership events. The natal planets in each sign determine WHAT happens at that age.", "mixed"),
    ("bcp_vimshottari_confirm", "BCP events must be confirmed by Vimshottari dasha for accurate timing",
     "BCP alone is insufficient. Use BCP to identify the YEAR, then Vimshottari dasha to identify the MONTH. Both must agree for event to manifest. BCP gives the age, dasha gives the sub-timing.", "mixed"),
]

for rh, cond, desc, nature in BCP:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'timing', 'domain': 'timing',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Bhrigu Chakra Paddhati article'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# ADDITIONAL ARTICLE RULES (from reading multiple articles)
# ══════════════════════════════════════════════════════════════════

MISC_ARTICLES = [
    # Debilitated planets article (7 pages read)
    ("debil_great_exception", "Parashara's Great Exception: debilitated planets in kendra can give Raja Yoga results",
     "BPHS exception rule: Even a debilitated planet in 1st/4th/7th/10th house CAN give raja yoga results IF other conditions support. The debilitation gives initial struggle, then kendra placement gives rise. Many great leaders have debilitated planets in kendras.", "mixed"),

    # Chara Dasha article (10 pages read)
    ("chara_dasha_rasi_strength", "In Chara Dasha: the RASI (sign) is the dasha lord, not a planet. Read results from sign as temporary lagna",
     "During Aries Chara Dasha: treat Aries as temporary lagna. 7th from Aries = marriage events. 10th from Aries = career. The planets in and aspecting (by rasi aspects) Aries determine results.", "mixed"),

    # Excellence in studies article (7 pages read)
    ("edu_excellence_mercury_jupiter", "Mercury + Jupiter connection to 4th/5th/9th houses = excellence in studies",
     "Academic excellence requires: (1) Mercury strong (intelligence), (2) Jupiter strong (wisdom/guru), (3) 4th house strong (education foundation), (4) 5th house strong (intellect), (5) 9th house strong (higher learning). All five aligned = academic brilliance.", "benefic"),
    ("edu_break_saturn_mars_4th", "Saturn/Mars/Rahu afflicting 4th house or Mercury = education breaks",
     "Education interrupted when: Saturn restricts 4th (delays), Mars inflames 4th (conflict), or Rahu confuses 4th (wrong direction). Mercury afflicted = intelligence blocked. Timing: these planets' dasha + transit over 4th.", "malefic"),

    # Dasha Lagna Key article (16 pages read)
    ("dasha_lagna_key", "The sign occupied by Mahadasha lord becomes 'Dasha Lagna' — read ALL houses from there",
     "During any Mahadasha: the sign containing the Mahadasha lord = temporary ascendant (Dasha Lagna). 2nd from there = finances during dasha, 7th = marriage, 10th = career. This gives MUCH more detailed dasha interpretation than just 'Sun dasha = Sun results'.", "mixed"),

    # Fate and Fortune article (12 pages read)
    ("fate_fortune_5th_9th", "5th house = Poorva Punya (past life merit), 9th house = Bhagya (fortune). Both together = greatest blessing",
     "5th house shows what karma you earned in past lives. 9th house shows what fortune you receive in this life. When 5th and 9th lords are connected (conjunction/exchange/aspect), past merit converts to present fortune = luckiest combination.", "benefic"),
]

for entry in MISC_ARTICLES:
    if len(entry) == 4:
        rh, cond, desc, nature = entry
    else:
        rh, cond, desc = entry[:3]
        nature = "mixed"
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'yoga' if 'yoga' in rh or 'excellence' in rh or 'fortune' in rh else 'timing' if 'dasha' in rh or 'chara' in rh else 'medical' if 'cancer' in rh else 'dignity',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Various articles from astropdfdb'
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

print(f'Added {len(new)} rules from remaining articles')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nFinal breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
