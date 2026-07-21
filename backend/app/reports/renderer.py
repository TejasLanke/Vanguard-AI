"""HTML renderer for report documents."""

from html import escape

from app.reports.models import ReportDocument


def render_html(document: ReportDocument) -> str:
    def items(values: list[str]) -> str:
        return "".join(f"<li>{escape(value)}</li>" for value in values) or "<li>None recorded</li>"

    timeline = "".join(
        f"<tr><td>{escape(event.timestamp.isoformat())}</td><td>{escape(event.label)}</td><td>{escape(event.detail)}</td></tr>"
        for event in document.timeline
    )
    evidence = "".join(
        f"<tr><td>{escape(item.get('tool', 'unknown'))}</td><td><pre>{escape(str(item.get('result', {})))}</pre></td></tr>"
        for item in document.evidence
    )
    charts = "".join(
        f"<h3>{escape(chart.title)}</h3><p>{escape(chart.note or '')}</p>"
        for chart in document.charts
    )
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>{escape(document.title)}</title><style>body{{font-family:Arial,sans-serif;max-width:980px;margin:40px auto;color:#172033}}section{{margin:28px 0}}table{{width:100%;border-collapse:collapse}}td,th{{border:1px solid #ccd3df;padding:8px;text-align:left}}pre{{white-space:pre-wrap}}</style></head><body><h1>{escape(document.title)}</h1><p>Generated {escape(document.generated_at.isoformat())}</p><section><h2>Executive Summary</h2><p>{escape(document.executive_summary)}</p></section><section><h2>Investigation Scope</h2><p>{escape(document.investigation_scope)}</p></section><section><h2>Timeline</h2><table><tr><th>Time</th><th>Event</th><th>Detail</th></tr>{timeline}</table></section><section><h2>Findings</h2><ul>{items(document.findings)}</ul></section><section><h2>Evidence</h2><table><tr><th>Tool</th><th>Result</th></tr>{evidence}</table></section><section><h2>Statistics</h2><pre>{escape(str(document.statistics))}</pre></section><section><h2>Charts</h2>{charts}</section><section><h2>AI Analysis</h2><p>{escape(document.ai_analysis)}</p></section><section><h2>Recommendations</h2><ul>{items(document.recommendations)}</ul></section><section><h2>Appendix</h2><pre>{escape(str(document.appendix))}</pre></section></body></html>"""
