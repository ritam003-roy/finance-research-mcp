"""Attributable analyst synthesis designed for future LLM provider replacement."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from typing import Any, Protocol

logger = logging.getLogger(__name__)


class CompanyAnalyst(Protocol):
    """Contract for an analyst that synthesizes structured company research."""

    def analyze(self, financial_analysis: dict[str, Any], filing_context: Sequence[dict[str, object]]) -> dict[str, Any]: ...


class RuleBasedCompanyAnalyst:
    """Transparent default analyst with no external model or hidden inference."""

    def analyze(self, financial_analysis: dict[str, Any], filing_context: Sequence[dict[str, object]]) -> dict[str, Any]:
        """Create an attributable research brief from the platform's analysis data."""
        score = financial_analysis.get("overall_financial_health_score")
        strengths = financial_analysis.get("strengths", [])
        risks = financial_analysis.get("investment_risks", [])
        summary = financial_analysis.get("investment_summary", "No investment summary available.")
        logger.info("Generated rule-based company brief for CIK %s.", financial_analysis.get("cik"))
        return {
            "analyst_type": "rule_based",
            "headline": f"Financial health score: {score}/100" if score is not None else "Financial health score unavailable",
            "research_brief": summary,
            "key_strengths": strengths,
            "key_risks": risks,
            "filing_evidence": list(filing_context),
            "disclosure": "This deterministic analyst is AI-ready infrastructure, not an LLM opinion or investment recommendation.",
        }
