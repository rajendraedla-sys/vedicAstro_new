"""Final batch of article rules - Navamsa, Pushkar, Prashna, Nodes, Retrograde, Karmic, D2, D3"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# NAVAMSA (D9) DETAILED RULES (from CS Patel article, 27+9 pages)
# ══════════════════════════════════════════════════════════════════

NAVAMSA = [
    ("d9_vargottama_power", "Planet in same sign in Rasi AND Navamsa = Vargottama — extremely strong",
     "Vargottama planet gives 100% of its results. Even a debilitated planet gains significant strength if Vargottama. Vargottama Lagna = strongest possible Lagna. All 7 planets Vargottama = great king (extraordinarily rare).", "benefic"),
    ("d9_marriage_primary", "D9 (Navamsa) is the PRIMARY chart for marriage and dharma analysis",
     "D9 shows: (1) Nature of spouse, (2) Quality of married life, (3) Dharmic path, (4) Inner spiritual nature. A badly placed 7th lord in Rasi but well-placed in D9 = marriage eventually works. Well in Rasi but bad in D9 = unhappy marriage despite appearing good.", "mixed"),
    ("d9_lagna_spouse", "D9 Lagna shows native's inner nature; D9 7th house shows spouse's true nature",
     "D9 Lagna = who you REALLY are inside (vs Rasi Lagna = external self). D9 7th house = who your spouse REALLY is. D9 7th lord strong = good inner spouse quality. D9 7th afflicted = spouse has internal issues regardless of external appearance.", "mixed"),
    ("d9_pushkar_navamsa", "Planets in Pushkar Navamsa positions are considered VERY auspicious",
     "Pushkar Navamsas: Fire signs=7th+9th navamsa, Earth signs=3rd+5th, Air signs=6th+8th, Water signs=1st+5th. Planets in these specific navamsa positions gain extraordinary benefic power. 24 out of 108 navamsa quarters are Pushkar = ~22% chance.", "benefic"),
    ("d9_pushkar_bhaga", "Pushkar Bhaga: specific degrees within each sign that are extremely auspicious",
     "Pushkar Bhaga degrees: Aries=21°, Taurus=14°, Gemini=18°, Cancer=8°, Leo=19°, Virgo=9°, Libra=24°, Scorpio=11°, Sagittarius=23°, Capricorn=14°, Aquarius=19°, Pisces=9°. Planets at these EXACT degrees are enormously powerful and auspicious.", "benefic"),
    ("d9_last_navamsa_bad", "Planet in the LAST navamsa of a sign is NOT considered auspicious (unless Vargottama)",
     "Last navamsa = exhausted energy. The planet has traversed the entire sign and is 'tired'. Results diminish. EXCEPTION: if the last navamsa happens to be Vargottama, it becomes strong instead.", "malefic"),
    ("d9_rising_navamsa", "Chara signs: 1st navamsa rising = chief of family. Sthira: 5th navamsa. Dwiswabhavi: 9th navamsa",
     "The specific rising navamsa based on sign type indicates leadership in family. These are called 'Udit' (rising) navamsas — natives born with these become heads of their family or community.", "benefic"),
]

for rh, cond, desc, nature in NAVAMSA:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'divisional', 'domain': 'marriage',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'CS Patel Navamsa in Astrology + Pushkar Navamsa Notes'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# RAHU-KETU (NODES) DETAILED RULES (from article, 14 pages)
# ══════════════════════════════════════════════════════════════════

NODES = [
    ("nodes_chameleon", "Rahu and Ketu are chameleons — they take on the qualities of planets they conjoin or whose signs they occupy",
     "Nodes have no independent nature. Rahu with Jupiter = acts like amplified Jupiter (wisdom expanded). Rahu with Mars = amplified Mars (aggression/accidents). Ketu with Venus = detachment from pleasures. The SIGN lord and CONJUNCT planet determine node behavior.", "mixed"),
    ("nodes_rahu_amplifies", "Rahu AMPLIFIES the planet it conjuncts — both positive and negative qualities magnified",
     "Rahu with a well-placed planet magnifies its positive results enormously. Rahu with an afflicted planet magnifies suffering. When Rahu is with a planet in its own sign, that planet becomes 'incredibly powerful' (as seen in martial arts champions, tech billionaires).", "mixed"),
    ("nodes_ketu_separates", "Ketu SEPARATES the native from whatever it touches — creates detachment and past-life mastery",
     "Ketu in 7th = detached from marriage (or past-life mastery in relationships). Ketu in 10th = detached from career (or already mastered authority in past life). Ketu gives spiritual insight INTO whatever house it occupies but takes away material attachment to it.", "mixed"),
    ("nodes_rahu_kendra_yoga", "When Rahu is in kendra with a planet ruling houses 1, 5, or 9 = success in life",
     "Rahu in angular house with a trikona lord creates a powerful yoga. Rahu amplifies the fortune/dharma energy of the trikona lord. Many successful people have Rahu in kendra with 9th lord (fortune amplified).", "benefic"),
    ("nodes_axis_life_direction", "Rahu-Ketu axis shows life's PRIMARY karmic direction: Rahu = where you're GOING, Ketu = where you've BEEN",
     "Rahu's house/sign = soul's current life mission, obsession, growth area. Ketu's house/sign = past-life mastery, what you already know, what you're letting go of. The axis defines the fundamental tension in life between comfort zone (Ketu) and growth edge (Rahu).", "mixed"),
    ("nodes_rahu_dasha_foreign", "Rahu dasha often brings foreign connections, technology, unconventional events, sudden changes",
     "Rahu 18-year dasha is the most transformative period. Typical events: foreign travel/settlement, technology career, unconventional relationships, sudden rise or fall, obsessive pursuits. The SIGN Rahu occupies determines the specific nature of transformation.", "mixed"),
    ("nodes_ketu_dasha_spiritual", "Ketu dasha brings detachment, spiritual growth, past-life resolution, mysterious events",
     "Ketu 7-year dasha often feels like 'losing grip' on material life. Events: spiritual initiation, career ending, relationship detachment, mysterious health issues, intuitive abilities awakening. Best period for meditation and inner work.", "mixed"),
]

for rh, cond, desc, nature in NODES:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'general',
            'condition': {'planets': ['Rahu', 'Ketu'], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Rahu-Ketu Nodes article + classical texts'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# PRASHNA (HORARY) ASTROLOGY RULES (from article, 10 pages)
# ══════════════════════════════════════════════════════════════════

PRASHNA = [
    ("prashna_principle", "Prashna chart = chart cast at moment of asking a question. Analyzed like natal chart for that specific question",
     "The formation of a question in mind = pregnancy. Asking the question = birth. Therefore the chart at that moment reveals the answer. Used when birth details unavailable OR for immediate specific questions.", "mixed"),
    ("prashna_lagna_querent", "In Prashna: Lagna represents the querent, 7th represents the matter asked about or the opponent",
     "If asking about marriage: 7th is spouse. If about career: 10th is career. If about court case: 7th is opponent. The strength of Lagna vs the relevant house determines the outcome in favor or against the querent.", "mixed"),
    ("prashna_moon_key", "Moon's condition in Prashna chart is the MOST important single factor",
     "Strong Moon in Prashna = favorable answer. Weak/afflicted Moon = unfavorable. Moon in kendra = quick result. Moon in dusthana = obstacles. Moon with benefics = good outcome. Moon with malefics = bad outcome.", "mixed"),
    ("prashna_timing_answer", "The time when the question will be answered/resolved = determined by lagna lord's position",
     "Lagna lord in movable sign = quick answer (days). Fixed sign = slow (months). Dual sign = moderate (weeks). Lagna lord in kendra = very quick. In 12th = long delay or never.", "mixed"),
]

for rh, cond, desc, nature in PRASHNA:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Essence of Prashna Techniques article'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# KARMIC ASTROLOGY — Sun in each sign's karmic lesson (from article, 8 pages)
# ══════════════════════════════════════════════════════════════════

KARMIC = [
    ("karma_aries", "Sun in Aries: Soul learning about individual identity, leadership, courage", "Karmic lesson: asserting self without aggression. Past life: may have been passive/dependent. This life: learning to lead, initiate, be brave. Shadow: selfishness, aggression.", "mixed"),
    ("karma_taurus", "Sun in Taurus: Soul learning about security, values, material world", "Karmic lesson: building genuine security without possessiveness. Past life: may have been impoverished or overly materialistic. This life: learning true value. Shadow: greed, stubbornness.", "mixed"),
    ("karma_gemini", "Sun in Gemini: Soul exploring communication, versatility, knowledge", "Karmic lesson: using communication honestly. Gemini can talk anyone into anything = much karma to reap. This life: learning truthful expression. Shadow: deception, superficiality.", "mixed"),
    ("karma_cancer", "Sun in Cancer: Soul exploring emotions, nurturing, family", "Karmic lesson: emotional maturity without dependency. Past life: family karma intense. This life: recognizing soul family, creating secure emotional base. Shadow: clinginess, emotional manipulation.", "mixed"),
    ("karma_leo", "Sun in Leo: Soul making its mark on the world through creative power", "Karmic lesson: power and creative self-expression without ego. Heart-centered sign. Past life: may have abused power. This life: learning heart-based leadership. Shadow: arrogance, attention-seeking.", "mixed"),
    ("karma_virgo", "Sun in Virgo: Soul learning service and discrimination", "Karmic lesson: service without self-sacrifice, perfection without impossible standards. Past life: may have been a healer or servant. This life: learning healthy boundaries in service. Shadow: criticism, anxiety.", "mixed"),
    ("karma_libra", "Sun in Libra: Soul entering true relationship with another", "Karmic lesson: balancing self with other without losing identity. Past life relationship patterns repeat. This life: learning partnership. Shadow: people-pleasing, indecisiveness.", "mixed"),
    ("karma_scorpio", "Sun in Scorpio: Soul ready to explore dark places for transformation", "Karmic lesson: power, death, rebirth without destruction. Past life: intense power struggles. This life: alchemical transformation. Shadow: obsession, revenge, manipulation.", "mixed"),
    ("karma_sagittarius", "Sun in Sagittarius: Soul on a quest for understanding and truth", "Karmic lesson: seeking truth without imposing beliefs. Past life: may have been religious authority. This life: expanding horizons. Shadow: dogmatism, recklessness, preaching.", "mixed"),
    ("karma_capricorn", "Sun in Capricorn: Soul building structures and participating in society", "Karmic lesson: authority and structure without rigidity. Past life: authority figure. This life: wise use of social structures. Shadow: cold ambition, workaholism.", "mixed"),
    ("karma_aquarius", "Sun in Aquarius: Soul seeking revolution and humanitarian advancement", "Karmic lesson: revolution without alienation. Past life: revolutionary, scientist, astrologer. This life: using intellect for humanity. Shadow: emotional detachment, eccentricity.", "mixed"),
    ("karma_pisces", "Sun in Pisces: Soul has opportunity to move off the eternal wheel of karma", "Karmic lesson: surrender and compassion without martyrdom. Past life: spiritual seeker. This life: completing the karmic cycle. Shadow: escapism, victim mentality, confusion.", "mixed"),
]

for rh, cond, desc, nature in KARMIC:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'spiritual',
            'condition': {'planets': ['Sun'], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.82,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Karmic Astrology article + Judy Hall Past Life Astrology'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# HORA (D2) AND DREKKANA (D3) DIVISIONAL RULES
# ══════════════════════════════════════════════════════════════════

D2_D3 = [
    ("d2_sun_hora_wealth", "Planet in Sun's Hora (first 15° of odd signs, last 15° of even signs) = wealth through self-effort",
     "Sun Hora = Leo energy = wealth earned through leadership, authority, government, self-effort. Planets in Sun Hora in 2nd/11th = self-earned wealth.", "benefic"),
    ("d2_moon_hora_wealth", "Planet in Moon's Hora (last 15° of odd signs, first 15° of even signs) = wealth through public/others",
     "Moon Hora = Cancer energy = wealth through public dealing, inheritance, mother, property, liquid assets. Planets in Moon Hora in 2nd/11th = wealth from others.", "benefic"),
    ("d3_drekkana_siblings", "Drekkana (D3) chart is used specifically for siblings, courage, and the 3rd house matters",
     "D3 1st house = elder sibling. D3 7th house = younger sibling. D3 lagna lord strong = good courage. Benefics in D3 = supportive siblings. Mars strong in D3 = exceptional courage and initiative.", "mixed"),
]

for rh, cond, desc, nature in D2_D3:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'divisional', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Hora and Drekkana articles + BPHS'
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

print(f'Added {len(new)} rules from final article batch')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nFinal complete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
