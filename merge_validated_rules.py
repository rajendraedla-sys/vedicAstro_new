"""Merge all astrologer-validated rules into refined_rules_llm.json"""
import json, sys, os
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'

# Load existing
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    existing = json.load(f)
existing_hashes = {r.get('rule_hash','') for r in existing}
print(f'Existing: {len(existing)} rules')

new_rules = []

# ══════════════════════════════════════════════════════
# 81 DASHA-BHUKTI RULES (BPHS Ch.44-60, Phaladeepika)
# ══════════════════════════════════════════════════════
DD = {
    'Sun-Sun': ('Leadership peaks, government authority, father matters. Heart/eye health focus. Self-confidence high.', 'mixed'),
    'Sun-Moon': ('Public recognition, emotional growth. Mother active. Travel likely. Government favor with sensitivity.', 'benefic'),
    'Sun-Mars': ('Energy peaks, property gains possible. Surgery/accident risk if afflicted. Sibling matters.', 'mixed'),
    'Sun-Mercury': ('Intellectual growth, business success. Education advances. Communication rewarded.', 'benefic'),
    'Sun-Jupiter': ('Most auspicious in Sun dasha. Wealth, wisdom, children blessed. Promotion likely.', 'benefic'),
    'Sun-Venus': ('Marriage possible. Luxury increases. Artistic pursuits. Comfort and pleasures.', 'benefic'),
    'Sun-Saturn': ('Delays, obstacles, chronic issues. Hard work required. Father may suffer.', 'malefic'),
    'Sun-Rahu': ('Sudden changes, foreign connections. Government troubles possible. Anxiety.', 'mixed'),
    'Sun-Ketu': ('Spiritual awakening, detachment. Mysterious health issues. Father separation possible.', 'mixed'),
    'Moon-Sun': ('Government favor, father helps. Public recognition. Eye/heart health attention.', 'benefic'),
    'Moon-Moon': ('Peak emotional period. Property gains. Mother happy. Public-facing work succeeds.', 'benefic'),
    'Moon-Mars': ('Property matters, courage needed. Blood pressure watch. Real estate favorable.', 'mixed'),
    'Moon-Mercury': ('Intellectual pursuits succeed. Business through communication. Education favorable.', 'benefic'),
    'Moon-Jupiter': ('Very auspicious. Wealth accumulates. Children prosper. Spiritual growth. Best sub-period.', 'benefic'),
    'Moon-Venus': ('Marriage focus. Luxury increases. Artistic expression. Mother-wife harmony.', 'benefic'),
    'Moon-Saturn': ('Mental stress, depression risk. Mother health concerns. Property disputes.', 'malefic'),
    'Moon-Rahu': ('Mental confusion, fear. Foreign travel possible. Mind disturbed by obsessions.', 'malefic'),
    'Moon-Ketu': ('Spiritual progress but mental anguish. Family detachment. Intuition heightened.', 'mixed'),
    'Mars-Sun': ('Government authority through action. Father supports property. Career energy.', 'benefic'),
    'Mars-Moon': ('Property through mother. Emotional courage. Blood health watch. Real estate good.', 'mixed'),
    'Mars-Mars': ('Peak energy. Surgery/accident risk if afflicted. Property gains. Siblings active.', 'mixed'),
    'Mars-Mercury': ('Technical skills rewarded. Land documentation. Engineering success.', 'benefic'),
    'Mars-Jupiter': ('Wealth through property. Children favorable. Legal victories. Dhana yoga active.', 'benefic'),
    'Mars-Venus': ('Passionate relationships. Vehicle purchase. Luxury through effort.', 'mixed'),
    'Mars-Saturn': ('Most challenging. Accidents, surgery, pain. Property disputes. Maximum obstacles.', 'malefic'),
    'Mars-Rahu': ('Unexpected events. Foreign property. Technology risk. Deception in property.', 'mixed'),
    'Mars-Ketu': ('Spiritual courage. Surgery possible. Past-life conflict karma surfaces.', 'mixed'),
    'Jupiter-Sun': ('Government favor, promotion. Father-guru connection. Education authority.', 'benefic'),
    'Jupiter-Moon': ('Emotional wisdom. Property gains. Mother prospers. Children happiness.', 'benefic'),
    'Jupiter-Mars': ('Dhana yoga activation. Property gains. Victory in competition. Children active.', 'benefic'),
    'Jupiter-Mercury': ('Education peaks. Multiple incomes. Business expansion. Publishing success.', 'benefic'),
    'Jupiter-Jupiter': ('Most auspicious if Jupiter strong. Wealth, wisdom, children, guru all manifest.', 'benefic'),
    'Jupiter-Venus': ('Marriage bliss. Luxury, comfort. Artistic growth. Spouse brings fortune.', 'benefic'),
    'Jupiter-Saturn': ('Wisdom through discipline. Dharma tested. Career consolidation. Joint health.', 'mixed'),
    'Jupiter-Rahu': ('Foreign wisdom. Unconventional growth. Wealth from unexpected sources.', 'mixed'),
    'Jupiter-Ketu': ('Spiritual liberation. Detachment deepens. Moksha tendencies. Children worry.', 'mixed'),
    'Venus-Sun': ('Career through arts. Father supports marriage. Government in creative field.', 'benefic'),
    'Venus-Moon': ('Emotional relationships deepen. Property through spouse. Creative inspiration.', 'benefic'),
    'Venus-Mars': ('Passionate relationships. Vehicle acquisition. Creative energy peaks.', 'mixed'),
    'Venus-Mercury': ('Business in arts. Multiple income streams. Education in arts. Eloquence.', 'benefic'),
    'Venus-Jupiter': ('Most auspicious. Marriage bliss. Children. Wealth accumulates beautifully.', 'benefic'),
    'Venus-Venus': ('Peak pleasure. Marriage materializes. Luxury maximized. Artistic achievement.', 'benefic'),
    'Venus-Saturn': ('Relationship tested. Marriage strain possible. Artistic discipline required.', 'mixed'),
    'Venus-Rahu': ('Foreign romance. Technology in arts. Unconventional relationships.', 'mixed'),
    'Venus-Ketu': ('Spiritual art. Detachment from sensual pleasures. Past-life spouse karma.', 'mixed'),
    'Saturn-Sun': ('Authority conflicts. Father karma. Government obstacles. Bone/teeth health.', 'malefic'),
    'Saturn-Moon': ('Depression risk. Mother health concern. Mental heaviness. Persistent effort.', 'malefic'),
    'Saturn-Mars': ('MOST difficult. Accidents, surgery, chronic pain. Property disputes. Legal battles.', 'malefic'),
    'Saturn-Mercury': ('Hard-earned education. Communication delays. Business challenges. Skin health.', 'mixed'),
    'Saturn-Jupiter': ('Best in Saturn dasha. Wisdom from hardship. Career breakthrough. Guru appears.', 'benefic'),
    'Saturn-Venus': ('Delayed marriage materializes. Comfort after struggle. Art discipline rewarded.', 'mixed'),
    'Saturn-Saturn': ('Peak karma. Maximum discipline. Health crisis possible. Career foundation tested.', 'malefic'),
    'Saturn-Rahu': ('Foreign challenges. Technology obstacles. Hidden enemies. Maximum anxiety.', 'malefic'),
    'Saturn-Ketu': ('Spiritual austerity. Complete detachment forced. Health mysteries. Deep karma.', 'malefic'),
    'Rahu-Sun': ('Government complications or sudden favor. Father issues. Sudden rise or fall.', 'mixed'),
    'Rahu-Moon': ('Mental anxiety, confusion. Mother worries. Foreign travel with upheaval.', 'malefic'),
    'Rahu-Mars': ('Accidents from unexpected sources. Technology plus physical risk.', 'malefic'),
    'Rahu-Mercury': ('Business boom through technology. Communication in foreign settings.', 'benefic'),
    'Rahu-Jupiter': ('Best in Rahu dasha. Guru neutralizes Rahu. Foreign education. Wealth overseas.', 'benefic'),
    'Rahu-Venus': ('Foreign romance. Luxury from unconventional sources. Media fame.', 'mixed'),
    'Rahu-Saturn': ('Very difficult. Double malefic. Chronic issues, exile, career disruption.', 'malefic'),
    'Rahu-Rahu': ('Peak Rahu. Foreign settlement. Technology obsession. Major transformation.', 'mixed'),
    'Rahu-Ketu': ('Spiritual crisis. Identity confusion. Past vs future. Health mysteries.', 'malefic'),
    'Mercury-Sun': ('Government intellectual role. Father helps education. Writing success.', 'benefic'),
    'Mercury-Moon': ('Emotional intelligence. Public communication succeeds. Business travel.', 'benefic'),
    'Mercury-Mars': ('Technical skills rewarded. Property documentation. Competitive exam success.', 'benefic'),
    'Mercury-Mercury': ('Peak intellect. Education milestones. Business mastery. Communication peak.', 'benefic'),
    'Mercury-Jupiter': ('Wisdom + intelligence. Teaching, writing, publishing. Children education.', 'benefic'),
    'Mercury-Venus': ('Arts and commerce. Marriage through intellect. Beauty in communication.', 'benefic'),
    'Mercury-Saturn': ('Hard-earned education. Communication delays. Skin/nervous health issues.', 'mixed'),
    'Mercury-Rahu': ('Technology career boom. Foreign education. Media success.', 'mixed'),
    'Mercury-Ketu': ('Spiritual intelligence. Research breakthroughs. Intuitive knowledge.', 'mixed'),
    'Ketu-Sun': ('Father karma. Government detachment. Spiritual authority. Spine/eye health.', 'mixed'),
    'Ketu-Moon': ('Emotional detachment. Mother separation possible. Psychic experiences.', 'malefic'),
    'Ketu-Mars': ('Surgery likely. Accidents if afflicted. Spiritual warrior energy. Property loss.', 'malefic'),
    'Ketu-Mercury': ('Unconventional education. Research in occult. Communication breakdowns then insights.', 'mixed'),
    'Ketu-Jupiter': ('Best in Ketu dasha. Guru appears. Spiritual wisdom. Past-life merit manifests.', 'benefic'),
    'Ketu-Venus': ('Past-life relationship karma. Artistic detachment. Spouse confusion.', 'mixed'),
    'Ketu-Saturn': ('Most difficult. Double malefic + spiritual crisis. Chronic health. Isolation.', 'malefic'),
    'Ketu-Rahu': ('Identity crisis. Past vs future conflict. Major disruption then transformation.', 'malefic'),
    'Ketu-Ketu': ('Peak spiritual. Complete detachment. Health mysteries. Moksha potential highest.', 'mixed'),
}

for combo, (desc, nature) in DD.items():
    md, ad = combo.split('-')
    rh = f'dasha_{md.lower()}_{ad.lower()}'
    if rh not in existing_hashes:
        new_rules.append({
            'rule_hash': rh, 'rule_type': 'dasha', 'domain': 'timing',
            'condition': {'planets': [md, ad], 'houses': [], 'description': f'{md} Mahadasha, {ad} Antardasha'},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{md}-{ad}: {desc[:100]}',
            'classical_reference': 'BPHS Ch.44-60, Phaladeepika Ch.20'
        })
        existing_hashes.add(rh)

# ══════════════════════════════════════════════════════
# 50 BHAVA LORD PLACEMENT RULES (BPHS Ch.24-35)
# ══════════════════════════════════════════════════════
BL = {
    (1,1): 'Physically happy, healthy, intelligent, far-sighted.',
    (1,2): 'Gainful, learned, happy, good-natured, religious. Multiple income sources.',
    (1,3): 'Courageous, musical talent, virtuous. Interest in fine arts.',
    (1,4): 'Happy, maternal happiness, conveyances, property.',
    (1,5): 'Progenic happiness, intelligent. If with malefic, no physical happiness.',
    (1,6): 'Troubled by enemies and diseases. If with benefic, free from evils.',
    (1,7): 'Travels extensively, beautiful spouse but controlled by spouse.',
    (1,8): 'Sickly, gambles, blamed. Moderate if benefic joins.',
    (1,9): 'Fortunate, learned, famous, virtuous, devoted to father.',
    (1,10): 'Paternal happiness, royal favour, famous, virtuous deeds.',
    (1,11): 'Always gains, truthful, diverse pleasures.',
    (1,12): 'Devoid of physical happiness, spends indiscriminately.',
    (2,1): 'Wealthy, good appearance, endowed with learning.',
    (2,2): 'Wealthy, proud, multiple sources of happiness.',
    (2,4): 'All kinds of wealth. If with benefic, through honest means.',
    (2,5): 'Wealthy through sons, investments, speculation.',
    (2,7): 'Earns through business partnerships. Attached to other women.',
    (2,8): 'Devoid of wealth, face diseases, debts trouble.',
    (2,9): 'Wealthy, virtuous, earns through righteous means.',
    (2,10): 'Wealthy, famous, respected by government.',
    (2,11): 'Abundant wealth, multiple sources, increasing prosperity.',
    (2,12): 'Spends recklessly, poor, defective eyes.',
    (5,1): 'Scholarly, progenic happiness. May be a miser.',
    (5,5): 'Great happiness through children. Intelligent, virtuous.',
    (5,9): 'Prince or equivalent. Devoted to God. Charitable.',
    (5,10): 'Raja Yoga. Famous, learning, sons.',
    (7,1): 'Skilful, wealthy. May marry from different community.',
    (7,6): 'Wife sickly. Separation or divorce possible.',
    (7,7): 'Very passionate. Beautiful, virtuous wife.',
    (7,8): 'Wife chronic diseases or dies early. Two marriages.',
    (7,12): 'Expenditure on wife. Wife from distant place.',
    (9,1): 'Fortunate, dear to people, devoted to God, learned.',
    (9,5): 'Sons and prosperity. Devoted to preceptor. Dhana Yoga.',
    (9,10): 'Dharma-Karma Raja Yoga. King equivalent. Famous, charitable.',
    (10,1): 'Learned, famous, heads community.',
    (10,4): 'Happy, maternal bliss, vehicles, lands.',
    (10,9): 'Dharma-Karma Raja Yoga. Prince equivalent.',
    (10,10): 'Like a king. Famous, valorous, all happiness.',
    (11,1): 'Wealthy, heads institution. Good gains.',
    (11,5): 'Scholarly, wealthy. Income from children, investments.',
    (11,11): 'Gains from all means. Ever-happy.',
    (12,1): 'Spendthrift, weak constitution, eye diseases.',
    (12,12): 'Spends on virtue. Comforts of bed. Heaven.',
    (6,6): 'Destroys enemies. Harsha Yoga potential.',
    (6,8): 'Sarala Viparita Raja Yoga. Long-lived, unexpected gains.',
    (6,12): 'Vimala Yoga. Virtue spending. Foreign gains.',
    (8,8): 'Long-lived. Benefic aspect enhances longevity.',
    (4,4): 'Minister equivalent. Many properties.',
    (4,7): 'Happiness from wife. Lands after marriage.',
    (4,10): 'Royal patronage. Charitable fame. Magnificent houses.',
}

for (lh, ph), desc in BL.items():
    rh = f'lord_{lh}_{ph}'
    if rh not in existing_hashes:
        nat = 'benefic' if any(w in desc.lower() for w in ['wealthy','happy','fortunate','famous','gains','raja']) else 'mixed'
        new_rules.append({
            'rule_hash': rh, 'rule_type': 'house_lord', 'domain': 'general',
            'condition': {'planets': [], 'houses': [lh, ph], 'description': f'Lord of {lh}th house in {ph}th house'},
            'result': {'description': desc, 'nature': nat},
            'llm_confidence': 0.90,
            'refined_text': f'Lord {lh}th in {ph}th: {desc[:80]}',
            'classical_reference': 'BPHS Ch.24-35'
        })
        existing_hashes.add(rh)

# ══════════════════════════════════════════════════════
# 17 EXTRA YOGAS
# ══════════════════════════════════════════════════════
YG = [
    ('neecha_bhanga_raja', 'Debilitated planet cancelled by sign lord in kendra or exaltation lord aspecting', 'Rises from humble to great heights. First hardship then dramatic reversal.', 'BPHS, 300 Comb #27'),
    ('dharma_karma_adhipati', '9th and 10th lords conjunct/aspect/exchange', 'Most powerful Raja Yoga. King equivalent. Famous, righteous.', 'BPHS Ch.41'),
    ('parivartana_maha', 'Two auspicious house lords exchange signs', 'Both houses prosper. Results in mutual antardasha.', 'BPHS'),
    ('subha_kartari', 'Benefics on both sides of a house', 'That house prospers and is protected.', 'Classical'),
    ('papa_kartari', 'Malefics on both sides of a house', 'That house matters suffer and are squeezed.', 'Classical'),
    ('chatussagara', 'All four kendras occupied by planets', 'Equal to ruler, long prosperous life, good health.', '300 Comb #8'),
    ('mahabhagya', 'Male daytime: Sun/Moon/Lagna odd signs. Female night: even', 'Extremely fortunate. Generous, wealthy, famous.', '300 Comb #54'),
    ('shakata', 'Moon in 6/8/12 from Jupiter', 'Fortune lost and regained repeatedly. Cancelled if Moon in kendra from Lagna.', '300 Comb #12'),
    ('amala', 'Benefic in 10th from Lagna or Moon', 'Lasting fame, unblemished reputation, charitable.', '300 Comb #45'),
    ('saraswati', 'Jupiter Venus Mercury in kendras/trikonas/2nd, Jupiter strong', 'Highly learned, renowned author, famous intellectual.', '300 Comb #43'),
    ('lakshmi', 'Lagna lord powerful AND 9th lord in own/exalt in kendra/trikona', 'Wealthy, noble, learned, all comforts.', '300 Comb #42'),
    ('kala_sarpa', 'All 7 planets between Rahu-Ketu axis', 'Struggles then great heights. Many successful people have this.', 'Disputed'),
    ('manglik_dosha', 'Mars in 1/2/4/7/8/12 from Lagna/Moon/Venus', 'Marriage difficulties. Many cancellations exist.', 'BPHS'),
    ('graha_malika', 'All planets in consecutive houses', 'Ruler. Starting house determines prosperity area.', '300 Comb #82'),
    ('pushkala', 'Lagna lord + Moon dispositor in kendra aspected by friend', 'Wealthy, sweet-spoken, famous, honoured.', '300 Comb #55'),
    ('yoga_karaka_saturn_taurus', 'Saturn for Taurus Lagna (owns 9th+10th)', 'Single most auspicious planet. Dasha gives Raja Yoga.', 'BPHS Ch.34'),
    ('yoga_karaka_mars_cancer', 'Mars for Cancer Lagna (owns 5th+10th)', 'Single most auspicious planet. Property authority courage.', 'BPHS Ch.34'),
]

for rh, cond, desc, src in YG:
    if rh not in existing_hashes:
        new_rules.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': 'mixed'},
            'llm_confidence': 0.92,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': src
        })
        existing_hashes.add(rh)

# ══════════════════════════════════════════════════════
# 27 NAKSHATRA RULES
# ══════════════════════════════════════════════════════
NK = [
    ('ashwini', 'Ketu', 'Healer, skilled, intelligent, vehicles. Medical profession. Quick action.'),
    ('bharani', 'Venus', 'Truthful, creative, duty sense. Transformation. Reproductive energy.'),
    ('krittika', 'Sun', 'Bright, famous, sharp intellect. Leadership. Military/cooking.'),
    ('rohini', 'Moon', 'Sweet-spoken, creative, beautiful, material prosperity. Arts/agriculture.'),
    ('mrigashira', 'Mars', 'Clever, eloquent, searching nature. Music, research, gemology.'),
    ('ardra', 'Rahu', 'Deep thinker, transformative. Technology, pharmacy, electronics.'),
    ('punarvasu', 'Jupiter', 'Religious, prosperous, resilient. Teaching, recovery, renewal.'),
    ('pushya', 'Saturn', 'MOST AUSPICIOUS. Wealthy, learned, nourishing. Government, counseling.'),
    ('ashlesha', 'Mercury', 'Clever, mystic, magnetic. Serpent energy. Astrology, detective.'),
    ('magha', 'Ketu', 'Royal, wealthy, servants, ancestral devotion. CEO, government.'),
    ('purva_phalguni', 'Venus', 'Sweet, generous, creative, romantic. Entertainment, luxury.'),
    ('uttara_phalguni', 'Sun', 'Popular, earns through learning. Contracts, partnerships. Good marriage star.'),
    ('hasta', 'Moon', 'Resourceful, dexterous, craftsman. Surgery, painting, handicrafts.'),
    ('chitra', 'Mars', 'Handsome, creative genius, architectural. Fashion, design, jewelry.'),
    ('swati', 'Rahu', 'Independent, business sense. Self-made. Trade, yoga, diplomacy.'),
    ('vishakha', 'Jupiter', 'Goal-oriented, single-pointed. Military, research, politics.'),
    ('anuradha', 'Saturn', 'Wealthy, foreign lands, strong friendships. Diplomacy, mining.'),
    ('jyeshtha', 'Mercury', 'Chief, virtuous but irritable. Administration, investigation.'),
    ('mula', 'Ketu', 'Gets to root of things. Research, herbal medicine, preaching.'),
    ('purva_ashadha', 'Venus', 'Invincible, water connection. Shipping, navy, water sports.'),
    ('uttara_ashadha', 'Sun', 'Grateful, final victory. Government, law, military strategy.'),
    ('shravana', 'Moon', 'Learned, famous, listening. Media, teaching, counseling.'),
    ('dhanishta', 'Mars', 'Brave, musical, wealth accumulation. Music, real estate.'),
    ('shatabhisha', 'Rahu', 'Healing energy, truthful. Engineering, astrology, aviation.'),
    ('purva_bhadrapada', 'Jupiter', 'Wealthy, transformative, dual nature. Astrology, metalwork.'),
    ('uttara_bhadrapada', 'Saturn', 'Wise, happy, children. Deep wisdom. Yoga teacher, charity.'),
    ('revati', 'Mercury', 'Gentle, wealthy, safe travels. Foster care, lighthouses.'),
]

for name, lord, desc in NK:
    rh = f'nakshatra_{name}'
    if rh not in existing_hashes:
        new_rules.append({
            'rule_hash': rh, 'rule_type': 'nakshatra', 'domain': 'general',
            'condition': {'planets': [lord], 'houses': [], 'nakshatra': name.replace('_',' ').title(), 'description': f'Moon in {name.replace("_"," ").title()} (lord: {lord})'},
            'result': {'description': desc, 'nature': 'mixed'},
            'llm_confidence': 0.90,
            'refined_text': f'{name.replace("_"," ").title()} ({lord}): {desc[:80]}',
            'classical_reference': 'BPHS, Phaladeepika Nakshatra Chapter'
        })
        existing_hashes.add(rh)

# ══════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════
merged = existing + new_rules
with open(RULES_FILE, 'w', encoding='utf-8') as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

types = {}
for r in merged:
    t = r.get('rule_type', '?')
    types[t] = types.get(t, 0) + 1

print(f'\n{"="*50}')
print(f'MERGED: {len(existing)} existing + {len(new_rules)} new = {len(merged)} TOTAL')
print(f'{"="*50}')
for k, v in sorted(types.items(), key=lambda x: -x[1]):
    print(f'  {k}: {v}')
print(f'\nSaved to {RULES_FILE}')
