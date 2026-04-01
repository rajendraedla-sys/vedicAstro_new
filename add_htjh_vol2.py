"""Add rules from How to Judge Horoscope Vol 2 (Houses 7-12) by BV Raman"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# HOW TO JUDGE HOROSCOPE VOL 2 — Houses 7-12
# Read from BV Raman, pages 10-470
# ══════════════════════════════════════════════════════════════════

HTJH2 = [
    # === 7TH HOUSE - MARRIAGE (pp.10-80) ===
    ("htjh2_marriage_happy", "7th lord strong in kendra/trikona + Venus unafflicted + benefic in 7th or aspecting", "Happy marriage, beautiful/virtuous spouse, harmonious partnership. The stronger the 7th lord, the better the marriage.", "benefic", "How to Judge Vol 2 Ch.7"),
    ("htjh2_marriage_delayed", "Saturn aspects or occupies 7th house, OR 7th lord with Saturn, OR Venus combust", "Marriage delayed beyond normal age. If Saturn is yoga karaka, delay but eventual good marriage.", "mixed", "How to Judge Vol 2 Ch.7"),
    ("htjh2_marriage_discord", "Mars in 7th (Kuja Dosha) OR malefic in 7th without benefic aspect", "Marital discord, aggressive spouse, possible separation. Mars in 7th specifically creates dominating spouse.", "malefic", "How to Judge Vol 2 Ch.7"),
    ("htjh2_marriage_multiple", "Venus in dual sign + 7th lord in dual sign + 7th house is dual sign", "Multiple marriages or relationships. Each dual element adds to the possibility.", "mixed", "How to Judge Vol 2 Ch.7"),
    ("htjh2_marriage_timing_venus", "Marriage most likely during dasha of: 7th lord, Venus, planet aspecting/in 7th, or lord of sign occupied by Venus", "Timing of marriage is primarily through 7th lord dasha, Venus dasha, or connecting planet dashas.", "mixed", "How to Judge Vol 2 Ch.7"),
    ("htjh2_spouse_direction", "7th lord's sign determines direction spouse comes from: Fire=East, Earth=South, Air=West, Water=North", "Direction and distance of spouse from native's birthplace can be estimated from 7th lord's sign element.", "mixed", "How to Judge Vol 2 Ch.7"),
    ("htjh2_navamsa_7th", "Quality of married life judged from D9 (Navamsa) 7th house and its lord", "D9 chart is crucial for marriage analysis. D9 7th lord strong = good spouse. D9 7th afflicted = marriage problems despite good rasi chart.", "mixed", "How to Judge Vol 2 Ch.7"),

    # === 8TH HOUSE - LONGEVITY (pp.80-190) ===
    ("htjh2_longevity_short", "8th lord in lagna + lagna lord in 8th (exchange) + no benefic involvement", "Short life indicated. Additional malefic connections shorten further. Jupiter's aspect can save.", "malefic", "How to Judge Vol 2 Ch.8"),
    ("htjh2_longevity_long", "8th lord strong + Saturn strong (longevity karaka) + benefics in kendras", "Long life. Saturn as natural longevity significator in strength is the primary indicator.", "benefic", "How to Judge Vol 2 Ch.8"),
    ("htjh2_death_timing", "Death typically in dasha of: 2nd lord (primary maraka), 7th lord (secondary maraka), or planet in 2nd/7th", "Maraka planets are lords of 2nd and 7th. Their dashas are the most dangerous for life. Jupiter's involvement gives a reprieve.", "malefic", "How to Judge Vol 2 Ch.8"),
    ("htjh2_accident_prone", "Mars in 8th + Rahu/Ketu involved + 8th lord with malefic", "Native is accident-prone. Surgical interventions likely. Blood disorders. Sudden events in life.", "malefic", "How to Judge Vol 2 Ch.8"),
    ("htjh2_inheritance", "8th lord well-placed + benefic in 8th + 8th lord connected to 2nd/11th", "Inheritance, insurance claims, sudden windfall. Wealth from unexpected/hidden sources.", "benefic", "How to Judge Vol 2 Ch.8"),

    # === 9TH HOUSE - FORTUNE (pp.190-240) ===
    ("htjh2_fortune_great", "9th lord in kendra/trikona + Jupiter strong + Sun (father karaka) well-placed", "Great fortune, lucky father, dharmic nature, long-distance travel for benefit, higher education.", "benefic", "How to Judge Vol 2 Ch.9"),
    ("htjh2_fortune_foreign", "9th lord in 12th or 12th lord in 9th + Rahu connected to 9th house", "Fortune through foreign lands. International career or settlement abroad. Travel brings luck.", "benefic", "How to Judge Vol 2 Ch.9"),
    ("htjh2_father_health", "Sun afflicted + 9th lord in 6/8/12 + malefic in 9th", "Father's health or longevity affected. Father may die early or be estranged.", "malefic", "How to Judge Vol 2 Ch.9"),
    ("htjh2_guru_spiritual", "9th lord strong + Jupiter in kendra + 9th house with benefic", "Strong guru/teacher connection. Spiritual progress. Higher education in philosophy/religion.", "benefic", "How to Judge Vol 2 Ch.9"),

    # === 10TH HOUSE - CAREER (pp.240-370) ===
    ("htjh2_career_government", "Sun strong in 10th + 10th lord in kendra + lagna lord powerful", "Government career, authority position, administrative role. Sun in 10th = natural authority.", "benefic", "How to Judge Vol 2 Ch.10"),
    ("htjh2_career_business", "Mercury + Venus strong in kendras + 10th lord connected to 2nd/11th", "Business career, commerce, trade. Mercury gives intellect, Venus gives client relations.", "benefic", "How to Judge Vol 2 Ch.10"),
    ("htjh2_career_medical", "Mars + Ketu connected to 10th + 6th lord involvement", "Medical/surgical career, dentistry, pharmacy. Mars for surgery, Ketu for diagnosis.", "benefic", "How to Judge Vol 2 Ch.10"),
    ("htjh2_career_legal", "Jupiter + Saturn + Mercury connected to 10th house/lord", "Legal career, judiciary, magistrate, philosopher. Saturn gives justice, Jupiter gives wisdom.", "benefic", "How to Judge Vol 2 Ch.10"),
    ("htjh2_career_arts", "Venus strong + connected to 10th + Moon involvement", "Arts, entertainment, music, dance, fashion, cosmetics career. Venus dominates creative professions.", "benefic", "How to Judge Vol 2 Ch.10"),
    ("htjh2_career_technology", "Rahu/Mercury connected to 10th + Saturn involvement", "Technology, IT, engineering, research career. Rahu = unconventional technology, Saturn = discipline.", "benefic", "How to Judge Vol 2 Ch.10"),
    ("htjh2_career_change", "10th lord in movable sign + Rahu aspects 10th + multiple planets influence 10th", "Career changes, multiple professions. Each planet influencing 10th adds a career dimension.", "mixed", "How to Judge Vol 2 Ch.10"),
    ("htjh2_career_fame", "Amala Yoga (benefic in 10th from lagna/moon) + 10th lord unafflicted", "Fame in profession. Public recognition. Unblemished career reputation.", "benefic", "How to Judge Vol 2 Ch.10"),

    # === 11TH HOUSE - GAINS (pp.370-420) ===
    ("htjh2_gains_steady", "11th lord strong in own/exalt + benefic in 11th + 11th lord connected to 2nd", "Steady, continuous income growth. Multiple sources of gain. Desires fulfilled.", "benefic", "How to Judge Vol 2 Ch.11"),
    ("htjh2_gains_windfall", "Jupiter exalted + connected to 8th/11th + Rahu in 11th", "Sudden windfall, lottery-like gains, inheritance, insurance. Unexpected wealth.", "benefic", "How to Judge Vol 2 Ch.11"),
    ("htjh2_gains_elder_sibling", "11th lord strong + benefic in 11th + no malefic affliction", "Supportive elder siblings. Gains through friends and social network.", "benefic", "How to Judge Vol 2 Ch.11"),
    ("htjh2_gains_blocked", "11th lord in 6/8/12 + malefic in 11th + no benefic aspect", "Income blocked, desires unfulfilled, elder siblings troubled, social network unsupportive.", "malefic", "How to Judge Vol 2 Ch.11"),

    # === 12TH HOUSE - LOSSES/MOKSHA (pp.420-470) ===
    ("htjh2_expenses_charitable", "12th lord strong + Jupiter aspect on 12th + benefic in 12th", "Expenses on charity, religion, spiritual pursuits. Foreign travel for spiritual purposes.", "benefic", "How to Judge Vol 2 Ch.12"),
    ("htjh2_expenses_wasteful", "12th lord weak + malefic in 12th + 12th lord with 6th/8th lord", "Wasteful expenses, hospitalization, imprisonment, losses through deception.", "malefic", "How to Judge Vol 2 Ch.12"),
    ("htjh2_foreign_settlement", "12th lord connected to lagna/10th + Rahu in 12th or 4th + 9th lord involvement", "Foreign settlement, career abroad, life away from motherland.", "mixed", "How to Judge Vol 2 Ch.12"),
    ("htjh2_moksha_potential", "Ketu in 12th + Jupiter aspects + 12th lord in kendra with benefic", "Moksha potential. Spiritual liberation. Final emancipation. The highest achievement in Hindu philosophy.", "benefic", "How to Judge Vol 2 Ch.12"),
    ("htjh2_sleep_bed", "Venus strong + 12th house with benefic + Moon well-placed", "Good sleep, comfortable bed, sexual pleasure. Venus in 12th = excellent for bed comforts.", "benefic", "How to Judge Vol 2 Ch.12"),
    ("htjh2_imprisonment", "12th lord with 6th lord + Saturn in 12th + Rahu involved", "Risk of imprisonment, confinement, hospitalization. Bondage in some form.", "malefic", "How to Judge Vol 2 Ch.12"),
]

for rh, cond, desc, nature, ref in HTJH2:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'yoga',
            'domain': 'marriage' if '7th' in rh or 'marriage' in rh else 'career' if '10th' in rh or 'career' in rh else 'health' if '8th' in rh or 'longevity' in rh else 'wealth' if '11th' in rh or 'gain' in rh else 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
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

print(f'Added {len(new)} rules from How to Judge Vol 2')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
