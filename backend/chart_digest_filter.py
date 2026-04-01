"""
Chart Digest Filter for Agent-Specific Views

Filters ChartDigest to role-specific views per agent to prevent
context overflow and focus each agent on relevant data.
"""

from typing import Dict, List, Any, Optional
import re
import json


class ChartDigestFilter:
    """
    Filter ChartDigest to role-specific views per agent.
    Prevents context overflow and focuses each agent on relevant data.
    """

    # Agent-specific field views
    AGENT_VIEWS = {
        "lagna_verify": [
            "lagna", "lagna_degree", "lagna_nakshatra", "lagna_pada",
            "planets.Moon", "planets.Sun", "planets.Mars",
            "planets.Lagna", "ayanamsha", "reliability_score",
            "reliability_source", "geocoded"
        ],
        "socratic": [
            "lagna", "lagna_nakshatra", "house_lords",
            "planets", "active_dasha", "yogas",
            "nakshatra", "nakshatra_pada", "karakas"
        ],
        "observatory": [
            "lagna", "planets", "house_lords", "active_dasha",
            "yogas", "karakas", "special_lagnas", "d9_positions"
        ],
        "rectification": [
            "lagna", "lagna_degree", "planets.Moon", "planets.Sun",
            "active_dasha", "nakshatra", "nakshatra_pada",
            "geocoded", "houses"
        ],
        "pattern_matching": [
            "lagna", "planets", "houses", "active_dasha",
            "yogas", "karakas", "d9_positions"
        ],
        "research": [
            "yogas[0:5]", "lagna", "active_dasha", "karakas",
            "special_lagnas", "gochara"
        ],
        "timing": [
            "active_dasha", "gochara", "ashtakavarga",
            "tajaka", "shadbala", "planets",
            "d9_positions", "special_lagnas", "houses"
        ],
        "prediction": [
            "yogas[0:10]", "house_lords", "karakas", "active_dasha",
            "special_lagnas", "d9_positions", "gochara",
            "planets", "lagna", "reliability_score", "timing_windows"
        ],
        "embedding": [
            "all"
        ],
        "learning": [
            "lagna", "active_dasha", "yogas", "predictions",
            "confirmed_events", "trust_score"
        ]
    }

    # Minimum required fields that should always be present
    CORE_FIELDS = ["lagna", "planets", "active_dasha"]

    @classmethod
    def filter(cls, chart_digest: Dict[str, Any], agent_role: str) -> Dict[str, Any]:
        """
        Filter chart_digest to only include fields relevant for the agent.

        Args:
            chart_digest: Full chart data
            agent_role: One of the AGENT_VIEWS keys

        Returns:
            Filtered chart_digest with only relevant fields
        """
        if not chart_digest:
            return {}

        if agent_role not in cls.AGENT_VIEWS:
            # Unknown agent - return core fields only
            return cls._extract_core_fields(chart_digest)

        fields = cls.AGENT_VIEWS[agent_role]

        if "all" in fields:
            return chart_digest

        filtered = {}

        for field in fields:
            value = cls._extract_field(chart_digest, field)
            if value is not None:
                cls._set_nested(filtered, field, value)

        return filtered

    @classmethod
    def _extract_core_fields(cls, data: Dict) -> Dict:
        """Extract only core fields for unknown agents."""
        result = {}
        for field in cls.CORE_FIELDS:
            if field in data:
                result[field] = data[field]
        return result

    @classmethod
    def _extract_field(cls, data: Dict, field: str) -> Any:
        """
        Extract a field, handling nested paths and array slices.

        Supports:
        - Simple fields: "lagna"
        - Nested paths: "planets.Moon"
        - Array slicing: "yogas[0:10]"
        """
        if not data:
            return None

        # Handle array slicing: "yogas[0:10]"
        slice_match = re.match(r'(\w+)\[(\d+):(\d+)\]', field)
        if slice_match:
            name, start, end = slice_match.groups()
            if name in data and isinstance(data[name], list):
                return data[name][int(start):int(end)]
            return None

        # Handle nested paths: "planets.Moon"
        if '.' in field:
            parts = field.split('.')
            current = data
            for part in parts:
                if isinstance(current, dict) and part in current:
                    current = current[part]
                else:
                    return None
            return current

        # Simple field
        return data.get(field)

    @classmethod
    def _set_nested(cls, data: Dict, field: str, value: Any) -> None:
        """
        Set a value in nested dict structure.

        Handles:
        - Simple fields: directly set
        - Nested paths: create intermediate dicts
        - Array slicing: use base name
        """
        # Handle array slicing - just use the base name
        slice_match = re.match(r'(\w+)\[\d+:\d+\]', field)
        if slice_match:
            data[slice_match.group(1)] = value
            return

        # Handle nested paths
        if '.' in field:
            parts = field.split('.')
            current = data
            for part in parts[:-1]:
                if part not in current:
                    current[part] = {}
                current = current[part]
            current[parts[-1]] = value
            return

        # Simple field
        data[field] = value

    @classmethod
    def get_context_size(cls, filtered_digest: Dict) -> int:
        """
        Estimate token count for the filtered digest.

        Uses rough estimate of 4 characters per token.

        Args:
            filtered_digest: Filtered chart data

        Returns:
            Estimated token count
        """
        try:
            json_str = json.dumps(filtered_digest)
            return len(json_str) // 4
        except (TypeError, ValueError):
            return 0

    @classmethod
    def validate_agent_view(cls, agent_role: str) -> bool:
        """Check if agent role has defined view."""
        return agent_role in cls.AGENT_VIEWS

    @classmethod
    def get_available_agents(cls) -> List[str]:
        """Get list of all defined agent roles."""
        return list(cls.AGENT_VIEWS.keys())

    @classmethod
    def get_agent_fields(cls, agent_role: str) -> List[str]:
        """Get list of fields for a specific agent."""
        return cls.AGENT_VIEWS.get(agent_role, [])

    @classmethod
    def create_agent_context(
        cls,
        chart_digest: Dict[str, Any],
        agent_role: str,
        additional_context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Create complete agent context including filtered chart and additional data.

        Args:
            chart_digest: Full chart data
            agent_role: Agent role identifier
            additional_context: Extra context to include

        Returns:
            Complete context dict for agent prompt
        """
        context = {
            "chart": cls.filter(chart_digest, agent_role),
            "agent_role": agent_role,
            "context_size": 0
        }

        if additional_context:
            context.update(additional_context)

        context["context_size"] = cls.get_context_size(context)

        return context

    @classmethod
    def filter_for_embedding(cls, chart_digest: Dict[str, Any]) -> Dict[str, Any]:
        """
        Filter chart for embedding computation.

        Includes all numeric and categorical data, excludes verbose text.

        Args:
            chart_digest: Full chart data

        Returns:
            Filtered dict suitable for embedding
        """
        # For embedding, we want structured data
        embedding_fields = [
            "lagna", "lagna_degree", "nakshatra", "nakshatra_pada",
            "planets", "houses", "active_dasha", "yogas",
            "ashtakavarga", "shadbala", "d9_positions", "karakas"
        ]

        filtered = {}
        for field in embedding_fields:
            if field in chart_digest:
                value = chart_digest[field]
                # Convert complex objects to simplified form
                if field == "planets":
                    filtered[field] = cls._simplify_planets(value)
                elif field == "yogas":
                    filtered[field] = cls._simplify_yogas(value)
                else:
                    filtered[field] = value

        return filtered

    @classmethod
    def _simplify_planets(cls, planets: Dict) -> Dict:
        """Simplify planet data for embedding."""
        simplified = {}
        for planet, data in planets.items():
            if isinstance(data, dict):
                simplified[planet] = {
                    "sign": data.get("sign"),
                    "sign_num": data.get("sign_num"),
                    "house": data.get("house"),
                    "degree": data.get("degree"),
                    "nakshatra": data.get("nakshatra"),
                    "dignity": data.get("dignity")
                }
        return simplified

    @classmethod
    def _simplify_yogas(cls, yogas: List) -> List:
        """Simplify yoga data for embedding."""
        if not isinstance(yogas, list):
            return []
        return [
            {
                "name": y.get("name"),
                "strength": y.get("strength")
            }
            for y in yogas[:10]  # Limit to top 10
            if isinstance(y, dict)
        ]


# Convenience function for common use case
def filter_chart_for_agent(chart_digest: Dict, agent_role: str) -> Dict:
    """Convenience wrapper for ChartDigestFilter.filter()"""
    return ChartDigestFilter.filter(chart_digest, agent_role)
