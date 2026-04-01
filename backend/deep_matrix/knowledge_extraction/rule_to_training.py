"""
Rule to Training Converter

Converts LLM-verified astrological rules into training data for ML models.
Integrates with:
1. Deep Matrix feature extractor
2. RAG knowledge base
3. Rule-based labeling system
"""

import json
import os
import sys
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime

# Add parent directories to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@dataclass
class TrainingRule:
    """A rule formatted for ML training"""
    rule_id: str
    topic: str
    sub_topic: str

    # Feature conditions (what to check in chart)
    feature_conditions: List[Dict[str, Any]]

    # Label generation
    positive_label: float  # Score when conditions match
    negative_label: float  # Score when conditions don't match

    # Metadata
    confidence: float
    source: str
    tradition: str


class RuleToTrainingConverter:
    """
    Converts verified rules to ML training format
    """

    # Mapping of condition types to feature names
    CONDITION_TO_FEATURE = {
        'planet_in_house': lambda c: f"{c.get('planet', 'unknown')}_in_house_{c.get('house', 0)}",
        'planet_in_sign': lambda c: f"{c.get('planet', 'unknown')}_in_{c.get('sign', 'unknown')}",
        'dignity': lambda c: f"{c.get('planet', 'unknown')}_dignity_{c.get('state', 'unknown')}",
        'aspect': lambda c: f"aspect_{c.get('from', 'unknown')}_to_{c.get('to', 'unknown')}",
        'lord_placement': lambda c: f"lord_{c.get('lord_of', 0)}_in_{c.get('in_house', 0)}",
        'yoga': lambda c: f"yoga_{c.get('name', 'unknown')}",
        'conjunction': lambda c: f"conjunction_{c.get('planet1', 'unknown')}_{c.get('planet2', 'unknown')}",
    }

    # Topic to feature prefix mapping
    TOPIC_PREFIXES = {
        'career': ['house_10', 'Saturn', 'Sun', 'lord_10'],
        'wealth': ['house_2', 'house_11', 'Jupiter', 'Venus', 'lord_2', 'lord_11'],
        'health': ['house_6', 'house_8', 'Ascendant', 'Mars'],
        'marriage': ['house_7', 'Venus', 'Jupiter', 'lord_7'],
        'spiritual': ['house_12', 'house_9', 'Ketu', 'Jupiter', 'lord_12'],
        'children': ['house_5', 'Jupiter', 'lord_5'],
        'education': ['house_4', 'house_5', 'Mercury', 'Jupiter'],
    }

    def __init__(self, verified_rules_path: str = None):
        self.verified_rules_path = verified_rules_path
        self.training_rules: List[TrainingRule] = []
        self.rag_entries: List[Dict] = []

    def load_verified_rules(self, path: str = None) -> List[Dict]:
        """Load verified rules from JSON file"""
        path = path or self.verified_rules_path
        if not path or not os.path.exists(path):
            return []

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('rules', [])

    def convert_rule(self, rule: Dict) -> TrainingRule:
        """Convert a single verified rule to training format"""

        # Extract feature conditions
        feature_conditions = []
        for condition in rule.get('conditions', []):
            cond_type = condition.get('type', '')
            if cond_type in self.CONDITION_TO_FEATURE:
                feature_name = self.CONDITION_TO_FEATURE[cond_type](condition)
                feature_conditions.append({
                    'feature': feature_name,
                    'original': condition
                })

        # Calculate labels based on confidence
        confidence = rule.get('classical_validity', 0.5)
        positive_label = 0.5 + (confidence * 0.5)  # 0.5 to 1.0
        negative_label = 0.5 - (confidence * 0.3)  # 0.2 to 0.5

        return TrainingRule(
            rule_id=rule.get('rule_id', ''),
            topic=rule.get('topic', 'general'),
            sub_topic=rule.get('sub_topic', ''),
            feature_conditions=feature_conditions,
            positive_label=positive_label,
            negative_label=negative_label,
            confidence=confidence,
            source=rule.get('source_file', ''),
            tradition=rule.get('tradition', 'Parashari')
        )

    def convert_all(self, rules: List[Dict] = None) -> List[TrainingRule]:
        """Convert all verified rules to training format"""
        if rules is None:
            rules = self.load_verified_rules()

        # Only convert valid rules
        valid_rules = [r for r in rules if r.get('is_valid_rule', False)]

        self.training_rules = [self.convert_rule(r) for r in valid_rules]
        return self.training_rules

    def generate_labeling_functions(self) -> Dict[str, List[Dict]]:
        """
        Generate labeling functions for rule_based_labeling.py format
        Groups rules by topic
        """
        labeling_functions = {}

        for rule in self.training_rules:
            topic = rule.topic
            if topic not in labeling_functions:
                labeling_functions[topic] = []

            # Create labeling function
            func = {
                'rule_id': rule.rule_id,
                'name': f"rule_{rule.rule_id}",
                'conditions': rule.feature_conditions,
                'weight': rule.confidence,
                'positive_score': rule.positive_label,
                'negative_score': rule.negative_label,
                'source': rule.source
            }
            labeling_functions[topic].append(func)

        return labeling_functions

    def build_rag_knowledge(self, rules: List[Dict] = None) -> List[Dict]:
        """Build RAG knowledge entries from rules"""
        if rules is None:
            rules = self.load_verified_rules()

        self.rag_entries = []

        for rule in rules:
            if not rule.get('is_valid_rule', False):
                continue

            # Create searchable content
            content_parts = [
                rule.get('original_text', ''),
                rule.get('topic', ''),
                rule.get('sub_topic', ''),
                rule.get('llm_analysis', '')
            ]

            # Add condition descriptions
            for cond in rule.get('conditions', []):
                cond_type = cond.get('type', '')
                if cond_type == 'planet_in_house':
                    content_parts.append(
                        f"{cond.get('planet')} in {cond.get('house')} house"
                    )
                elif cond_type == 'aspect':
                    content_parts.append(
                        f"{cond.get('from')} aspects {cond.get('to')}"
                    )
                elif cond_type == 'dignity':
                    content_parts.append(
                        f"{cond.get('planet')} is {cond.get('state')}"
                    )

            # Add outcomes
            content_parts.extend(rule.get('positive_outcomes', []))
            content_parts.extend(rule.get('negative_outcomes', []))

            rag_entry = {
                'id': rule.get('rule_id'),
                'type': 'astrological_principle',
                'topic': rule.get('topic'),
                'sub_topic': rule.get('sub_topic'),
                'rule_type': rule.get('rule_type'),
                'content': ' '.join(content_parts),
                'original_text': rule.get('original_text'),
                'conditions': rule.get('conditions'),
                'outcomes': {
                    'positive': rule.get('positive_outcomes', []),
                    'negative': rule.get('negative_outcomes', [])
                },
                'metadata': {
                    'source': os.path.basename(rule.get('source_file', '')),
                    'page': rule.get('source_page'),
                    'chapter': rule.get('source_chapter'),
                    'tradition': rule.get('tradition'),
                    'confidence': rule.get('classical_validity', 0.5)
                }
            }

            self.rag_entries.append(rag_entry)

        return self.rag_entries

    def export_for_deep_matrix(self, output_dir: str):
        """Export rules in format for Deep Matrix training"""
        os.makedirs(output_dir, exist_ok=True)

        # Export labeling functions
        labeling_funcs = self.generate_labeling_functions()
        with open(os.path.join(output_dir, 'llm_verified_rules.json'), 'w') as f:
            json.dump({
                'labeling_functions': labeling_funcs,
                'count': sum(len(v) for v in labeling_funcs.values()),
                'by_topic': {k: len(v) for k, v in labeling_funcs.items()},
                'generated_at': datetime.now().isoformat()
            }, f, indent=2)

        # Export RAG knowledge
        with open(os.path.join(output_dir, 'rag_knowledge.json'), 'w') as f:
            json.dump({
                'entries': self.rag_entries,
                'count': len(self.rag_entries),
                'generated_at': datetime.now().isoformat()
            }, f, indent=2)

        print(f"Exported {sum(len(v) for v in labeling_funcs.values())} labeling functions")
        print(f"Exported {len(self.rag_entries)} RAG entries")

        return {
            'labeling_functions': sum(len(v) for v in labeling_funcs.values()),
            'rag_entries': len(self.rag_entries)
        }


def integrate_with_rule_based_labeling(verified_rules_path: str,
                                       output_path: str):
    """
    Integrate LLM-verified rules with existing rule_based_labeling.py
    """
    converter = RuleToTrainingConverter(verified_rules_path)
    rules = converter.load_verified_rules()

    print(f"Loaded {len(rules)} rules")

    # Convert to training format
    training_rules = converter.convert_all(rules)
    print(f"Converted {len(training_rules)} valid rules to training format")

    # Build RAG knowledge
    rag_entries = converter.build_rag_knowledge(rules)
    print(f"Built {len(rag_entries)} RAG entries")

    # Export
    converter.export_for_deep_matrix(output_path)

    # Generate Python code for rule_based_labeling integration
    labeling_code = generate_rule_integration_code(converter.generate_labeling_functions())

    with open(os.path.join(output_path, 'generated_rules.py'), 'w') as f:
        f.write(labeling_code)

    print(f"Generated rule integration code")

    return converter


def generate_rule_integration_code(labeling_functions: Dict) -> str:
    """Generate Python code to integrate rules with rule_based_labeling.py"""

    code = '''"""
Auto-generated rules from LLM-verified classical texts
Integrate with rule_based_labeling.py
"""

# LLM-verified rules grouped by topic
LLM_VERIFIED_RULES = {
'''

    for topic, rules in labeling_functions.items():
        code += f'    "{topic}": [\n'
        for rule in rules[:20]:  # Limit to 20 per topic for readability
            code += f'''        {{
            "rule_id": "{rule['rule_id']}",
            "conditions": {rule['conditions']},
            "weight": {rule['weight']:.2f},
            "positive_score": {rule['positive_score']:.2f},
        }},
'''
        code += '    ],\n'

    code += '''}\n
def apply_llm_rules(chart_features: dict, topic: str) -> float:
    """Apply LLM-verified rules to generate label"""
    if topic not in LLM_VERIFIED_RULES:
        return 0.5

    total_score = 0.0
    total_weight = 0.0

    for rule in LLM_VERIFIED_RULES[topic]:
        # Check if conditions match
        conditions_met = 0
        total_conditions = len(rule['conditions'])

        for cond in rule['conditions']:
            feature_name = cond.get('feature', '')
            if feature_name in chart_features:
                if chart_features[feature_name] > 0:
                    conditions_met += 1

        if total_conditions > 0:
            match_ratio = conditions_met / total_conditions
            if match_ratio >= 0.5:  # At least half conditions met
                score = rule['positive_score'] * match_ratio
                weight = rule['weight']
                total_score += score * weight
                total_weight += weight

    if total_weight > 0:
        return total_score / total_weight
    return 0.5
'''

    return code


if __name__ == "__main__":
    # Test integration
    verified_path = "D:/vedicastro/backend/deep_matrix/extracted_knowledge/verified_rules.json"
    output_path = "D:/vedicastro/backend/deep_matrix/extracted_knowledge"

    if os.path.exists(verified_path):
        integrate_with_rule_based_labeling(verified_path, output_path)
    else:
        print(f"Verified rules not found at {verified_path}")
        print("Run LLM extraction first with: python llm_astrologer.py")
