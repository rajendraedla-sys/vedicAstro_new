# Birth Time Rectification (BTR) Architecture
**Version:** 1.0
**Author:** AI Data Analyst & Vedic Astrology Expert
**Context:** Expansion of the 5-Questions Research Framework into a dynamic, age-aware, multi-point triangulation BTR engine.

---

## 1. Executive Summary
Birth Time Rectification (BTR) is the holy grail of computational astrology. A birth time rounded to the nearest 15 minutes by a hospital nurse renders divisional charts (Vargas) like the D9 (Navamsa) and D10 (Dashamsa) inaccurate, corrupting downstream predictions for marriage and career. 

This architecture outlines an **Opt-In, Age-Aware, Conversational BTR Engine**. It reverses the traditional prediction pipeline: instead of generating predictions from a fixed time, it uses an LLM to collect 5-6 verified past life events, translates them into astrological constraints (Varga positions/Dasha periods), and uses an ML Triangulation Algorithm to calculate the mathematically intersection of valid birth times down to the minute.

---

## 2. End-to-End System Architecture

### A. Frontend (React / UI Flow)
1. **The Opt-In Gate:** After initial chart generation, UI presents: *"For maximum precision, would you like to verify your exact birth time using 5 quick questions about your past?"*
2. **The Dynamic Chat:** A specialized React component `BTRChatInterface.jsx` handles sequential probing. It must feel conversational, not like a rigid form.
3. **The Recalculation Spinner:** Once 5 events are collected, a "Synchronizing Chart..." animation plays while the backend recomputes the celestial mechanics.

### B. Backend (FastAPI / State Machine)
1. **State Manager:** `BTRSessionManager` tracks `collected_events`, `confidence_score`, and `current_time_window`.
2. **Sweep Generator:** Upon opt-in, the backend runs `swisseph`/`pyjhora` to generate a matrix of charts for `T_0 - 15 mins` to `T_0 + 15 mins` at 1-minute intervals.
3. **Varga Transition Mapper:** Maps exactly at what minute the D1, D3, D4, D7, D9, D10, D12, and D24 charts change ascendants (Lagnas) or key planetary house placements.

### C. Database (PostgreSQL Schema)
```sql
CREATE TABLE btr_sessions (
    session_id UUID PRIMARY KEY,
    user_id UUID,
    stated_time TIMESTAMP,
    rectified_time TIMESTAMP,
    confidence_score FLOAT, -- 0.0 to 1.0
    status VARCHAR(20) -- pending, success, failed, skipped
);

CREATE TABLE btr_events (
    id UUID PRIMARY KEY,
    session_id UUID REFERENCES btr_sessions(session_id),
    varga VARCHAR(5), -- 'D9', 'D10', etc.
    event_type VARCHAR(50), -- 'marriage', 'first_job', 'sibling'
    user_answer JSONB,
    inferred_astrological_state JSONB,
    valid_time_window TSTZRANGE
);
```

### D. ML & LLM Integration
* **LLM (The Communicator):** Translates rigid astrological queries into natural, age-appropriate questions. Extracts dates and boolean facts from user NLP responses.
* **ML Triangulation (The Math):** A Bayesian optimizer. Let $W_i$ be the valid time window for Event $i$. The rectified time $T_{rect} = \bigcap_{i=1}^{n} W_i$. If the intersection is empty ($\emptyset$), the ML model drops the event with the lowest "memory reliability weight" (e.g., childhood events are weighted lower than recent marriages) and recalculates.

---

## 3. The Age-Aware Expanded Framework
To avoid asking a 19-year-old about their second child, the framework branches based on `current_year - birth_year`.

### Cohort A: Youth (Age 15 - 24)
* **D3 (Drekkana - Siblings):** "Do you have an immediately younger sibling? Male or female?" *(Determines D3 Lagna and 3rd house lord).*
* **D12 (Dwadashamsa - Parents):** "Did your father or mother experience a major career shift or relocation around [Year]?"
* **D24 (Chaturvimshamsha - Education):** "Did you change your field of study or face a sudden academic break around [Year]?"
* **D6 (Shashthamsa - Health/Accidents):** "Did you have a notable physical injury, surgery, or bone fracture around [Year]?"

### Cohort B: Young Professionals (Age 25 - 35)
* **D10 (Dashamsa - Career):** "When did you secure your first major career role? Was it in [Year A] or [Year B]?"
* **D9 (Navamsa - Relationships):** "Was there a significant relationship milestone (meeting someone important or a breakup) between [Date] and [Date]?"
* **D4 (Chaturthamsa - Relocation):** "Did you move to a new city/country or change residences around [Year]?"

### Cohort C: Mature Adults (Age 35+)
* **D7 (Saptamsa - Children):** "What is the gender of your first child? What year were they born?"
* **D10 (Career Peak):** "In what year did you receive your most significant promotion or start your own business?"
* **D4/D16 (Property/Vehicles):** "Did you purchase a primary home or major vehicle in [Year]?"

---

## 4. Practical Issues & Mitigations

1. **Flawed Human Memory:** Users routinely get years wrong. 
   * *Mitigation:* The LLM prompts for "ranges" (e.g., "Was it late 2018 or early 2019?"). The ML assigns a Gaussian blur to user-provided dates, expanding the valid time window $W_i$.
2. **Subjectivity of Events:** A "promotion" to one user is just a "title change" to another.
   * *Mitigation:* Favor objective events (births, deaths, marriages, moving cities) over subjective ones (promotions, breakups).
3. **The Empty Intersection Problem:** User answers conflict astrologically (no single minute satisfies all 5 charts).
   * *Mitigation:* The ML engine uses a "Best Fit" algorithm. It finds the 1-minute window that satisfies 4 out of 5 conditions, flagging the 5th as a likely memory error or transit-driven anomaly, yielding a `confidence_score` of 0.8 instead of 1.0.

---

## 5. 10 BTR Dry Runs (Scenarios & Algorithms in Action)

### Run 1: The Youth (Age 19) - Exact Match
* **Stated Time:** 14:30.
* **Probes:** D3 (Siblings), D24 (Education). 
* **User Data:** Has younger sister; changed major in college in Fall 2024.
* **Astrological Mapping:** D3 Lagna must be an even sign (female). D24 must show Dasha activation of 8th/12th lord in late 2024.
* **Sweep Output:** D3 is even only from 14:34 to 14:45. D24 break aligns precisely at 14:36 to 14:39.
* **Result:** Time rectified to **14:37**. Shift: +7 mins. Confidence: 0.95.

### Run 2: The Young Professional (Age 28) - Minor Adjustment
* **Stated Time:** 08:00 (Classic hospital rounding).
* **Probes:** D10 (First job), D4 (Moved cities).
* **User Data:** First job Sept 2021. Moved cities March 2023.
* **Sweep Output:** 08:00 puts D10 Lagna in Taurus (slow start). 07:56 puts D10 Lagna in Aries (matches aggressive job hunt in 2021 under Mars Dasha). D4 lagna changes at 07:58, aligning 4th house with 2023 transit.
* **Result:** Time rectified to **07:57**. Shift: -3 mins. Confidence: 0.90.

### Run 3: The Mature Adult (Age 45) - Major Adjustment
* **Stated Time:** "Around 18:00".
* **Probes:** D7 (Children), D9 (Marriage).
* **User Data:** Married 2008. Two kids: Boy (2010), Girl (2014).
* **Astrological Mapping:** D7 must show odd sign (boy) then even sign (girl) for 5th and 7th houses. D9 Venus must be activated in 2008.
* **Sweep Output:** At 18:00, D7 shows Girl first. To get Boy first, time must be pushed back past 17:48. At 17:46, D9 aligns perfectly with 2008 marriage dasha.
* **Result:** Time rectified to **17:46**. Shift: -14 mins. Confidence: 0.98.

### Run 4: The Cusp Lagna (D1 Shift)
* **Stated Time:** 10:15. Lagna changes from Gemini to Cancer at 10:16.
* **Probes:** D1 personality (Mutable Air vs Cardinal Water).
* **User Data:** "Are you highly communicative, restless, and logic-driven, or deeply emotional, home-oriented, and intuitive?" User answers: "Extremely analytical, I work in data."
* **Result:** System confidently locks Lagna to Gemini. Rectified to **10:12** to be safe within the Gemini boundary. Shift: -3 mins.

### Run 5: Flawed Memory (Conflict Resolution)
* **Stated Time:** 04:20.
* **User Data:** Married in 2015. Bought house in 2018.
* **Sweep Output:** Marriage points to 04:15. House points to 04:25. No intersection.
* **LLM Intervention:** "Was 2015 your legal marriage, or when you met/moved in together?" User: "We moved in together in 2015, married legally in 2017."
* **Re-Sweep:** 2017 marriage aligns perfectly with 04:25.
* **Result:** Rectified to **04:25**. Shift: +5 mins.

### Run 6: Missing Parent Data (Adaptive Probing)
* **Stated Time:** 23:45. Age 22.
* **Probes:** System asks D12 (Parents) question. User: "I was adopted, I don't know."
* **System Adaptation:** LLM gracefully pivots to D6 (Shashthamsa - Health). "Understood. Did you experience a major bone fracture or sports injury around 2018?" User: "Yes, broke my leg skiing in Feb 2018."
* **Result:** D6 Mars dasha alignment calculates time at **23:41**. Shift: -4 mins.

### Run 7: The "Accurate" User (No Adjustment)
* **Stated Time:** 11:11 (From detailed birth certificate).
* **User Data:** Answers 4 questions (D9, D10, D4, D3).
* **Sweep Output:** The window 11:10 to 11:13 satisfies all 4 conditions perfectly.
* **Result:** Time maintained at **11:11**. "Chart Verified" badge unlocked. Confidence: 1.0.

### Run 8: D10 vs D9 Conflict (ML Weighting)
* **Stated Time:** 09:30.
* **User Data:** Promoted in 2020. Severe breakup in 2021.
* **Sweep Output:** Promotion needs 09:32. Breakup needs 09:28.
* **ML Logic:** Career events (D10) are usually documented and objective. Breakups (D9) often happen emotionally months before the physical split. ML weights D10 higher.
* **Result:** Rectified to **09:32**. Shift: +2 mins.

### Run 9: Borderline Navamsa (D9 Shift)
* **Stated Time:** 14:00. D9 Lagna changes from Aries to Taurus at 14:02.
* **Probes:** "Is your spouse highly independent/athletic/technical (Aries), or artistic/finance-oriented/stable (Taurus)?" User: "She's an aggressive tech startup founder."
* **Result:** D9 locked to Aries. Rectified to **13:58** (centering the D9 lagna). Shift: -2 mins.

### Run 10: The Wide Window (Coarse to Fine)
* **Stated Time:** "Between 2:00 PM and 3:00 PM".
* **Phase 1 (Coarse - D1/Moon):** LLM asks basic personality/moon questions. Narrows to 2:20 PM - 2:40 PM.
* **Phase 2 (Fine - D9/D10):** LLM asks specific marriage/career dates.
* **Result:** Triangulation successfully narrows a 60-minute window down to a 3-minute window (**14:27**). Shift: +27 mins from baseline 14:00.

---

## 6. Post-Rectification Integration (Closing the Loop)

Successful rectification must trigger a system-wide "Data Refresh" to ensure that the individual session stays in sync with the global ML and the user experience remains accurate.

### A. The "Gold Standard" Data Feed
Once a user confirms the rectified time ("This aligns perfectly with my life"), the chart and its metadata are tagged as `is_rectified=TRUE` and `data_quality='gold_standard'` in the `birth_data` table.
*   **Analyst Value:** These charts become the primary training set for the Deep Matrix XGBoost model, filtering out the "noise" of unverified birth times.

### B. Automated Feature Re-Extraction
A birth time shift of even 2 minutes invalidates the 2,584-dimension feature vector. The `recompute_chart()` sequence must:
1.  Update birth time in PostgreSQL.
2.  Trigger `DeepMatrixExtractor.extract()` for the new time.
3.  Overwrite the `feature_vector` in the session state.
4.  Push the new vector to the `PredictionGenerator` for immediate forecast recalculation.

### C. Nadi Search & Embedding Invalidation
Similarity is calculated via vector embeddings of the chart.
*   **Action:** Post-rectification, the system must generate a new **Chart Embedding** and re-run the **Nadi Similar Chart Search**.
*   **UI Impact:** The "Similar People" section should visibly update to show new historical matches that align with the rectified D9/D10 positions.

### D. Cache Invalidation (Report Cleanup)
Any existing report in the `generated_reports` table for the current `session_id` must be deleted or archived.
*   **Logic:** Prevents the user from accidentally downloading a 20-year report based on the old, inaccurate birth time. The next "Generate Report" request will now use the rectified JSON.

### E. "Zero-Form" UI: Timeline Event Pinning
Instead of a purely text-based chat, the BTR process integrates with the **D3.js Timeline Scrubber**.
1.  **Pinning:** The user drags a "Life Event Pin" (Marriage, Job, Surgery) onto the timeline.
2.  **Coordinate Capture:** The UI captures the exact `Date` from the timeline coordinate.
3.  **BTR Input:** This date is sent to the backend as a verified anchor point for the triangulation algorithm, replacing the need for the user to type dates manually.

---
*End of Architecture Document.*