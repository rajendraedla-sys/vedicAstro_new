"""Add rules from BV Raman How to Judge + Sarvartha Chintamani reading"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# BV RAMAN "HOW TO JUDGE HOROSCOPE" Vol 1 practical rules
# Read from pages 40-300, houses 1-6
# ══════════════════════════════════════════════════════════════════

HTJH_RULES = [
    # === PRACTICAL LAGNA ANALYSIS ===
    ("htjh_lagna_strong", "Lagna lord in kendra/trikona, aspected by benefics, lagna unafflicted", "Native has good health, personality, fame, and success in life. Strong foundation for all houses.", "benefic", "How to Judge Horoscope Vol 1"),
    ("htjh_lagna_weak", "Lagna lord in 6/8/12, afflicted by malefics, no benefic aspect", "Poor health, personality disorders, life filled with obstacles. Every other house result diminished.", "malefic", "How to Judge Horoscope Vol 1"),
    ("htjh_lagna_each_sign", "Each lagna sign gives specific physical and temperamental traits unique to that sign", "Aries: active, muscular, medium height. Taurus: stocky, pleasant. Gemini: tall, quick. Cancer: round face. Leo: broad shoulders. Virgo: slender. Libra: handsome. Scorpio: magnetic. Sagittarius: tall, athletic. Capricorn: thin, angular. Aquarius: tall, fair. Pisces: short, fleshy.", "mixed", "How to Judge Horoscope Vol 1 Ch.1"),

    # === WEALTH PRACTICAL RULES (2nd house) ===
    ("htjh_2nd_benefic_strong", "2nd lord strong in kendra/trikona + benefic in 2nd + 11th lord well placed", "Definite wealth accumulation. Multiple income sources. Good family support.", "benefic", "How to Judge Horoscope Vol 1 Ch.2"),
    ("htjh_2nd_dhana_primary", "Most important Dhana Yoga: 2nd lord + 11th lord in mutual kendra/trikona or exchange", "Primary wealth combination. Supplemented by Jupiter's strength and 9th lord connection.", "benefic", "How to Judge Horoscope Vol 1 Ch.2"),
    ("htjh_2nd_speech", "Mercury/Jupiter in 2nd or aspecting 2nd with strength", "Sweet, learned, eloquent speech. Good for teaching, writing, public speaking careers.", "benefic", "How to Judge Horoscope Vol 1 Ch.2"),
    ("htjh_2nd_family_discord", "Malefic in 2nd without benefic aspect, 2nd lord in 6/8/12", "Family discord, harsh speech, financial problems. Teeth/eye issues. Poor eating habits.", "malefic", "How to Judge Horoscope Vol 1 Ch.2"),

    # === SIBLINGS PRACTICAL RULES (3rd house) ===
    ("htjh_3rd_mars_strong", "Mars strong (own/exalt/kendra) + 3rd lord strong + benefic in 3rd", "Courageous native with supportive siblings. Success in communication, writing, short travels.", "benefic", "How to Judge Horoscope Vol 1 Ch.3"),
    ("htjh_3rd_loss_siblings", "Mars afflicted + 3rd lord in 6/8/12 + malefic in 3rd", "Loss or estrangement from siblings. Lack of courage. Communication failures.", "malefic", "How to Judge Horoscope Vol 1 Ch.3"),

    # === PROPERTY/EDUCATION PRACTICAL (4th house) ===
    ("htjh_4th_property", "4th lord strong + benefic in 4th + Moon strong + Venus well-placed", "Beautiful home, vehicles, good education, happy mother, domestic peace.", "benefic", "How to Judge Horoscope Vol 1 Ch.4"),
    ("htjh_4th_education", "4th lord in kendra with Mercury/Jupiter aspect, 4th house unafflicted", "High academic qualifications, love of learning, scholarly disposition.", "benefic", "How to Judge Horoscope Vol 1 Ch.4"),
    ("htjh_4th_loss_property", "4th lord in 6/8/12 + Mars/Saturn/Rahu in 4th", "Loss of property, domestic unhappiness, mother's ill health, vehicle accidents.", "malefic", "How to Judge Horoscope Vol 1 Ch.4"),

    # === CHILDREN PRACTICAL (5th house) ===
    ("htjh_5th_children_happy", "5th lord strong + Jupiter in kendra from 5th lord + benefic in 5th", "Many children who are devoted, educated, and successful. Happiness through progeny.", "benefic", "How to Judge Horoscope Vol 1 Ch.5"),
    ("htjh_5th_no_children", "5th lord in 6/8/12 + Saturn/Mars in 5th + Jupiter weak/afflicted", "Childlessness or delayed children. First child may have difficulties. Adoption possible.", "malefic", "How to Judge Horoscope Vol 1 Ch.5"),
    ("htjh_5th_intelligence", "Strong Mercury + 5th lord in kendra + Jupiter aspect on 5th", "Exceptional intelligence, advisory capacity, good at investments and speculation.", "benefic", "How to Judge Horoscope Vol 1 Ch.5"),

    # === ENEMIES/DISEASE PRACTICAL (6th house) ===
    ("htjh_6th_victory", "6th lord in 6th (Harsha) or in 8/12 + Mars in 3/6/11 from lagna", "Victory over enemies, strong immunity, success in competition, litigation wins.", "benefic", "How to Judge Horoscope Vol 1 Ch.6"),
    ("htjh_6th_chronic_disease", "6th lord in lagna or with lagna lord + malefic in 6th aspecting lagna", "Chronic diseases, recurring enemies, debts. The specific disease depends on the sign/planet involved.", "malefic", "How to Judge Horoscope Vol 1 Ch.6"),

    # === CAREER SOURCE BY PLANET (from Phaladeepika Ch.5 + How to Judge) ===
    ("career_source_sun", "Sun as strongest planet in 10th from lagna or moon", "Career through father, government, authority, politics, administration, gold.", "benefic", "Phaladeepika Ch.5 + How to Judge"),
    ("career_source_moon", "Moon as strongest planet in 10th from lagna or moon", "Career through mother, public dealing, travel, nursing, water-related, food, hotels.", "benefic", "Phaladeepika Ch.5"),
    ("career_source_mars", "Mars as strongest planet in 10th from lagna or moon", "Career through military, police, surgery, engineering, property, sports, fire.", "benefic", "Phaladeepika Ch.5"),
    ("career_source_mercury", "Mercury as strongest planet in 10th from lagna or moon", "Career through friends, communication, writing, teaching, commerce, accounting, IT.", "benefic", "Phaladeepika Ch.5"),
    ("career_source_jupiter", "Jupiter as strongest planet in 10th from lagna or moon", "Career through brothers, teaching, law, religion, advisory, banking, philosophy.", "benefic", "Phaladeepika Ch.5"),
    ("career_source_venus", "Venus as strongest planet in 10th from lagna or moon", "Career through wife, arts, luxury, entertainment, cosmetics, fashion, music, vehicles.", "benefic", "Phaladeepika Ch.5"),
    ("career_source_saturn", "Saturn as strongest planet in 10th from lagna or moon", "Career through servants/employees, mining, oil, agriculture, real estate, labor, industry.", "benefic", "Phaladeepika Ch.5"),

    # === SARVARTHA CHINTAMANI DASHA-IN-HOUSE RULES ===
    ("sc_mars_1st_dasha_malefic", "Mars in 1st house — during sub-periods of malefics: wounds, injuries, indigestion", "Mars in lagna makes the native accident-prone during malefic sub-periods. Benefic sub-periods give govt favor and happiness from brothers.", "mixed", "Sarvartha Chintamani Ch.12"),
    ("sc_mercury_debil_dasha", "Mercury in sign prior to debilitation during its ruling period", "Native suffers much, lacks discretion, affairs with other women, trouble through ruler/fire/thieves.", "malefic", "Sarvartha Chintamani"),
    ("sc_10th_9th_lords_mutual", "10th lord in 9th AND 9th lord strong with benefic aspect", "Native engaged in Japa (prayer), religious rites, becomes renowned for righteous deeds.", "benefic", "Sarvartha Chintamani"),
    ("sc_11th_strong_lord_dasha", "Strong 11th lord in own/exalt/kendra during its dasha", "Continuous growth in wealth, gains from multiple sources, desires fulfilled.", "benefic", "Sarvartha Chintamani"),
    ("sc_12th_weak_lord_dasha", "Weak 12th lord during its dasha", "Native suffers from excessive expenses, eye problems, imprisonment or hospitalization.", "malefic", "Sarvartha Chintamani"),
    ("sc_rahu_aquarius_lagna_malefic", "Rahu in Aquarius/Scorpio/Leo in lagna, aspected by malefics, no Jupiter aspect", "Native sent to death in 17th year. Very dangerous if Jupiter doesn't protect.", "malefic", "Sarvartha Chintamani Sl.65"),

    # === SPECIAL COMBINATION RULES (from multiple reading) ===
    ("special_sade_sati_start", "Saturn transiting 12th from natal Moon (Sade Sati begins)", "Mental stress, financial pressure, health concerns begin. First 2.5 years of 7.5 year cycle. Expenditure increases.", "malefic", "Classical transit rules"),
    ("special_sade_sati_peak", "Saturn transiting over natal Moon (Sade Sati peak)", "Maximum mental pressure, career changes, family discord. The most challenging 2.5 years. Mother's health may suffer.", "malefic", "Classical transit rules"),
    ("special_sade_sati_end", "Saturn transiting 2nd from natal Moon (Sade Sati ending)", "Financial pressure, speech issues, family problems. Gradually easing. Last 2.5 years.", "malefic", "Classical transit rules"),
    ("special_jupiter_transit_natal", "Jupiter transiting over natal Jupiter (Jupiter Return ~12 years)", "Expansion, growth, wisdom. New cycle of fortune begins. Major life decisions favorable.", "benefic", "Classical transit rules"),
    ("special_saturn_return", "Saturn transiting over natal Saturn (~29.5 year cycle)", "Major karmic checkpoint. Career restructuring, responsibility increases, maturity test. First return age ~29.", "mixed", "Classical transit rules"),
]

for rh, cond, desc, nature, ref in HTJH_RULES:
    if rh not in existing:
        cat = 'transit' if 'transit' in rh or 'sade_sati' in rh or 'saturn_return' in rh else 'yoga'
        new.append({
            'rule_hash': rh,
            'rule_type': cat,
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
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

print(f'Added {len(new)} rules (How to Judge + Sarvartha Chintamani + Career + Transit)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
