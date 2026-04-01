"""Rules from Roots of Nadi Astrology (Satyanarayan Naik) - read pp.1-206 page by page"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# MEDICAL ASTROLOGY RULES (Roots of Nadi pp.196-199)
# 30 specific disease combination rules from Bhrigu Nandi Nadi
# ══════════════════════════════════════════════════════════════════

MEDICAL = [
    ("med_ear_disease", "Rahu, Mercury, Jupiter or Venus in conjunction/trine/opposition to each other", "Ear diseases. Any combination of these planets in mutual relationship indicates hearing/ear problems.", "malefic"),
    ("med_dental_decay", "Saturn or Rahu conjunct/trine/opposition Mars", "Dental decaying or disfigurement. Mars (surgery) + Saturn/Rahu (chronic) = teeth problems.", "malefic"),
    ("med_healthy_teeth", "Jupiter or Venus in place of Saturn or Rahu (aspecting dental significators)", "Healthy teeth. Benefics replacing malefics in dental combinations protect dental health.", "benefic"),
    ("med_eyesight", "Saturn/Rahu/Ketu conjunct/trine/opposition Sun or Moon", "Troubles in eyesight. Malefic nodes/Saturn afflicting luminaries (eyes) = vision problems.", "malefic"),
    ("med_eye_burning", "Above eyesight combo + Mars joins", "Regular irritation or burning sensation in eyes. Mars adds inflammation to eye affliction.", "malefic"),
    ("med_cataract_surgery", "Ketu influencing Sun or Moon + Mars also joins", "Cataract in the eyes warranting surgery. Ketu (obstruction) + Mars (surgery) on luminaries = surgical eye condition.", "malefic"),
    ("med_cold_breathing", "Moon or Venus conjunct/trine/opposition Jupiter or Saturn", "Cold related problems resulting in obstructive breathing. Kapha planets mutual affliction = respiratory issues.", "malefic"),
    ("med_bronchitis_asthma", "Saturn+Moon+Ketu conjunct/trine/opposition combination", "Bronchitis or asthma. Saturn (chronic) + Moon (fluid) + Ketu (obstruction) = chronic respiratory disease.", "malefic"),
    ("med_uterus_female", "Moon+Venus+Ketu any two linked to Saturn or Jupiter", "Female will have uterus problems. Venus+Moon (female reproductive) afflicted by nodes = gynecological issues.", "malefic"),
    ("med_urinary_bladder", "Rahu+Moon or Venus linked in trine/opposition to Saturn or Jupiter", "Urinary/bladder infection. Rahu (toxin) + Moon/Venus (fluid) + Saturn (chronic) = urinary tract infection.", "malefic"),
    ("med_kidney", "Ketu+Moon or Venus linked in trine/opposition to Saturn or Jupiter", "Kidney problems. Ketu (blockage) replacing Rahu in urinary combo = kidney issues.", "malefic"),
    ("med_kidney_stone", "Above kidney combo + Mars joins", "Stone in kidney. Mars (stone/hardening) added to kidney affliction = kidney stones specifically.", "malefic"),
    ("med_blood_impurity_mental", "Mars+Moon conjunct or in trine to Rahu", "Diseases due to blood impurities AND mental related problems. Mars (blood) + Moon (mind) + Rahu (toxin).", "malefic"),
    ("med_circulatory_mental", "Mars+Moon conjunct/trine with Ketu instead of Rahu", "Problems in circulatory system and mental irritations. Ketu replaces Rahu giving neurological variant.", "malefic"),
    ("med_blood_stress", "Saturn+Moon+Mars conjunction/trine/opposition", "Defects in blood and stressed lifestyle. Triple malefic on Moon = blood disorders + chronic stress.", "malefic"),
    ("med_bp_digestive", "Jupiter+Mars+Rahu or Ketu in trine/conjunction/opposition", "Blood pressure and digestive problems. Jupiter (liver) + Mars (inflammation) + Rahu (toxin).", "malefic"),
    ("med_hyperacidity", "Jupiter+Rahu or Mars linked in trines/opposition", "Hyperacidity. Jupiter (liver/digestion) afflicted by Rahu/Mars = acid reflux, GERD.", "malefic"),
    ("med_heart_male", "Mars+Sun+Rahu/Ketu any two linked to Jupiter conjunction/trine/opposition", "Heart related problems in males. Sun (heart) + Mars (inflammation) + Rahu/Ketu + Jupiter = cardiac conditions.", "malefic"),
    ("med_heart_female", "Above heart combo + linked to Venus for females", "Heart related problems in females. Same as male combo but Venus involvement indicates female cardiac issues.", "malefic"),
    ("med_diabetes", "Moon+Venus linked to Jupiter or Saturn conjunction/opposition/trine", "Diabetes. Moon+Venus (sweet/fluid) + Jupiter/Saturn (chronic expansion/restriction) = sugar disorders.", "malefic"),
    ("med_rheumatic", "Saturn or Jupiter conjunct/trine Rahu or Ketu", "Rheumatic/joint pains. Slow planets + nodes = chronic joint/bone diseases. Arthritis indicator.", "malefic"),
    ("med_accident_prone", "Above rheumatic combo + Mars instead of Ketu", "Accident or injury prone. Mars replacing Ketu in joint combo = physical trauma rather than chronic.", "malefic"),
    ("med_ibs", "Jupiter+Mars+Ketu conjunction/trine/opposition", "Irritable bowel syndrome. Jupiter (digestive) + Mars (inflammation) + Ketu (irregular) = IBS.", "malefic"),
    ("med_cancer", "Moon+Mars+Ketu with Jupiter (males) or Venus (females)", "Carcinoma in body parts. Also indicates removal of a body part. Moon (growth) + Mars (abnormal) + Ketu (mysterious) = cancer indicator. CRITICAL: multiple confirmation needed.", "malefic"),
    ("med_skin_infection", "Mercury+Moon conjunction/trine", "Skin related infections. Mercury (skin) + Moon (sensitivity) = dermatological issues.", "malefic"),
    ("med_skin_patches", "Above skin combo + Rahu or Ketu joins", "Patches on the skin (vitiligo, leucoderma). Nodes add discoloration to skin affliction.", "malefic"),
    ("med_acne", "Mars+Ketu/Rahu+Sun any two linked to Jupiter or Venus(females)", "Acne. Mars (inflammation) + Sun (heat) + nodes on Jupiter/Venus = facial skin eruptions.", "malefic"),
    ("med_psychological", "Moon-Rahu OR Moon-Mars-Rahu OR Moon-Ketu OR Moon-Mars-Ketu combinations", "Psychological problems. Any Moon-Rahu or Moon-Ketu combo especially with Mars = mental health disorders. 4 specific combinations identified.", "malefic"),
    ("med_immobility", "Natal Jupiter+Saturn both in axis of transit Rahu-Ketu", "Physical immobility due to medical or social factors. Double malefic transit lock on benefics = paralysis-like condition.", "malefic"),
    ("med_near_death", "Natal Jupiter encounters transit Rahu AND natal Saturn encounters transit Ketu", "Serious problems nearing death situations. Both benefics simultaneously eclipsed by transiting nodes = most dangerous health transit.", "malefic"),
]

for rh, cond, desc, nature in MEDICAL:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'medical',
            'domain': 'health',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Roots of Nadi Astrology (Naik) pp.196-199, Bhrigu Nandi Nadi medical rules'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# AYURVEDIC HUMOR PLANETARY MAPPING (p.199)
# ══════════════════════════════════════════════════════════════════

AYURVEDA = [
    ("ayur_vata", "Saturn (Manda Vata) + Mercury (Shighra Vata) + Rahu (Visha Vata) = VATA humor", "These three planets govern Vata (air/movement) in the body. Their affliction causes Vata disorders: joint pain, gas, nervous system problems, anxiety, dryness.", "mixed"),
    ("ayur_pitta", "Mars (Teevra Pitta) + Sun (Jwara Pitta) + Ketu (Vrana Pitta) = PITTA humor", "These three planets govern Pitta (fire/transformation). Their affliction causes Pitta disorders: inflammation, fever, ulcers, skin rashes, anger, acidity.", "mixed"),
    ("ayur_kapha", "Jupiter (Jeeva Kapha) + Venus (Drava Kapha) + Moon (Sleshma Kapha) = KAPHA humor", "These three planets govern Kapha (water/structure). Their affliction causes Kapha disorders: obesity, diabetes, cold, congestion, lethargy, water retention.", "mixed"),
    ("ayur_disease_formula", "Combine one planet from each humor group to identify disease type", "Example: Saturn (Manda Vata) + Ketu (Vrana Pitta) + Moon (Sleshma Kapha) = Asthma. This Ayurvedic-astrological mapping allows precise disease identification from planetary combinations.", "mixed"),
]

for rh, cond, desc, nature in AYURVEDA:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'medical',
            'domain': 'health',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Roots of Nadi Astrology p.199, Ayurvedic-Astrological mapping'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# NADI CAREER SIGNIFICATIONS (pp.201-204)
# ══════════════════════════════════════════════════════════════════

NADI_CAREER = [
    ("nadi_career_sun", "Sun as career significator in Nadi", "Government jobs, famous institutions, politicians, physicians, goldsmiths. Sun = recognition, governing, establishing.", "benefic"),
    ("nadi_career_moon", "Moon as career significator in Nadi", "Cook, farmer, nurse, sailor, travel agent, navigator, baker, waiter. Moon = changes, transport, liquid, food, art.", "mixed"),
    ("nadi_career_mars", "Mars as career significator in Nadi", "Uniformed services (military/police), surgeon, dentist, engineer, mechanic, blacksmith, carpenter. Mars = technical, powered.", "mixed"),
    ("nadi_career_mercury", "Mercury as career significator in Nadi", "Accountant, teacher, writer, editor, broker, journalist, imports/exports, mathematician. Mercury = knowledge, commercial.", "benefic"),
    ("nadi_career_jupiter", "Jupiter as career significator in Nadi", "Priest, manager, minister, lawyer, judge, banker, temple worker. Jupiter = promotion, wisdom, governance.", "benefic"),
    ("nadi_career_venus", "Venus as career significator in Nadi", "Artist, jeweler, musician, singer, dancer, perfume seller, treasurer. Venus = money, assets, luxuries, arts.", "benefic"),
    ("nadi_career_saturn", "Saturn as career significator in Nadi", "Watchman, cleaner, miner, brick layer, cobbler. Saturn = main significator of profession, discipline, service.", "mixed"),
    ("nadi_career_rahu", "Rahu as career significator in Nadi", "Scientist, photographer, actor, labourer, car driver, electronic repairer, 2nd hand dealer. Rahu = shadow, foreign, hard work.", "mixed"),
    ("nadi_career_ketu", "Ketu as career significator in Nadi", "Doctor, faith healer, lawyer, judge, astrologer, fisherman, tailor, hunter. Ketu = medicine, law, spiritual, ending.", "mixed"),
]

for rh, cond, desc, nature in NADI_CAREER:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'nadi',
            'domain': 'career',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Roots of Nadi Astrology pp.201-204'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# NADI WEALTH YOGA FORMULA (p.204)
# ══════════════════════════════════════════════════════════════════

NADI_WEALTH = [
    ("nadi_wealth_supreme", "Saturn linking to Venus, Mercury, Sun in order — directly together or in trines — without interference", "Supreme yoga of wealth in Nadi system. Saturn (profession) → Venus (money) → Mercury (property) → Sun (recognition) in unbroken chain = maximum wealth.", "benefic"),
    ("nadi_wealth_ordinary", "Jupiter linking to Venus in same sign or trines", "Ordinary material conditions only. Jupiter+Venus without Saturn involvement = comfortable but not wealthy.", "mixed"),
    ("nadi_education_good", "Mercury having Jupiter link will give good education. If Sun combines = merits in education.", "General rule: Mercury (education) + Jupiter (guru/expansion) = good education. Sun adds merit/recognition to education.", "benefic"),
    ("nadi_timing_saturn_rotation", "Rotate Saturn through each sign from natal position — results based on planets in 2nd, 7th, 12th from Saturn's transit sign", "KEY Nadi timing technique: Past events tally when Saturn is rotated. For future: ALSO rotate Jupiter, Rahu, Ketu along with Saturn. Without Jupiter rotation, future predictions fail.", "mixed"),
]

for rh, cond, desc, nature in NADI_WEALTH:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'nadi',
            'domain': 'wealth' if 'wealth' in rh else 'timing' if 'timing' in rh else 'education',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Roots of Nadi Astrology pp.18, 204'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# PLANET DISEASE SIGNIFICATIONS (p.198-199)
# ══════════════════════════════════════════════════════════════════

PLANET_DISEASES = [
    ("disease_sun", "Sun diseases", "Bile, diarrhea, eye disease, headache, fever, loss of appetite, heart disease, thirst, sun stroke. Sun governs vitality and heat.", "malefic"),
    ("disease_moon", "Moon diseases", "Eye diseases, cold/cough, blood impurities, venereal disease, skin disease, lunacy, influenza, phlegm, smallpox/measles, mental disorder, epilepsy, typhoid, sinus, dropsy, swellings.", "malefic"),
    ("disease_mars", "Mars diseases", "Accidents, blood defects, cuts, wounds, dog bite, piles, blood pressure, heart disease, constipation, anemia, bile disorders.", "malefic"),
    ("disease_mercury", "Mercury diseases", "Stomach disorder, skin diseases, eczema, itches, scabies, ring worm, leucoderma, leprosy, intestinal complaints, mental disorder, sore throat, tonsils, dumbness, baldness.", "malefic"),
    ("disease_jupiter", "Jupiter diseases", "Liver complaints, jaundice, hernia, bronchitis. Jupiter governs expansion — diseases of excess/growth.", "malefic"),
    ("disease_venus", "Venus diseases", "Diabetes, semen disorder, anemia, ovary diseases, venereal diseases, uterine disorders, eye diseases, phlegm. Venus governs reproductive and sweet/fluid systems.", "malefic"),
    ("disease_saturn", "Saturn diseases", "Rheumatism, arthritis, lethargy, gas troubles, defective speech, tooth ailments, indigestion, ulcer, asthma. Saturn governs chronic and structural diseases.", "malefic"),
    ("disease_rahu", "Rahu diseases", "Accidents, sexual perversity, cataract, tooth ailments, leprosy, body pains, stammering, intestine problems, rheumatism, pox, sudden death, insanity, snake bite.", "malefic"),
    ("disease_ketu", "Ketu diseases", "Body pains, tumor, growths, wounds, leprosy, itches, suicidal tendencies, stomach ache, small pox, piles, cancer, sudden death, skin eruptions, insect bites, viral fever.", "malefic"),
]

for rh, cond, desc, nature in PLANET_DISEASES:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'medical',
            'domain': 'health',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Roots of Nadi Astrology pp.198-199'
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

print(f'Added {len(new)} rules from Roots of Nadi (medical + career + wealth + Ayurveda)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nComplete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
