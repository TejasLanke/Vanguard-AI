"""Chart-ready models independent of the frontend."""

from typing import Literal

from pydantic import BaseModel, Field

ChartType = Literal["line", "bar", "pie", "table", "placeholder"]


class ChartPoint(BaseModel):
    label: str
    value: float
    metadata: dict[str, object] = Field(default_factory=dict)


class ChartSeries(BaseModel):
    name: str
    points: list[ChartPoint] = Field(default_factory=list)


class ChartSpec(BaseModel):
    chart_id: str
    title: str
    chart_type: ChartType
    series: list[ChartSeries] = Field(default_factory=list)
    source_tool: str | None = None
    available: bool = True
    note: str | None = None
