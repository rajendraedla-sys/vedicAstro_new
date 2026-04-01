# Intelligent Horoscope System Design

## The Problem

Current system acts as a **Rule Translator**:
```
Input: Chart data
Process: Find matching rules → Output rule text
Result: "7th lord in 5th = love marriage (BPHS 12.3)"
```

This is useless because:
1. No age context (marriage advice to a 60-year-old?)
2. No retrospective analysis (what HAPPENED during past dashas?)
3. No timing intelligence (WHEN will it manifest?)
4. No common sense reasoning (just rule dumping)

## The Solution: Life-Stage Intelligent Analysis

### Core Principle

> "An AI astrologer should think: Given this person's age, gender, and life stage — what questions are RELEVANT? What ALREADY happened? What's COMING?"

---

## Architecture: 4-Layer Intelligence

### Layer 1: Life Context Engine

```python
class LifeContextEngine:
    """
    Determines what's relevant based on natal context.
    """

    def __init__(self, dob: date, gender: str, location: str):
        self.current_age = calculate_age(dob)
        self.gender = gender
        self.cultural_context = infer_culture(location)

    def get_life_stage(self) -> LifeStage:
        """Map age to life stage with relevant concerns."""
        if self.current_age < 18:
            return LifeStage(
                name="Education & Foundation",
                primary_concerns=["education", "health", "personality_development"],
                secondary_concerns=["skills", "early_career_direction"],
                houses_focus=[1, 2, 3, 4, 5, 9],  # Self, family, siblings, mother, intelligence, higher ed
                irrelevant=["marriage_timing", "children_timing", "retirement"]
            )
        elif 18 <= self.current_age < 28:
            return LifeStage(
                name="Career Launch & Relationships",
                primary_concerns=["higher_education", "career_start", "relationships", "marriage_timing"],
                secondary_concerns=["travel", "independence", "first_job"],
                houses_focus=[5, 7, 9, 10, 11],
                irrelevant=["children_marriage", "grandchildren", "retirement"]
            )
        elif 28 <= self.current_age < 40:
            return LifeStage(
                name="Establishment & Family",
                primary_concerns=["career_growth", "marriage", "children", "property", "wealth"],
                secondary_concerns=["spouse_career", "relocation", "investments"],
                houses_focus=[2, 4, 5, 7, 10, 11],
                questions_to_ask=[
                    "Are you married?" -> if no, analyze delays
                    "Do you have children?" -> if no, analyze timing
                ]
            )
        elif 40 <= self.current_age < 55:
            return LifeStage(
                name="Peak & Consolidation",
                primary_concerns=["career_peak", "children_education", "health", "wealth_management"],
                secondary_concerns=["children_marriage", "property", "legacy"],
                houses_focus=[2, 5, 6, 10, 11],
                irrelevant=["own_marriage_timing", "education_choice"]
            )
        elif 55 <= self.current_age < 70:
            return LifeStage(
                name="Transition & Legacy",
                primary_concerns=["health", "retirement", "grandchildren", "spiritual_growth"],
                secondary_concerns=["children_settlement", "property_distribution", "travel"],
                houses_focus=[6, 8, 9, 12],
                irrelevant=["career_start", "own_marriage", "own_children"]
            )
        else:
            return LifeStage(
                name="Wisdom & Liberation",
                primary_concerns=["health", "longevity", "spirituality", "peace"],
                secondary_concerns=["family_harmony", "legacy", "moksha"],
                houses_focus=[1, 6, 8, 9, 12],
                irrelevant=["career", "marriage", "children_birth"]
            )

    def get_natural_event_ages(self) -> Dict[str, AgeRange]:
        """
        Return culturally-adjusted typical ages for life events.
        Astrologer uses these as reference points.
        """
        # Indian context (adjust for culture)
        if self.gender == "male":
            return {
                "education_completion": AgeRange(21, 25),
                "first_job": AgeRange(22, 26),
                "marriage": AgeRange(26, 32),
                "first_child": AgeRange(28, 35),
                "career_peak": AgeRange(45, 55),
                "children_marriage": AgeRange(50, 60),
            }
        else:  # female
            return {
                "education_completion": AgeRange(21, 24),
                "first_job": AgeRange(22, 25),
                "marriage": AgeRange(23, 28),
                "first_child": AgeRange(25, 32),
                "career_peak": AgeRange(40, 50),
                "children_marriage": AgeRange(48, 58),
            }
```

---

### Layer 2: Dasha-Life Mapper

```python
class DashaLifeMapper:
    """
    Maps dasha periods to life stages and analyzes what
    happened/will happen during each.
    """

    def __init__(self, chart_data: Dict, dob: date):
        self.dashas = self._calculate_all_dashas(chart_data, dob)
        self.current_age = calculate_age(dob)
        self.dob = dob

    def get_dasha_at_age(self, age: int) -> DashaPeriod:
        """What dasha was running at a specific age?"""
        target_date = self.dob + timedelta(days=age*365.25)
        for dasha in self.dashas:
            if dasha.start <= target_date <= dasha.end:
                return dasha
        return None

    def analyze_life_event_timing(self, event: str, natural_age_range: AgeRange) -> EventAnalysis:
        """
        Analyze a life event by checking what dashas covered the natural age range.

        Example: Marriage for male (26-32)
        - Check what dasha ran during ages 26-32
        - Evaluate if that dasha lord is favorable for 7th house
        - Determine if timing was good, delayed, or denied
        """
        analysis = EventAnalysis(event=event)

        for age in range(natural_age_range.start, natural_age_range.end + 1):
            dasha = self.get_dasha_at_age(age)
            analysis.dashas_during_window.append({
                "age": age,
                "dasha": dasha.lord,
                "antardasha": dasha.sub_lord,
                "favorability": self._assess_favorability(dasha, event)
            })

        # Determine overall assessment
        favorable_years = [d for d in analysis.dashas_during_window if d["favorability"] > 0.6]

        if len(favorable_years) >= 3:
            analysis.prediction = "ON_TIME"
            analysis.reasoning = f"Favorable dasha ({favorable_years[0]['dasha']}) during natural marriage age"
        elif len(favorable_years) >= 1:
            analysis.prediction = "POSSIBLE_WITH_EFFORT"
            analysis.reasoning = f"Mixed dasha during marriage age, effort needed"
        else:
            analysis.prediction = "DELAYED"
            # Find next favorable period
            next_favorable = self._find_next_favorable_period(event, natural_age_range.end)
            analysis.reasoning = f"Unfavorable dasha during natural age. Better period: {next_favorable}"
            analysis.suggested_timing = next_favorable

        return analysis

    def _assess_favorability(self, dasha: DashaPeriod, event: str) -> float:
        """
        Assess how favorable a dasha is for a specific event.
        Uses rule-based + common sense logic.
        """
        event_house_map = {
            "marriage": 7,
            "children": 5,
            "career": 10,
            "wealth": 2,
            "health": 6,
            "education": 4,
            "travel": 9,
            "property": 4,
        }

        target_house = event_house_map.get(event, 1)
        dasha_lord = dasha.lord

        # Check: Is dasha lord connected to target house?
        score = 0.5  # Base

        # Lord of target house running its dasha = excellent
        if self.chart.get_house_lord(target_house) == dasha_lord:
            score += 0.3

        # Dasha lord placed in target house
        if self.chart.get_planet_house(dasha_lord) == target_house:
            score += 0.2

        # Dasha lord aspects target house
        if self.chart.planet_aspects_house(dasha_lord, target_house):
            score += 0.15

        # Natural benefic for this event
        if event == "marriage" and dasha_lord in ["Venus", "Jupiter", "Moon"]:
            score += 0.1
        elif event == "career" and dasha_lord in ["Sun", "Saturn", "Mars"]:
            score += 0.1

        # Natural malefic penalty (unless well-placed)
        if dasha_lord in ["Saturn", "Rahu", "Ketu"] and score < 0.7:
            score -= 0.1

        return min(1.0, max(0.0, score))
```

---

### Layer 3: Retrospective Analyzer

```python
class RetrospectiveAnalyzer:
    """
    Analyzes PAST periods to understand what happened and validate predictions.
    This is what makes the system "learn" from the native's actual life.
    """

    def __init__(self, chart_data: Dict, dob: date, current_age: int):
        self.chart = chart_data
        self.dasha_mapper = DashaLifeMapper(chart_data, dob)
        self.current_age = current_age

    def generate_retrospective_questions(self) -> List[RetrospectiveQuestion]:
        """
        Generate questions about past events to validate chart interpretation.
        An intelligent astrologer asks: "Did X happen during Y period?"
        """
        questions = []

        # For each major life stage that's PAST
        if self.current_age > 25:
            questions.append(RetrospectiveQuestion(
                topic="education",
                question="Did you complete higher education? If yes, at what age?",
                purpose="Validate 4th/5th/9th house analysis",
                dasha_check=self.dasha_mapper.get_dasha_at_age(22)
            ))

        if self.current_age > 28:
            questions.append(RetrospectiveQuestion(
                topic="career_start",
                question="When did you get your first significant job?",
                purpose="Validate 10th house and career dasha",
                dasha_check=self.dasha_mapper.get_dasha_at_age(24)
            ))

        if self.current_age > 30:
            marriage_dasha = self.dasha_mapper.get_dasha_at_age(28)
            questions.append(RetrospectiveQuestion(
                topic="marriage",
                question="Are you married? If yes, at what age?",
                purpose=f"Validate 7th house. During typical marriage age (26-30), you were in {marriage_dasha.lord} dasha.",
                dasha_check=marriage_dasha,
                followup_if_no="Was there any significant relationship during ages 25-30?"
            ))

        if self.current_age > 35:
            questions.append(RetrospectiveQuestion(
                topic="children",
                question="Do you have children? If yes, when was your first child born?",
                purpose="Validate 5th house",
                dasha_check=self.dasha_mapper.get_dasha_at_age(30)
            ))

        if self.current_age > 40:
            questions.append(RetrospectiveQuestion(
                topic="major_challenges",
                question="Were there any major health issues, losses, or transformations around ages 35-40?",
                purpose="Validate 6th/8th house transits",
                dasha_check=self.dasha_mapper.get_dasha_at_age(37)
            ))

        return questions

    def correlate_event_to_dasha(self, event: str, event_age: int) -> Correlation:
        """
        User says: "I got married at 29"
        System analyzes: What dasha was running? Does it match 7th house significations?
        """
        dasha_at_event = self.dasha_mapper.get_dasha_at_age(event_age)

        correlation = Correlation(
            event=event,
            age=event_age,
            dasha=dasha_at_event.lord,
            antardasha=dasha_at_event.sub_lord
        )

        # Check if dasha matches event
        event_house = {"marriage": 7, "job": 10, "child": 5, "education": 4}[event]

        match_reasons = []
        mismatch_reasons = []

        # Lord of event house
        if self.chart.get_house_lord(event_house) == dasha_at_event.lord:
            match_reasons.append(f"{dasha_at_event.lord} is lord of {event_house}th house")

        # Dasha lord in event house
        if self.chart.get_planet_house(dasha_at_event.lord) == event_house:
            match_reasons.append(f"{dasha_at_event.lord} is placed in {event_house}th house")

        # Aspects
        if self.chart.planet_aspects_house(dasha_at_event.lord, event_house):
            match_reasons.append(f"{dasha_at_event.lord} aspects {event_house}th house")

        if match_reasons:
            correlation.validation = "CONFIRMED"
            correlation.explanation = f"Event aligns with chart: {'; '.join(match_reasons)}"
        else:
            correlation.validation = "INVESTIGATE"
            correlation.explanation = f"Event timing doesn't obviously connect to {event_house}th house. Need deeper analysis (divisional charts, transits)."

        return correlation
```

---

### Layer 4: Intelligent Narrative Generator

```python
class IntelligentNarrativeGenerator:
    """
    Generates human-like analysis, not rule dumps.
    Uses LLM to weave insights into coherent story.
    """

    def __init__(self, chart: Dict, life_context: LifeContextEngine,
                 dasha_mapper: DashaLifeMapper, retrospective: RetrospectiveAnalyzer):
        self.chart = chart
        self.life = life_context
        self.dashas = dasha_mapper
        self.retro = retrospective

    async def generate_intelligent_analysis(self, topic: str) -> str:
        """
        Generate analysis that an intelligent astrologer would give.
        """
        life_stage = self.life.get_life_stage()
        current_dasha = self.dashas.get_current_dasha()

        # Gather context
        context = {
            "native_age": self.life.current_age,
            "gender": self.life.gender,
            "life_stage": life_stage.name,
            "relevant_concerns": life_stage.primary_concerns,
            "current_dasha": current_dasha.lord,
            "current_antardasha": current_dasha.sub_lord,
        }

        # Topic-specific analysis
        if topic == "marriage":
            context.update(await self._build_marriage_context())
        elif topic == "career":
            context.update(await self._build_career_context())
        # ... etc

        # Generate intelligent narrative
        prompt = self._build_narrative_prompt(topic, context)
        narrative = await self.llm.generate(prompt)

        return narrative

    async def _build_marriage_context(self) -> Dict:
        """Build comprehensive marriage analysis context."""
        natural_ages = self.life.get_natural_event_ages()
        marriage_range = natural_ages["marriage"]

        context = {
            "seventh_house_lord": self.chart.get_house_lord(7),
            "seventh_lord_position": self.chart.get_planet_house(self.chart.get_house_lord(7)),
            "venus_position": self.chart.get_planet_data("Venus"),
            "planets_in_7th": self.chart.get_planets_in_house(7),
        }

        # Age-aware analysis
        if self.life.current_age < marriage_range.start:
            # Too young - focus on future
            context["analysis_type"] = "PROSPECTIVE"
            context["relevant_period"] = self.dashas.analyze_life_event_timing("marriage", marriage_range)
            context["narrative_focus"] = f"Marriage timing likely in your {marriage_range.start}s"

        elif marriage_range.start <= self.life.current_age <= marriage_range.end + 5:
            # Prime marriage age - urgent relevance
            context["analysis_type"] = "ACTIVE"
            current_favorability = self.dashas._assess_favorability(self.dashas.get_current_dasha(), "marriage")
            context["current_period_favorable"] = current_favorability > 0.6
            context["narrative_focus"] = "This is your prime period for marriage"

        else:
            # Past prime age - retrospective focus
            context["analysis_type"] = "RETROSPECTIVE"
            past_analysis = self.dashas.analyze_life_event_timing("marriage", marriage_range)
            context["past_period_analysis"] = past_analysis

            if past_analysis.prediction == "DELAYED":
                # Find what went wrong
                context["narrative_focus"] = f"Marriage was delayed due to {past_analysis.reasoning}"
                # Find upcoming opportunity
                next_good_period = self.dashas._find_next_favorable_period("marriage", self.life.current_age)
                context["upcoming_opportunity"] = next_good_period

        return context

    def _build_narrative_prompt(self, topic: str, context: Dict) -> str:
        """
        Build LLM prompt for intelligent narrative.
        """
        return f"""You are an experienced Vedic astrologer analyzing a chart.

NATIVE CONTEXT:
- Age: {context['native_age']} years old
- Gender: {context['gender']}
- Life Stage: {context['life_stage']}
- Current Concerns: {context['relevant_concerns']}
- Current Dasha: {context['current_dasha']}-{context['current_antardasha']}

TOPIC: {topic.upper()}

CHART DATA:
{json.dumps(context, indent=2)}

INSTRUCTIONS:
1. DO NOT just list rules. THINK like an astrologer.
2. Consider the native's AGE - what's relevant NOW?
3. If analyzing marriage for someone over 35 who's unmarried, explain WHY delays happened.
4. Always connect dasha periods to life events.
5. Give SPECIFIC timing: "Your Jupiter dasha starting 2028 will be favorable" not "Jupiter is good for marriage"
6. If something negative, also give the positive angle or remedial direction.
7. Use plain language. Explain what "7th lord in 6th" MEANS for their actual life.

Generate a 2-3 paragraph analysis that a native would find genuinely useful and insightful.
"""
```

---

## Report Generation Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    INTELLIGENT REPORT FLOW                       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  1. LIFE CONTEXT ANALYSIS                                        │
│     - Calculate current age from DOB                             │
│     - Determine life stage (education/career/family/senior)      │
│     - Identify RELEVANT concerns for this stage                  │
│     - Filter out IRRELEVANT topics                               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  2. DASHA-LIFE MAPPING                                           │
│     - Calculate complete dasha timeline                          │
│     - Map each life stage to dasha periods                       │
│     - For past: What dasha ran during key ages?                  │
│     - For future: When does favorable dasha come?                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  3. RETROSPECTIVE ANALYSIS (if age > 25)                         │
│     - Generate questions about past events                       │
│     - If user provides answers → correlate to dashas             │
│     - Validate chart interpretation with actual life             │
│     - Adjust confidence based on correlation                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  4. PROSPECTIVE ANALYSIS                                         │
│     - For each relevant life topic:                              │
│       - When is the favorable dasha?                             │
│       - What transits support it?                                │
│       - What's the timing window?                                │
│     - Rank predictions by relevance to life stage                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  5. INTELLIGENT NARRATIVE                                        │
│     - Weave analysis into coherent story                         │
│     - Connect past → present → future                            │
│     - Plain language explanations                                │
│     - Actionable insights with timing                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## Example Output Comparison

### BEFORE (Rule Translator):

```
## 7. Marriage & Partnership (Kalatra Bhava)

**House Lord:** Venus
**Lord's Position:** 6th house

### House Lord Analysis
- Lord of 7th in 6th indicates struggles in marriage (BPHS 24.6)
- Venus in enemy sign shows relationship challenges (Jataka Parijata 8.12)

### Planets in This House
- No planets in 7th house

### Relevant Yogas
- No specific yogas for 7th house

**Key Points:**
- Lord of 7th in 6th indicates struggles
- Venus in enemy sign shows challenges
- No planets in 7th house

*Based on 4 classical rules*
```

### AFTER (Intelligent Astrologer):

```
## Marriage & Relationships

**Your Context:** You're 34, male, currently unmarried.

### What Happened?
Your natural marriage window was ages 26-32. During this period, you were running
**Saturn Mahadasha** (2018-2035). Saturn is the 4th lord placed in 8th house — this
creates delays in marriage, not denial. Saturn's aspect on 7th house from 8th made
you cautious and perhaps overly selective.

### Current Situation
You're still in Saturn dasha, but now in **Saturn-Venus antardasha** (2024-2027).
Venus is your 7th lord — this is actually the most favorable sub-period for marriage
within your Saturn era. This 3-year window is your best opportunity.

### Timing Recommendation
- **Best period:** Saturn-Venus (current, until mid-2027)
- **Jupiter transit:** Jupiter enters your 7th house in April 2025 — excellent support
- **Action window:** Late 2025 to early 2027 is optimal

### What To Understand
The delay wasn't "bad karma" — Saturn teaches patience and ensures you find a mature,
stable partnership rather than an impulsive one. The person you meet during this
period is likely to be serious-minded, possibly older or more established.

**Confidence:** 78% | Based on dasha analysis + transit alignment
```

---

## Implementation Plan

### Phase 1: Core Infrastructure
1. `LifeContextEngine` - age/stage awareness
2. `DashaLifeMapper` - dasha timeline with life mapping
3. Update `HoroscopeReport` to include life context

### Phase 2: Retrospective System
1. `RetrospectiveAnalyzer` - past event correlation
2. Question generation for past validation
3. Correlation scoring system

### Phase 3: Intelligent Narrative
1. LLM prompt engineering for astrologer-style output
2. Topic-specific context builders
3. Before/after comparison display

### Phase 4: User Feedback Loop
1. Store user's life event confirmations
2. Use confirmed events to adjust future predictions
3. Build confidence from validated predictions

---

## Key Differences from Current System

| Aspect | Current (Translator) | New (Intelligent) |
|--------|---------------------|-------------------|
| Age awareness | None | Full life-stage mapping |
| Dasha integration | Separate chapter | Woven into every topic |
| Past analysis | None | Retrospective questions |
| Timing | "Jupiter good for marriage" | "Marriage window: 2025-2027" |
| Language | Rule citations | Plain explanations |
| Relevance | All 12 houses equal | Prioritized by life stage |
| Learning | Static | Improves with user feedback |
