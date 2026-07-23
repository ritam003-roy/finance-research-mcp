"""Markdown and lightweight PDF report export utilities."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class ReportExportError(RuntimeError):
    """Raised when a requested report cannot be written safely."""


def company_report_markdown(analysis: dict[str, Any], analyst_brief: dict[str, Any] | None = None) -> str:
    """Build a portable Markdown research report from structured analysis."""
    title = analysis.get("entity_name") or "Company"
    score = analysis.get("overall_financial_health_score", "Unavailable")
    lines = [f"# {title} financial research report", "", f"Financial health score: **{score}/100**", "", "## Investment summary", str(analysis.get("investment_summary", "Unavailable")), "", "## Strengths"]
    lines.extend(f"- {item}" for item in analysis.get("strengths", []) or ["No strengths identified from available data."])
    lines.extend(["", "## Risks"])
    lines.extend(f"- {item}" for item in analysis.get("investment_risks", []) or ["No risks identified from available data."])
    if analyst_brief:
        lines.extend(["", "## Analyst brief", str(analyst_brief.get("research_brief", "Unavailable"))])
    lines.extend(["", "## Disclosure", "This report uses SEC-reported data and is not investment advice."])
    return "\n".join(lines) + "\n"


def export_markdown(markdown: str, output_path: str) -> str:
    """Write Markdown to a caller-selected path within the current workspace."""
    destination = _safe_output_path(output_path, ".md")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(markdown, encoding="utf-8")
    logger.info("Wrote Markdown report to %s.", destination)
    return str(destination)


def export_pdf(markdown: str, output_path: str) -> str:
    """Write a simple text PDF, using ReportLab when it is installed."""
    destination = _safe_output_path(output_path, ".pdf")
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        from reportlab.lib.pagesizes import LETTER
        from reportlab.pdfgen.canvas import Canvas
    except ImportError:
        _write_minimal_pdf(destination, markdown)
    else:
        canvas = Canvas(str(destination), pagesize=LETTER)
        _, height = LETTER
        y = height - 54
        for line in markdown.splitlines():
            canvas.drawString(54, y, line[:110])
            y -= 14
            if y < 54:
                canvas.showPage(); y = height - 54
        canvas.save()
    logger.info("Wrote PDF report to %s.", destination)
    return str(destination)


def _safe_output_path(output_path: str, suffix: str) -> Path:
    destination = Path(output_path)
    if destination.suffix.lower() != suffix:
        raise ReportExportError(f"output_path must end with {suffix}.")
    if destination.is_absolute() or ".." in destination.parts:
        raise ReportExportError("output_path must be a relative path inside the project.")
    return destination


def _write_minimal_pdf(destination: Path, text: str) -> None:
    """Fallback PDF writer for environments without ReportLab."""
    safe_lines = [line.encode("latin-1", "replace").decode("latin-1").replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")[:100] for line in text.splitlines()]
    stream = "BT /F1 11 Tf 54 740 Td " + " ".join(f"({line}) Tj 0 -14 Td" for line in safe_lines[:45]) + " ET"
    objects = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>", "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>", f"<< /Length {len(stream.encode('latin-1'))} >>\nstream\n{stream}\nendstream"]
    content = "%PDF-1.4\n"; offsets = [0]
    for index, object_text in enumerate(objects, 1):
        offsets.append(len(content.encode("latin-1"))); content += f"{index} 0 obj\n{object_text}\nendobj\n"
    xref = len(content.encode("latin-1")); content += f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n" + "".join(f"{offset:010d} 00000 n \n" for offset in offsets[1:]) + f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    destination.write_bytes(content.encode("latin-1"))
