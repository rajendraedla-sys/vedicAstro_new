"""
LLM-Powered Rule Refinement Pipeline

Takes raw extracted rules and refines them using LLM to:
1. Fix malformed text
2. Extract clear conditions and results
3. Identify planets, houses, signs involved
4. Add classical references
5. Assign confidence scores
6. Store refined rules in database

This runs as a background process, refining rules in batches.
"""

import json
import logging
import hashlib
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from datetime import datetime
import asyncio

logger = logging.getLogger(__name__)

# =============================================================================
# REFINEMENT PROMPT TEMPLATES
# =============================================================================

RULE_REFINEMENT_PROMPT = """You are a Vedic astrology expert. Analyze this raw extracted text and convert it into a structured astrological rule.

RAW TEXT:
"{raw_text}"

SOURCE: {source_doc}
DETECTED TYPE: {rule_type}

TASK: Extract a clear, usable astrological rule from this text.

Return a JSON object with these fields:
{{
  "is_valid_rule": true/false,  // Is this actually a usable astrological rule?
  "rule_type": "planet_placement" | "house_signification" | "yoga" | "dasha_effect" | "timing" | "aspect" | "combination",
  "condition": {{
    "description": "Clear description of when this rule applies",
    "planets": ["list of planets involved"],
    "houses": [list of house numbers],
    "signs": ["list of signs involved"],
    "aspects": ["any aspects mentioned"],
    "dignity": "exalted/debilitated/own/etc if mentioned"
  }},
  "result": {{
    "description": "What happens when the condition is met",
    "domain": "career/marriage/health/wealth/children/spiritual/general",
    "nature": "benefic/malefic/mixed",
    "timing": "any timing mentioned"
  }},
  "confidence": 0.0-1.0,  // How confident are you this is a valid, usable rule?
  "classical_reference": "Source text if identifiable (BPHS, Jataka Parijata, etc.)",
  "refined_text": "A clean, one-sentence statement of the rule",
  "rejection_reason": "If is_valid_rule is false, explain why"
}}

IMPORTANT:
- Only mark is_valid_rule=true if this is a SPECIFIC, ACTIONABLE astrological rule
- Generic statements like "planets affect houses" are NOT valid rules
- Rules must have clear CONDITIONS and RESULTS
- If the text is fragmentary or unclear, mark as invalid
"""

BATCH_SIZE = 20  # Rules to process per batch
QUALITY_THRESHOLD = 0.7  # Minimum confidence to accept


# =============================================================================
# DATABASE SCHEMA FOR REFINED RULES
# =============================================================================

REFINED_RULES_SCHEMA = """
CREATE TABLE IF NOT EXISTS refined_rules (
    id SERIAL PRIMARY KEY,
    rule_hash VARCHAR(64) UNIQUE NOT NULL,
    original_rule_id VARCHAR(100),
    source_document VARCHAR(255),
    source_page INTEGER,

    -- Rule classification
    rule_type VARCHAR(50) NOT NULL,
    domain VARCHAR(50),

    -- Structured condition
    condition_text TEXT NOT NULL,
    condition_planets TEXT[],
    condition_houses INTEGER[],
    condition_signs TEXT[],
    condition_aspects TEXT[],
    condition_dignity VARCHAR(50),

    -- Structured result
    result_text TEXT NOT NULL,
    result_nature VARCHAR(20),
    result_timing TEXT,

    -- Quality metrics
    llm_confidence FLOAT NOT NULL,
    human_verified BOOLEAN DEFAULT FALSE,
    usage_count INTEGER DEFAULT 0,
    success_rate FLOAT,

    -- Metadata
    refined_text TEXT NOT NULL,
    classical_reference TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_refined_rules_type ON refined_rules(rule_type);
CREATE INDEX IF NOT EXISTS idx_refined_rules_planets ON refined_rules USING GIN(condition_planets);
CREATE INDEX IF NOT EXISTS idx_refined_rules_houses ON refined_rules USING GIN(condition_houses);
CREATE INDEX IF NOT EXISTS idx_refined_rules_domain ON refined_rules(domain);
CREATE INDEX IF NOT EXISTS idx_refined_rules_confidence ON refined_rules(llm_confidence);
"""


# =============================================================================
# REFINEMENT ENGINE
# =============================================================================

class RuleRefinementPipeline:
    """
    LLM-powered pipeline to refine raw extracted rules.
    """

    def __init__(self, db_connection=None):
        self.db = db_connection
        self.stats = {
            'total_processed': 0,
            'valid_rules': 0,
            'rejected_rules': 0,
            'errors': 0
        }
        self.refined_rules = []  # In-memory storage if no DB

    async def refine_rule(self, raw_rule: Dict) -> Optional[Dict]:
        """
        Use LLM to refine a single raw rule.
        """
        try:
            from backend.openai_client import get_openai_client, DEFAULT_MODEL
        except ImportError:
            try:
                # Fallback for direct script execution
                from openai_client import get_openai_client, DEFAULT_MODEL
            except ImportError:
                logger.error("OpenAI client not available")
                return None

        client = get_openai_client()

        prompt = RULE_REFINEMENT_PROMPT.format(
            raw_text=raw_rule.get('raw_text', raw_rule.get('text', '')),
            source_doc=raw_rule.get('source_doc', 'Unknown'),
            rule_type=raw_rule.get('rule_type', 'unknown')
        )

        try:
            response = client.chat.completions.create(
                model=DEFAULT_MODEL,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                max_completion_tokens=500,
                temperature=0.3  # Low temperature for consistency
            )

            result = json.loads(response.choices[0].message.content)

            # Add metadata
            result['original_rule_id'] = raw_rule.get('rule_id', '')
            result['source_document'] = raw_rule.get('source_doc', '')
            result['source_page'] = raw_rule.get('source_page', 0)
            result['rule_hash'] = self._hash_rule(result)

            return result

        except Exception as e:
            logger.error(f"Error refining rule: {e}")
            return None

    def _hash_rule(self, rule: Dict) -> str:
        """Generate unique hash for a rule."""
        content = f"{rule.get('condition', {}).get('description', '')}{rule.get('result', {}).get('description', '')}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    async def process_batch(self, rules: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        """
        Process a batch of rules concurrently.
        Returns (valid_rules, rejected_rules)
        """
        valid = []
        rejected = []

        # Process in parallel (but limit concurrency)
        tasks = [self.refine_rule(rule) for rule in rules]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for i, result in enumerate(results):
            self.stats['total_processed'] += 1

            if isinstance(result, Exception):
                self.stats['errors'] += 1
                continue

            if result is None:
                self.stats['errors'] += 1
                continue

            if result.get('is_valid_rule') and result.get('confidence', 0) >= QUALITY_THRESHOLD:
                valid.append(result)
                self.stats['valid_rules'] += 1
            else:
                rejected.append({
                    'original': rules[i],
                    'reason': result.get('rejection_reason', 'Low confidence')
                })
                self.stats['rejected_rules'] += 1

        return valid, rejected

    async def save_refined_rules(self, rules: List[Dict]):
        """Save refined rules to database or file."""
        if self.db:
            # Save to PostgreSQL
            await self._save_to_db(rules)
        else:
            # Save to JSON file
            self._save_to_file(rules)

    async def _save_to_db(self, rules: List[Dict]):
        """Save to PostgreSQL database."""
        for rule in rules:
            condition = rule.get('condition', {})
            result = rule.get('result', {})

            query = """
                INSERT INTO refined_rules (
                    rule_hash, original_rule_id, source_document, source_page,
                    rule_type, domain,
                    condition_text, condition_planets, condition_houses,
                    condition_signs, condition_aspects, condition_dignity,
                    result_text, result_nature, result_timing,
                    llm_confidence, refined_text, classical_reference
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18)
                ON CONFLICT (rule_hash) DO UPDATE SET
                    usage_count = refined_rules.usage_count + 1,
                    updated_at = NOW()
            """

            try:
                await self.db.execute(query,
                    rule['rule_hash'],
                    rule.get('original_rule_id'),
                    rule.get('source_document'),
                    rule.get('source_page'),
                    rule.get('rule_type'),
                    result.get('domain'),
                    condition.get('description'),
                    condition.get('planets', []),
                    condition.get('houses', []),
                    condition.get('signs', []),
                    condition.get('aspects', []),
                    condition.get('dignity'),
                    result.get('description'),
                    result.get('nature'),
                    result.get('timing'),
                    rule.get('confidence', 0),
                    rule.get('refined_text'),
                    rule.get('classical_reference')
                )
            except Exception as e:
                logger.error(f"Error saving rule to DB: {e}")

    def _save_to_file(self, rules: List[Dict]):
        """Save to JSON file."""
        self.refined_rules.extend(rules)

        output_path = Path(__file__).parent / "extracted_knowledge" / "refined_rules_llm.json"
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.refined_rules, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved {len(self.refined_rules)} refined rules to {output_path}")


# =============================================================================
# MAIN REFINEMENT RUNNER
# =============================================================================

async def run_refinement_pipeline(
    batch_size: int = BATCH_SIZE,
    max_rules: int = None,
    rule_type_filter: str = None
):
    """
    Run the refinement pipeline on extracted rules.

    Args:
        batch_size: Number of rules to process per batch
        max_rules: Maximum rules to process (None = all)
        rule_type_filter: Only process rules of this type
    """
    # Load raw rules
    rules_path = Path(__file__).parent / "extracted_knowledge" / "extracted_rules.json"

    if not rules_path.exists():
        logger.error(f"Rules file not found: {rules_path}")
        return

    with open(rules_path, encoding='utf-8') as f:
        all_rules = json.load(f)

    # Filter rules
    if rule_type_filter:
        all_rules = [r for r in all_rules if r.get('rule_type') == rule_type_filter]

    # Deduplicate by raw text
    seen = set()
    unique_rules = []
    for rule in all_rules:
        text = rule.get('raw_text', rule.get('text', ''))
        if text and len(text) > 20 and text not in seen:
            seen.add(text)
            unique_rules.append(rule)

    if max_rules:
        unique_rules = unique_rules[:max_rules]

    logger.info(f"Processing {len(unique_rules)} unique rules")

    # Initialize pipeline
    pipeline = RuleRefinementPipeline()

    # Process in batches
    all_valid = []
    all_rejected = []

    for i in range(0, len(unique_rules), batch_size):
        batch = unique_rules[i:i + batch_size]
        logger.info(f"Processing batch {i//batch_size + 1} ({len(batch)} rules)")

        valid, rejected = await pipeline.process_batch(batch)
        all_valid.extend(valid)
        all_rejected.extend(rejected)

        # Save incrementally
        if valid:
            await pipeline.save_refined_rules(valid)

        logger.info(f"Batch complete: {len(valid)} valid, {len(rejected)} rejected")

    # Final stats
    logger.info("=" * 50)
    logger.info("REFINEMENT COMPLETE")
    logger.info(f"Total processed: {pipeline.stats['total_processed']}")
    logger.info(f"Valid rules: {pipeline.stats['valid_rules']}")
    logger.info(f"Rejected: {pipeline.stats['rejected_rules']}")
    logger.info(f"Errors: {pipeline.stats['errors']}")

    return {
        'valid_rules': all_valid,
        'rejected_rules': all_rejected,
        'stats': pipeline.stats
    }


# =============================================================================
# QUICK REFINEMENT FOR SINGLE RULE
# =============================================================================

def refine_single_rule_sync(raw_rule: Dict) -> Optional[Dict]:
    """
    Synchronous wrapper to refine a single rule.
    Useful for testing and debugging.
    """
    pipeline = RuleRefinementPipeline()
    return asyncio.run(pipeline.refine_rule(raw_rule))


# =============================================================================
# CLI ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    import sys

    logging.basicConfig(level=logging.INFO)

    # Parse arguments
    max_rules = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    rule_type = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"Refining up to {max_rules} rules, type filter: {rule_type}")

    # Run pipeline
    result = asyncio.run(run_refinement_pipeline(
        batch_size=10,
        max_rules=max_rules,
        rule_type_filter=rule_type
    ))

    # Print sample refined rules
    if result['valid_rules']:
        print("\nSAMPLE REFINED RULES:")
        for rule in result['valid_rules'][:3]:
            print(f"\nType: {rule.get('rule_type')}")
            print(f"Condition: {rule.get('condition', {}).get('description')}")
            print(f"Result: {rule.get('result', {}).get('description')}")
            print(f"Refined: {rule.get('refined_text')}")
            print(f"Confidence: {rule.get('confidence')}")
