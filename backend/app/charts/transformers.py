"""Convert Elasticsearch aggregation structures into chart points."""

from collections.abc import Mapping
from typing import cast
from uuid import uuid4

from app.ai.models import ToolExecution
from app.charts.models import ChartPoint, ChartSeries, ChartSpec, ChartType


def _bucket_series(name: str, aggregation: Mapping[str, object]) -> ChartSeries | None:
    buckets = aggregation.get("buckets")
    if not isinstance(buckets, list):
        return None
    points: list[ChartPoint] = []
    for item in buckets:
        if not isinstance(item, Mapping):
            continue
        label = item.get("key_as_string", item.get("key"))
        value = item.get("doc_count", item.get("value", 0))
        if label is None or not isinstance(value, (int, float)):
            continue
        points.append(ChartPoint(label=str(label), value=float(value)))
    return ChartSeries(name=name, points=points) if points else None


def _find_buckets(value: object, path: str = "") -> list[tuple[str, ChartSeries]]:
    if not isinstance(value, Mapping):
        return []
    found: list[tuple[str, ChartSeries]] = []
    series = _bucket_series(path or "aggregation", value)
    if series:
        found.append((path or "aggregation", series))
    for key, child in value.items():
        if isinstance(child, Mapping):
            found.extend(_find_buckets(child, str(key)))
    return found


def build_chart_specs(tool_results: list[ToolExecution]) -> list[ChartSpec]:
    specs: list[ChartSpec] = []
    for execution in tool_results:
        aggregations = execution.result.get("aggregations")
        if not isinstance(aggregations, Mapping):
            continue
        for name, series in _find_buckets(aggregations):
            lowered = name.lower()
            title = (
                "Event Count Over Time"
                if any(token in lowered for token in ("time", "date", "histogram"))
                else f"{name.replace('_', ' ').title()} Distribution"
            )
            chart_type = "line" if "time" in title.lower() else "bar"
            specs.append(
                ChartSpec(
                    chart_id=str(uuid4()),
                    title=title,
                    chart_type=cast(ChartType, chart_type),
                    series=[series],
                    source_tool=execution.name,
                )
            )
    if not specs:
        specs.append(
            ChartSpec(
                chart_id=str(uuid4()),
                title="Geographic Distribution",
                chart_type="placeholder",
                source_tool="structured-results",
                available=False,
                note="No geographic aggregation was returned by the investigation.",
            )
        )
    return specs
