"""Add rules from Jataka Parijata Vol 2 + Bhrigu Nandi Nadi + Uttara Kalamrita reading"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# BHRIGU NANDI NADI PRINCIPLES (from reading pp.4-306)
# These are planet-conjunction combination rules unique to Nadi system
# ══════════════════════════════════════════════════════════════════

NADI_RULES = [
    # === Core Nadi Principles ===
    ("nadi_sun_venus_conj", "Sun conjunct Venus in any house", "Father is fortunate, native connected to luxury/beauty industry. Government + arts combination. If Saturn also involved: father serves in government institution.", "mixed", "Bhrigu Nandi Nadi"),
    ("nadi_sun_mercury_conj", "Sun conjunct Mercury in any house", "Father is learned, native has good education. Government + communication. Native may serve in education sector or administrative writing.", "benefic", "Bhrigu Nandi Nadi"),
    ("nadi_sun_saturn_conj", "Sun conjunct Saturn in any house", "Father faces hardships, delayed recognition. Native struggles with authority. Government + discipline conflict. Late success in career.", "malefic", "Bhrigu Nandi Nadi"),
    ("nadi_sun_mars_conj", "Sun conjunct Mars in any house", "Father is courageous/military. Native has strong willpower, leadership through action. Government + aggression. Property through government.", "mixed", "Bhrigu Nandi Nadi"),
    ("nadi_sun_jupiter_conj", "Sun conjunct Jupiter in any house", "Father is learned/religious. Native has Guru's blessings + government favor. Most auspicious Sun combination. Teaching, advisory roles.", "benefic", "Bhrigu Nandi Nadi"),
    ("nadi_sun_rahu_conj", "Sun conjunct Rahu in any house (Grahan Yoga on Sun)", "Father troubled by unconventional circumstances. Native has ego confusion, foreign father connection. Government position through unconventional path.", "malefic", "Bhrigu Nandi Nadi"),
    ("nadi_moon_saturn_conj", "Moon conjunct Saturn in any house (Visha Yoga)", "Mother faces chronic health issues. Native has depression tendency, emotional restriction. Called Iswaramsa in Nadi — spiritual through suffering.", "malefic", "Bhrigu Nandi Nadi"),
    ("nadi_moon_mars_conj", "Moon conjunct Mars in any house (Chandra-Mangala Yoga)", "Wealth through enterprise but emotional aggression. Mother is strong-willed. Property gains. Blood pressure issues for native and mother.", "mixed", "Bhrigu Nandi Nadi"),
    ("nadi_moon_jupiter_conj", "Moon conjunct Jupiter in any house", "Mother is religious/learned. Native has excellent emotional intelligence. Best placement for wealth and wisdom. Children prosper.", "benefic", "Bhrigu Nandi Nadi"),
    ("nadi_moon_venus_conj", "Moon conjunct Venus in any house", "Mother is beautiful/artistic. Native has strong aesthetic sense, comfortable life. Marriage to beautiful person. Luxury through emotional connections.", "benefic", "Bhrigu Nandi Nadi"),
    ("nadi_moon_rahu_conj", "Moon conjunct Rahu in any house (Grahan Yoga on Moon)", "Mother has mysterious health issues. Native has mental anxiety, phobias, psychic sensitivity. Foreign mother connection. Emotional manipulation.", "malefic", "Bhrigu Nandi Nadi"),
    ("nadi_moon_ketu_conj", "Moon conjunct Ketu in any house", "Mother is spiritual/detached. Native has psychic abilities, past-life emotional patterns. Excellent for meditation but difficult for material emotions.", "mixed", "Bhrigu Nandi Nadi"),
    ("nadi_jupiter_venus_conj", "Jupiter conjunct Venus in any house", "Immense wealth and luxury. Marriage is prosperous. Called Lakshmi Yoga by Nadi texts. Children are beautiful and educated. Best wealth combination.", "benefic", "Bhrigu Nandi Nadi"),
    ("nadi_jupiter_saturn_conj", "Jupiter conjunct Saturn in any house", "Wisdom through discipline. Delayed but lasting success. Called Brahma Yoga in some Nadi texts. Career in law, judiciary, administration.", "mixed", "Bhrigu Nandi Nadi"),
    ("nadi_jupiter_mars_conj", "Jupiter conjunct Mars in any house", "Guru-warrior combination. Property through righteous means. Victory in competition through wisdom. Children are active and successful.", "benefic", "Bhrigu Nandi Nadi"),
    ("nadi_jupiter_rahu_conj", "Jupiter conjunct Rahu in any house (Guru Chandal Yoga)", "Wisdom corrupted by ambition. Unorthodox beliefs. Foreign guru or spiritual confusion. Can give great material success but moral confusion.", "malefic", "Bhrigu Nandi Nadi"),
    ("nadi_jupiter_ketu_conj", "Jupiter conjunct Ketu in any house (Ganesh Yoga)", "Extremely spiritual combination. Past-life spiritual merit manifests. Moksha potential very high. Less material success but great inner peace.", "benefic", "Bhrigu Nandi Nadi"),
    ("nadi_venus_saturn_conj", "Venus conjunct Saturn in any house", "Marriage to older/serious person. Artistic discipline. Luxury comes late but lasts. Film/art industry through hard work. Delayed relationship satisfaction.", "mixed", "Bhrigu Nandi Nadi"),
    ("nadi_venus_mars_conj", "Venus conjunct Mars in any house", "Passionate relationships, possible multiple partners. Property + luxury combination. Creative energy. Can cause marital discord if in 7th.", "mixed", "Bhrigu Nandi Nadi"),
    ("nadi_venus_rahu_conj", "Venus conjunct Rahu in any house", "Foreign spouse possible. Unconventional relationships. Technology + arts. Film/media industry. Sudden wealth through luxury/beauty business.", "mixed", "Bhrigu Nandi Nadi"),
    ("nadi_mars_saturn_conj", "Mars conjunct Saturn in any house", "Most difficult conjunction. Accidents, surgery, chronic pain. Property disputes. Career obstacles. But if in 3rd/6th/10th/11th: victory after struggle.", "malefic", "Bhrigu Nandi Nadi"),
    ("nadi_mars_rahu_conj", "Mars conjunct Rahu in any house (Angarak Yoga)", "Explosive anger, accidents, technology + physical work. Foreign military/police. Very dangerous if in 1st/7th/8th. Sudden events.", "malefic", "Bhrigu Nandi Nadi"),
    ("nadi_saturn_rahu_conj", "Saturn conjunct Rahu in any house", "Maximum restriction + amplification of restriction. Foreign exile. Technology + discipline. Very slow progress. Hidden chronic diseases.", "malefic", "Bhrigu Nandi Nadi"),

    # === Nadi House-from-Planet Principle ===
    ("nadi_2nd_from_planet", "Planet in 2nd from another planet", "The 2nd planet influences the wealth/speech/family matters of the 1st planet's significations. Nadi reads charts planet-to-planet, not house-to-lagna.", "mixed", "Bhrigu Nandi Nadi Core Principle"),
    ("nadi_12th_from_planet", "Planet in 12th from another planet", "The 12th planet causes loss/expenditure to the 1st planet's significations. Key Nadi principle: 12th from any planet damages that planet.", "malefic", "Bhrigu Nandi Nadi Core Principle"),
    ("nadi_transit_conjunction", "When transit planet conjuncts natal planet (same sign)", "The transit triggers the natal planet's results. Nadi timing: events happen when Jupiter transits over key natal planets.", "mixed", "Bhrigu Nandi Nadi Core Principle"),

    # === Jataka Parijata Raja Yogas (from Vol 2 reading, pp.80-200) ===
    ("jp_raja_saturn_aquarius_4exalted", "Saturn in Aquarius as Lagna + 4 planets exalted", "Emperor is born. Extremely rare and powerful combination.", "benefic", "Jataka Parijata Vol 2, Sl.23"),
    ("jp_raja_mars_9th_5th", "Mars lord of 9th and 5th from Lagna, strong and unafflicted", "Native becomes commander or holds high military/police authority.", "benefic", "Jataka Parijata Vol 2"),
    ("jp_fever_1_6_lords_sun", "Lords of 1st and 6th conjunct Sun", "Produces fever and hot diseases. Medical astrology rule.", "malefic", "Jataka Parijata Vol 2, Sl.72"),
    ("jp_fever_1_6_lords_moon", "Lords of 1st and 6th conjunct Moon", "Accident in water or water-related illness.", "malefic", "Jataka Parijata Vol 2, Sl.72"),
    ("jp_fever_1_6_lords_mars", "Lords of 1st and 6th conjunct Mars", "Danger in war, hot boils, surgical conditions.", "malefic", "Jataka Parijata Vol 2, Sl.72"),
    ("jp_vargottama_aspects", "Moon or Lagna in Vargottama aspected by planets in 4th/7th/10th", "Very prosperous native. The Vargottama strengthens the point enormously.", "benefic", "Jataka Parijata Vol 2, Sl.5"),
    ("jp_bhadra_yoga_full", "Bhadra Yoga with commanding stature, lion-like face, broad chest, long arms", "King high-spirited, valorous, wealthy. Bhadra Mahapurusha in full expression.", "benefic", "Jataka Parijata Vol 2, Sl.62"),
    ("jp_avatara_raja", "Venus and Jupiter in kendras + exalted Saturn in kendra + movable lagna", "Avatara Raja Yoga — native becomes an exceptional ruler or authority.", "benefic", "Jataka Parijata Vol 2, Sl.160"),

    # === Uttara Kalamrita Rules (from reading pp.28-80) ===
    ("uk_mutual_relation_auspicious", "Planets mutually related (exaltation/own/friend sign, kendra Vargottama, aspect, conjunction) prove auspicious", "Mutual planetary relationships always enhance both planets' results. The more connections, the stronger.", "benefic", "Uttara Kalamrita Section 4"),
    ("uk_rahu_ketu_dual_sign_wealth", "Rahu/Ketu in dual signs + lords of those signs or Rahu/Ketu with kendra/kona lords", "During Rahu/Ketu dasha: wealth, power gained. If with 6/8/12 lords instead: loss and mother's side relatives suffer.", "mixed", "Uttara Kalamrita Sl.15-16"),
    ("uk_10th_saturn_adopted", "10th house and lord associated with/aspected by Saturn", "Native will have adopted sons. Saturn restricts biological children in 10th house context.", "mixed", "Uttara Kalamrita Sl.37"),
    ("uk_benefic_auspicious_ratio", "Venus=1/4, Full Moon+Jupiter=1/2, Full Moon+Jupiter together=3/4, all benefics combined=1 Rupa", "Graduated beneficence: benefics contribute proportionally. Venus is least beneficial, combined benefics are strongest.", "benefic", "Uttara Kalamrita"),
    ("uk_malefic_evil_ratio", "Waning Moon+malefic Mercury=1/4, Sun=1/2, Rahu+Mars=3/4, Ketu+Saturn=1 full malefic", "Graduated maleficence: malefics damage proportionally. Ketu+Saturn is most harmful combination.", "malefic", "Uttara Kalamrita"),
]

for rh, cond, desc, nature, ref in NADI_RULES:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'nadi' if 'nadi' in rh else 'yoga',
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

print(f'Added {len(new)} rules (Nadi + Jataka Parijata + Uttara Kalamrita)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
