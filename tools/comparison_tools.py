"""Peer comparison MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from clients.sec_client import SECClient
from tools.company_tools import build_company_financials
from utils.ratios import calculate_financial_ratios, percentage_ratios


def build_company_comparison(first_data: dict[str, Any], second_data: dict[str, Any]) -> dict[str, Any]:
    """Compare two SEC Company Facts payloads on consistently derived indicators."""
    first = build_company_financials(first_data, 2)
    second = build_company_financials(second_data, 2)
    first_ratios = percentage_ratios(calculate_financial_ratios(first["latest_metrics"]))
    second_ratios = percentage_ratios(calculate_financial_ratios(second["latest_metrics"]))

    return {
        "companies": [
            {"entity_name": first["entity_name"], "cik": first["cik"]},
            {"entity_name": second["entity_name"], "cik": second["cik"]},
        ],
        "comparison": {
            "revenue": _pair(first["latest_metrics"], second["latest_metrics"], "revenue"),
            "margins": _ratio_pairs(first_ratios, second_ratios, ("gross_margin", "operating_margin", "net_margin")),
            "roe": _pair(first_ratios, second_ratios, "roe"),
            "roic": _pair(first_ratios, second_ratios, "roic"),
            "cash_flow": _pair(first["latest_metrics"], second["latest_metrics"], "free_cash_flow"),
            "debt": _pair(first["latest_metrics"], second["latest_metrics"], "debt"),
            "valuation": {
                "market_cap": _pair(first["latest_metrics"], second["latest_metrics"], "market_cap"),
                "enterprise_value": _pair(first["latest_metrics"], second["latest_metrics"], "enterprise_value"),
                "note": "Market valuation is unavailable from SEC Company Facts; provide market data to standalone valuation tools.",
            },
        },
        "growth": {
            "revenue_growth_percent": {
                first["entity_name"] or "first_company": _revenue_growth(first["histories"].get("revenue", [])),
                second["entity_name"] or "second_company": _revenue_growth(second["histories"].get("revenue", [])),
            }
        },
    }


def register_comparison_tools(server: FastMCP, sec_client: SECClient) -> None:
    """Register company comparison tools."""

    @server.tool()
    def compare_companies(
        first_cik: str, second_cik: str, contact_email: str
    ) -> dict[str, Any]:
        """Compare revenue, margins, returns, cash flow, debt, growth, and valuation availability."""
        first_data = sec_client.fetch_company_facts(first_cik, contact_email)
        second_data = sec_client.fetch_company_facts(second_cik, contact_email)
        return build_company_comparison(first_data, second_data)


def _pair(
    first: dict[str, Any], second: dict[str, Any], name: str
) -> dict[str, float | int | None]:
    return {"first_company": first.get(name), "second_company": second.get(name)}


def _ratio_pairs(
    first: dict[str, float | None], second: dict[str, float | None], names: tuple[str, ...]
) -> dict[str, dict[str, float | None]]:
    return {name: _pair(first, second, name) for name in names}


def _revenue_growth(history: list[dict[str, Any]]) -> float | None:
    if len(history) < 2:
        return None
    current, previous = history[0].get("value"), history[1].get("value")
    if not isinstance(current, (int, float)) or not isinstance(previous, (int, float)) or previous == 0:
        return None
    return round(((current / previous) - 1) * 100, 2)
