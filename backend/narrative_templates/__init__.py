"""
Narrative Templates Package
===========================

Templates for generating Past/Present/Future narrative sections.

Each template module provides:
1. Topic-specific prompt templates
2. Section generator functions
3. Data formatting utilities
"""

from backend.narrative_templates.past_chapter import (
    PastChapterTemplate,
    generate_past_narrative,
    PAST_PROMPT_TEMPLATE,
)
from backend.narrative_templates.present_chapter import (
    PresentChapterTemplate,
    generate_present_narrative,
    PRESENT_PROMPT_TEMPLATE,
)
from backend.narrative_templates.future_chapter import (
    FutureChapterTemplate,
    generate_future_narrative,
    FUTURE_PROMPT_TEMPLATE,
)

__all__ = [
    "PastChapterTemplate",
    "PresentChapterTemplate",
    "FutureChapterTemplate",
    "generate_past_narrative",
    "generate_present_narrative",
    "generate_future_narrative",
    "PAST_PROMPT_TEMPLATE",
    "PRESENT_PROMPT_TEMPLATE",
    "FUTURE_PROMPT_TEMPLATE",
]
