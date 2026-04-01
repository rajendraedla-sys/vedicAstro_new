"""
Response Formatter

Formats prediction responses for different output modes:
- JSON API responses
- Human-readable markdown
- Streaming chunks
- Error handling and fallbacks

Provides consistent output formatting across the application.
"""

from typing import Dict, List, Optional, Any, Generator
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from enum import Enum
import json

from .prediction_engine import (
    PredictionResponse,
    PredictionResult,
    PredictionFactor,
    ConfidenceLevel,
    TimingWindow
)
from .explanation_generator import Explanation, ExplanationGenerator


class OutputFormat(Enum):
    """Output format types."""
    JSON = "json"
    MARKDOWN = "markdown"
    HTML = "html"
    PLAIN = "plain"
    STREAMING = "streaming"


class ResponseStatus(Enum):
    """Response status codes."""
    SUCCESS = "success"
    PARTIAL = "partial"
    ERROR = "error"
    PENDING = "pending"


@dataclass
class FormattedResponse:
    """A formatted response."""
    status: ResponseStatus
    format: OutputFormat
    content: str
    metadata: Dict
    errors: List[str]


@dataclass
class StreamChunk:
    """A chunk for streaming output."""
    chunk_id: int
    content: str
    is_final: bool
    chunk_type: str  # "summary", "analysis", "factor", "timing", "caveat"


class ResponseFormatter:
    """
    Formats prediction responses for various output modes.
    """

    def __init__(self, include_metadata: bool = True):
        """
        Initialize response formatter.

        Args:
            include_metadata: Whether to include metadata in responses
        """
        self.include_metadata = include_metadata
        self.explanation_generator = ExplanationGenerator()

    def format(
        self,
        response: PredictionResponse,
        output_format: OutputFormat = OutputFormat.JSON
    ) -> FormattedResponse:
        """
        Format a prediction response.

        Args:
            response: PredictionResponse to format
            output_format: Desired output format

        Returns:
            FormattedResponse
        """
        try:
            if output_format == OutputFormat.JSON:
                content = self._format_json(response)
            elif output_format == OutputFormat.MARKDOWN:
                content = self._format_markdown(response)
            elif output_format == OutputFormat.HTML:
                content = self._format_html(response)
            elif output_format == OutputFormat.PLAIN:
                content = self._format_plain(response)
            else:
                content = self._format_json(response)

            return FormattedResponse(
                status=ResponseStatus.SUCCESS,
                format=output_format,
                content=content,
                metadata=self._build_metadata(response) if self.include_metadata else {},
                errors=[]
            )

        except Exception as e:
            return FormattedResponse(
                status=ResponseStatus.ERROR,
                format=output_format,
                content="",
                metadata={},
                errors=[str(e)]
            )

    def _format_json(self, response: PredictionResponse) -> str:
        """Format as JSON."""
        output = {
            "request_id": response.request_id,
            "generated_at": response.generated_at,
            "overall_confidence": response.overall_confidence,
            "chart_summary": response.chart_summary,
            "predictions": []
        }

        for prediction in response.predictions:
            pred_dict = {
                "topic": prediction.topic,
                "summary": prediction.summary,
                "detailed_analysis": prediction.detailed_analysis,
                "confidence": prediction.confidence,
                "confidence_level": prediction.confidence_level.value,
                "factors": [
                    {
                        "name": f.name,
                        "category": f.category,
                        "influence": f.influence,
                        "strength": f.strength,
                        "description": f.description
                    }
                    for f in prediction.factors
                ],
                "timing_windows": [
                    {
                        "description": tw.description,
                        "intensity": tw.intensity,
                        "triggers": tw.triggers
                    }
                    for tw in prediction.timing_windows
                ],
                "warnings": prediction.warnings,
                "suggestions": prediction.suggestions
            }
            output["predictions"].append(pred_dict)

        if self.include_metadata:
            output["metadata"] = response.metadata
            output["sources_used"] = response.sources_used

        return json.dumps(output, indent=2)

    def _format_markdown(self, response: PredictionResponse) -> str:
        """Format as Markdown."""
        lines = []

        # Header
        lines.append("# Astrological Prediction Report")
        lines.append(f"\n*Generated: {response.generated_at}*")
        lines.append(f"\n*Request ID: {response.request_id}*\n")

        # Chart Summary
        lines.append("## Chart Summary\n")
        cs = response.chart_summary
        lines.append(f"- **Ascendant:** {cs.get('lagna', 'Unknown')}")
        lines.append(f"- **Moon Sign:** {cs.get('moon_sign', 'Unknown')}")
        lines.append(f"- **Sun Sign:** {cs.get('sun_sign', 'Unknown')}")
        lines.append(f"- **Nakshatra:** {cs.get('nakshatra', 'Unknown')}")
        lines.append(f"- **Current Dasha:** {cs.get('current_dasha', 'Unknown')}")
        lines.append(f"- **Yoga Count:** {cs.get('yoga_count', 0)}")
        lines.append("")

        # Overall Confidence
        confidence_pct = response.overall_confidence * 100
        lines.append(f"**Overall Assessment Confidence:** {confidence_pct:.0f}%\n")

        # Predictions
        for prediction in response.predictions:
            lines.append(f"## {prediction.topic.title()} Analysis\n")

            # Summary
            lines.append(f"### Summary\n{prediction.summary}\n")

            # Confidence
            conf_pct = prediction.confidence * 100
            conf_level = prediction.confidence_level.value.replace("_", " ").title()
            lines.append(f"**Confidence:** {conf_pct:.0f}% ({conf_level})\n")

            # Key Factors
            lines.append("### Key Factors\n")
            positive_factors = [f for f in prediction.factors if f.influence == "positive"]
            negative_factors = [f for f in prediction.factors if f.influence == "negative"]

            if positive_factors:
                lines.append("**Supportive Factors:**")
                for f in sorted(positive_factors, key=lambda x: x.strength, reverse=True)[:3]:
                    lines.append(f"- {f.name} ({f.strength:.0%}): {f.description}")
                lines.append("")

            if negative_factors:
                lines.append("**Challenging Factors:**")
                for f in sorted(negative_factors, key=lambda x: x.strength, reverse=True)[:2]:
                    lines.append(f"- {f.name} ({f.strength:.0%}): {f.description}")
                lines.append("")

            # Timing
            if prediction.timing_windows:
                lines.append("### Timing Indicators\n")
                for tw in prediction.timing_windows:
                    lines.append(f"- {tw.description}")
                lines.append("")

            # Suggestions
            if prediction.suggestions:
                lines.append("### Suggestions\n")
                for s in prediction.suggestions:
                    lines.append(f"- {s}")
                lines.append("")

            # Warnings
            if prediction.warnings:
                lines.append("### Important Notes\n")
                for w in prediction.warnings:
                    lines.append(f"- {w}")
                lines.append("")

        # Footer
        lines.append("---")
        lines.append("\n*This report is generated using Vedic astrological principles. ")
        lines.append("Predictions indicate tendencies and should be considered alongside ")
        lines.append("personal judgment and circumstances.*")

        return "\n".join(lines)

    def _format_html(self, response: PredictionResponse) -> str:
        """Format as HTML."""
        html_parts = []

        html_parts.append("<!DOCTYPE html>")
        html_parts.append("<html><head>")
        html_parts.append("<meta charset='UTF-8'>")
        html_parts.append("<title>Astrological Prediction Report</title>")
        html_parts.append("<style>")
        html_parts.append("body { font-family: Georgia, serif; max-width: 800px; margin: 0 auto; padding: 20px; }")
        html_parts.append("h1 { color: #2c3e50; border-bottom: 2px solid #3498db; }")
        html_parts.append("h2 { color: #34495e; }")
        html_parts.append(".factor-positive { color: #27ae60; }")
        html_parts.append(".factor-negative { color: #e74c3c; }")
        html_parts.append(".confidence { background: #f8f9fa; padding: 10px; border-radius: 5px; }")
        html_parts.append(".warning { background: #fff3cd; padding: 10px; border-left: 4px solid #ffc107; }")
        html_parts.append("</style>")
        html_parts.append("</head><body>")

        html_parts.append("<h1>Astrological Prediction Report</h1>")
        html_parts.append(f"<p><em>Generated: {response.generated_at}</em></p>")

        # Chart Summary
        html_parts.append("<h2>Chart Summary</h2>")
        html_parts.append("<ul>")
        cs = response.chart_summary
        html_parts.append(f"<li><strong>Ascendant:</strong> {cs.get('lagna', 'Unknown')}</li>")
        html_parts.append(f"<li><strong>Moon Sign:</strong> {cs.get('moon_sign', 'Unknown')}</li>")
        html_parts.append(f"<li><strong>Current Dasha:</strong> {cs.get('current_dasha', 'Unknown')}</li>")
        html_parts.append("</ul>")

        # Predictions
        for prediction in response.predictions:
            html_parts.append(f"<h2>{prediction.topic.title()} Analysis</h2>")
            html_parts.append(f"<p>{prediction.summary}</p>")

            conf_pct = prediction.confidence * 100
            html_parts.append(f"<div class='confidence'>Confidence: {conf_pct:.0f}%</div>")

            # Factors
            html_parts.append("<h3>Key Factors</h3><ul>")
            for f in sorted(prediction.factors, key=lambda x: x.strength, reverse=True)[:5]:
                css_class = "factor-positive" if f.influence == "positive" else "factor-negative" if f.influence == "negative" else ""
                html_parts.append(f"<li class='{css_class}'><strong>{f.name}</strong>: {f.description}</li>")
            html_parts.append("</ul>")

            # Warnings
            if prediction.warnings:
                html_parts.append("<h3>Important Notes</h3>")
                for w in prediction.warnings:
                    html_parts.append(f"<div class='warning'>{w}</div>")

        html_parts.append("</body></html>")

        return "\n".join(html_parts)

    def _format_plain(self, response: PredictionResponse) -> str:
        """Format as plain text."""
        lines = []

        lines.append("ASTROLOGICAL PREDICTION REPORT")
        lines.append("=" * 40)
        lines.append(f"Generated: {response.generated_at}")
        lines.append("")

        # Chart Summary
        lines.append("CHART SUMMARY")
        lines.append("-" * 20)
        cs = response.chart_summary
        lines.append(f"Ascendant: {cs.get('lagna', 'Unknown')}")
        lines.append(f"Moon Sign: {cs.get('moon_sign', 'Unknown')}")
        lines.append(f"Current Dasha: {cs.get('current_dasha', 'Unknown')}")
        lines.append("")

        # Predictions
        for prediction in response.predictions:
            lines.append(f"{prediction.topic.upper()} ANALYSIS")
            lines.append("-" * 20)
            lines.append(prediction.summary)
            lines.append("")

            conf_pct = prediction.confidence * 100
            lines.append(f"Confidence: {conf_pct:.0f}%")
            lines.append("")

            lines.append("Key Factors:")
            for f in prediction.factors[:5]:
                sign = "+" if f.influence == "positive" else "-" if f.influence == "negative" else " "
                lines.append(f"  [{sign}] {f.name}: {f.description}")
            lines.append("")

        return "\n".join(lines)

    def _build_metadata(self, response: PredictionResponse) -> Dict:
        """Build metadata dictionary."""
        return {
            "request_id": response.request_id,
            "generated_at": response.generated_at,
            "prediction_count": len(response.predictions),
            "sources_count": len(response.sources_used),
            **response.metadata
        }

    def stream_response(
        self,
        response: PredictionResponse
    ) -> Generator[StreamChunk, None, None]:
        """
        Generate streaming chunks for a response.

        Args:
            response: PredictionResponse to stream

        Yields:
            StreamChunk objects
        """
        chunk_id = 0

        # Summary chunk
        for prediction in response.predictions:
            yield StreamChunk(
                chunk_id=chunk_id,
                content=prediction.summary,
                is_final=False,
                chunk_type="summary"
            )
            chunk_id += 1

            # Analysis chunks
            analysis_parts = prediction.detailed_analysis.split("\n\n")
            for part in analysis_parts:
                if part.strip():
                    yield StreamChunk(
                        chunk_id=chunk_id,
                        content=part,
                        is_final=False,
                        chunk_type="analysis"
                    )
                    chunk_id += 1

            # Factor chunks
            for factor in prediction.factors[:5]:
                factor_text = f"{factor.name}: {factor.description}"
                yield StreamChunk(
                    chunk_id=chunk_id,
                    content=factor_text,
                    is_final=False,
                    chunk_type="factor"
                )
                chunk_id += 1

            # Warning chunks
            for warning in prediction.warnings:
                yield StreamChunk(
                    chunk_id=chunk_id,
                    content=warning,
                    is_final=False,
                    chunk_type="caveat"
                )
                chunk_id += 1

        # Final chunk
        yield StreamChunk(
            chunk_id=chunk_id,
            content="[END]",
            is_final=True,
            chunk_type="end"
        )

    def format_error(
        self,
        error: Exception,
        request_id: Optional[str] = None
    ) -> FormattedResponse:
        """
        Format an error response.

        Args:
            error: The exception that occurred
            request_id: Optional request ID

        Returns:
            FormattedResponse with error
        """
        error_content = {
            "status": "error",
            "error_type": type(error).__name__,
            "message": str(error),
            "request_id": request_id or "unknown"
        }

        return FormattedResponse(
            status=ResponseStatus.ERROR,
            format=OutputFormat.JSON,
            content=json.dumps(error_content, indent=2),
            metadata={"request_id": request_id} if request_id else {},
            errors=[str(error)]
        )

    def format_partial(
        self,
        response: PredictionResponse,
        completed_topics: List[str],
        pending_topics: List[str]
    ) -> FormattedResponse:
        """
        Format a partial response (some topics complete).

        Args:
            response: Partial PredictionResponse
            completed_topics: Topics that completed
            pending_topics: Topics still pending

        Returns:
            FormattedResponse with partial status
        """
        content = self._format_json(response)

        # Add partial status info
        partial_info = {
            "partial_status": {
                "completed_topics": completed_topics,
                "pending_topics": pending_topics,
                "completion_percentage": len(completed_topics) / (len(completed_topics) + len(pending_topics)) * 100
            }
        }

        # Merge with content
        content_dict = json.loads(content)
        content_dict.update(partial_info)

        return FormattedResponse(
            status=ResponseStatus.PARTIAL,
            format=OutputFormat.JSON,
            content=json.dumps(content_dict, indent=2),
            metadata={"partial": True},
            errors=[]
        )


class APIResponseBuilder:
    """Builds API-ready responses."""

    def __init__(self):
        """Initialize API response builder."""
        self.formatter = ResponseFormatter()

    def build_success(
        self,
        data: Any,
        message: str = "Success"
    ) -> Dict:
        """Build success response."""
        return {
            "success": True,
            "message": message,
            "data": data,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    def build_error(
        self,
        error: str,
        code: int = 400,
        details: Optional[Dict] = None
    ) -> Dict:
        """Build error response."""
        response = {
            "success": False,
            "error": {
                "message": error,
                "code": code
            },
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        if details:
            response["error"]["details"] = details

        return response

    def build_prediction_response(
        self,
        prediction_response: PredictionResponse,
        include_raw: bool = False
    ) -> Dict:
        """Build prediction API response."""
        formatted = self.formatter.format(prediction_response, OutputFormat.JSON)

        response = self.build_success(
            data=json.loads(formatted.content),
            message="Prediction generated successfully"
        )

        if include_raw:
            response["_raw"] = {
                "factors_count": sum(len(p.factors) for p in prediction_response.predictions),
                "sources": prediction_response.sources_used
            }

        return response


def create_formatter(include_metadata: bool = True) -> ResponseFormatter:
    """Create a response formatter instance."""
    return ResponseFormatter(include_metadata)


def format_prediction(
    response: PredictionResponse,
    format_type: str = "json"
) -> str:
    """
    Convenience function to format a prediction response.

    Args:
        response: PredictionResponse to format
        format_type: "json", "markdown", "html", or "plain"

    Returns:
        Formatted string
    """
    formatter = ResponseFormatter()
    output_format = OutputFormat(format_type)

    result = formatter.format(response, output_format)
    return result.content
