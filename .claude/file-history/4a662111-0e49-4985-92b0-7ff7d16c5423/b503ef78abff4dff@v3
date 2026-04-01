"""
Feedback Bridge — Closes the ML Learning Loop.

Reads from prediction_feedback (PostgreSQL) → converts to training format →
feeds into ContinuousLearningSystem → triggers model retraining.

This is THE missing link between user feedback and model improvement.

Architecture:
    prediction_feedback (DB)
         ↓
    FeedbackBridge.load_feedback_from_db()
         ↓
    Convert to (features, labels) training pairs
         ↓
    PatternDiscoveryEngine.retrain_with_feedback()
         ↓
    Updated model weights saved to disk
         ↓
    PredictionGenerator loads new model
         ↓
    VedicResearchEngine reads accuracy weights
         ↓
    Future predictions use feedback-adjusted weights
"""

import logging
import json
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)

# Accuracy → numeric weight for training
ACCURACY_WEIGHTS = {
    "accurate": 1.0,
    "partial": 0.5,
    "wrong": 0.0,
}

# Map research question IDs to prediction domains
RESEARCH_Q_TO_DOMAIN = {
    "q1_foreign": "foreign_settlement",
    "q2_career": "career",
    "q3_direction": "direction",
    "q4_children": "children",
    "q5_partner": "marriage",
}


class FeedbackBridge:
    """Bridge between DB feedback and ML training pipeline."""

    def __init__(self, models_dir: str = None):
        self.models_dir = Path(models_dir) if models_dir else Path(__file__).parent / "models"
        self.accuracy_cache = {}  # domain → {rule_key: accuracy_rate}
        self._last_load = None

    async def load_feedback_from_db(self, since_days: int = 90) -> List[Dict]:
        """Read feedback from PostgreSQL prediction_feedback table.

        Returns list of feedback records with accuracy and domain info.
        """
        try:
            from database import fetch_all
            cutoff = datetime.now() - timedelta(days=since_days)

            rows = await fetch_all(
                """SELECT chart_id, session_id, domain, accuracy,
                          user_note, what_actually_happened,
                          dasha_combination, houses_activated, rules_used,
                          lagna, created_at
                   FROM prediction_feedback
                   WHERE created_at > $1
                   ORDER BY created_at DESC
                   LIMIT 5000""",
                cutoff
            )

            feedback = []
            for row in rows:
                # Parse user_note (may contain JSON from research validation)
                note_data = {}
                note_str = row.get("user_note", "") or row.get("what_actually_happened", "") or ""
                if note_str:
                    try:
                        note_data = json.loads(note_str) if note_str.startswith("{") else {"text": note_str}
                    except (json.JSONDecodeError, TypeError):
                        note_data = {"text": str(note_str)}

                accuracy_str = row.get("accuracy", "")
                feedback.append({
                    "chart_id": row.get("chart_id", ""),
                    "session_id": row.get("session_id", ""),
                    "domain": row.get("domain", ""),
                    "rating": accuracy_str,
                    "accuracy_weight": ACCURACY_WEIGHTS.get(accuracy_str, 0.5),
                    "note_data": note_data,
                    "dasha_combination": row.get("dasha_combination") or {},
                    "houses_activated": row.get("houses_activated") or [],
                    "rules_used": row.get("rules_used") or [],
                    "lagna": row.get("lagna", ""),
                    "created_at": str(row.get("created_at", "")),
                })

            logger.info(f"FeedbackBridge: loaded {len(feedback)} feedback records from DB")
            return feedback

        except Exception as e:
            logger.warning(f"FeedbackBridge: DB load failed: {e}")
            return []

    async def compute_accuracy_by_domain(self) -> Dict[str, Dict]:
        """Compute accuracy rates per prediction domain from feedback.

        Returns: {domain: {total, correct, partial, wrong, accuracy_rate}}
        """
        feedback = await self.load_feedback_from_db()
        domain_stats = {}

        for fb in feedback:
            # Determine domain from period_key or note_data
            domain = fb.get("domain", "")
            if not domain and fb.get("period_key") == "research_5q":
                # Research validation — extract per-question domains
                answers = fb.get("note_data", {}).get("answers", [])
                for ans in answers:
                    qid = ans.get("question_id", "")
                    d = RESEARCH_Q_TO_DOMAIN.get(qid, "general")
                    if d not in domain_stats:
                        domain_stats[d] = {"total": 0, "correct": 0, "partial": 0, "wrong": 0}
                    domain_stats[d]["total"] += 1
                    if ans.get("answer") == "yes":
                        domain_stats[d]["correct"] += 1
                    elif ans.get("answer") == "partial":
                        domain_stats[d]["partial"] += 1
                    else:
                        domain_stats[d]["wrong"] += 1
                continue

            if not domain:
                domain = "general"

            if domain not in domain_stats:
                domain_stats[domain] = {"total": 0, "correct": 0, "partial": 0, "wrong": 0}
            domain_stats[domain]["total"] += 1

            rating = fb.get("rating", "")
            if rating == "accurate":
                domain_stats[domain]["correct"] += 1
            elif rating == "partial":
                domain_stats[domain]["partial"] += 1
            elif rating == "wrong":
                domain_stats[domain]["wrong"] += 1

        # Compute accuracy rates
        for domain, stats in domain_stats.items():
            total = stats["total"]
            if total > 0:
                stats["accuracy_rate"] = round(
                    (stats["correct"] + stats["partial"] * 0.5) / total, 3
                )
            else:
                stats["accuracy_rate"] = 0.5  # No data → neutral

        self.accuracy_cache = domain_stats
        self._last_load = datetime.now()

        logger.info(f"FeedbackBridge: accuracy by domain: {json.dumps({d: s['accuracy_rate'] for d, s in domain_stats.items()})}")
        return domain_stats

    async def compute_rule_accuracy(self) -> Dict[str, float]:
        """Compute per-rule accuracy from dasha_combination and rules_used feedback.

        Returns: {rule_key: accuracy_rate} — e.g., {"Jupiter-MD_Saturn-AD": 0.72}
        """
        feedback = await self.load_feedback_from_db()
        rule_stats = {}

        for fb in feedback:
            dasha = fb.get("dasha_combination", {})
            if isinstance(dasha, str):
                try:
                    dasha = json.loads(dasha)
                except (json.JSONDecodeError, TypeError):
                    dasha = {}

            # Build rule key from dasha combination
            md = dasha.get("md", dasha.get("maha_dasha", ""))
            ad = dasha.get("ad", dasha.get("antar_dasha", ""))
            if md and ad:
                rule_key = f"{md}-MD_{ad}-AD"
                if rule_key not in rule_stats:
                    rule_stats[rule_key] = {"total": 0, "accurate": 0}
                rule_stats[rule_key]["total"] += 1
                if fb["accuracy_weight"] >= 0.5:
                    rule_stats[rule_key]["accurate"] += 1

            # Also track per-rule accuracy from rules_used
            rules_used = fb.get("rules_used", [])
            if isinstance(rules_used, str):
                try:
                    rules_used = json.loads(rules_used)
                except (json.JSONDecodeError, TypeError):
                    rules_used = []

            for rule in rules_used:
                rkey = str(rule)[:50]
                if rkey not in rule_stats:
                    rule_stats[rkey] = {"total": 0, "accurate": 0}
                rule_stats[rkey]["total"] += 1
                if fb["accuracy_weight"] >= 0.5:
                    rule_stats[rkey]["accurate"] += 1

        # Convert to accuracy rates
        result = {}
        for key, stats in rule_stats.items():
            if stats["total"] >= 3:  # Minimum samples for significance
                result[key] = round(stats["accurate"] / stats["total"], 3)

        return result

    async def get_feedback_training_pairs(self) -> Tuple[List[Dict], List[float]]:
        """Convert feedback to (features_dict, label) training pairs.

        Each pair: (chart features dict, accuracy score 0.0-1.0)
        Used to fine-tune the ML model.
        """
        feedback = await self.load_feedback_from_db()
        features_list = []
        labels = []

        for fb in feedback:
            # Build feature dict from feedback metadata
            features = {}
            lagna = fb.get("lagna", "")
            if lagna:
                features["lagna"] = lagna

            dasha = fb.get("dasha_combination", {})
            if isinstance(dasha, str):
                try:
                    dasha = json.loads(dasha)
                except (json.JSONDecodeError, TypeError):
                    dasha = {}
            features["md_lord"] = dasha.get("md", "")
            features["ad_lord"] = dasha.get("ad", "")

            houses = fb.get("houses_activated", [])
            if isinstance(houses, str):
                try:
                    houses = json.loads(houses)
                except (json.JSONDecodeError, TypeError):
                    houses = []
            features["houses_activated"] = houses

            features["domain"] = fb.get("domain", "general")
            features["period_key"] = fb.get("period_key", "")

            features_list.append(features)
            labels.append(fb["accuracy_weight"])

        return features_list, labels

    async def should_retrain(self, min_samples: int = 50) -> Tuple[bool, str]:
        """Check if model should be retrained based on feedback volume and accuracy drift.

        Returns: (should_retrain: bool, reason: str)
        """
        feedback = await self.load_feedback_from_db(since_days=30)

        if len(feedback) < min_samples:
            return False, f"Only {len(feedback)} feedback samples (need {min_samples})"

        # Check if accuracy is drifting
        recent = feedback[:20]
        recent_accuracy = sum(fb["accuracy_weight"] for fb in recent) / len(recent)

        if recent_accuracy < 0.4:
            return True, f"Recent accuracy {recent_accuracy:.2f} < 0.4 threshold — model degradation"

        # Check model age
        model_files = sorted(self.models_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if model_files:
            model_age_days = (datetime.now() - datetime.fromtimestamp(model_files[0].stat().st_mtime)).days
            if model_age_days > 30 and len(feedback) >= min_samples:
                return True, f"Model is {model_age_days} days old with {len(feedback)} new feedback samples"

        return False, f"No retrain needed: {len(feedback)} samples, accuracy {recent_accuracy:.2f}"

    def get_accuracy_weight(self, domain: str) -> float:
        """Get the feedback-derived accuracy weight for a domain.

        Used by vedic_research_engine to adjust prediction confidence.
        Returns 0.5 (neutral) if no feedback data available.
        """
        if not self.accuracy_cache:
            return 0.5
        stats = self.accuracy_cache.get(domain, {})
        return stats.get("accuracy_rate", 0.5)

    async def export_accuracy_weights(self) -> Dict[str, float]:
        """Export accuracy weights for all domains. Called by research engine.

        Returns: {"foreign_settlement": 0.82, "career": 0.65, ...}
        """
        if not self.accuracy_cache or (
            self._last_load and (datetime.now() - self._last_load).seconds > 3600
        ):
            await self.compute_accuracy_by_domain()

        return {d: s.get("accuracy_rate", 0.5) for d, s in self.accuracy_cache.items()}

    async def compute_rule_accuracy_by_condition(self) -> Dict[str, Dict]:
        """Compute per-rule accuracy broken down by lagna, dasha, domain.

        Returns: {
            "H12_SAV_ge_32": {
                "overall": {"total": 45, "accurate": 33, "accuracy": 0.73},
                "by_lagna": {"Cancer": {"total": 8, "accuracy": 0.91}, ...},
                "by_domain": {"foreign_settlement": {"total": 20, "accuracy": 0.85}, ...},
            }
        }
        """
        feedback = await self.load_feedback_from_db()
        rules = {}  # rule_key → {overall, by_lagna, by_domain}

        for fb in feedback:
            lagna = fb.get("lagna", "unknown")
            domain = fb.get("domain", "general")
            acc_w = fb["accuracy_weight"]

            # Extract research validation answers for per-question rules
            note = fb.get("note_data", {})
            answers = note.get("answers", []) if isinstance(note, dict) else []

            if answers:
                for ans in answers:
                    qid = ans.get("question_id", "")
                    rule_key = RESEARCH_Q_TO_DOMAIN.get(qid, qid)
                    is_accurate = ans.get("answer") == "yes"
                    is_partial = ans.get("answer") == "partial"

                    if rule_key not in rules:
                        rules[rule_key] = {"overall": {"total": 0, "accurate": 0, "partial": 0},
                                           "by_lagna": {}, "by_domain": {}}

                    rules[rule_key]["overall"]["total"] += 1
                    if is_accurate:
                        rules[rule_key]["overall"]["accurate"] += 1
                    elif is_partial:
                        rules[rule_key]["overall"]["partial"] += 1

                    # By lagna
                    if lagna not in rules[rule_key]["by_lagna"]:
                        rules[rule_key]["by_lagna"][lagna] = {"total": 0, "accurate": 0}
                    rules[rule_key]["by_lagna"][lagna]["total"] += 1
                    if is_accurate or is_partial:
                        rules[rule_key]["by_lagna"][lagna]["accurate"] += 1

                    # By domain
                    d = RESEARCH_Q_TO_DOMAIN.get(qid, "general")
                    if d not in rules[rule_key]["by_domain"]:
                        rules[rule_key]["by_domain"][d] = {"total": 0, "accurate": 0}
                    rules[rule_key]["by_domain"][d]["total"] += 1
                    if is_accurate or is_partial:
                        rules[rule_key]["by_domain"][d]["accurate"] += 1
            else:
                # Non-research feedback — use dasha_combination as rule key
                dasha = fb.get("dasha_combination", {})
                if isinstance(dasha, str):
                    try:
                        dasha = json.loads(dasha)
                    except (json.JSONDecodeError, TypeError):
                        dasha = {}
                md = dasha.get("md", dasha.get("maha_dasha", ""))
                ad = dasha.get("ad", dasha.get("antar_dasha", ""))
                rule_key = f"{md}-MD_{ad}-AD" if md and ad else domain

                if rule_key not in rules:
                    rules[rule_key] = {"overall": {"total": 0, "accurate": 0, "partial": 0},
                                       "by_lagna": {}, "by_domain": {}}

                rules[rule_key]["overall"]["total"] += 1
                if acc_w >= 0.75:
                    rules[rule_key]["overall"]["accurate"] += 1
                elif acc_w >= 0.25:
                    rules[rule_key]["overall"]["partial"] += 1

        # Compute accuracy rates
        for rk, data in rules.items():
            ov = data["overall"]
            t = ov["total"]
            if t > 0:
                ov["accuracy"] = round((ov["accurate"] + ov.get("partial", 0) * 0.5) / t, 3)
            for lagna, ld in data["by_lagna"].items():
                if ld["total"] > 0:
                    ld["accuracy"] = round(ld["accurate"] / ld["total"], 3)
            for dom, dd in data["by_domain"].items():
                if dd["total"] > 0:
                    dd["accuracy"] = round(dd["accurate"] / dd["total"], 3)

        return rules

    async def load_feedback_with_chart_data(self, since_days: int = 90) -> List[Dict]:
        """Load feedback joined with chart_digest from birth_data.

        Extended version that includes full chart for each feedback record.
        """
        try:
            from database import fetch_all
            cutoff = datetime.now() - timedelta(days=since_days)

            rows = await fetch_all(
                """SELECT pf.chart_id, pf.session_id, pf.domain, pf.accuracy,
                          pf.user_note, pf.what_actually_happened,
                          pf.dasha_combination, pf.houses_activated, pf.rules_used,
                          pf.lagna, pf.created_at,
                          bd.chart_digest
                   FROM prediction_feedback pf
                   LEFT JOIN birth_data bd ON bd.session_id = pf.session_id
                   WHERE pf.created_at > $1
                   ORDER BY pf.created_at DESC
                   LIMIT 2000""",
                cutoff
            )

            result = []
            for row in rows:
                note_data = {}
                note_str = row.get("user_note", "") or ""
                if note_str:
                    try:
                        note_data = json.loads(note_str) if note_str.startswith("{") else {"text": note_str}
                    except (json.JSONDecodeError, TypeError):
                        note_data = {"text": str(note_str)}

                chart = row.get("chart_digest")
                if isinstance(chart, str):
                    try:
                        chart = json.loads(chart)
                    except (json.JSONDecodeError, TypeError):
                        chart = None

                result.append({
                    "chart_id": row.get("chart_id", ""),
                    "session_id": row.get("session_id", ""),
                    "domain": row.get("domain", ""),
                    "rating": row.get("accuracy", ""),
                    "accuracy_weight": ACCURACY_WEIGHTS.get(row.get("accuracy", ""), 0.5),
                    "note_data": note_data,
                    "dasha_combination": row.get("dasha_combination") or {},
                    "lagna": row.get("lagna", ""),
                    "chart_digest": chart,
                    "created_at": str(row.get("created_at", "")),
                })

            logger.info(f"FeedbackBridge: loaded {len(result)} feedback+chart records")
            return result
        except Exception as e:
            logger.warning(f"FeedbackBridge: feedback+chart load failed: {e}")
            return []


# Singleton
_bridge = None

def get_feedback_bridge() -> FeedbackBridge:
    global _bridge
    if _bridge is None:
        _bridge = FeedbackBridge()
    return _bridge
