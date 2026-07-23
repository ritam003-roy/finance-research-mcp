"""Company-level financial metrics and ratio MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from clients.sec_client import SECClient
from utils.financial_data import extract_financial_histories, history_as_dicts, latest_values
from utils.ratios import calculate_financial_ratios, percentage_ratios


def build_company_financials(data: dict[str, Any], years: int) -> dict[str, Any]:
    """Build reusable company financial data from a single SEC API response."""
    histories = extract_financial_histories(data, years)
    return {
        "entity_name": data.get("entityName"),
        "cik": data.get("cik"),
        "latest_metrics": latest_values(histories),
        "histories": history_as_dicts(histories),
        "data_source": "SEC EDGAR Company Facts",
        "market_data_note": "Market capitalization is not available from SEC Company Facts and is returned as null.",
    }


def register_company_tools(server: FastMCP, sec_client: SECClient) -> None:
    """Register company financial metric and ratio tools."""

    @server.tool()
    def get_company_financials(cik: str, contact_email: str, years: int = 5) -> dict[str, Any]:
        """Return supported annual financial metrics and plot-ready histories for a company."""
        return build_company_financials(sec_client.fetch_company_facts(cik, contact_email), years)

    @server.tool()
    def get_financial_ratios(cik: str, contact_email: str) -> dict[str, Any]:
        """Calculate profitability, liquidity, leverage, and efficiency ratios from SEC data."""
        financials = build_company_financials(sec_client.fetch_company_facts(cik, contact_email), 2)
        values = financials["latest_metrics"]
        return {
            "entity_name": financials["entity_name"],
            "cik": financials["cik"],
            "ratios": percentage_ratios(calculate_financial_ratios(values)),
            "ratio_units": {
                "gross_margin": "percent",
                "operating_margin": "percent",
                "net_margin": "percent",
                "roe": "percent",
                "roa": "percent",
                "roic": "percent",
                "roi": "percent",
                "cash_conversion_cycle": "days",
                "remaining_ratios": "multiple",
            },
            "source_metrics": values,
        }
