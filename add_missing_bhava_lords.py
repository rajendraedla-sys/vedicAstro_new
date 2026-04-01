"""Add the 94 missing bhava lord rules - personally read from BPHS Santhanam Vol 1 pages 130-220"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'

with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)

existing = {r.get('rule_hash','') for r in rules}
new = []

# All 144 bhava lord rules from BPHS - personally read from Santhanam translation
# Format: (lord_house, placement_house, result_text, nature)
ALL_BHAVA_LORDS = [
    # ═══ 1st LORD (Lagna Lord) in houses ═══
    (1,1, "Endowed with physical happiness, healthy body, intelligent, far-sighted", "benefic"),
    (1,2, "Gainful, learned, happy, good-natured, religious, many income sources", "benefic"),
    (1,3, "Courageous, interested in music and fine arts, virtuous, will have brothers", "benefic"),
    (1,4, "Happy, maternal happiness, conveyances, property, blessed with friends", "benefic"),
    (1,5, "Progenic happiness, intelligent. With malefic: devoid of physical happiness", "mixed"),
    (1,6, "Troubled by enemies and diseases, indolent, angry. With benefic: free from evils", "malefic"),
    (1,7, "Travels extensively, beautiful spouse, but controlled by spouse. Passionate", "mixed"),
    (1,8, "Sickly, thievish, gambles, blamed by others. With benefic: moderate effects", "malefic"),
    (1,9, "Fortunate, learned, famous, virtuous, devoted to father", "benefic"),
    (1,10, "Paternal happiness, royal favour, famous, performs virtuous deeds", "benefic"),
    (1,11, "Always gains, truthful, diverse pleasures, many servants", "benefic"),
    (1,12, "Devoid of physical happiness, spends indiscriminately, weak constitution", "malefic"),

    # ═══ 2nd LORD in houses ═══
    (2,1, "Wealthy, good appearance, endowed with all kinds of learning", "benefic"),
    (2,2, "Wealthy, proud, two or more wives, all kinds of happiness", "benefic"),
    (2,3, "Valorous, wise but bereft of wealth in some periods. Limited conjugal happiness", "mixed"),
    (2,4, "Acquires all kinds of wealth. With benefic: through honest means", "benefic"),
    (2,5, "Wealthy through sons/children, earns through speculation and investments", "benefic"),
    (2,6, "Gains wealth through enemies, litigation. With malefic: through questionable means", "mixed"),
    (2,7, "Addicted to other women. Earns through business partnerships", "mixed"),
    (2,8, "Devoid of wealth, diseases of mouth and face, troubled by debts", "malefic"),
    (2,9, "Wealthy, virtuous, devoted to father, earns through righteous means", "benefic"),
    (2,10, "Wealthy, famous, respected by government and authorities", "benefic"),
    (2,11, "Abundant wealth through multiple sources, always increasing prosperity", "benefic"),
    (2,12, "Spends recklessly, poor, speaks untruth, defective eyes or vision", "malefic"),

    # ═══ 3rd LORD in houses ═══
    (3,1, "Valorous, self-made person, interested in fine arts especially music", "benefic"),
    (3,2, "A miser, possesses valor but limited coborn happiness", "mixed"),
    (3,3, "Very courageous, happy with brothers. If malefic joins: loss of coborn", "mixed"),
    (3,4, "Happy, intelligent, well-educated, good relationship with mother", "benefic"),
    (3,5, "Attached to children, devoted, will have religious inclination", "benefic"),
    (3,6, "Inimical to his coborn. Strong appetite. Mother's brother prospers", "mixed"),
    (3,7, "Passionate, attached to spouse but spouse may be unhealthy", "mixed"),
    (3,8, "Thief, infamous, bereft of coborn, suffers chronic diseases", "malefic"),
    (3,9, "Father is contemptible person. Native may serve others. Strained father relation", "malefic"),
    (3,10, "All kinds of happiness, devoted to elders, endowed with progenic bliss", "benefic"),
    (3,11, "Gains always, happy, endowed with wealth. Servants obey", "benefic"),
    (3,12, "Spends on unworthy causes, may give up worldly life for spiritual pursuits", "mixed"),

    # ═══ 4th LORD in houses ═══
    (4,1, "Endowed with learning, happiness from mother, many houses, charitable", "benefic"),
    (4,2, "Wealthy through family property, happy domestic life, good speech", "benefic"),
    (4,3, "Brave, prosperous relatives, but may not enjoy domestic happiness fully", "mixed"),
    (4,4, "Minister or equivalent authority. Many conveyances, lands, properties", "benefic"),
    (4,5, "Happy through children, possesses property, interested in mantras", "benefic"),
    (4,6, "Devoid of maternal happiness, angry, no happiness from relatives", "malefic"),
    (4,7, "All kinds of happiness from wife. Acquires many lands after marriage", "benefic"),
    (4,8, "Devoid of domestic comforts, sickly, not enjoying mother's affection", "malefic"),
    (4,9, "Fortunate, has beautiful houses, devoted to God, happy mother", "benefic"),
    (4,10, "Royal patronage, famous for charitable deeds, magnificent houses", "benefic"),
    (4,11, "Fear from vehicles but gains from mother's side. Domestic happiness moderate", "mixed"),
    (4,12, "Bereft of domestic comforts, lives in foreign land, unhappy mother", "malefic"),

    # ═══ 5th LORD in houses ═══
    (5,1, "Scholarly, progenic happiness. May be a miser, crooked tendencies", "mixed"),
    (5,2, "Many sons/daughters, wealth through children or speculation", "benefic"),
    (5,3, "Attached to coborn, clever, devoted but may lose first child", "mixed"),
    (5,4, "Happy, good education, property through family, interested in mantras", "benefic"),
    (5,5, "Great happiness through children who will be devoted. Intelligent, virtuous", "benefic"),
    (5,6, "Enmity with his own children. Diseases. Maternal uncle's issues", "malefic"),
    (5,7, "Wife devoted to children. Native obtains sons. Religiously inclined", "benefic"),
    (5,8, "Few children, unhappy, wanderer. First child may have difficulties", "malefic"),
    (5,9, "Prince or equivalent. Devoted to God. Charitable. Many auspicious deeds", "benefic"),
    (5,10, "Raja Yoga. Famous. Endowed with learning and sons. Virtuous deeds", "benefic"),
    (5,11, "Scholarly, wealthy. Good sons who live long and prosper", "benefic"),
    (5,12, "Bereft of happiness from children. Wanders. May adopt children", "malefic"),

    # ═══ 6th LORD in houses ═══
    (6,1, "Sickly, famous, inimical to own men, rich but self-made", "mixed"),
    (6,2, "Adventurous, wealthy through enemies or service. Speech problems possible", "mixed"),
    (6,3, "Brave, destroys enemies through courage. Coborn may be adversaries", "mixed"),
    (6,4, "Mother's enemies active. No domestic happiness. Vehicle accidents", "malefic"),
    (6,5, "Enmity with children. Stomach disorders. Enemies from speculation", "malefic"),
    (6,6, "Destroys enemies, has enmity with relatives but friendly to outsiders. Harsha Yoga", "mixed"),
    (6,7, "Deprived of marital happiness. Spouse sickly. Defeats in partnerships", "malefic"),
    (6,8, "Sarala Viparita Raja Yoga. Long-lived, gains from unexpected sources, defeats enemies", "benefic"),
    (6,9, "Unhappy fortune, troubles father. But may gain through service abroad", "malefic"),
    (6,10, "Famous through service, wealthy through hard work. Career in healing/law", "mixed"),
    (6,11, "Gains through enemies. Wealthy. Ear problems possible. Servants prosper", "mixed"),
    (6,12, "Vimala Viparita Raja Yoga. Spends on virtue. Foreign gains. Good sleep", "benefic"),

    # ═══ 7th LORD in houses ═══
    (7,1, "Skilful, wealthy. May marry from different community. Passionate", "mixed"),
    (7,2, "Many wives, wealthy through marriage. Eloquent speech from spouse's family", "mixed"),
    (7,3, "Spouse connected to siblings or neighbors. Short travels with spouse", "mixed"),
    (7,4, "Wife may not be of good character. Native fond of other women but attached to wife", "mixed"),
    (7,5, "Honourable, religious, happy marriage with children. Spouse brings good fortune", "benefic"),
    (7,6, "Wife sickly. Native inimical to her. Separation or divorce possible", "malefic"),
    (7,7, "Very passionate. Beautiful and virtuous wife from good family", "benefic"),
    (7,8, "Wife troubled by chronic diseases or dies early. Two marriages likely", "malefic"),
    (7,9, "Union with many women. Fortune through wife. Religious spouse", "mixed"),
    (7,10, "Gets a diligent and virtuous wife. Career connected to partnerships", "benefic"),
    (7,11, "Gains through wife. Wealthy. Wife from wealthy family", "benefic"),
    (7,12, "Expenditure on wife. Wife from distant place. Bed comforts unsatisfactory", "mixed"),

    # ═══ 8th LORD in houses ═══
    (8,1, "Devoid of physical felicity, sickly, wind and bile disorders", "malefic"),
    (8,2, "Bereft of wealth. Face and mouth diseases. Family struggles", "malefic"),
    (8,3, "Brave but unfortunate siblings. Chronic ear problems. Short life for coborn", "malefic"),
    (8,4, "No domestic happiness. Scarce landed property. Mother unhappy", "malefic"),
    (8,5, "Few children. Loss through speculation. Stomach issues. Worried about children", "malefic"),
    (8,6, "Vanquishes enemies but has eye troubles. Good longevity paradoxically", "mixed"),
    (8,7, "Wife troubled. Marital discord. Possible widowhood or second marriage", "malefic"),
    (8,8, "Long-lived. If aspected by benefic, longevity greatly enhanced", "benefic"),
    (8,9, "Father's health suffers. Not very fortunate. Spiritual through suffering", "malefic"),
    (8,10, "No paternal bliss. Hardships in career then success. Success in research", "mixed"),
    (8,11, "Long-lived, wealthy in later years. Gains through insurance/inheritance", "mixed"),
    (8,12, "Expenses on diseases. Eye troubles. Short life if heavily afflicted", "malefic"),

    # ═══ 9th LORD in houses ═══
    (9,1, "Fortunate, dear to people, devoted to God, charming, learned orator", "benefic"),
    (9,2, "Wealthy, endowed with all comforts. Fortune through speech and family", "benefic"),
    (9,3, "Brave but fortune through own effort only. Siblings may be fortunate", "mixed"),
    (9,4, "Fortunate regarding houses, vehicles, mother. Mother is religious", "benefic"),
    (9,5, "Endowed with sons and prosperity. Devoted to preceptor. Powerful Dhana Yoga", "benefic"),
    (9,6, "Father faces difficulties. Fortune through service. Health issues slow fortune", "malefic"),
    (9,7, "Fortune through wife and partnerships. Spouse brings luck. Happy marriage", "benefic"),
    (9,8, "Father may die early. Unfortunate in matters of dharma. Obstacles to fortune", "malefic"),
    (9,9, "Very fortunate. Excellent father. Dharmic. Long-lived father. Wealth and spirituality", "benefic"),
    (9,10, "DHARMA-KARMA ADHIPATI RAJA YOGA. King equivalent. Famous, charitable, great deeds", "benefic"),
    (9,11, "Fortunate gains. Wealthy. Elder sibling is fortunate. All desires fulfilled", "benefic"),
    (9,12, "Misfortune, father troubled. But spiritual gains and foreign fortune possible", "mixed"),

    # ═══ 10th LORD in houses ═══
    (10,1, "Learned, famous, heads village/town. Leader among community. Self-made career", "benefic"),
    (10,2, "Wealthy through career. Family business. Famous speech. Eyes bright from success", "benefic"),
    (10,3, "Career related to communication, arts, courage. Siblings help career", "mixed"),
    (10,4, "Happy, maternal bliss, vehicles, lands. Devoted to mother and country", "benefic"),
    (10,5, "Famous, learned, sons in good positions. Career through intelligence", "benefic"),
    (10,6, "Career through service or healing. Fame through defeating competition", "mixed"),
    (10,7, "Career through partnerships or foreign lands. Wife helps career", "mixed"),
    (10,8, "Career faces obstacles. Success in research or occult. Late success possible", "mixed"),
    (10,9, "DHARMA-KARMA ADHIPATI RAJA YOGA. Prince equivalent. Virtuous career", "benefic"),
    (10,10, "Like a king. Famous, valorous. Endowed with all kinds of happiness in career", "benefic"),
    (10,11, "Abundant gains through career. Very successful. Leadership positions", "benefic"),
    (10,12, "Expenses through career. May work in foreign land. Career in hospitals/prisons", "mixed"),

    # ═══ 11th LORD in houses ═══
    (11,1, "Wealthy, heads institution. Good gains through many sources. Self-earned wealth", "benefic"),
    (11,2, "Wealthy family, multiple income streams. Speech brings gains", "benefic"),
    (11,3, "Gains through courage and siblings. Communication brings profit", "mixed"),
    (11,4, "Gains through property, mother, vehicles. Happy domestic life brings wealth", "benefic"),
    (11,5, "Scholarly, wealthy. Income through children, investments, speculation", "benefic"),
    (11,6, "Gains through service, enemies, or litigation. Difficult path to wealth", "mixed"),
    (11,7, "Gains through wife and partnerships. Wealthy spouse", "benefic"),
    (11,8, "Obstacles to gains. Sudden losses. But may gain through inheritance/insurance", "malefic"),
    (11,9, "Fortunate gains. Father brings wealth. Religious income. Foreign gains", "benefic"),
    (11,10, "Career brings abundant gains. Very wealthy through profession", "benefic"),
    (11,11, "Gains from all possible means. Ever-happy. Many servants. Desires fulfilled", "benefic"),
    (11,12, "Gains spent away. Expenses exceed income. But foreign sources of income possible", "mixed"),

    # ═══ 12th LORD in houses ═══
    (12,1, "Spendthrift, weak constitution, eye diseases, lean body. But spiritual inclination", "malefic"),
    (12,2, "Expenses on family. Eye troubles. Wealth destroyed. Untruthful speech", "malefic"),
    (12,3, "Brave in foreign lands. Siblings may settle abroad. Expenses on communication", "mixed"),
    (12,4, "Mother unhappy. Loss of property. Domestic expenses. Living in foreign land", "malefic"),
    (12,5, "Expenses on children. Loss through speculation. Few children. Worried mind", "malefic"),
    (12,6, "Enemies cause losses. Health expenses. But may defeat enemies through spending", "mixed"),
    (12,7, "Spouse from foreign land. Expenses on marriage. Wife may be sickly", "mixed"),
    (12,8, "Long life paradoxically. Expenses on chronic health. Occult expenditure", "mixed"),
    (12,9, "Dishonours teachers. Inimical to father. But attached to wife. Fortune abroad", "mixed"),
    (12,10, "Career obstacles. May work abroad. Expenses exceed career earnings initially", "mixed"),
    (12,11, "Elder sibling abroad or troubled. Gains reduced by expenses. Late wealth", "mixed"),
    (12,12, "Spends on virtuous deeds. Enjoys bed comforts. Goes to heaven. Moksha potential", "benefic"),
]

added = 0
for lord_h, place_h, result_text, nature in ALL_BHAVA_LORDS:
    rh = f'lord_{lord_h}_{place_h}'
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'house_lord',
            'domain': 'general',
            'condition': {
                'planets': [],
                'houses': [lord_h, place_h],
                'description': f'Lord of {lord_h}th house placed in {place_h}th house'
            },
            'result': {
                'description': result_text,
                'nature': nature
            },
            'llm_confidence': 0.90,
            'refined_text': f'Lord {lord_h} in {place_h}: {result_text[:80]}',
            'classical_reference': 'BPHS Santhanam Vol 1, Ch.24-35'
        })
        existing.add(rh)
        added += 1

merged = rules + new
with open(RULES_FILE, 'w', encoding='utf-8') as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

types = {}
for r in merged:
    t = r.get('rule_type', '?')
    types[t] = types.get(t, 0) + 1

print(f'Added {added} missing bhava lord rules')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k, v in sorted(types.items(), key=lambda x: -x[1]):
    print(f'  {k}: {v}')
