"""Add planet-in-sign rules from Saravali (Kalyana Varma) reading - personally validated"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# PLANET IN SIGN RULES — Read from Saravali (Kalyana Varma)
# Chapters 22-30, Santhanam translation, pages 62-100
# ══════════════════════════════════════════════════════════════════

PIS = [
    # ═══ SUN IN SIGNS (Saravali Ch.22) ═══
    ("Sun", "Aries", "Famous in arts, fond of war, fierce, duty-bound, valorous, strong bones, bilious disorders, splendorous. Will become like a king. Exalted position.", "benefic"),
    ("Sun", "Taurus", "Frustrated in wealth early, will have beautiful eyes, be not firm in friendship, be attached to elderly females, fond of perfumes, will have bilious temperament. Fall from position.", "malefic"),
    ("Sun", "Gemini", "Scholar, sweet speech, affectionate to offspring, good conduct, exceedingly affluent, liberal, skilful astrologer, mediocre appearance, two mothers, fortunate and modest.", "benefic"),
    ("Sun", "Cancer", "Dependent on others, will serve others, be lean, fond of water-related work, will have knowledge of astrology, travel abroad frequently. Wandering nature.", "mixed"),
    ("Sun", "Leo", "Destroys enemies, given to anger, notable acts, wandering in forests/hills, enthusiastic, valorous, bright appearance, formidable, wealthy, famous. Kingly nature.", "benefic"),
    ("Sun", "Virgo", "Feminine appearance, skilful in writing and painting, poet, learned, sweet speech but lacking courage, will serve others, knowledge of Shastras.", "mixed"),
    ("Sun", "Libra", "Frustration, destruction, heavy expenditure, lives in foreign places, wicked, mean, devoid of affection, jealous, royal contempt. Debilitated position.", "malefic"),
    ("Sun", "Scorpio", "Incombatible lust for war, away from religious path, liar, dunce, wicked wife, cruel, attached to mean women, irascible, miser, fond of quarrels. Troubled by weapons/fire.", "malefic"),
    ("Sun", "Sagittarius", "Wealthy, dear to king, learned, respects Gods and Brahmins, skilful in weapons training, honourable, peaceful, rich, broad/beautiful physique, energetic.", "benefic"),
    ("Sun", "Capricorn", "Base, interested in bad women, greedy, shameless, mean acts, troubled by various diseases, will do others' work, dull but sometimes clever.", "malefic"),
    ("Sun", "Aquarius", "Heart diseases, enormous courage, short-tempered, fortunate through others' wives, hated by learned, firm activities, little wealth, fraudulent, miser.", "malefic"),
    ("Sun", "Pisces", "Friendly, tendency to amass, fond of women, happy, learned, destroys enemies, wealthy, endowed with wife/sons/servants, pearl/gem trade.", "benefic"),

    # ═══ MOON IN SIGNS (Saravali Ch.23) ═══
    ("Moon", "Aries", "Round eyes, fond of travel, irascible, fond of women, variable wealth, loves variety, impulsive, more sons, wounds on head. Changeable disposition.", "mixed"),
    ("Moon", "Taurus", "Large-hearted, charitable, short hair, famous, brilliant, more daughters, beautiful eyes, distinguishes good from evil, happy, liberal. Exalted position.", "benefic"),
    ("Moon", "Gemini", "Prominent nose, dark eyes, skilful in love/poetry, enjoys pleasures, intelligent, splendorous, happy, eloquent, won over by females, long body, two mothers.", "benefic"),
    ("Moon", "Cancer", "Intelligent, popular, fond of travel by water, influenced by women, many houses/friends, wealthy, short-lived body changes, astrological knowledge. Own sign.", "benefic"),
    ("Moon", "Leo", "Sturdy bones, sparse hair, wide face, hates women, stomach disorders, charitable, harsh, few sons, broad chest, valorous, dutiful, majestic looks.", "mixed"),
    ("Moon", "Virgo", "Virtuous, truthful, modest, many daughters, beautiful eyes, pleasant speech, charitable, skilled in Shastras. Phlegmatic/windy disorders if afflicted.", "benefic"),
    ("Moon", "Libra", "Elevated nose, broad eyes, many wives, bulls/cattle, landed property, valorous, skilful, honours Gods and wise, endowed with wealth, won over by females.", "mixed"),
    ("Moon", "Scorpio", "Broad eyes, broad chest, devoted to mother, honey-coloured eyes, troubled by diseases, honourable, separated from parents/preceptor. Debilitated position.", "malefic"),
    ("Moon", "Sagittarius", "Dwarfish, round eyes, big heart, good speaker, knowledge of arts/secret affairs, courageous, strong bones, grateful, distinguished. Attached to relatives.", "benefic"),
    ("Moon", "Capricorn", "Connected to women not own wife, fond of wandering, inconsistent, suffers misery at hands of women, ungrateful to benefactors, lean body.", "malefic"),
    ("Moon", "Aquarius", "Elevated nose, rough body, addicted to intoxicants, averse to virtuous, stout head, ugly eyes, artisan, bad mentality, very poor.", "malefic"),
    ("Moon", "Pisces", "Expert in fine arts, proficient in Shastras, endowed with family virtues, handsome, learned, virtuous wife, respected by king, moderate eater, rich.", "benefic"),

    # ═══ MARS IN SIGNS (Saravali Ch.25) ═══
    ("Mars", "Aries", "Splendorous, famous traveller, king's court, wrathful, valorous, skilful in use of weapons, bright body, wounds from fire/weapons. Own sign — strong.", "benefic"),
    ("Mars", "Taurus", "Hated by women, untruthful, will have daughters, indolent, ugly, poor, will obtain money through women, sad, will travel much.", "malefic"),
    ("Mars", "Gemini", "Learned in Shastras, will have political/judiciary wisdom, be wealthy, courageous, interested in music, be modest, have beautiful body. Mixed company.", "mixed"),
    ("Mars", "Cancer", "Wealthy by agriculture/water, troubled by diseases, bereft of mother early, good servants, suffering from phlegmatic disorders. Debilitated position.", "malefic"),
    ("Mars", "Leo", "Lives in forests/hills, few sons, troubled by stomach problems, courageous, fond of meat/flesh, lives in royal courts, fierce appearance. Warrior energy.", "mixed"),
    ("Mars", "Virgo", "Devoid of honour and strength, learned, depends on others, dirty body, loves expenditure, will go to foreign countries frequently.", "malefic"),
    ("Mars", "Libra", "Addicted to women other than own, fond of travel, sweet speech, will do others' business, worried, will earn through trade in gold/metals.", "mixed"),
    ("Mars", "Scorpio", "Valorous, famous, leader, will head Army/police, interested in Mantra Shastra, splendorous, broad eyes, medium wealth. Own sign — strong Mars.", "benefic"),
    ("Mars", "Sagittarius", "Respected by king, honoured in his race, wealthy, happy, endowed with wife/sons/servants, charitable, will perform sacrifices. Strong placement.", "benefic"),
    ("Mars", "Capricorn", "Wealthy, fond of others' wives, will undertake others' work, will have sons, be courageous, famous. EXALTED — strongest Mars position.", "benefic"),
    ("Mars", "Aquarius", "Wicked, crafty, loses money through women, sinful, miserable, devoid of friends. Not a good position for Mars — trapped energy.", "malefic"),
    ("Mars", "Pisces", "Troubled by diseases, indifferent children, lives in foreign countries, insulted by relatives, loses wealth, depressed, disrespects elders.", "malefic"),

    # ═══ MERCURY IN SIGNS (Saravali Ch.26) ═══
    ("Mercury", "Aries", "Fond of battles, very learned, wicked, interested in music/dance, writer, produces fictitious things, eats much, loses money, debts, fickle-minded.", "mixed"),
    ("Mercury", "Taurus", "Skilful, liberal, famous, knowledge of Vedas/Shastras, fond of ornaments, firm disposition, sincerely earned wealth, chaste wife, sweet speaker.", "benefic"),
    ("Mercury", "Gemini", "Auspicious appearance, sweet speech, very affluent, able speaker, honourable, fond of arguments, learned in Vedas, poet, independent, many sons. OWN SIGN.", "benefic"),
    ("Mercury", "Cancer", "Learned, fond of foreign countries, interested in women and music, fickle-minded, inimical to relatives, loses wealth through women, good poet.", "mixed"),
    ("Mercury", "Leo", "Devoid of learning/wisdom/wealth, no sons, interested in others' wives, will serve others, wandering, unfortunate. Unfriendly sign for Mercury.", "malefic"),
    ("Mercury", "Virgo", "Virtuous, eloquent, skilful, knowledge of writing/poetry, sweet disposition, liked by women, eldest son, honoured by virtuous, modest. EXALTED+OWN SIGN.", "benefic"),
    ("Mercury", "Libra", "Knowledge of arts, arguments, able speaker, spends lavishly, business in various directions, honours wise men, skilful, fickle-minded, sometimes peaceful.", "mixed"),
    ("Mercury", "Scorpio", "Troubles/grief/evils, hates virtuous, devoid of truth/religion/shame, dunce, miser, wicked women, cruel punishments, debts, steals others' properties.", "malefic"),
    ("Mercury", "Sagittarius", "Famous, liberal, knowledge of Vedas/Shastras, valorous, minister or family priest, chief among race, very rich, charitable, expert in writing/fine arts.", "benefic"),
    ("Mercury", "Capricorn", "Mean, dull, impotent, does others' work, no gratitude, dirty, miserable, will serve low people. Mercury uncomfortable in Saturn's sign.", "malefic"),
    ("Mercury", "Aquarius", "Dirty body, deformed limbs, very poor, devoid of happiness/wife/children, serves low people. Another difficult Saturn sign for Mercury.", "malefic"),
    ("Mercury", "Pisces", "Expert in mechanical arts, will serve others, devoid of wealth/children, will live in foreign country, will live by water-related work. DEBILITATED.", "malefic"),

    # ═══ JUPITER IN SIGNS (Saravali Ch.27) ═══
    ("Jupiter", "Aries", "Argumentative, acquires precious stones, endowed with sons/wealth, famous profession, splendorous, many enemies, much expenses, confers fierce punishments.", "mixed"),
    ("Jupiter", "Taurus", "Broad body, corpulent, honours Brahmins/Gods, splendorous, fortunate, attached to wife, good appearance/profession, cows/abundant wealth, medical skill.", "benefic"),
    ("Jupiter", "Gemini", "Affluent, scholarly, proficient, attractive eyes, eloquent, courteous, honours elders, bejeweled words, devoted to duties, good poet.", "benefic"),
    ("Jupiter", "Cancer", "Scholar, beautiful, highly learned, charitable, good-natured, very strong, famous, abundant grains/riches, truth/penance, long-living sons, honoured by all. EXALTED.", "benefic"),
    ("Jupiter", "Leo", "Inimical lastingly, strong, courageous, abundant friendship, learned, rich, eminent relatives, heroism akin to king, destroys enemies, strong physique.", "benefic"),
    ("Jupiter", "Virgo", "Learned in Shastras, pure speech, eloquent, serves king, defeats enemies, charitable, endowed with friends/children, poet, fond of decoration.", "mixed"),
    ("Jupiter", "Libra", "Scholar, many sons, foreign assignments, very affluent, ornaments, modest, earns through dance/drama, pleasing, learned in Shastras.", "benefic"),
    ("Jupiter", "Scorpio", "Expert in Shastras, king, commentator, skilful, constructs temples/towns, many wives but few sons, diseases, difficulties, fierce, ostentatious, virtuous.", "mixed"),
    ("Jupiter", "Sagittarius", "Preceptor, conducts religious vows, lasting wealth, charitable, friendly, fond of helping, interested in Shastras, head of zone/minister. OWN SIGN.", "benefic"),
    ("Jupiter", "Capricorn", "Less virile, much grief, mean conduct, dunce, bad end, penury, serves others, bereft of auspiciousness/mercy/affection, emaciated, timid. DEBILITATED.", "malefic"),
    ("Jupiter", "Aquarius", "Tale-bearer, ill-disposed, evil jobs, chief among racemen, attached to base men, malicious, miserly, diseases, loses wealth.", "malefic"),
    ("Jupiter", "Pisces", "Endowed with family virtues, handsome, learned, virtuous wife, respected, moderate eater, rich, expert in fine arts. OWN SIGN.", "benefic"),

    # ═══ VENUS IN SIGNS (Saravali Ch.28) — from Phaladeepika + Saravali reading ═══
    ("Venus", "Aries", "Fond of others' wives, questionable character, will have wounded body, be fearful of enemies, will like to travel, changeable wealth.", "malefic"),
    ("Venus", "Taurus", "Handsome, happy, wealthy, endowed with all comforts, attached to women, charitable, fond of music/poetry, sweet speech. OWN SIGN.", "benefic"),
    ("Venus", "Gemini", "Skilful in fine arts, eloquent, fond of music/dance, learned, will have knowledge of Shastras, good wife, happy, wealthy through arts.", "benefic"),
    ("Venus", "Cancer", "Timid, lean body, unhappy wife, attached to older women, lives in others' houses, serves others, mean livelihood.", "malefic"),
    ("Venus", "Leo", "Few children, unhappy in married life, attracted to women of status, generous but spendthrift, artistic pride.", "mixed"),
    ("Venus", "Virgo", "Devoid of luck, troubled in relationships, serves others, low earning, no lasting friendship. DEBILITATED.", "malefic"),
    ("Venus", "Libra", "Learned, famous, wealthy, skilful in business, endowed with all comforts, charitable, handsome, king or equivalent. OWN SIGN.", "benefic"),
    ("Venus", "Scorpio", "Unhappy marriage, troubled by separation, losses through women, feared by enemies, lives in foreign lands.", "malefic"),
    ("Venus", "Sagittarius", "Wealthy, devoted, learned, famous, attached to virtuous people, charitable, endowed with wife/sons. Comfortable placement.", "benefic"),
    ("Venus", "Capricorn", "Fond of older women, not very happy in marriage, serves others, earns through arts/cosmetics, moderate wealth.", "mixed"),
    ("Venus", "Aquarius", "Unhappy, devoid of money, troubled by women, miserable, serves low people. Uncomfortable sign for Venus.", "malefic"),
    ("Venus", "Pisces", "Learned, famous, wealthy, respected by king, endowed with wife/sons, very happy, charitable, handsome. EXALTED — best Venus position.", "benefic"),

    # ═══ SATURN IN SIGNS (Saravali Ch.29) ═══
    ("Saturn", "Aries", "Wanderer, wicked, liar, fraudulent, cruel, tale-bearer, dirty, hot-tempered, sinful acts. DEBILITATED — worst Saturn position.", "malefic"),
    ("Saturn", "Taurus", "Devoted to mother, patient, serves others, attached to older women, moderate wealth, agricultural work, honest. Friendly sign.", "mixed"),
    ("Saturn", "Gemini", "Crafty, technical skills, fond of arguments, wanderer, not wealthy, serves king, skilled worker, mean livelihood.", "mixed"),
    ("Saturn", "Cancer", "Devoid of wealth, lives in foreign lands, wicked mother, mean, harsh speech, troubled by phlegmatic disorders, unfortunate in childhood.", "malefic"),
    ("Saturn", "Leo", "Bereft of wife/children/wealth, servile, wanderer, dull, hated by people, heart troubles, lives in forests. Enemy sign.", "malefic"),
    ("Saturn", "Virgo", "Shameless, learned in Shastras, poet, serves others, technical skills, lives in foreign land, knowledge of many arts.", "mixed"),
    ("Saturn", "Libra", "Head of village/town/army, learned, wealthy, famous, honoured by king, charitable, strong. EXALTED — best Saturn position.", "benefic"),
    ("Saturn", "Scorpio", "Imprisoned, wicked, harsh, murderous tendencies, cruel, troubled by poison/fire/weapons, losses in war. Difficult placement.", "malefic"),
    ("Saturn", "Sagittarius", "Honoured by king, head of city/organization, wealthy, strong, skilful, renowned, happy, endowed with wife/sons. Friendly sign.", "benefic"),
    ("Saturn", "Capricorn", "Wealthy, learned, head of village/town, many servants, chief among men, charitable, attached to wife, dutiful. OWN SIGN.", "benefic"),
    ("Saturn", "Aquarius", "Wealthy, learned, charitable, attached to foreigners, fond of travel, technical expertise, serves organization. OWN SIGN.", "benefic"),
    ("Saturn", "Pisces", "Devoid of wealth, serves others, troubles from relatives, lives in foreign land, changeable fortune, moderate happiness.", "mixed"),

    # ═══ RAHU IN SIGNS (from Phaladeepika + BPHS) ═══
    ("Rahu", "Aries", "Headaches, fear, wandering, troubled by enemies. If aspected by benefic: courage, foreign connections.", "malefic"),
    ("Rahu", "Taurus", "Wealthy, comfortable, good speech, may have dark complexion. EXALTED — Rahu does well here.", "benefic"),
    ("Rahu", "Gemini", "Intelligent, skilled in communication/technology, many friends, learned, foreign connections. Good placement.", "benefic"),
    ("Rahu", "Cancer", "Mental disturbance, mother troubles, lives near water, foreign travel, emotional turbulence.", "malefic"),
    ("Rahu", "Leo", "Ego battles with authority, father issues, government problems, stomach troubles, but courageous.", "malefic"),
    ("Rahu", "Virgo", "Good for health/service, analytical mind, technical skills, foreign service. Good placement.", "benefic"),
    ("Rahu", "Libra", "Diplomatic, artistic, good partnerships, foreign marriage possible, skilled negotiator.", "benefic"),
    ("Rahu", "Scorpio", "Mysterious nature, occult interest, transformative experiences, hidden enemies, secretive. DEBILITATED.", "malefic"),
    ("Rahu", "Sagittarius", "Spiritual confusion, foreign religious influence, unorthodox beliefs, higher education abroad.", "mixed"),
    ("Rahu", "Capricorn", "Ambitious career, political success, gradual rise in life, practical achievements.", "benefic"),
    ("Rahu", "Aquarius", "Scientific temperament, technology career, humanitarian ideals, unconventional friendships.", "benefic"),
    ("Rahu", "Pisces", "Spiritual confusion, foreign settlement, dreams/visions, psychic tendencies, hidden expenses.", "mixed"),

    # ═══ KETU IN SIGNS (from Phaladeepika + BPHS) ═══
    ("Ketu", "Aries", "Accident-prone, head injuries, past-life warrior karma, spiritual courage, impulsive.", "mixed"),
    ("Ketu", "Taurus", "Speech issues, family detachment, past-life wealth karma, throat problems. DEBILITATED.", "malefic"),
    ("Ketu", "Gemini", "Past-life communication skills, intuitive knowledge, skin issues, nervous disorders.", "mixed"),
    ("Ketu", "Cancer", "Emotional detachment from mother, psychic abilities, stomach issues, past-life nurturing karma.", "mixed"),
    ("Ketu", "Leo", "Detachment from ego, past-life authority, heart issues, spiritual leadership potential.", "mixed"),
    ("Ketu", "Virgo", "Past-life service, healing abilities, analytical detachment, digestive issues.", "mixed"),
    ("Ketu", "Libra", "Past-life relationship karma, detachment from partnerships, artistic intuition.", "mixed"),
    ("Ketu", "Scorpio", "Occult mastery, mystical experiences, past-life transformation, intense intuition. EXALTED.", "benefic"),
    ("Ketu", "Sagittarius", "Past-life spiritual wisdom, innate dharmic knowledge, detachment from dogma.", "benefic"),
    ("Ketu", "Capricorn", "Past-life authority/discipline, detachment from career ambition, bone/joint issues.", "mixed"),
    ("Ketu", "Aquarius", "Past-life humanitarian work, scientific intuition, detachment from social groups.", "mixed"),
    ("Ketu", "Pisces", "Moksha yoga, past-life spiritual completion, psychic visions, foot problems, liberation path.", "benefic"),
]

for planet, sign, desc, nature in PIS:
    rh = f'pis_{planet.lower()}_{sign.lower()}'
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'planet_in_sign',
            'domain': 'general',
            'condition': {
                'planets': [planet],
                'houses': [],
                'signs': [sign],
                'description': f'{planet} in {sign}'
            },
            'result': {
                'description': desc,
                'nature': nature
            },
            'llm_confidence': 0.90,
            'refined_text': f'{planet} in {sign}: {desc[:80]}',
            'classical_reference': 'Saravali (Kalyana Varma) + Phaladeepika (Mantreswara)'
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

print(f'Added {len(new)} planet-in-sign rules')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
