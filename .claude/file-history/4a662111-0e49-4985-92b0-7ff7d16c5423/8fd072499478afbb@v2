"""
Feedback Analysis Agent — The "Astro Data Scientist"
=====================================================

Analyzes prediction feedback to understand WHY astrological rules
succeeded or failed. Generates hypotheses, detects conflicts,
proposes improvements, and saves updated rule weights.

Architecture (parallel to BTR):
    BTR:   life_events → constraint_windows → intersect → rectified_time
    AGENT: feedback → rule_validations → 7-layer_scoring → rule_weights + hypotheses
"""

import logging
import json
import math
import uuid
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field, asdict
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ══════════════════════════════════════════════════════════════════════════════

class AnalysisStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ConditionalAccuracy:
    """Accuracy for a rule under specific conditions."""
    rule_key: str
    domain: str
    total: int = 0
    accurate: int = 0
    partial: int = 0
    wrong: int = 0
    accuracy_rate: float = 0.5
    wilson_lower: float = 0.0  # Wilson CI lower bound
    by_lagna: Dict[str, Dict] = field(default_factory=dict)
    by_dasha: Dict[str, Dict] = field(default_factory=dict)


@dataclass
class RuleReliabilityScore:
    """7-layer reliability score (mirrors rate_dasha_period_7layer)."""
    rule_key: str
    domain: str
    # 7 layers
    layer_sample_size: float = 0.0
    layer_accuracy: float = 0.0
    layer_condition_specificity: float = 0.0
    layer_conflict_rate: float = 0.0
    layer_dasha_context: float = 0.0
    layer_planet_strength: float = 0.0
    layer_cross_domain: float = 0.0
    # Composite
    composite_score: float = 0.0
    stars: int = 3
    star_display: str = "★★★☆☆"
    factors: List[str] = field(default_factory=list)


@dataclass
class RuleConflict:
    """Two rules that contradict each other."""
    rule_a: str
    rule_b: str
    domain: str
    conflict_type: str
    winner: str
    resolution: str
    evidence_count: int = 0


@dataclass
class Hypothesis:
    """LLM-generated hypothesis about why a rule failed."""
    rule_key: str
    hypothesis: str
    key_differentiator: str
    proposed_condition: Optional[str]
    confidence: float
    classical_reference: str = ""
    success_count: int = 0
    failure_count: int = 0


@dataclass
class RuleImprovement:
    """Proposed improvement to a rule."""
    rule_key: str
    improvement_type: str  # add_condition, adjust_threshold, restrict_domain, deprecate
    description: str
    current_accuracy: float
    projected_accuracy: float
    evidence_count: int


@dataclass
class AnalysisResult:
    """Complete output of one analysis run."""
    run_id: str = ""
    started_at: str = ""
    completed_at: str = ""
    status: str = "pending"
    feedback_count: int = 0
    rules_analyzed: int = 0
    conflicts_found: int = 0
    hypotheses_generated: int = 0
    improvements_proposed: int = 0
    conditional_accuracies: Dict = field(default_factory=dict)
    reliability_scores: Dict = field(default_factory=dict)
    conflicts: List = field(default_factory=list)
    hypotheses: List = field(default_factory=list)
    improvements: List = field(default_factory=list)
    rule_weights: Dict = field(default_factory=dict)
    domain_weights: Dict = field(default_factory=dict)


# ══════════════════════════════════════════════════════════════════════════════
# THE AGENT
# ══════════════════════════════════════════════════════════════════════════════

class FeedbackAnalysisAgent:
    """Background agent that analyzes feedback to improve rule accuracy."""

    MIN_SAMPLES_PER_RULE = 3
    MIN_TOTAL_SAMPLES = 10
    LLM_BATCH_SIZE = 5

    LAYER_WEIGHTS = {
        "sample_size": 0.15,
        "accuracy": 0.25,
        "condition_specificity": 0.15,
        "conflict_rate": 0.10,
        "dasha_context": 0.15,
        "planet_strength": 0.10,
        "cross_domain": 0.10,
    }

    def __init__(self, models_dir: str = None):
        self.models_dir = Path(models_dir) if models_dir else Path(__file__).parent / "deep_matrix" / "models"
        self.weights_path = self.models_dir / "rule_accuracy_weights.json"

    async def should_run(self) -> Tuple[bool, str]:
        """Check if analysis should run."""
        try:
            from deep_matrix.feedback_bridge import get_feedback_bridge
            bridge = get_feedback_bridge()
            feedback = await bridge.load_feedback_from_db(since_days=30)

            if len(feedback) < self.MIN_TOTAL_SAMPLES:
                return False, f"Only {len(feedback)} feedback samples (need {self.MIN_TOTAL_SAMPLES})"

            # Check last run
            if self.weights_path.exists():
                data = json.loads(self.weights_path.read_text())
                last_run = data.get("last_analysis")
                if last_run:
                    days_since = (datetime.now() - datetime.fromisoformat(last_run)).days
                    if days_since < 1 and len(feedback) < 50:
                        return False, f"Last analysis {days_since} days ago, only {len(feedback)} new samples"

            return True, f"{len(feedback)} feedback samples available"
        except Exception as e:
            return False, f"Check failed: {e}"

    async def run_full_analysis(self) -> AnalysisResult:
        """Execute the complete 7-phase analysis pipeline."""
        result = AnalysisResult(
            run_id=str(uuid.uuid4())[:8],
            started_at=datetime.now().isoformat(),
            status="running",
        )

        try:
            # Phase 1: Load feedback
            logger.info(f"[AnalysisAgent] Phase 1: Loading feedback data...")
            from deep_matrix.feedback_bridge import get_feedback_bridge
            bridge = get_feedback_bridge()
            feedback = await bridge.load_feedback_from_db(since_days=90)
            result.feedback_count = len(feedback)

            if len(feedback) < self.MIN_TOTAL_SAMPLES:
                result.status = "skipped"
                result.completed_at = datetime.now().isoformat()
                return result

            # Phase 2: Conditional accuracy
            logger.info(f"[AnalysisAgent] Phase 2: Computing conditional accuracy for {len(feedback)} records...")
            rule_conditions = await bridge.compute_rule_accuracy_by_condition()
            cond_accuracies = {}
            for rk, data in rule_conditions.items():
                ov = data.get("overall", {})
                total = ov.get("total", 0)
                if total < self.MIN_SAMPLES_PER_RULE:
                    continue
                ca = ConditionalAccuracy(
                    rule_key=rk,
                    domain=list(data.get("by_domain", {}).keys())[0] if data.get("by_domain") else "general",
                    total=total,
                    accurate=ov.get("accurate", 0),
                    partial=ov.get("partial", 0),
                    wrong=total - ov.get("accurate", 0) - ov.get("partial", 0),
                    accuracy_rate=ov.get("accuracy", 0.5),
                    wilson_lower=self._wilson_lower(ov.get("accurate", 0) + ov.get("partial", 0) // 2, total),
                    by_lagna=data.get("by_lagna", {}),
                    by_dasha=data.get("by_dasha", {}),
                )
                cond_accuracies[rk] = ca

            result.conditional_accuracies = {k: asdict(v) for k, v in cond_accuracies.items()}
            result.rules_analyzed = len(cond_accuracies)

            # Phase 3: 7-layer reliability scoring
            logger.info(f"[AnalysisAgent] Phase 3: Scoring {len(cond_accuracies)} rules with 7-layer method...")
            reliability = {}
            for rk, ca in cond_accuracies.items():
                score = self._score_rule_reliability(ca, cond_accuracies)
                reliability[rk] = score
            result.reliability_scores = {k: asdict(v) for k, v in reliability.items()}

            # Phase 4: Conflict detection
            logger.info(f"[AnalysisAgent] Phase 4: Detecting rule conflicts...")
            conflicts = self._detect_conflicts(cond_accuracies, feedback)
            result.conflicts = [asdict(c) for c in conflicts]
            result.conflicts_found = len(conflicts)

            # Phase 5: LLM hypothesis generation (for failed rules)
            failed_rules = {rk: ca for rk, ca in cond_accuracies.items() if ca.accuracy_rate < 0.5 and ca.total >= 5}
            if failed_rules:
                logger.info(f"[AnalysisAgent] Phase 5: Generating hypotheses for {len(failed_rules)} underperforming rules...")
                hypotheses = await self._generate_hypotheses(failed_rules, feedback)
                result.hypotheses = [asdict(h) for h in hypotheses]
                result.hypotheses_generated = len(hypotheses)

            # Phase 6: Improvement proposals
            logger.info(f"[AnalysisAgent] Phase 6: Proposing improvements...")
            improvements = self._propose_improvements(cond_accuracies, reliability)
            result.improvements = [asdict(imp) for imp in improvements]
            result.improvements_proposed = len(improvements)

            # Phase 7: Persistence
            logger.info(f"[AnalysisAgent] Phase 7: Saving results...")
            rule_weights, domain_weights = self._compute_output_weights(reliability, cond_accuracies)
            result.rule_weights = rule_weights
            result.domain_weights = domain_weights
            await self._save_results(result)

            result.status = "completed"
            result.completed_at = datetime.now().isoformat()
            logger.info(f"[AnalysisAgent] Analysis complete: {result.rules_analyzed} rules, "
                        f"{result.conflicts_found} conflicts, {result.hypotheses_generated} hypotheses, "
                        f"{result.improvements_proposed} improvements")

        except Exception as e:
            result.status = "failed"
            result.completed_at = datetime.now().isoformat()
            logger.error(f"[AnalysisAgent] Analysis failed: {e}", exc_info=True)

        return result

    # ── Phase 3: 7-Layer Reliability Scoring ──

    def _score_rule_reliability(self, ca: ConditionalAccuracy,
                                 all_rules: Dict[str, ConditionalAccuracy]) -> RuleReliabilityScore:
        """Score a rule's reliability using 7 layers."""
        score = RuleReliabilityScore(rule_key=ca.rule_key, domain=ca.domain)
        raw = 0.0

        # Layer 1: Sample size (0-2)
        if ca.total >= 30:
            score.layer_sample_size = 2.0
            score.factors.append(f'{ca.total} samples (high confidence)')
        elif ca.total >= 10:
            score.layer_sample_size = 1.0
            score.factors.append(f'{ca.total} samples (moderate)')
        elif ca.total >= 5:
            score.layer_sample_size = 0.5
            score.factors.append(f'{ca.total} samples (low)')
        else:
            score.layer_sample_size = -0.5
            score.factors.append(f'{ca.total} samples (insufficient)')
        raw += score.layer_sample_size

        # Layer 2: Accuracy rate (0-3)
        if ca.accuracy_rate >= 0.8:
            score.layer_accuracy = 3.0
            score.factors.append(f'{ca.accuracy_rate:.0%} accuracy (excellent)')
        elif ca.accuracy_rate >= 0.6:
            score.layer_accuracy = 2.0
            score.factors.append(f'{ca.accuracy_rate:.0%} accuracy (good)')
        elif ca.accuracy_rate >= 0.4:
            score.layer_accuracy = 1.0
            score.factors.append(f'{ca.accuracy_rate:.0%} accuracy (moderate)')
        else:
            score.layer_accuracy = -1.0
            score.factors.append(f'{ca.accuracy_rate:.0%} accuracy (poor)')
        raw += score.layer_accuracy

        # Layer 3: Condition specificity (0-2) — high variance across lagnas = unreliable
        lagna_accs = [v.get("accuracy", 0.5) for v in ca.by_lagna.values() if v.get("total", 0) >= 2]
        if len(lagna_accs) >= 2:
            variance = max(lagna_accs) - min(lagna_accs)
            if variance > 0.4:
                score.layer_condition_specificity = -1.0
                best_lagna = max(ca.by_lagna.items(), key=lambda x: x[1].get("accuracy", 0))
                worst_lagna = min(ca.by_lagna.items(), key=lambda x: x[1].get("accuracy", 0))
                score.factors.append(f'High lagna variance: {best_lagna[0]}={best_lagna[1].get("accuracy", 0):.0%} vs {worst_lagna[0]}={worst_lagna[1].get("accuracy", 0):.0%}')
            elif variance < 0.15:
                score.layer_condition_specificity = 2.0
                score.factors.append('Consistent across lagnas')
            else:
                score.layer_condition_specificity = 1.0
        raw += score.layer_condition_specificity

        # Layer 4: Conflict rate (0-1) — placeholder (populated if conflicts detected)
        score.layer_conflict_rate = 0.0  # Updated in Phase 4
        raw += score.layer_conflict_rate

        # Layer 5: Dasha context (0-2) — does accuracy vary by dasha?
        dasha_accs = [v.get("accuracy", 0.5) for v in ca.by_dasha.values() if v.get("total", 0) >= 2]
        if len(dasha_accs) >= 2 and max(dasha_accs) - min(dasha_accs) > 0.3:
            score.layer_dasha_context = -0.5
            score.factors.append('Accuracy varies significantly by dasha period')
        elif dasha_accs:
            score.layer_dasha_context = 1.0
        raw += score.layer_dasha_context

        # Layer 6: Planet strength correlation (0-2) — placeholder
        score.layer_planet_strength = 0.0  # Would need chart_digest per feedback
        raw += score.layer_planet_strength

        # Layer 7: Cross-domain consistency (0-1)
        domain_accs = [v.get("accuracy", 0.5) for v in ca.by_lagna.values() if v.get("total", 0) >= 2]
        if len(domain_accs) >= 2 and max(domain_accs) - min(domain_accs) < 0.2:
            score.layer_cross_domain = 1.0
            score.factors.append('Consistent cross-domain')
        raw += score.layer_cross_domain

        # Map to 1-5 stars (same as rate_dasha_period_7layer)
        score.composite_score = round(raw, 2)
        if raw >= 7:
            score.stars = 5
        elif raw >= 5:
            score.stars = 4
        elif raw >= 2:
            score.stars = 3
        elif raw >= 0:
            score.stars = 2
        else:
            score.stars = 1
        score.star_display = '★' * score.stars + '☆' * (5 - score.stars)

        return score

    # ── Phase 4: Conflict Detection ──

    def _detect_conflicts(self, accuracies: Dict[str, ConditionalAccuracy],
                           feedback: List[Dict]) -> List[RuleConflict]:
        """Find rules that contradict each other (parallel to horoscope_engine._rules_conflict)."""
        conflicts = []
        rules = list(accuracies.keys())

        for i, ra in enumerate(rules):
            for rb in rules[i+1:]:
                ca_a = accuracies[ra]
                ca_b = accuracies[rb]
                # Same domain, opposite accuracy directions
                if ca_a.domain == ca_b.domain:
                    # One accurate, one wrong → conflict
                    if ca_a.accuracy_rate >= 0.7 and ca_b.accuracy_rate <= 0.3:
                        winner = ra
                        resolution = f"{ra} ({ca_a.accuracy_rate:.0%}) dominates over {rb} ({ca_b.accuracy_rate:.0%})"
                    elif ca_b.accuracy_rate >= 0.7 and ca_a.accuracy_rate <= 0.3:
                        winner = rb
                        resolution = f"{rb} ({ca_b.accuracy_rate:.0%}) dominates over {ra} ({ca_a.accuracy_rate:.0%})"
                    else:
                        continue

                    conflicts.append(RuleConflict(
                        rule_a=ra, rule_b=rb,
                        domain=ca_a.domain,
                        conflict_type="accuracy_divergence",
                        winner=winner,
                        resolution=resolution,
                        evidence_count=ca_a.total + ca_b.total,
                    ))

        return conflicts

    # ── Phase 5: LLM Hypothesis Generation ──

    async def _generate_hypotheses(self, failed_rules: Dict[str, ConditionalAccuracy],
                                     feedback: List[Dict]) -> List[Hypothesis]:
        """Use LLM to analyze why rules failed."""
        hypotheses = []

        try:
            from openai_client import get_openai_client, FAST_MODEL
            client = get_openai_client()
        except Exception as e:
            logger.warning(f"[AnalysisAgent] LLM unavailable for hypothesis generation: {e}")
            # Fallback: statistical-only hypotheses
            for rk, ca in failed_rules.items():
                best_lagna = max(ca.by_lagna.items(), key=lambda x: x[1].get("accuracy", 0)) if ca.by_lagna else ("unknown", {})
                worst_lagna = min(ca.by_lagna.items(), key=lambda x: x[1].get("accuracy", 0)) if ca.by_lagna else ("unknown", {})
                hypotheses.append(Hypothesis(
                    rule_key=rk,
                    hypothesis=f"Rule has {ca.accuracy_rate:.0%} accuracy. Best for {best_lagna[0]} lagna ({best_lagna[1].get('accuracy', 0):.0%}), worst for {worst_lagna[0]} ({worst_lagna[1].get('accuracy', 0):.0%}).",
                    key_differentiator=f"Lagna specificity: {best_lagna[0]} vs {worst_lagna[0]}",
                    proposed_condition=f"Consider restricting to {best_lagna[0]} lagna" if best_lagna[1].get("accuracy", 0) > 0.7 else None,
                    confidence=0.4,
                    success_count=ca.accurate,
                    failure_count=ca.wrong,
                ))
            return hypotheses

        # Batch LLM calls
        batch = list(failed_rules.items())[:self.LLM_BATCH_SIZE]
        for rk, ca in batch:
            prompt = self._build_hypothesis_prompt(rk, ca)
            try:
                response = await asyncio.to_thread(
                    lambda: client.chat.completions.create(
                        model=FAST_MODEL,
                        messages=[
                            {"role": "system", "content": (
                                "You are a Vedic astrology research analyst. Analyze why an astrological prediction rule "
                                "succeeded or failed based on the statistical evidence. Use classical texts (BPHS, Jataka Parijata) "
                                "combined with the data. Return JSON only."
                            )},
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=500,
                        temperature=0.2,
                    )
                )
                text = response.choices[0].message.content.strip()
                # Parse JSON from LLM
                if text.startswith("```"):
                    text = text.split("```")[1].strip()
                    if text.startswith("json"):
                        text = text[4:].strip()
                parsed = json.loads(text)
                hypotheses.append(Hypothesis(
                    rule_key=rk,
                    hypothesis=parsed.get("hypothesis", ""),
                    key_differentiator=parsed.get("key_differentiator", ""),
                    proposed_condition=parsed.get("proposed_condition"),
                    confidence=float(parsed.get("confidence", 0.5)),
                    classical_reference=parsed.get("classical_reference", ""),
                    success_count=ca.accurate,
                    failure_count=ca.wrong,
                ))
            except Exception as e:
                logger.warning(f"[AnalysisAgent] LLM hypothesis failed for {rk}: {e}")
                hypotheses.append(Hypothesis(
                    rule_key=rk,
                    hypothesis=f"Analysis failed: {str(e)[:50]}",
                    key_differentiator="",
                    proposed_condition=None,
                    confidence=0.0,
                ))

        return hypotheses

    def _build_hypothesis_prompt(self, rule_key: str, ca: ConditionalAccuracy) -> str:
        """Build LLM prompt for hypothesis generation."""
        lagna_table = "\n".join(
            f"  - {lagna}: {data.get('accuracy', 0):.0%} ({data.get('total', 0)} samples)"
            for lagna, data in ca.by_lagna.items()
        ) or "  No per-lagna data available"

        return f"""## Rule Under Analysis
Rule key: "{rule_key}"
Domain: {ca.domain}
Overall accuracy: {ca.accuracy_rate:.0%} ({ca.total} total: {ca.accurate} accurate, {ca.partial} partial, {ca.wrong} wrong)

## Accuracy by Lagna (Ascendant):
{lagna_table}

## Task:
Why does this rule underperform? Analyze the pattern differences between lagnas where it works vs fails.
Return JSON:
{{
  "hypothesis": "One-sentence hypothesis",
  "key_differentiator": "The single most important factor",
  "proposed_condition": "New condition to add (or null)",
  "confidence": 0.0-1.0,
  "classical_reference": "Relevant text if applicable"
}}"""

    # ── Phase 6: Improvement Proposals ──

    def _propose_improvements(self, accuracies: Dict[str, ConditionalAccuracy],
                                reliability: Dict[str, RuleReliabilityScore]) -> List[RuleImprovement]:
        """Generate concrete improvement proposals."""
        improvements = []

        for rk, ca in accuracies.items():
            rel = reliability.get(rk)
            if not rel:
                continue

            # DEPRECATE: very low accuracy across all conditions
            if ca.accuracy_rate < 0.25 and ca.total >= 10:
                improvements.append(RuleImprovement(
                    rule_key=rk,
                    improvement_type="deprecate",
                    description=f"Rule accuracy {ca.accuracy_rate:.0%} across {ca.total} samples — consider removing",
                    current_accuracy=ca.accuracy_rate,
                    projected_accuracy=0.0,
                    evidence_count=ca.total,
                ))
                continue

            # ADD_CONDITION: if accuracy varies significantly by lagna
            lagna_accs = {l: d.get("accuracy", 0) for l, d in ca.by_lagna.items() if d.get("total", 0) >= 3}
            if lagna_accs:
                best = max(lagna_accs, key=lagna_accs.get)
                worst = min(lagna_accs, key=lagna_accs.get)
                if lagna_accs[best] - lagna_accs[worst] > 0.35:
                    good_lagnas = [l for l, a in lagna_accs.items() if a >= 0.6]
                    if good_lagnas and len(good_lagnas) < len(lagna_accs):
                        improvements.append(RuleImprovement(
                            rule_key=rk,
                            improvement_type="add_condition",
                            description=f"Rule works for {', '.join(good_lagnas)} lagna ({lagna_accs[best]:.0%}) but fails for {worst} ({lagna_accs[worst]:.0%}). Add lagna filter.",
                            current_accuracy=ca.accuracy_rate,
                            projected_accuracy=lagna_accs[best],
                            evidence_count=sum(ca.by_lagna[l].get("total", 0) for l in good_lagnas),
                        ))

            # ADJUST_THRESHOLD: if accuracy is moderate (could be improved)
            if 0.35 <= ca.accuracy_rate <= 0.55 and ca.total >= 10:
                improvements.append(RuleImprovement(
                    rule_key=rk,
                    improvement_type="adjust_threshold",
                    description=f"Rule at {ca.accuracy_rate:.0%} accuracy — scoring thresholds may need adjustment",
                    current_accuracy=ca.accuracy_rate,
                    projected_accuracy=ca.accuracy_rate + 0.1,
                    evidence_count=ca.total,
                ))

        return improvements

    # ── Phase 7: Output + Persistence ──

    def _compute_output_weights(self, reliability: Dict[str, RuleReliabilityScore],
                                  accuracies: Dict[str, ConditionalAccuracy]) -> Tuple[Dict, Dict]:
        """Compute rule_weights and domain_weights for vedic_research_engine."""
        rule_weights = {}
        for rk, rel in reliability.items():
            ca = accuracies.get(rk)
            if not ca:
                continue
            rule_weights[rk] = {
                "accuracy": ca.accuracy_rate,
                "reliability_stars": rel.stars,
                "sample_count": ca.total,
                "conditions": {
                    f"{l}_lagna": d.get("accuracy", 0.5)
                    for l, d in ca.by_lagna.items()
                    if d.get("total", 0) >= 2
                },
                "improvements": [
                    f"{imp.improvement_type}: {imp.description[:80]}"
                    for imp in self._propose_improvements({rk: ca}, {rk: rel})
                ],
            }

        # Domain weights (backward compat with feedback_accuracy_weights.json format)
        domain_agg = {}
        for rk, ca in accuracies.items():
            d = ca.domain
            if d not in domain_agg:
                domain_agg[d] = {"total": 0, "weighted_acc": 0}
            domain_agg[d]["total"] += ca.total
            domain_agg[d]["weighted_acc"] += ca.accuracy_rate * ca.total
        domain_weights = {
            d: round(v["weighted_acc"] / max(v["total"], 1), 3)
            for d, v in domain_agg.items()
        }

        return rule_weights, domain_weights

    async def _save_results(self, result: AnalysisResult):
        """Save to JSON file + DB table."""
        # Part A: JSON file (extended format)
        weights_data = {
            "domain_accuracy": result.domain_weights,
            "rule_weights": result.rule_weights,
            "analysis_run_id": result.run_id,
            "last_analysis": datetime.now().isoformat(),
            "feedback_count": result.feedback_count,
            "rules_analyzed": result.rules_analyzed,
            "conflicts": result.conflicts_found,
            "hypotheses": result.hypotheses_generated,
            "improvements": result.improvements_proposed,
        }
        try:
            self.weights_path.write_text(json.dumps(weights_data, indent=2, default=str))
            logger.info(f"[AnalysisAgent] Saved weights to {self.weights_path}")
        except Exception as e:
            logger.error(f"[AnalysisAgent] Failed to save weights: {e}")

        # Part B: DB table
        try:
            from database import execute
            await execute(
                """INSERT INTO rule_analysis
                   (run_id, started_at, completed_at, status, feedback_count, rules_analyzed,
                    conflicts_found, hypotheses_generated, improvements_proposed,
                    conditional_accuracies, reliability_scores, conflicts, hypotheses,
                    improvements, rule_weights)
                   VALUES ($1, $2::timestamp, $3::timestamp, $4, $5, $6, $7, $8, $9, $10::jsonb, $11::jsonb,
                           $12::jsonb, $13::jsonb, $14::jsonb, $15::jsonb)""",
                result.run_id, result.started_at, result.completed_at, result.status,
                result.feedback_count, result.rules_analyzed,
                result.conflicts_found, result.hypotheses_generated, result.improvements_proposed,
                json.dumps(result.conditional_accuracies, default=str),
                json.dumps(result.reliability_scores, default=str),
                json.dumps(result.conflicts, default=str),
                json.dumps(result.hypotheses, default=str),
                json.dumps(result.improvements, default=str),
                json.dumps(result.rule_weights, default=str),
            )
        except Exception as e:
            logger.warning(f"[AnalysisAgent] DB save failed: {e}")

    # ── API helpers ──

    async def get_latest_analysis(self) -> Optional[Dict]:
        """Fetch latest analysis from DB."""
        try:
            from database import fetch_one
            row = await fetch_one(
                "SELECT * FROM rule_analysis ORDER BY created_at DESC LIMIT 1"
            )
            return dict(row) if row else None
        except Exception:
            # Fallback: read from JSON file
            if self.weights_path.exists():
                return json.loads(self.weights_path.read_text())
            return None

    async def get_rule_detail(self, rule_key: str) -> Optional[Dict]:
        """Get detail for a specific rule from latest analysis."""
        analysis = await self.get_latest_analysis()
        if not analysis:
            return None
        rw = analysis.get("rule_weights", {})
        if isinstance(rw, str):
            rw = json.loads(rw)
        detail = rw.get(rule_key)
        if not detail:
            return None
        # Add reliability score and hypotheses
        rs = analysis.get("reliability_scores", {})
        if isinstance(rs, str):
            rs = json.loads(rs)
        hyp = analysis.get("hypotheses", [])
        if isinstance(hyp, str):
            hyp = json.loads(hyp)
        detail["reliability"] = rs.get(rule_key, {})
        detail["hypotheses"] = [h for h in hyp if h.get("rule_key") == rule_key]
        return detail

    # ── Utilities ──

    @staticmethod
    def _wilson_lower(successes: int, total: int, z: float = 1.96) -> float:
        """Wilson score lower bound — conservative accuracy estimate for small samples."""
        if total == 0:
            return 0.0
        p = successes / total
        denom = 1 + z * z / total
        center = p + z * z / (2 * total)
        spread = z * math.sqrt((p * (1 - p) + z * z / (4 * total)) / total)
        return round(max(0, (center - spread) / denom), 4)
