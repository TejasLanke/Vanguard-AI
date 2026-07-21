"""Chart builder facade."""

import logging

from app.ai.models import ToolExecution
from app.charts.models import ChartSpec
from app.charts.transformers import build_chart_specs

logger = logging.getLogger(__name__)


class ChartBuilder:
    """Build reusable chart specifications from structured tool results."""

    def build(self, tool_results: list[ToolExecution]) -> list[ChartSpec]:
        specs = build_chart_specs(tool_results)
        logger.info("charts_generated", extra={"chart_count": len(specs)})
        return specs
