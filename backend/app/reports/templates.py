"""Reusable report template metadata."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ReportTemplate:
    key: str
    display_name: str
    sections: tuple[str, ...]


SOC_INVESTIGATION_TEMPLATE = ReportTemplate(
    key="soc_investigation",
    display_name="SOC Investigation Report",
    sections=(
        "executive_summary",
        "scope",
        "timeline",
        "findings",
        "evidence",
        "statistics",
        "charts",
        "analysis",
        "recommendations",
        "appendix",
    ),
)


def get_template(key: str) -> ReportTemplate:
    if key == SOC_INVESTIGATION_TEMPLATE.key:
        return SOC_INVESTIGATION_TEMPLATE
    raise ValueError(f"Unsupported report template: {key}")
