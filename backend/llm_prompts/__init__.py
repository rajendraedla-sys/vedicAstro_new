"""
LLM Prompts Package
===================

Topic-specific LLM prompt templates for intelligent narrative generation.

Each topic module provides:
1. Past section prompt (TOPIC_PAST_PROMPT)
2. Present section prompt (TOPIC_PRESENT_PROMPT)
3. Future section prompt (TOPIC_FUTURE_PROMPT)
4. Helper functions for prompt building

Available topics:
- marriage: Marriage & relationships analysis
- career: Career & profession analysis
- children: Children & progeny analysis
- health: Health & vitality analysis
- wealth: Wealth & finances analysis
"""

from backend.llm_prompts.marriage_prompts import (
    MARRIAGE_PAST_PROMPT,
    MARRIAGE_PRESENT_PROMPT,
    MARRIAGE_FUTURE_PROMPT,
    build_marriage_prompt,
)
from backend.llm_prompts.career_prompts import (
    CAREER_PAST_PROMPT,
    CAREER_PRESENT_PROMPT,
    CAREER_FUTURE_PROMPT,
    build_career_prompt,
)
from backend.llm_prompts.topic_prompts import (
    CHILDREN_PAST_PROMPT,
    CHILDREN_PRESENT_PROMPT,
    CHILDREN_FUTURE_PROMPT,
    HEALTH_PAST_PROMPT,
    HEALTH_PRESENT_PROMPT,
    HEALTH_FUTURE_PROMPT,
    WEALTH_PAST_PROMPT,
    WEALTH_PRESENT_PROMPT,
    WEALTH_FUTURE_PROMPT,
    get_topic_prompts,
)

__all__ = [
    # Marriage
    "MARRIAGE_PAST_PROMPT",
    "MARRIAGE_PRESENT_PROMPT",
    "MARRIAGE_FUTURE_PROMPT",
    "build_marriage_prompt",
    # Career
    "CAREER_PAST_PROMPT",
    "CAREER_PRESENT_PROMPT",
    "CAREER_FUTURE_PROMPT",
    "build_career_prompt",
    # Other topics
    "CHILDREN_PAST_PROMPT",
    "CHILDREN_PRESENT_PROMPT",
    "CHILDREN_FUTURE_PROMPT",
    "HEALTH_PAST_PROMPT",
    "HEALTH_PRESENT_PROMPT",
    "HEALTH_FUTURE_PROMPT",
    "WEALTH_PAST_PROMPT",
    "WEALTH_PRESENT_PROMPT",
    "WEALTH_FUTURE_PROMPT",
    "get_topic_prompts",
]
