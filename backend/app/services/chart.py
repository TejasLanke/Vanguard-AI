"""Chart service boundary."""

from app.ai.models import ToolExecution
from app.charts.builders import ChartBuilder
from app.charts.models import ChartSpec


class ChartService:
    def __init__(self, builder: ChartBuilder) -> None:
        self.builder = builder

    def build_charts(self, tool_results: list[ToolExecution]) -> list[ChartSpec]:
        return self.builder.build(tool_results)
