"""Rules from Scientific Hindu Astrology (BV Raman 521p) - read page by page"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# 2-PLANET CONJUNCTION EFFECTS (BV Raman pp.352-353)
# These are systematic AND different from Nadi rules (more personality-focused)
# ══════════════════════════════════════════════════════════════════

CONJ_2 = [
    ("conj_sun_moon", "Sun-Moon conjunction", "Submissive to wife, clever in every undertaking, daring, defective sight. Amavasya (new moon) birth if close conjunction. Personality dominated by ego-emotion tension.", "mixed"),
    ("conj_sun_mars", "Sun-Mars conjunction", "Famous, strong, energetic, intellectual, untruthful, accident-prone, irritable, daring. Pitta constitution. Government + military energy.", "mixed"),
    ("conj_sun_mercury", "Sun-Mercury conjunction (Budhaditya if Mercury not combust)", "Learning, strong, fickle, philosophical. If Mercury ahead of Sun = better. Mercury combust = speech/education issues despite intelligence.", "mixed"),
    ("conj_sun_jupiter", "Sun-Jupiter conjunction", "Religious, active, wealthy, liked by rulers. Teacher archetype. Father is religious/learned. Government + wisdom.", "benefic"),
    ("conj_sun_venus", "Sun-Venus conjunction", "Intelligent, attentive to wife's relatives, skilled in arts, loses eyesight gradually. Wealth after marriage. Love of dance. Venus likely combust.", "mixed"),
    ("conj_sun_saturn", "Sun-Saturn conjunction", "Sorrows from wife and children, attached to traditional dharma. Father-son conflict. Authority + discipline tension. Career through hardship.", "malefic"),
    ("conj_moon_mars", "Moon-Mars conjunction (Chandra-Mangala)", "Courageous, brave, defect in blood circulation, deceitful, love of painting. Wealth through enterprise. Emotional aggression.", "mixed"),
    ("conj_moon_mercury", "Moon-Mercury conjunction", "Skilled in poetry and arts, riches, overcome by women, righteous, fond of humour. Emotional intelligence. Business talent.", "benefic"),
    ("conj_moon_jupiter", "Moon-Jupiter conjunction (Gajakesari if in kendra)", "Loyal friend, righteous conduct, respects relatives, devoted to gods/elders, wealthy. Best personality combination.", "benefic"),
    ("conj_moon_venus", "Moon-Venus conjunction", "Fond of good clothes/flowers/scents, knowledge of duties, famous in community, indolent, skilled in trading. Luxury-loving.", "benefic"),
    ("conj_moon_saturn", "Moon-Saturn conjunction (Visha Yoga)", "Attached to older women, different conveyances, philosophical, fond of sacred lore, NOT wealthy, good following. Depression tendency.", "malefic"),
    ("conj_mars_mercury", "Mars-Mercury conjunction", "Real estate business, interest in traffic/engineering, works in metals, medical preparations, mathematics. Technical mind.", "mixed"),
    ("conj_mars_jupiter", "Mars-Jupiter conjunction", "Interest in sculpture, knowledge of sacred lore, eloquent, wise and skilled. Dharmic warrior. Property through wisdom.", "benefic"),
    ("conj_mars_venus", "Mars-Venus conjunction", "Licentious OR deeply attached to wife, mathematician, angry, gambling, untruthful. Passionate nature. Luxury through action.", "mixed"),
    ("conj_mars_saturn", "Mars-Saturn conjunction", "Skin trouble, accidents, love of magic, bad outlook/conduct, low work, untruthful. Most difficult conjunction. Internal tension.", "malefic"),
    ("conj_mercury_jupiter", "Mercury-Jupiter conjunction", "Wisdom, commonsense, interest in philosophy/law. Teaching talent. Best combination for education and advisory roles.", "benefic"),
    ("conj_mercury_venus", "Mercury-Venus conjunction", "Artistic intelligence, business in luxury goods, writing about beauty/arts. Commerce + aesthetics combination.", "benefic"),
    ("conj_mercury_saturn", "Mercury-Saturn conjunction", "Technical/analytical mind but pessimistic outlook. Engineering, mathematics, research. Slow but deep thinker.", "mixed"),
    ("conj_jupiter_venus", "Jupiter-Venus conjunction", "Wealth, knowledge, comfort. Best material combination. BUT Jupiter and Venus are mutual enemies — creates tension between wisdom and pleasure.", "benefic"),
    ("conj_jupiter_saturn", "Jupiter-Saturn conjunction", "Knowledge of various branches, healthy, authority, responsible. Wisdom through discipline. Judge, administrator, philosopher.", "mixed"),
    ("conj_venus_saturn", "Venus-Saturn conjunction", "Authorship, philosophical and religious enquiries. Art through discipline. Delayed marriage but lasting when it comes.", "mixed"),
]

for rh, cond, desc, nature in CONJ_2:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Scientific Hindu Astrology (BV Raman) pp.352-353'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# 3-PLANET CONJUNCTION EFFECTS (BV Raman pp.354-355)
# UNIQUE to this text — not found in any other book
# ══════════════════════════════════════════════════════════════════

CONJ_3 = [
    ("conj3_sun_moon_mars", "Sun-Moon-Mars triple conjunction", "Skilled in handling machines/bricks, sense of shame, fond of all kinds of work. Technical-emotional-action combination.", "mixed"),
    ("conj3_sun_moon_mercury", "Sun-Moon-Mercury triple conjunction", "Skilled, strong, interest in knowledge, governmental work, brave. Mechanical engineering aptitude. Authority + emotion + intellect.", "benefic"),
    ("conj3_sun_moon_jupiter", "Sun-Moon-Jupiter triple conjunction", "Anger, envy, service, wandering, firm intellect, fickle. Despite triple benefic energy — creates restlessness. Spiritual leadership potential.", "mixed"),
    ("conj3_sun_moon_venus", "Sun-Moon-Venus triple conjunction", "Fond of others' women and wealth, learned in many branches. Artistic + emotional + authoritative. Complex personality.", "mixed"),
    ("conj3_sun_moon_saturn", "Sun-Moon-Saturn triple conjunction", "Good knowledge of sexology, stubborn, serves others, poverty. Triple tension: ego+emotion+discipline. Difficult early life.", "malefic"),
    ("conj3_sun_mars_mercury", "Sun-Mars-Mercury triple conjunction", "Famous, skilled in warfare, daring, harsh speech, has money/wife/children. Military intelligence. Strategic mind.", "mixed"),
    ("conj3_sun_mars_jupiter", "Sun-Mars-Jupiter triple conjunction", "Skilled and eloquent speech, great wealth, truthful, equal to rulers. Best triple for authority + action + wisdom.", "benefic"),
    ("conj3_sun_mars_venus", "Sun-Mars-Venus triple conjunction", "Good family, beauty, wealth, eye-disease. Authority + passion + aesthetics. Creative leadership but health risk.", "mixed"),
    ("conj3_sun_mars_saturn", "Sun-Mars-Saturn triple conjunction", "Defective limb, poor, sickly, stubborn, no relatives. MOST DIFFICULT triple conjunction. Triple malefic energy.", "malefic"),
    ("conj3_sun_mercury_jupiter", "Sun-Mercury-Jupiter triple conjunction", "Eye disease, wealthy, stubborn, knowledge of sciences, authorship. Scholar + authority + intellect. Publishing success.", "mixed"),
    ("conj3_sun_mercury_venus", "Sun-Mercury-Venus triple conjunction", "Restless, talkative, wandering, lives abroad, ruled by wife. Arts + communication + authority. Diplomatic career abroad.", "mixed"),
    ("conj3_sun_mercury_saturn", "Sun-Mercury-Saturn triple conjunction", "Loss of traditional conduct, hated, conquered by others, rejected by relatives. Authority + intellect + restriction = frustration.", "malefic"),
    ("conj3_sun_jupiter_venus", "Sun-Jupiter-Venus triple conjunction", "Eye disease, courage, intelligent, poor, serves others, interest in politics. Wisdom + authority + pleasure in conflict.", "mixed"),
    ("conj3_sun_jupiter_saturn", "Sun-Jupiter-Saturn triple conjunction", "Respected, foe of relatives, favoured by rulers, fearless. Authority + wisdom + discipline = senior administrator.", "mixed"),
    ("conj3_sun_venus_saturn", "Sun-Venus-Saturn triple conjunction", "Fear from foes, loss of honour, crooked, skin disease. Authority + pleasure + restriction = suppressed desires.", "malefic"),
    ("conj3_moon_mars_mercury", "Moon-Mars-Mercury triple conjunction", "Sinful deeds, no relatives and friends. Emotion + aggression + intellect = manipulative if badly placed.", "malefic"),
    ("conj3_moon_mars_jupiter", "Moon-Mars-Jupiter triple conjunction", "Bent body, fond of women, stealing, angry. Despite Jupiter = emotional aggression overrides wisdom.", "malefic"),
    ("conj3_moon_mars_saturn", "Moon-Mars-Saturn triple conjunction", "No maternal happiness, corrupt mind, hatred of people. Emotion + aggression + restriction = deep psychological issues.", "malefic"),
    ("conj3_moon_mercury_jupiter", "Moon-Mercury-Jupiter triple conjunction", "Wealth, goodness, happiness, good speaker, famous, strong. BEST triple for public speaking and teaching.", "benefic"),
    ("conj3_moon_mercury_venus", "Moon-Mercury-Venus triple conjunction", "Knowledge of different branches, miserly nature, bad conduct. Artistic intelligence but moral weakness.", "mixed"),
    ("conj3_moon_mercury_saturn", "Moon-Mercury-Saturn triple conjunction", "Unhealthy, defective limb, commonsense, speaker, respected, rules. Technical speaker despite health issues.", "mixed"),
    ("conj3_moon_jupiter_venus", "Moon-Jupiter-Venus triple conjunction", "Knowledge, commonsense, company of good and wise. BEST triple for wisdom + comfort + emotional balance.", "benefic"),
    ("conj3_moon_jupiter_saturn", "Moon-Jupiter-Saturn triple conjunction", "Knowledge of various branches, healthy, authority, responsible. Mature emotional wisdom. Senior advisory roles.", "benefic"),
    ("conj3_moon_venus_saturn", "Moon-Venus-Saturn triple conjunction", "Authorship, philosophical and religious enquiries. Emotional art through discipline. Writer/philosopher.", "mixed"),
    ("conj3_mars_mercury_jupiter", "Mars-Mercury-Jupiter triple conjunction", "Scholarship, rulership, enquiry into ultimate Reality, skilled in music. Action + intellect + wisdom = renaissance person.", "benefic"),
    ("conj3_mars_mercury_venus", "Mars-Mercury-Venus triple conjunction", "Devoid of good family background, defective limb, fickle, wicked, unpleasant speech. Technical passion misdirected.", "malefic"),
    ("conj3_mars_mercury_saturn", "Mars-Mercury-Saturn triple conjunction", "Service of low king, exile, tolerance. Action + intellect + restriction = forced service. Patience through hardship.", "malefic"),
    ("conj3_mars_jupiter_venus", "Mars-Jupiter-Venus triple conjunction", "Favoured by ruler, happiness from wife, loved/honoured by people. Action + wisdom + pleasure = blessed life.", "benefic"),
    ("conj3_mars_jupiter_saturn", "Mars-Jupiter-Saturn triple conjunction", "Favoured by ruler, defective limb, devoid of traditional customs, quarrels with friends. Authority through unconventional means.", "mixed"),
    ("conj3_mars_venus_saturn", "Mars-Venus-Saturn triple conjunction", "Worries from immoral sources, sorrows, loves to be away or abroad. Passion + pleasure + restriction = exile/scandal.", "malefic"),
    ("conj3_mercury_jupiter_saturn", "Mercury-Jupiter-Saturn triple conjunction", "Good house and wealth and prosperity. Intellect + wisdom + discipline = BEST triple for lasting material success.", "benefic"),
]

for rh, cond, desc, nature in CONJ_3:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Scientific Hindu Astrology (BV Raman) pp.354-355, UNIQUE 3-planet combos'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# CAREER-DISEASE PLANET COMBO MAPPING (BV Raman p.310)
# ══════════════════════════════════════════════════════════════════

CAREER_DISEASE_MAP = [
    ("career_combo_textiles", "Moon-Mercury conjunction = career in textiles/textile engineering", "Moon (fabric/cloth) + Mercury (business/skill) = textile industry career.", "mixed"),
    ("career_combo_marine", "Moon-Mars-Mercury = marine engineering career", "Moon (water) + Mars (engineering) + Mercury (technology) = marine/naval engineering.", "mixed"),
    ("career_combo_mechanical", "Sun-Moon-Mercury = mechanical engineering career", "Sun (power) + Moon (movement) + Mercury (technology) = mechanical engineering.", "mixed"),
    ("career_combo_mining", "Moon-Saturn-Mercury = mining engineering career", "Moon (underground water) + Saturn (earth/minerals) + Mercury (technology) = mining.", "mixed"),
    ("disease_combo_digestive", "Sun-Moon-Mercury affliction = digestive troubles", "Sun (fire/digestion) + Moon (stomach) + Mercury (nervous system) afflicted = digestive disorders.", "malefic"),
    ("disease_combo_hernia", "Sun-Moon-Jupiter affliction = hernia and appendicitis", "Sun (inflammation) + Moon (fluid) + Jupiter (expansion/liver) afflicted = hernia/appendicitis.", "malefic"),
    ("disease_combo_diabetes_bvr", "Sun-Moon-Venus affliction (or Moon-Venus-Jupiter) = diabetes", "Moon (sweetness/fluid) + Venus (sugar/reproductive) + Jupiter/Sun (expansion/metabolism) = diabetes. Cross-validates Nadi diabetes rule.", "malefic"),
]

for rh, cond, desc, nature in CAREER_DISEASE_MAP:
    if rh not in existing:
        rtype = 'medical' if 'disease' in rh else 'yoga'
        new.append({
            'rule_hash': rh, 'rule_type': rtype, 'domain': 'career' if 'career' in rh else 'health',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Scientific Hindu Astrology (BV Raman) p.310'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# KALA SARPA SUB-TYPES (BV Raman pp.349-351)
# 6 specific types based on house distribution
# ══════════════════════════════════════════════════════════════════

KS_TYPES = [
    ("ks_type_1_7", "Kala Sarpa: all planets in houses 1-7", "Generally good for spiritual activities. Rahu in 1st heading toward 7th = soul-focused life journey.", "mixed"),
    ("ks_type_2_8", "Kala Sarpa: all planets in houses 2-8", "Bad for finances. Wealth constantly under pressure. Earning capacity restricted.", "malefic"),
    ("ks_type_3_9", "Kala Sarpa: all planets in houses 3-9", "Native advocates unpopular causes and comes to limelight through controversy. Unconventional fame.", "mixed"),
    ("ks_type_4_10", "Kala Sarpa: all planets in houses 4-10", "Difficulties, disappointments, failures, disgrace. Children cause discomfort. Most challenging type for material life.", "malefic"),
    ("ks_type_5_11", "Kala Sarpa: all planets in houses 5-11", "Misuses trust, has bad friends. Gains through questionable means. Intelligence directed wrongly.", "malefic"),
    ("ks_type_6_12", "Kala Sarpa: all planets in houses 6-12", "Risk of imprisonment or confinement. Service-oriented life forced by circumstances.", "malefic"),
]

for rh, cond, desc, nature in KS_TYPES:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'general',
            'condition': {'planets': ['Rahu', 'Ketu'], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Scientific Hindu Astrology (BV Raman) pp.349-351'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# SARPA SAPA (Curse of Snake) — Childlessness indicators (p.351)
# ══════════════════════════════════════════════════════════════════

SARPA = [
    ("sarpa_sapa_rahu_5th", "Rahu in 5th house (especially in Aries/Scorpio/Virgo) = Sarpa Sapa (Snake Curse)", "Counter-productive for children. During first year of marriage, couple should perform Naga Pratishta at Rameswaram or Tryambakeshwar.", "malefic"),
    ("sarpa_sapa_rahu_5th_lord", "Rahu with lord of 5th house = Sarpa Sapa", "Delays or denies children. Rahu eclipses the 5th lord's ability to give progeny. Remedy: Naga Pratishta.", "malefic"),
    ("sarpa_sapa_rahu_5th_mars", "Rahu in 5th aspected by Mars = severe Sarpa Sapa", "Most severe form — Mars adds violence to Rahu's obstruction of children. Surgery/miscarriage possible. Strong remedies needed.", "malefic"),
    ("sarpa_sapa_rahu_lagna_mars_jup_5th", "Rahu in Lagna while Mars and Jupiter in 5th = Sarpa Sapa", "Complex curse: Rahu controls self while Mars+Jupiter fight in children house. Conflicted desire for children.", "malefic"),
    ("sarpa_sapa_rahu_mercury_5th", "Rahu with Mercury in 5th = Sarpa Sapa", "Intelligence (Mercury) eclipsed by Rahu in children house. Children may have learning disabilities or native struggles with children's education.", "malefic"),
]

for rh, cond, desc, nature in SARPA:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'children',
            'condition': {'planets': ['Rahu'], 'houses': [5], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Scientific Hindu Astrology (BV Raman) p.351'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# RAHU-KETU OWNERSHIP AND DIGNITY (BV Raman pp.348-349)
# Resolves the controversy about Rahu/Ketu ownership
# ══════════════════════════════════════════════════════════════════

RAHU_KETU_DIGNITY = [
    ("rahu_owns_aquarius", "Rahu owns Aquarius (co-ruler with Saturn), Moolatrikona in Aquarius, exalted at 20° Gemini",
     "BV Raman resolves the controversy: Rahu owns Aquarius (based on Jaimini Sutra 1.1.28 and Parashara). Friends/foes same as Saturn. Rahu exalted in Gemini explains why Rahu does well in Mercury's signs.", "mixed"),
    ("ketu_owns_scorpio", "Ketu owns Scorpio (co-ruler with Mars), Moolatrikona in Leo, exalted at 6° Sagittarius",
     "Ketu owns Scorpio (based on same sources). Friends/foes same as Sun. Ketu in Scorpio = own sign (not just exaltation). Ketu exalted in Sagittarius = spiritual wisdom. Jaimini: 'Ketu is a benefic' (Sutra 2.5.50).", "mixed"),
    ("jupiter_ketu_benefic", "Jupiter with Ketu = benefic results. Jupiter with Rahu = Guru-Chandala destroying all yogas",
     "Critical distinction: Jupiter+Ketu is AUSPICIOUS (spiritual wisdom, Ganesh Yoga). Jupiter+Rahu is INAUSPICIOUS (Guru-Chandala, destroys good yogas). The OPPOSITE of what many beginners assume.", "mixed"),
]

for rh, cond, desc, nature in RAHU_KETU_DIGNITY:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'dignity', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Scientific Hindu Astrology (BV Raman) pp.348-349 + Jaimini Sutra 1.1.28, 2.5.50'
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

print(f'Added {len(new)} rules from Scientific Hindu Astrology')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nComplete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
