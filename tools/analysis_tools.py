"""High-level company analysis and chart-data MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from clients.sec_client import SECClient
from tools.company_tools import build_company_financials
from utils.ratios import calculate_financial_ratios, percentage_ratios


def build_company_analysis(data: dict[str, Any], years: int = 5) -> dict[str, Any]:
    """Build a deterministic financial-health analysis from SEC Company Facts."""
    financials = build_company_financials(data, years)
    values = financials["latest_metrics"]
    ratios = percentage_ratios(calculate_financial_ratios(values))
    revenue_history = financials["histories"].get("revenue", [])
    revenue_growth = _growth_rate(revenue_history)
    revenue_cagr = _cagr(revenue_history)
    health_score, strengths, weaknesses, risks, positives = _assess_financial_health(
        values, ratios, revenue_growth
    )

    return {
        "entity_name": financials["entity_name"],
        "cik": financials["cik"],
        "business_summary": "Financial analysis derived from SEC EDGAR Company Facts; filing narrative is not yet indexed.",
        "revenue_analysis": {
            "latest_revenue": values.get("revenue"),
            "revenue_growth_percent": revenue_growth,
            "revenue_cagr_percent": revenue_cagr,
            "history": revenue_history,
        },
        "profitability_analysis": {
            "gross_profit": values.get("gross_profit"),
            "operating_income": values.get("operating_income"),
            "net_income": values.get("net_income"),
            "ebitda": values.get("ebitda"),
            "margins": {name: ratios.get(name) for name in ("gross_margin", "operating_margin", "net_margin")},
        },
        "cash_flow_analysis": {
            "operating_cash_flow": values.get("operating_cash_flow"),
            "capex": values.get("capex"),
            "free_cash_flow": values.get("free_cash_flow"),
        },
        "balance_sheet_analysis": {
            "cash": values.get("cash"),
            "debt": values.get("debt"),
            "total_assets": values.get("total_assets"),
            "total_liabilities": values.get("total_liabilities"),
            "shareholders_equity": values.get("shareholders_equity"),
        },
        "liquidity_analysis": {name: ratios.get(name) for name in ("current_ratio", "quick_ratio")},
        "leverage_analysis": {name: ratios.get(name) for name in ("debt_to_equity", "debt_ratio", "interest_coverage")},
        "capital_efficiency": {name: ratios.get(name) for name in ("roe", "roa", "roic", "asset_turnover", "cash_conversion_cycle")},
        "growth_analysis": {"revenue_growth_percent": revenue_growth, "revenue_cagr_percent": revenue_cagr},
        "strengths": strengths,
        "weaknesses": weaknesses,
        "investment_risks": risks,
        "investment_positives": positives,
        "overall_financial_health_score": health_score,
        "investment_summary": _investment_summary(health_score, strengths, weaknesses),
        "data_limitations": [
            "Analysis uses reported SEC XBRL facts and does not incorporate market prices or filing narrative.",
            "Unavailable metrics are returned as null rather than estimated.",
        ],
    }


def build_chart_data(data: dict[str, Any], years: int = 5) -> dict[str, Any]:
    """Return visualization-ready series without creating images."""
    financials = build_company_financials(data, years)
    histories = financials["histories"]
    return {
        "entity_name": financials["entity_name"],
        "cik": financials["cik"],
        "series": {
            "revenue_trend": histories.get("revenue", []),
            "income_trend": {
                "operating_income": histories.get("operating_income", []),
                "net_income": histories.get("net_income", []),
            },
            "cash_flow": {
                "operating_cash_flow": histories.get("operating_cash_flow", []),
                "capex": histories.get("capex", []),
            },
            "debt": {
                "current": histories.get("debt_current", []),
                "noncurrent": histories.get("debt_noncurrent", []),
            },
            "growth": {"revenue": _growth_series(histories.get("revenue", []))},
        },
    }


def register_analysis_tools(server: FastMCP, sec_client: SECClient) -> None:
    """Register high-level analysis and structured visualization tools."""

    @server.tool()
    def analyze_company(cik: str, contact_email: str, years: int = 5) -> dict[str, Any]:
        """Generate a comprehensive, deterministic financial-health analysis from SEC data."""
        return build_company_analysis(sec_client.fetch_company_facts(cik, contact_email), years)

    @server.tool()
    def get_company_chart_data(cik: str, contact_email: str, years: int = 5) -> dict[str, Any]:
        """Return structured revenue, income, cash-flow, debt, and growth data for plotting."""
        return build_chart_data(sec_client.fetch_company_facts(cik, contact_email), years)


def _growth_rate(history: list[dict[str, Any]]) -> float | None:
    if len(history) < 2:
        return None
    current, previous = history[0].get("value"), history[1].get("value")
    if not isinstance(current, (int, float)) or not isinstance(previous, (int, float)) or previous == 0:
        return None
    return round(((current / previous) - 1) * 100, 2)


def _cagr(history: list[dict[str, Any]]) -> float | None:
    if len(history) < 2:
        return None
    current, oldest = history[0].get("value"), history[-1].get("value")
    periods = len(history) - 1
    if not isinstance(current, (int, float)) or not isinstance(oldest, (int, float)) or current <= 0 or oldest <= 0:
        return None
    return round(((current / oldest) ** (1 / periods) - 1) * 100, 2)


def _growth_series(history: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chronological = list(reversed(history))
    return [
        {"period_end": current["period_end"], "growth_percent": _growth_rate([current, previous])}
        for previous, current in zip(chronological, chronological[1:], strict=False)
    ]


def _assess_financial_health(
    values: dict[str, Any], ratios: dict[str, float | None], revenue_growth: float | None
) -> tuple[int, list[str], list[str], list[str], list[str]]:
    score = 50
    strengths: list[str] = []
    weaknesses: list[str] = []
    risks: list[str] = []
    positives: list[str] = []
    if values.get("free_cash_flow") is not None and values["free_cash_flow"] > 0:
        score += 10; strengths.append("Positive free cash flow."); positives.append("Operations generate cash after capital expenditure.")
    else:
        score -= 10; weaknesses.append("Free cash flow is negative or unavailable.")
    if ratios.get("current_ratio") is not None and ratios["current_ratio"] >= 1.5:
        score += 10; strengths.append("Strong current liquidity.")
    elif ratios.get("current_ratio") is not None and ratios["current_ratio"] < 1:
        score -= 10; risks.append("Current liabilities exceed current assets.")
    if ratios.get("debt_to_equity") is not None and ratios["debt_to_equity"] <= 1:
        score += 10; positives.append("Leverage is moderate relative to equity.")
    elif ratios.get("debt_to_equity") is not None and ratios["debt_to_equity"] > 2:
        score -= 10; risks.append("Debt is high relative to shareholders' equity.")
    if ratios.get("net_margin") is not None and ratios["net_margin"] > 0:
        score += 10; strengths.append("The company is profitable on a net-income basis.")
    elif ratios.get("net_margin") is not None:
        score -= 10; weaknesses.append("The company reports a negative net margin.")
    if revenue_growth is not None and revenue_growth > 0:
        score += 10; positives.append("Latest annual revenue grew year over year.")
    elif revenue_growth is not None:
        score -= 5; risks.append("Latest annual revenue declined year over year.")
    return max(0, min(100, score)), strengths, weaknesses, risks, positives


def _investment_summary(score: int, strengths: list[str], weaknesses: list[str]) -> str:
    assessment = "strong" if score >= 70 else "mixed" if score >= 45 else "weak"
    return f"Reported financial indicators produce a {assessment} health score of {score}/100; this is not investment advice."
