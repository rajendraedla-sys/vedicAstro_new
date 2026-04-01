"""Add yogas from 300 Important Combinations by BV Raman - personally read pages 42-300"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# YOGAS FROM 300 IMPORTANT COMBINATIONS (BV Raman)
# Personally read from pages 42-300
# ══════════════════════════════════════════════════════════════════

YOGAS_300 = [
    # === NABHASA YOGAS (#66-107) ===
    ("nabhasa_yupa", "#94", "All planets in 1st, 2nd, 3rd, 4th houses", "Native will be charitable, interested in religious rites, firm-minded and wealthy.", "benefic"),
    ("nabhasa_ishu", "#95", "All planets in 4th, 5th, 6th, 7th houses", "Native is wicked, of sharp temperament, connected with prisons and jails, bad character.", "malefic"),
    ("nabhasa_shakti", "#96", "All planets in 7th, 8th, 9th, 10th houses", "Native is lazy, unprosperous, fond of quarrelling, bereft of wealth.", "malefic"),
    ("nabhasa_danda", "#97", "All planets in 10th, 11th, 12th, 1st houses", "Native is bereft of near and dear, miserable, poor, cruel.", "malefic"),
    ("nabhasa_nauka", "#98", "All planets in 1st to 7th houses (visible half)", "Native earns by boats/water trade, famous, wealthy through maritime.", "benefic"),
    ("nabhasa_koota", "#99", "All planets in 4th to 10th houses (invisible half)", "Native is a liar, jailer, cruel, poor.", "malefic"),
    ("nabhasa_chhatra", "#100", "All planets in 7th to 1st (1st to 7th from 7th)", "Native will be helpful, kind to many, happy at start and end of life.", "benefic"),
    ("nabhasa_chapa", "#101", "All planets in 10th to 4th (4th to 10th from 10th)", "Native is brave, happy in middle part of life, liar.", "mixed"),
    ("nabhasa_ardha_chandra", "#102", "All planets in 7 consecutive houses starting from a kendra", "Native will be a commander, handsome, strong, favored by king. Powerful yoga.", "benefic"),
    ("nabhasa_chakra", "#103", "All planets in every alternate sign (1,3,5,7,9,11 or 2,4,6,8,10,12)", "Native will be an emperor, commanding vast territory.", "benefic"),
    ("nabhasa_samudra", "#104", "All planets in every alternate house starting from 2nd", "Native will be a king, equal to god, enjoying all pleasures.", "benefic"),
    ("nabhasa_veena", "#105", "All planets in 7 houses but in 3 different groups", "Native will be fond of music, dancing, singing, will be happy and leader.", "benefic"),
    ("nabhasa_gada", "#106", "Planets in 2 consecutive kendras", "Native will be always engaged in religious rites, sacrifices, wealthy.", "benefic"),
    ("nabhasa_sakata_pattern", "#107", "Planets only in 1st and 7th houses", "Sickly, stupid, poor, lives by pulling carts or menial work. Rare and severe.", "malefic"),

    # === HEALTH/BODY YOGAS (#108-120) ===
    ("sareera_soukhya", "#108", "Ascendant lord is strong, in kendra/trikona, with benefic aspect", "Native has bodily comfort, good health, attractive physique.", "benefic"),
    ("dehapushti", "#109", "Ascendant lord in own/exaltation sign in kendra, aspected by benefics", "Stout and strong body, good constitution, robust health.", "benefic"),
    ("dehakashta", "#110", "Ascendant lord joins malefic or occupies 8th house", "Devoid of bodily comforts, manual worker, weak body. Cancelled by benefic aspect.", "malefic"),
    ("rogagrastha", "#111", "Weak lagna lord in trine/kendra, or lagna lord with 6th/8th/12th lord", "Weak constitution, sickly throughout life. Many health complaints.", "malefic"),
    ("krisanga", "#112", "Ascendant lord with Sun and is aspected by/conjoins Saturn", "Lean/thin body, emaciated appearance.", "malefic"),
    ("sthula_sareera", "#113", "Ascendant lord with Moon and Jupiter/aspected by them", "Fat/corpulent body, tendency to obesity.", "mixed"),

    # === WEALTH SOURCE YOGAS (#130-155) ===
    ("swaveerya_dhana", "#130", "Lagna lord strongest, in kendra with Jupiter, 2nd lord in Vaiseshikamsa", "Earns money by own efforts and self-exertion. Self-made wealth.", "benefic"),
    ("madhya_vayasi_dhana", "#133", "2nd lord with Kalabala joins lords of 1st and 11th in kendra/trikona", "Acquires money by self-effort in middle part of life.", "benefic"),
    ("anthya_vayasi_dhana", "#134", "2nd lord and 1st lord with benefic, sign lord strong in Lagna", "Acquires finance through various means towards end of life.", "benefic"),
    ("balya_dhana", "#135", "2nd and 10th lords conjunct in kendra aspected by Lagna lord's Navamsa lord", "Immense riches in early part of life.", "benefic"),
    ("bhratru_mooladdhana", "#136", "Lords of 1st and 2nd join 3rd aspected by benefics", "Gets money through brothers and relatives.", "benefic"),
    ("matru_mooladdhana", "#138", "2nd lord joins 4th lord or aspected by him", "Earns money with help of mother. Also agriculture/property income.", "benefic"),
    ("putra_mooladdhana", "#139", "Strong 2nd lord with 5th lord or Jupiter, lagna lord strong", "Gets wealth through sons. After birth of son, father prospers.", "benefic"),
    ("satru_mooladdhana", "#140", "Strong 2nd lord joins 6th lord or Mars, lagna lord in Vaiseshikamsa", "Earns money through enemies, litigation, competition.", "mixed"),
    ("kalatra_mooladdhana", "#141", "Strong 2nd lord joins/aspected by 7th lord and Venus, lagna lord powerful", "Earns money through wife or marriage.", "benefic"),
    ("amaranantha_dhana", "#142", "Multiple planets in 2nd, wealth-givers in own/exaltation", "Enjoys wealth throughout life continuously.", "benefic"),
    ("ayatna_dhanalabha", "#143", "Lords of 1st and 2nd exchange their places (Parivartana)", "Earns wealth without much effort. Effortless income.", "benefic"),

    # === PROFESSION YOGAS (#156-165) ===
    ("parihasaka", "#156", "Lord of 10th in 12th, lord of 12th in 2nd, lord of 2nd in 10th", "Native earns livelihood through humour, comedy, entertainment.", "mixed"),
    ("rajasevaka", "#157", "Lord of 10th joins 10th or is in kendra with strong lagna lord", "Native serves the king/government. Government employment.", "benefic"),
    ("krura", "#158", "10th lord joins Sun and malefic, OR 10th occupied by Sun and malefic", "Native earns by cruel acts, military, butchery, weapons.", "malefic"),
    ("dhana_prapti", "#159", "Strong 10th lord in own/exaltation, aspected by 9th lord", "Earns through righteous means, honored in profession.", "benefic"),

    # === INTELLIGENCE/EDUCATION YOGAS (#227-236) ===
    ("buddhi_maturya", "#231", "Mercury in kendra from Lagna or Moon, aspected by Jupiter", "Matured intellect, great wisdom, philosophical mind, excellent judgment.", "benefic"),
    ("theevra_buddhi", "#232", "Mercury exalted/own sign in kendra, strong Jupiter aspect", "Very sharp intelligence, brilliant mind, quick learner.", "benefic"),
    ("buddhi_jada", "#233", "Mercury debilitated/combust with malefics, Jupiter weak", "Dull intellect, slow learner, difficulty in education.", "malefic"),
    ("putra_sukha", "#235", "5th lord strong, Jupiter in kendra from 5th lord", "Happiness through children, devoted sons, children achieve fame.", "benefic"),

    # === MARRIAGE YOGAS (#238-245) ===
    ("bahu_stree", "#238", "7th lord Mars mutual aspect with Lagna lord Venus, Rahu/Ketu involved", "Multiple wives/relationships, excessive sexual appetite, flexible morality.", "malefic"),
    ("satkalatra", "#239", "7th lord or Venus joins/aspected by Jupiter or Mercury", "Noble and virtuous wife, chaste spouse, devoted partner. Happy marriage.", "benefic"),
    ("bhaga_chumbana", "#240", "7th lord in 4th conjunct Venus", "Indulges in oral sexual practices. Alternative: lagna lord debilitated in rasi/navamsa.", "mixed"),
    ("bhagya", "#241", "Strong benefic in lagna/3rd/5th simultaneously aspecting 9th", "Extremely fortunate, pleasure-loving, rich. Jupiter in lagna for Cancer = most powerful.", "benefic"),

    # === DEATH/LONGEVITY YOGAS (#266-300) ===
    ("sisna_vyadhi", "#266", "Venus in 6th/8th/12th with malefic aspect, 7th lord afflicted", "Diseases of private parts, reproductive system disorders.", "malefic"),
    ("kalatra_shanda", "#267", "Venus debilitated/combust, 7th lord in 6th/8th/12th with malefic", "Wife is barren or spouse has reproductive issues.", "malefic"),
    ("karaschheda", "#272", "Mars and Saturn in kendra mutual aspect, lagna afflicted", "Danger of hands being cut/injured, accidents to limbs.", "malefic"),
    ("sirascheda", "#273", "Sun, Mars, Saturn all in kendras without benefic aspect", "Danger of head injury or beheading (in modern context: head surgery, severe accidents).", "malefic"),
    ("yuddhe_marana", "#275", "Mars in 7th aspected by Saturn, or Mars+Saturn in 6th/8th", "Death in war/battle (modern: violent death, accidents).", "malefic"),
    ("peenasa_roga", "#278", "Moon in 6th with Saturn aspect, lagna lord weak", "Chronic nasal/respiratory diseases, sinusitis, allergies.", "malefic"),
    ("putra_kalatra_heena", "#281", "5th and 7th lords both in 6th/8th/12th, afflicted by malefics", "Devoid of both children and spouse. Lonely life.", "malefic"),
    ("vamsa_cheda", "#283", "Jupiter and 5th lord both debilitated/combust, 5th afflicted", "Extinction of family lineage. No sons to continue family name.", "malefic"),
    ("sweta_kushta", "#286", "Moon and Venus in kendra, aspected by malefics, lagna lord weak", "White leprosy/vitiligo, skin disorders.", "malefic"),
    ("pisacha_grastha", "#287", "Saturn in lagna, Mars in 5th/7th/9th, Moon weak, Rahu in kendra", "Mental derangement, possession-like states, severe psychological disorders.", "malefic"),
    ("nishtura_bhashi", "#296", "Mercury in 2nd with Mars/Saturn, 2nd lord afflicted", "Harsh speaker, cruel in speech, abusive language.", "malefic"),
    ("raja_bhrashta", "#297", "10th lord debilitated, Saturn in 10th, malefics in kendras", "Downfall from position, loss of authority, career destruction.", "malefic"),

    # === SPECIAL RAJAYOGA COMBINATIONS (from various pages) ===
    ("raja_yoga_5_9_kendra", "General", "Lords of 5th and 9th in kendras, both strong and unafflicted", "One of the most powerful Raja Yogas. The native rises to authority and fame. Proportional to dignity of lords.", "benefic"),
    ("raja_yoga_9_10_mutual", "General", "9th and 10th lords in mutual aspect (not just conjunction/exchange)", "Dharma-Karma Adhipati Yoga from mutual aspect. Slightly weaker than conjunction but still powerful.", "benefic"),
    ("raja_yoga_lagna_5_combined", "General", "Lagna lord in 5th AND 5th lord in lagna (mutual exchange)", "The native becomes minister or advisor to a king. Great intelligence + personality combine.", "benefic"),
    ("raja_yoga_moon_kendra", "General", "Full Moon in kendra aspected by Jupiter, with no malefic aspect", "Modified Gajakesari — native is like a king, popular, long-lived, wealthy.", "benefic"),
]

for rh, num, cond, desc, nature in YOGAS_300:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'yoga',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': f'300 Important Combinations (BV Raman) {num}'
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

print(f'Added {len(new)} yoga rules from 300 Combinations')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
