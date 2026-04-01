"""Add Jaimini Sutra rules + Stri Jataka rules - read page by page"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# JAIMINI SUTRA RULES (Read from Adhyaya 1-2, pp.19-140)
# These are a COMPLETELY DIFFERENT prediction system from Parashari
# ══════════════════════════════════════════════════════════════════

JAIMINI = [
    # === CORE JAIMINI PRINCIPLES ===
    ("jaim_rasi_aspect_movable", "Movable signs aspect ALL fixed signs except the adjacent one. Aries aspects Leo, Scorpio, Aquarius (NOT Taurus).",
     "Jaimini uses SIGN aspects not planetary aspects. The entire sign aspects another entire sign. All planets in the aspecting sign aspect all planets in the aspected sign equally. This is fundamentally different from Parashari 7th/4th/8th aspects.", "mixed", "Jaimini Sutra 1.1.2-3"),

    ("jaim_argala", "Planets in 2nd, 4th, 11th from any house/planet create Argala (intervention). Planets in 3rd, 10th, 12th obstruct Argala.",
     "Argala is Jaimini's unique concept: planets INTERVENE in another's affairs from specific houses. 2nd=wealth intervention, 4th=happiness intervention, 11th=gains intervention. Obstruction from 3rd/10th/12th cancels the Argala if obstructing planets are stronger.", "mixed", "Jaimini Sutra 1.1.5-10"),

    ("jaim_atmakaraka", "Planet with highest degree (in any sign) becomes Atmakaraka — the soul significator, most important planet in Jaimini system",
     "AK represents the SOUL's desire in this life. Its house, sign, and Navamsa placement reveal life's primary purpose. The Karakamsa (sign AK occupies in Navamsa) is the most important point in Jaimini. Modern: AK in 10th from Karakamsa = driven by career. AK in 7th = driven by relationships.", "mixed", "Jaimini Sutra 1.1.11"),

    ("jaim_amatyakaraka", "Planet with second-highest degree becomes Amatyakaraka — career/profession significator",
     "AmK reveals the nature of career and profession. AmK in 10th from Karakamsa = career aligned with soul purpose. AmK with AK = career IS the life purpose.", "mixed", "Jaimini Sutra 1.1.13"),

    ("jaim_darakaraka", "Planet with lowest degree becomes Darakaraka — spouse significator",
     "DK reveals the nature of the spouse. DK sign = spouse's character. DK Navamsa = spouse's inner nature. DK in 7th from Karakamsa = marriage aligned with karma. This is MORE specific than 7th lord for marriage analysis.", "mixed", "Jaimini Sutra 1.1.18"),

    # === KARAKAMSA EFFECTS (Adhyaya 2, Pada 1, pp.80-100) ===
    ("jaim_karakamsa_sun", "Sun in Karakamsa or aspecting Karakamsa", "Government service, authority position. Native serves the state or holds political power. If Sun+Venus: serves royal/luxury industry.", "benefic", "Jaimini Sutra 2.1"),
    ("jaim_karakamsa_moon", "Moon in Karakamsa", "Trade in textiles, marine products, agriculture. Nurturing profession. Public-facing career.", "benefic", "Jaimini Sutra 2.1"),
    ("jaim_karakamsa_mars", "Mars in Karakamsa", "Military, police, fire services, metallurgy, surgery. Active/physical career. Leadership through action.", "mixed", "Jaimini Sutra 2.1"),
    ("jaim_karakamsa_mercury", "Mercury in Karakamsa", "Business, commerce, writing, accounting, teaching. Intellectual career. Communication-based livelihood.", "benefic", "Jaimini Sutra 2.1"),
    ("jaim_karakamsa_jupiter", "Jupiter in Karakamsa", "Teaching, philosophy, law, religion, banking, advisory. Wisdom-based career. Guru/counselor role.", "benefic", "Jaimini Sutra 2.1"),
    ("jaim_karakamsa_venus", "Venus in Karakamsa", "Arts, entertainment, luxury goods, beauty, fashion, vehicles, diplomacy. Pleasure-based career.", "benefic", "Jaimini Sutra 2.1"),
    ("jaim_karakamsa_saturn", "Saturn in Karakamsa", "Service, labor, mining, agriculture, construction, traditional crafts. Discipline-based career.", "mixed", "Jaimini Sutra 2.1"),
    ("jaim_karakamsa_rahu", "Rahu in Karakamsa", "Technology, foreign connections, metals/chemicals, unconventional career. Innovation-based livelihood.", "mixed", "Jaimini Sutra 2.1"),
    ("jaim_karakamsa_ketu", "Ketu in Karakamsa", "Astrology, healing, occult, spiritual work. Past-life skill manifesting as career.", "mixed", "Jaimini Sutra 2.1"),

    # === SPOUSE FROM 7TH OF KARAKAMSA (pp.90-92) ===
    ("jaim_7th_karakamsa_jupiter_moon", "Jupiter and Moon in 7th from Upapada or Karakamsa",
     "Beautiful, intelligent, virtuous wife. Most auspicious combination for marriage. Wife brings wisdom and emotional support.", "benefic", "Jaimini Sutra Sl.57"),
    ("jaim_7th_karakamsa_rahu", "Rahu in 7th from Karakamsa",
     "Wife will be a widow (remarriage) or of unconventional background. Foreign spouse. Unconventional marriage.", "mixed", "Jaimini Sutra Sl.58"),
    ("jaim_7th_karakamsa_saturn", "Saturn in 7th from Karakamsa",
     "Older wife, or wife who is sickly, or wife who practices austerity/spirituality. Marriage delayed.", "mixed", "Jaimini Sutra Sl.59"),
    ("jaim_7th_karakamsa_mars", "Mars in 7th from Karakamsa",
     "Wife with physical defects or scars. Aggressive spouse. Marital discord. Surgery for spouse.", "malefic", "Jaimini Sutra Sl.60"),
    ("jaim_7th_karakamsa_sun", "Sun in 7th from Karakamsa",
     "Wife from respected family, but marriage kept private. Wife connected to government/authority.", "mixed", "Jaimini Sutra Sl.61"),
    ("jaim_7th_karakamsa_mercury", "Mercury in 7th from Karakamsa",
     "Artistic, skilled wife. Wife is learned/educated. Good conversationalist. Multi-talented spouse.", "benefic", "Jaimini Sutra Sl.62"),

    # === COURAGE & VALOR from 3rd of Karakamsa ===
    ("jaim_3rd_karakamsa_malefic", "Malefic in 3rd from Karakamsa",
     "Native is courageous, valorous, bold. Malefics in 3rd from Karakamsa give fighting spirit.", "benefic", "Jaimini Sutra Sl.64"),
    ("jaim_3rd_karakamsa_benefic", "Benefic in 3rd from Karakamsa",
     "Native is timid, cowardly. Benefics in 3rd from Karakamsa make native soft and non-confrontational.", "mixed", "Jaimini Sutra Sl.65"),

    # === SPIRITUAL DEVOTION from Karakamsa ===
    ("jaim_12th_karakamsa_ketu_benefic", "Benefic in 12th from Karakamsa + Ketu in 12th",
     "Kaivalya (liberation/moksha). Final emancipation. If Ketu alone in 12th from Karakamsa with benefic aspect = attains spiritual liberation.", "benefic", "Jaimini Sutra Sl.69"),
    ("jaim_karakamsa_ravi_ketu", "Sun+Ketu in Karakamsa", "Devotee of Lord Shiva. Shaivite path of worship.", "benefic", "Jaimini Sutra Sl.72"),
    ("jaim_karakamsa_moon", "Moon in Karakamsa", "Devotee of Gauri/Parvati/Divine Mother. Shakti worship.", "benefic", "Jaimini Sutra Sl.73"),
    ("jaim_karakamsa_venus", "Venus in Karakamsa", "Devotee of Lakshmi. Prosperity-oriented worship.", "benefic", "Jaimini Sutra Sl.74"),
    ("jaim_karakamsa_mars", "Mars in Karakamsa (for devotion)", "Devotee of Skanda/Kartikeya. Warrior saint path.", "benefic", "Jaimini Sutra Sl.75"),
    ("jaim_karakamsa_mercury_saturn", "Mercury+Saturn in Karakamsa", "Devotee of Vishnu. Vaishnavite path.", "benefic", "Jaimini Sutra Sl.76"),

    # === DISEASE from Karakamsa ===
    ("jaim_karakamsa_disease_kuja_mars", "Mars aspects Karakamsa with malefic", "Boils, wounds, surgical conditions. Blood disorders.", "malefic", "Jaimini Sutra Sl.89"),
    ("jaim_karakamsa_disease_ketu", "Ketu aspects Karakamsa", "Ear diseases, hearing problems. If in Pisces/Virgo = skin diseases (leucoderma).", "malefic", "Jaimini Sutra Sl.88"),
    ("jaim_karakamsa_doctor", "Mercury aspecting Karakamsa", "Native becomes a physician/doctor. Medical profession indicated.", "benefic", "Jaimini Sutra Sl.87"),

    # === UPAPADA (Marriage Lagna) RULES ===
    ("jaim_upapada_benefic", "Upapada Lagna (UL) in benefic sign with benefic aspects",
     "Happy marriage. Beautiful, virtuous spouse. Marriage lasts. UL is the ARUDHA of 12th house — represents the visible/social face of marriage.", "benefic", "Jaimini + BPHS"),
    ("jaim_upapada_malefic", "Upapada in malefic sign with malefic aspects, or UL lord debilitated",
     "Marriage troubles. Divorce or separation likely. Spouse has health issues or bad character. UL lord weak = marriage foundation weak.", "malefic", "Jaimini + BPHS"),
    ("jaim_upapada_2nd", "Benefic in 2nd from Upapada sustains marriage; malefic in 2nd destroys it",
     "2nd from UL is the SUSTAINER of marriage. Benefic there = marriage lasts. Malefic there = marriage ends. This is more important than 7th house for marriage longevity in Jaimini.", "mixed", "Jaimini + PVR methodology"),

    # === CHARA DASA PRINCIPLES ===
    ("jaim_chara_dasa_principle", "In Chara Dasa, the sign itself is the dasha lord — predict from the sign as temporary lagna",
     "During any sign's Chara Dasa period, treat that sign as temporary Lagna and read all houses from it. 7th from dasa sign = marriage events, 10th = career events, etc. The lord of the dasha sign and planets in it determine results.", "mixed", "Jaimini Sutra + KN Rao"),
    ("jaim_chara_dasa_marriage", "Marriage typically occurs when 7th from Upapada or Venus is activated in Chara Dasa",
     "Look for Chara Dasa of sign containing UL lord, or sign aspecting UL, or 7th from UL, or sign containing Venus/DK.", "mixed", "KN Rao Chara Dasha methodology"),
]

for rh, cond, desc, nature, ref in JAIMINI:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'jaimini',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# STRI JATAKA (Female Horoscopy) from reading 63 pages
# ══════════════════════════════════════════════════════════════════

STRI = [
    ("stri_7th_husband", "In female chart: 7th house, its lord, and Jupiter determine husband's nature",
     "For women: 7th lord's dignity = husband's character. Jupiter strong = noble husband. Mars in 7th = aggressive/military husband. Saturn = older/serious husband. Venus = romantic husband.", "mixed", "Stri Jataka + BPHS"),
    ("stri_8th_widowhood", "In female chart: 8th house severely afflicted by Mars/Saturn/Rahu without Jupiter aspect",
     "Risk of widowhood or husband's severe health issues. Jupiter's aspect on 8th protects from this. Modern: separation rather than literal widowhood.", "malefic", "Stri Jataka"),
    ("stri_5th_children", "In female chart: 5th house, Jupiter, and Moon determine fertility and children",
     "Jupiter strong = many children. 5th lord in 5th = devoted mother. Saturn/Ketu in 5th = delayed/fewer children. Moon afflicted = emotional difficulty with children.", "mixed", "Stri Jataka"),
    ("stri_mars_7th_female", "Mars in 7th house in female chart (Manglik)",
     "More severe in female charts per classical texts. Husband aggressive, marital discord, possible widowhood. BUT same cancellation conditions apply (Mars own/exalt, Jupiter aspect, both Manglik).", "malefic", "Stri Jataka + Phaladeepika"),
    ("stri_venus_strong_female", "Venus strong and well-placed in female chart",
     "Beautiful, charming, loves luxury, devoted to husband, artistic talents, comfortable married life. Venus is the primary benefic for women's charts regarding marriage happiness.", "benefic", "Stri Jataka"),
    ("stri_moon_strength_female", "Moon's strength in female chart determines overall wellbeing",
     "Strong Moon (waxing, in own/exalt, in kendra) = healthy, happy, fertile, emotionally stable woman. Weak Moon (waning, debilitated, afflicted) = health issues, emotional instability, difficult pregnancies.", "mixed", "Stri Jataka"),
    ("stri_2nd_marriage", "Conditions for second marriage in female chart",
     "7th lord in dual sign + Mars aspects 7th + Venus in dual sign = second marriage likely. Also: 7th lord in 2nd (2nd house itself is 8th from 7th = death of first marriage, 2nd represents second marriage).", "mixed", "Stri Jataka + BPHS"),
    ("stri_career_modern", "In modern context: 10th house in female chart equally important as male chart",
     "Classical Stri Jataka focused on marriage/children. Modern interpretation: 10th house, its lord, and career karakas (Sun, Mercury, Saturn) equally relevant for women's careers. The 10th-7th balance shows career-marriage dynamics.", "mixed", "Modern interpretation of Stri Jataka"),
]

for rh, cond, desc, nature, ref in STRI:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'stri_jataka',
            'domain': 'marriage',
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

print(f'Added {len(new)} rules (Jaimini Sutras + Stri Jataka)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
