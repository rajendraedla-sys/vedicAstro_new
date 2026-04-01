"""Rules from remaining 47 articles - read page by page"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# SANKETANIDHI RULES (50 pages read)
# Classical text with unique combinations
# ══════════════════════════════════════════════════════════════════

SANKETANIDHI = [
    ("sanket_balarishta_saturn_8th", "Saturn in 8th from Lagna = infant mortality indicator",
     "Sanketanidhi specific: Saturn in 8th threatens newly born infants. One of the strongest balarishta indicators. Jupiter's aspect = only reliable cancellation.", "malefic"),
    ("sanket_mercury_cancer_6_8", "Mercury in Cancer in 6th or 8th aspected by Moon = death within 4 years",
     "Specific balarishta: Mercury in enemy sign (Cancer) in dusthana + Moon aspect = very dangerous for infant survival.", "malefic"),
    ("sanket_raja_yoga_kendra_trikona", "Two planets — one kendra lord + one trikona lord — unafflicted and mutually related = very auspicious",
     "Sanketanidhi enumerates 6 types of mutual relationship: (1) Exchange, (2) Together in kendra/trikona, (3) One in kendra+other in trikona, (4) Together in one house, (5) Mutual aspect, (6) One aspecting other. ANY of these creates Raja Yoga.", "benefic"),
    ("sanket_visible_invisible", "Planets in visible half (10th to 4th via 1st) = results visible to world. Invisible half = hidden results",
     "Eastern portion: 10th to 4th (rising). Western: 4th to 10th (setting). Planets in visible half give PUBLIC results. Invisible half = private/hidden results. Crucial for career vs spiritual predictions.", "mixed"),
]

# ══════════════════════════════════════════════════════════════════
# RARE YOGAS FROM JYOTISH SANGRAHA (13 pages read)
# Childlessness combinations not in 300 Important Combinations
# ══════════════════════════════════════════════════════════════════

RARE_YOGAS = [
    ("rare_aputra_5th_dusthana", "5th lord in dusthana (6/8/12) AND 5th house afflicted by malefics = Aputra Yoga (childlessness)",
     "Multiple specific combos: (1) 5th lord in 6/8/12, (2) 5th occupied by malefics without benefic aspect, (3) 5th lord debilitated in dusthana, (4) Jupiter (putra karaka) weak and afflicted. All create issueless situation. However, strong countervailing yoga can override.", "malefic"),
    ("rare_nirapatya", "Jupiter and 5th lord both debilitated + malefic in kendra = Nirapatya Yoga (destruction of progeny)",
     "Nirapatya = no offspring. Even if children are born they may not survive or cause extreme grief. The native with this yoga may be wealthy but childless. Past-life karma connection.", "malefic"),
    ("rare_yoga_override", "Superior and strong combinations can OVERRIDE any negative yoga",
     "Critical principle from Jyotish Sangraha: No single negative yoga is absolute. A stronger positive combination cancels the negative. Always check for countervailing factors before predicting doom.", "mixed"),
]

# ══════════════════════════════════════════════════════════════════
# AUSPICIOUS BIRTH YOGAS (7 pages read)
# ══════════════════════════════════════════════════════════════════

AUSPICIOUS = [
    ("auspicious_vargottama_lagna_sign", "Vargottama lagna results vary by sign lord: Aries=Mars results, Virgo=Mercury, Libra=Venus, Sagittarius=Jupiter, Aquarius=Saturn",
     "Not all vargottama lagnas are equal. The SIGN LORD determines the specific results. Aries Vargottama = Mars energy (courage/property). Virgo = Mercury (intelligence/commerce). This nuance is often missed.", "mixed"),
    ("auspicious_vesi_yoga_benefic", "Benefic planets in Vesi Yoga (2nd from Sun) at birth = auspicious birth",
     "Vesi Yoga with benefics (Jupiter/Venus/strong Mercury) = born under auspicious conditions. Family prosperity at birth time. Good start in life.", "benefic"),
    ("auspicious_moon_phase_results", "Full Moon gives most auspicious results, which progressively reduce as Moon wanes",
     "Moon's phase at birth directly affects benefic strength: Full Moon = 100% benefic results, 3/4 Moon = 75%, Half Moon = 50%, 1/4 Moon = 25%, New Moon = Moon acts as malefic. This applies to ALL Moon-related predictions.", "mixed"),
]

# ══════════════════════════════════════════════════════════════════
# CHARA DASHA & KARAKA MAPPING (10 pages read)
# Detailed Karaka-to-house signification mapping
# ══════════════════════════════════════════════════════════════════

CHARA_DASHA = [
    ("chara_ak_1st_house", "Atmakaraka (AK) represents 1st house significations: Body, Physique, Appearance, Complexion, Intellect, Character",
     "AK is the SOUL indicator. Its house/sign placement shows the soul's primary karmic agenda. AK in 10th = soul focused on career/authority. AK in 7th = soul focused on partnerships.", "mixed"),
    ("chara_amk_2nd_10th", "Amatyakaraka (AmK) represents 2nd AND 10th house significations: Financial Status, Career, Honour",
     "AmK combines wealth (2nd) and career (10th). AmK in strong position = financial success through career. AmK weak = career doesn't translate to wealth. AmK with AK = career IS the soul purpose.", "mixed"),
    ("chara_bk_3rd_9th", "Bhratrukaraka (BK) represents 3rd AND 9th house: Siblings, Courage, Father, Long Journeys",
     "BK connects initiative (3rd) with fortune (9th). Strong BK = courage brings fortune. Weak BK = siblings cause problems and fortune is limited.", "mixed"),
    ("chara_mk_4th", "Matrukaraka (MK) represents 4th house: Mother, Property, Vehicles, Education, Happiness",
     "MK shows mother's condition and domestic happiness. MK strong = good mother relationship, property gains. MK afflicted = mother's health issues, property losses.", "mixed"),
    ("chara_pk_5th_9th", "Putrakaraka (PK) represents 5th AND 9th house: Children, Education, Wisdom, Romance, Father",
     "PK connects children (5th) with fortune (9th — 5th from 5th). Strong PK = blessed children who bring fortune. PK afflicted = children struggles.", "mixed"),
    ("chara_gk_6th_8th", "Gnatikaraka (GK) represents 6th AND 8th house: Enemies, Diseases, Servitude, Obstacles",
     "GK is the ONLY malefic karaka. Its position shows WHERE enemies and obstacles come from. GK in 10th = career enemies. GK in 7th = spouse as enemy. Understanding GK helps identify the source of life's problems.", "malefic"),
    ("chara_dk_7th", "Darakaraka (DK) represents 7th house: Spouse, Partnerships, Marriage, Desires",
     "DK is the planet with LOWEST degree. Its sign = spouse's nature. DK in Aries = assertive spouse. DK in Cancer = nurturing spouse. DK in Scorpio = intense spouse. DK placement is MORE specific for spouse description than 7th lord.", "mixed"),
]

# ══════════════════════════════════════════════════════════════════
# PARASHARA'S GREAT EXCEPTION (23 pages read)
# Debilitated planets in kendra paradox
# ══════════════════════════════════════════════════════════════════

PARASHARA_EXCEPTION = [
    ("parashara_exception_detail", "Parashara's Great Exception: Debilitated planets in kendra CAN give Raja Yoga — but with specific conditions",
     "The exception works because: (1) Kendra placement gives directional strength, (2) The struggle of debilitation + the platform of kendra creates drive for achievement, (3) The native starts low but rises dramatically. CONDITIONS: the debilitated planet must be the lord of a good house (trikona/kendra lord), and must have some form of Neecha Bhanga support. Without these, debilitated planet in kendra simply gives problems from an angular position.", "mixed"),
    ("parashara_exception_examples", "Famous examples of debilitated planets in kendra giving Raja Yoga",
     "Abraham Lincoln: Saturn debilitated in Aries in 10th = rose from poverty to Presidency through sheer discipline. Mahatma Gandhi: Venus debilitated in Virgo in 1st = transformed personal austerity into national leadership. The debilitation provides MOTIVATION and the kendra provides PLATFORM.", "mixed"),
]

# ══════════════════════════════════════════════════════════════════
# VENUS/SHUKRA SPECIFIC RULES (8 pages read)
# ══════════════════════════════════════════════════════════════════

VENUS_RULES = [
    ("venus_marriage_karaka", "Venus is THE natural karaka for marriage — its strength directly determines marital happiness",
     "Venus strong (own/exalt/friend sign, in kendra) = happy marriage with beautiful spouse. Venus weak (combust/debilitated/enemy sign) = marriage struggles regardless of 7th house condition. Venus combustion is the single most common cause of delayed/troubled marriages.", "mixed"),
    ("venus_comfort_index", "Venus represents overall life comfort — luxury, vehicles, beauty, artistic sense, sensual pleasures",
     "Strong Venus = comfortable life with good food, clothes, vehicles, artistic appreciation. Venus in 1st/4th/7th = excellent for comfort. Venus in 6th/8th/12th = struggles in comfort despite other wealth indicators. Venus+Jupiter = maximum luxury.", "benefic"),
    ("venus_friday_worship", "Venus afflicted natives should worship on Fridays — donate white items, wear diamond/opal",
     "Remedies for weak Venus: (1) Friday fasting, (2) White flower offerings to Goddess Lakshmi, (3) Diamond or Opal gemstone in platinum/silver on ring finger, (4) Donate white rice, sugar, camphor, (5) Maintain personal cleanliness and beauty.", "mixed"),
]

# ══════════════════════════════════════════════════════════════════
# SATURN IN CAREER RULES (6 pages read)
# ══════════════════════════════════════════════════════════════════

SATURN_CAREER = [
    ("saturn_career_10th_timing", "Saturn in 10th = career success after age 36, authority through hard work, government/administrative positions",
     "Saturn in 10th is one of the BEST career placements — but results come LATE. Before 36: struggles, hard work, no recognition. After 36: sudden rise to authority. Saturn's 10th house = iron discipline that eventually commands respect. Many IAS officers, judges, and CEOs have this.", "benefic"),
    ("saturn_career_delay_principle", "Saturn delays but does NOT deny — career success through Saturn always comes with persistence",
     "Saturn's principle in career: EVERY obstacle is a test. Pass the test = permanent advancement. Fail = repeat the lesson. Saturn rewards ONLY genuine hard work and discipline. Shortcuts fail during Saturn periods.", "mixed"),
    ("saturn_sade_sati_career", "Sade Sati (Saturn transit 12th/1st/2nd from Moon) often brings career restructuring",
     "During Sade Sati: career changes, job transfers, role restructuring are common. The native may feel undervalued. BUT if natal Saturn is strong, Sade Sati can bring PROMOTION through added responsibility. Weak natal Saturn + Sade Sati = career crisis.", "mixed"),
]

# Compile all
ALL_NEW = SANKETANIDHI + RARE_YOGAS + AUSPICIOUS + CHARA_DASHA + PARASHARA_EXCEPTION + VENUS_RULES + SATURN_CAREER

for entry in ALL_NEW:
    if len(entry) == 4:
        rh, cond, desc, nature = entry
    else:
        rh, cond, desc = entry[:3]
        nature = "mixed"
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'yoga' if 'yoga' in rh or 'auspicious' in rh or 'rare' in rh else 'jaimini' if 'chara' in rh else 'timing' if 'saturn' in rh or 'sade_sati' in rh else 'dignity' if 'parashara' in rh or 'venus' in rh else 'yoga',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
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
print('\nComplete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
