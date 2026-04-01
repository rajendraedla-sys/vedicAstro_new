"""
JyotishAI End-to-End Pipeline

Complete prediction pipeline that connects:
1. Chart Input -> Calculations
2. Calculations -> Yoga Detection
3. Chart + Yogas -> Research Context
4. Context -> Prediction Generation
5. Predictions -> Formatted Output

Supports batch processing and streaming.
"""

from typing import Dict, List, Optional, Any, Generator, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import time

from config import get_config, JyotishAIConfig
from jyotishai import JyotishAI, BirthData, AnalysisResult, ChartData


logger = logging.getLogger(__name__)


class PipelineStage(Enum):
    """Pipeline stages."""
    INPUT_VALIDATION = "input_validation"
    CHART_CALCULATION = "chart_calculation"
    YOGA_DETECTION = "yoga_detection"
    DIVISIONAL_CHARTS = "divisional_charts"
    DASHA_CALCULATION = "dasha_calculation"
    ASHTAKAVARGA = "ashtakavarga"
    RESEARCH_CONTEXT = "research_context"
    PREDICTION_GENERATION = "prediction_generation"
    OUTPUT_FORMATTING = "output_formatting"
    COMPLETE = "complete"


@dataclass
class StageResult:
    """Result from a pipeline stage."""
    stage: PipelineStage
    success: bool
    data: Any
    error: Optional[str] = None
    duration_ms: float = 0


@dataclass
class PipelineResult:
    """Complete pipeline result."""
    success: bool
    stages: List[StageResult]
    final_output: Optional[AnalysisResult] = None
    formatted_output: Optional[str] = None
    total_duration_ms: float = 0
    metadata: Dict = field(default_factory=dict)

    @property
    def failed_stages(self) -> List[StageResult]:
        """Get list of failed stages."""
        return [s for s in self.stages if not s.success]

    @property
    def stage_timings(self) -> Dict[str, float]:
        """Get timing for each stage."""
        return {s.stage.value: s.duration_ms for s in self.stages}


@dataclass
class PipelineConfig:
    """Pipeline configuration."""
    skip_divisional: bool = False
    skip_ashtakavarga: bool = False
    skip_research: bool = False
    topics: List[str] = field(default_factory=lambda: ["general"])
    output_format: str = "markdown"
    fail_fast: bool = True
    timeout_seconds: int = 60


class PipelineHooks:
    """Hooks for pipeline events."""

    def __init__(self):
        self._on_stage_start: List[Callable] = []
        self._on_stage_complete: List[Callable] = []
        self._on_error: List[Callable] = []
        self._on_complete: List[Callable] = []

    def on_stage_start(self, callback: Callable):
        """Register stage start callback."""
        self._on_stage_start.append(callback)
        return callback

    def on_stage_complete(self, callback: Callable):
        """Register stage complete callback."""
        self._on_stage_complete.append(callback)
        return callback

    def on_error(self, callback: Callable):
        """Register error callback."""
        self._on_error.append(callback)
        return callback

    def on_complete(self, callback: Callable):
        """Register completion callback."""
        self._on_complete.append(callback)
        return callback

    def emit_stage_start(self, stage: PipelineStage):
        for cb in self._on_stage_start:
            try:
                cb(stage)
            except Exception as e:
                logger.warning(f"Hook error: {e}")

    def emit_stage_complete(self, result: StageResult):
        for cb in self._on_stage_complete:
            try:
                cb(result)
            except Exception as e:
                logger.warning(f"Hook error: {e}")

    def emit_error(self, stage: PipelineStage, error: Exception):
        for cb in self._on_error:
            try:
                cb(stage, error)
            except Exception as e:
                logger.warning(f"Hook error: {e}")

    def emit_complete(self, result: PipelineResult):
        for cb in self._on_complete:
            try:
                cb(result)
            except Exception as e:
                logger.warning(f"Hook error: {e}")


class JyotishPipeline:
    """
    End-to-end prediction pipeline.

    Orchestrates the complete flow from birth data to predictions.
    """

    def __init__(
        self,
        app: Optional[JyotishAI] = None,
        config: Optional[PipelineConfig] = None
    ):
        """
        Initialize pipeline.

        Args:
            app: JyotishAI application instance
            config: Pipeline configuration
        """
        self.app = app or JyotishAI()
        self.config = config or PipelineConfig()
        self.hooks = PipelineHooks()

    def run(
        self,
        birth_data: BirthData,
        config: Optional[PipelineConfig] = None
    ) -> PipelineResult:
        """
        Run the complete pipeline.

        Args:
            birth_data: Birth data input
            config: Optional override configuration

        Returns:
            PipelineResult with all stage results
        """
        cfg = config or self.config
        stages: List[StageResult] = []
        start_time = time.time()
        context: Dict[str, Any] = {"birth_data": birth_data}

        try:
            # Stage 1: Input Validation
            result = self._run_stage(
                PipelineStage.INPUT_VALIDATION,
                lambda: self._validate_input(birth_data),
                cfg.fail_fast
            )
            stages.append(result)
            if not result.success and cfg.fail_fast:
                return self._create_result(stages, start_time, False)

            # Stage 2: Chart Calculation
            result = self._run_stage(
                PipelineStage.CHART_CALCULATION,
                lambda: self._calculate_chart(birth_data),
                cfg.fail_fast
            )
            stages.append(result)
            if not result.success and cfg.fail_fast:
                return self._create_result(stages, start_time, False)
            context["chart"] = result.data
            context["chart_data"] = result.data.to_dict() if hasattr(result.data, 'to_dict') else result.data

            # Stage 3: Yoga Detection
            result = self._run_stage(
                PipelineStage.YOGA_DETECTION,
                lambda: self._detect_yogas(context["chart"]),
                cfg.fail_fast
            )
            stages.append(result)
            if result.success:
                context["yogas"] = result.data
                context["chart_data"]["yogas"] = result.data

            # Stage 4: Divisional Charts (optional)
            if not cfg.skip_divisional:
                result = self._run_stage(
                    PipelineStage.DIVISIONAL_CHARTS,
                    lambda: self._calculate_divisional(context["chart"]),
                    fail_fast=False
                )
                stages.append(result)
                if result.success:
                    context["divisional"] = result.data

            # Stage 5: Dasha Calculation
            result = self._run_stage(
                PipelineStage.DASHA_CALCULATION,
                lambda: self._calculate_dasha(context["chart"]),
                fail_fast=False
            )
            stages.append(result)
            if result.success:
                context["dasha"] = result.data
                context["chart_data"]["dasha"] = result.data

            # Stage 6: Ashtakavarga (optional)
            if not cfg.skip_ashtakavarga:
                result = self._run_stage(
                    PipelineStage.ASHTAKAVARGA,
                    lambda: self._calculate_ashtakavarga(context["chart"]),
                    fail_fast=False
                )
                stages.append(result)
                if result.success:
                    context["ashtakavarga"] = result.data

            # Stage 7: Research Context (optional)
            if not cfg.skip_research:
                result = self._run_stage(
                    PipelineStage.RESEARCH_CONTEXT,
                    lambda: self._get_research_context(context["chart_data"]),
                    fail_fast=False
                )
                stages.append(result)
                if result.success:
                    context["research"] = result.data

            # Stage 8: Prediction Generation
            result = self._run_stage(
                PipelineStage.PREDICTION_GENERATION,
                lambda: self._generate_predictions(context["chart_data"], cfg.topics),
                cfg.fail_fast
            )
            stages.append(result)
            if result.success:
                context["predictions"] = result.data

            # Stage 9: Output Formatting
            analysis_result = self._create_analysis_result(context, birth_data)
            result = self._run_stage(
                PipelineStage.OUTPUT_FORMATTING,
                lambda: self._format_output(analysis_result, cfg.output_format),
                fail_fast=False
            )
            stages.append(result)

            # Create final result
            pipeline_result = self._create_result(
                stages,
                start_time,
                True,
                final_output=analysis_result,
                formatted_output=result.data if result.success else None
            )

            self.hooks.emit_complete(pipeline_result)
            return pipeline_result

        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            return self._create_result(stages, start_time, False, error=str(e))

    def run_streaming(
        self,
        birth_data: BirthData,
        config: Optional[PipelineConfig] = None
    ) -> Generator[StageResult, None, PipelineResult]:
        """
        Run pipeline with streaming stage results.

        Args:
            birth_data: Birth data input
            config: Optional override configuration

        Yields:
            StageResult for each completed stage

        Returns:
            Final PipelineResult
        """
        cfg = config or self.config
        stages: List[StageResult] = []
        start_time = time.time()
        context: Dict[str, Any] = {"birth_data": birth_data}

        # Stage 1: Input Validation
        result = self._run_stage(
            PipelineStage.INPUT_VALIDATION,
            lambda: self._validate_input(birth_data),
            cfg.fail_fast
        )
        stages.append(result)
        yield result
        if not result.success and cfg.fail_fast:
            return self._create_result(stages, start_time, False)

        # Stage 2: Chart Calculation
        result = self._run_stage(
            PipelineStage.CHART_CALCULATION,
            lambda: self._calculate_chart(birth_data),
            cfg.fail_fast
        )
        stages.append(result)
        yield result
        if not result.success and cfg.fail_fast:
            return self._create_result(stages, start_time, False)
        context["chart"] = result.data
        context["chart_data"] = result.data.to_dict() if hasattr(result.data, 'to_dict') else result.data

        # Stage 3: Yoga Detection
        result = self._run_stage(
            PipelineStage.YOGA_DETECTION,
            lambda: self._detect_yogas(context["chart"]),
            cfg.fail_fast
        )
        stages.append(result)
        yield result
        if result.success:
            context["yogas"] = result.data
            context["chart_data"]["yogas"] = result.data

        # Stage 4: Dasha
        result = self._run_stage(
            PipelineStage.DASHA_CALCULATION,
            lambda: self._calculate_dasha(context["chart"]),
            fail_fast=False
        )
        stages.append(result)
        yield result
        if result.success:
            context["dasha"] = result.data
            context["chart_data"]["dasha"] = result.data

        # Stage 5: Predictions
        result = self._run_stage(
            PipelineStage.PREDICTION_GENERATION,
            lambda: self._generate_predictions(context["chart_data"], cfg.topics),
            cfg.fail_fast
        )
        stages.append(result)
        yield result
        if result.success:
            context["predictions"] = result.data

        # Final result
        analysis_result = self._create_analysis_result(context, birth_data)
        return self._create_result(
            stages,
            start_time,
            True,
            final_output=analysis_result
        )

    def _run_stage(
        self,
        stage: PipelineStage,
        func: Callable,
        fail_fast: bool = True
    ) -> StageResult:
        """Run a single pipeline stage."""
        self.hooks.emit_stage_start(stage)
        start = time.time()

        try:
            data = func()
            duration = (time.time() - start) * 1000
            result = StageResult(
                stage=stage,
                success=True,
                data=data,
                duration_ms=duration
            )
        except Exception as e:
            duration = (time.time() - start) * 1000
            logger.error(f"Stage {stage.value} failed: {e}")
            self.hooks.emit_error(stage, e)
            result = StageResult(
                stage=stage,
                success=False,
                data=None,
                error=str(e),
                duration_ms=duration
            )

        self.hooks.emit_stage_complete(result)
        return result

    def _validate_input(self, birth_data: BirthData) -> Dict:
        """Validate input data."""
        errors = []

        if birth_data.year < 1 or birth_data.year > 2100:
            errors.append("Year must be between 1 and 2100")
        if birth_data.month < 1 or birth_data.month > 12:
            errors.append("Month must be between 1 and 12")
        if birth_data.day < 1 or birth_data.day > 31:
            errors.append("Day must be between 1 and 31")
        if birth_data.hour < 0 or birth_data.hour > 23:
            errors.append("Hour must be between 0 and 23")
        if birth_data.minute < 0 or birth_data.minute > 59:
            errors.append("Minute must be between 0 and 59")

        if errors:
            raise ValueError("; ".join(errors))

        return {"valid": True}

    def _calculate_chart(self, birth_data: BirthData) -> ChartData:
        """Calculate chart."""
        return self.app.calculate_chart(birth_data)

    def _detect_yogas(self, chart: ChartData) -> List[Dict]:
        """Detect yogas."""
        return self.app.detect_yogas(chart)

    def _calculate_divisional(self, chart: ChartData) -> Dict:
        """Calculate divisional charts."""
        return self.app.calculate_divisional_charts(chart)

    def _calculate_dasha(self, chart: ChartData) -> Dict:
        """Calculate dasha."""
        return self.app.calculate_dasha(chart)

    def _calculate_ashtakavarga(self, chart: ChartData) -> Dict:
        """Calculate ashtakavarga."""
        return self.app.calculate_ashtakavarga(chart)

    def _get_research_context(self, chart_data: Dict) -> Dict:
        """Get research context."""
        return self.app._get_research_context(chart_data)

    def _generate_predictions(self, chart_data: Dict, topics: List[str]) -> Dict:
        """Generate predictions."""
        return self.app._generate_predictions(chart_data, topics)

    def _format_output(self, result: AnalysisResult, format: str) -> str:
        """Format output."""
        return self.app.format_analysis(result, format)

    def _create_analysis_result(
        self,
        context: Dict,
        birth_data: BirthData
    ) -> AnalysisResult:
        """Create AnalysisResult from context."""
        return AnalysisResult(
            chart=context.get("chart_data", {}),
            yogas=context.get("yogas", []),
            divisional_charts=context.get("divisional", {}),
            dasha=context.get("dasha", {}),
            ashtakavarga=context.get("ashtakavarga", {}),
            predictions=context.get("predictions", {}),
            research_context=context.get("research", {}),
            metadata={
                "generated_at": datetime.now().isoformat(),
                "name": birth_data.name
            }
        )

    def _create_result(
        self,
        stages: List[StageResult],
        start_time: float,
        success: bool,
        final_output: Optional[AnalysisResult] = None,
        formatted_output: Optional[str] = None,
        error: Optional[str] = None
    ) -> PipelineResult:
        """Create pipeline result."""
        return PipelineResult(
            success=success,
            stages=stages,
            final_output=final_output,
            formatted_output=formatted_output,
            total_duration_ms=(time.time() - start_time) * 1000,
            metadata={"error": error} if error else {}
        )


class BatchPipeline:
    """
    Batch processing pipeline for multiple charts.
    """

    def __init__(self, pipeline: Optional[JyotishPipeline] = None):
        """Initialize batch pipeline."""
        self.pipeline = pipeline or JyotishPipeline()

    def process_batch(
        self,
        birth_data_list: List[BirthData],
        config: Optional[PipelineConfig] = None
    ) -> List[PipelineResult]:
        """
        Process multiple charts.

        Args:
            birth_data_list: List of birth data
            config: Pipeline configuration

        Returns:
            List of pipeline results
        """
        results = []
        for i, birth_data in enumerate(birth_data_list):
            logger.info(f"Processing chart {i + 1}/{len(birth_data_list)}")
            result = self.pipeline.run(birth_data, config)
            results.append(result)
        return results

    def process_batch_summary(
        self,
        birth_data_list: List[BirthData],
        config: Optional[PipelineConfig] = None
    ) -> Dict:
        """
        Process batch and return summary.

        Args:
            birth_data_list: List of birth data
            config: Pipeline configuration

        Returns:
            Summary statistics
        """
        results = self.process_batch(birth_data_list, config)

        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful
        total_time = sum(r.total_duration_ms for r in results)

        return {
            "total_processed": len(results),
            "successful": successful,
            "failed": failed,
            "success_rate": successful / len(results) if results else 0,
            "total_time_ms": total_time,
            "average_time_ms": total_time / len(results) if results else 0
        }


# =============================================================================
# Convenience Functions
# =============================================================================

def create_pipeline(config: Optional[PipelineConfig] = None) -> JyotishPipeline:
    """Create a pipeline instance."""
    return JyotishPipeline(config=config)


def run_pipeline(
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int,
    latitude: float = 0.0,
    longitude: float = 0.0,
    timezone: float = 0.0,
    topics: Optional[List[str]] = None
) -> PipelineResult:
    """
    Run pipeline with simple arguments.

    Args:
        year, month, day, hour, minute: Birth time
        latitude, longitude: Birth location
        timezone: Timezone offset
        topics: Prediction topics

    Returns:
        PipelineResult
    """
    birth_data = BirthData(
        year=year,
        month=month,
        day=day,
        hour=hour,
        minute=minute,
        latitude=latitude,
        longitude=longitude,
        timezone=timezone
    )

    config = PipelineConfig(topics=topics or ["general"])
    pipeline = JyotishPipeline(config=config)
    return pipeline.run(birth_data)
