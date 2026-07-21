"""Report export adapters."""

import logging
from io import BytesIO

from app.reports.models import ReportDocument
from app.reports.renderer import render_html

logger = logging.getLogger(__name__)


class ReportExporter:
    """Export the same document through independently replaceable formats."""

    def export(self, document: ReportDocument, export_format: str) -> tuple[bytes, str, str]:
        if export_format == "html":
            logger.info(
                "report_exported", extra={"session_id": document.session_id, "export_type": "html"}
            )
            return (
                render_html(document).encode("utf-8"),
                "text/html; charset=utf-8",
                f"{document.report_id}.html",
            )
        if export_format == "pdf":
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import inch
            from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

            stream = BytesIO()
            pdf = SimpleDocTemplate(
                stream,
                pagesize=letter,
                rightMargin=0.65 * inch,
                leftMargin=0.65 * inch,
                topMargin=0.6 * inch,
                bottomMargin=0.6 * inch,
            )
            styles = getSampleStyleSheet()
            story = [Paragraph(document.title, styles["Title"]), Spacer(1, 12)]
            for heading, value in (
                ("Executive Summary", document.executive_summary),
                ("Investigation Scope", document.investigation_scope),
                ("AI Analysis", document.ai_analysis),
            ):
                story.extend(
                    [
                        Paragraph(heading, styles["Heading2"]),
                        Paragraph(value, styles["BodyText"]),
                        Spacer(1, 8),
                    ]
                )
            for heading, values in (
                ("Findings", document.findings),
                ("Recommendations", document.recommendations),
            ):
                story.append(Paragraph(heading, styles["Heading2"]))
                story.extend(
                    Paragraph(f"• {value}", styles["BodyText"])
                    for value in values or ["None recorded"]
                )
            pdf.build(story)
            logger.info(
                "report_exported", extra={"session_id": document.session_id, "export_type": "pdf"}
            )
            return stream.getvalue(), "application/pdf", f"{document.report_id}.pdf"
        raise ValueError(f"Unsupported export format: {export_format}")
