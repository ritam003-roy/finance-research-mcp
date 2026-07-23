"""Transparent valuation MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from utils.valuation import (
    calculate_capm,
    calculate_dcf,
    calculate_equity_value,
    calculate_intrinsic_value,
    calculate_wacc,
    dcf_sensitivity_analysis,
)


def register_valuation_tools(server: FastMCP) -> None:
    """Register standalone, assumption-driven valuation tools."""

    @server.tool()
    def calculate_capm_cost_of_equity(
        risk_free_rate: float, beta: float, expected_market_return: float
    ) -> float:
        """Calculate CAPM cost of equity as a decimal rate."""
        return round(calculate_capm(risk_free_rate, beta, expected_market_return), 6)

    @server.tool()
    def calculate_wacc_rate(
        cost_of_equity: float,
        cost_of_debt: float,
        market_value_equity: float,
        market_value_debt: float,
        tax_rate: float,
    ) -> float:
        """Calculate WACC as a decimal rate from market-value capital weights."""
        return round(
            calculate_wacc(
                cost_of_equity,
                cost_of_debt,
                market_value_equity,
                market_value_debt,
                tax_rate,
            ),
            6,
        )

    @server.tool()
    def calculate_dcf_valuation(
        free_cash_flow: float,
        growth_rate: float,
        discount_rate: float,
        terminal_growth_rate: float,
        projection_years: int = 5,
    ) -> dict[str, Any]:
        """Calculate enterprise value with a constant-growth discounted cash flow model."""
        return calculate_dcf(
            free_cash_flow,
            growth_rate,
            discount_rate,
            terminal_growth_rate,
            projection_years,
        )

    @server.tool()
    def calculate_enterprise_value(
        market_cap: float, debt: float, cash: float
    ) -> float:
        """Calculate enterprise value from market capitalization, debt, and cash."""
        return round(market_cap + debt - cash, 2)

    @server.tool()
    def calculate_equity_value_from_enterprise_value(
        enterprise_value: float, cash: float, debt: float
    ) -> float:
        """Calculate equity value from enterprise value, cash, and debt."""
        return round(calculate_equity_value(enterprise_value, cash, debt), 2)

    @server.tool()
    def calculate_intrinsic_value_per_share(
        equity_value: float, diluted_shares_outstanding: float
    ) -> float:
        """Calculate intrinsic value per diluted share."""
        return round(calculate_intrinsic_value(equity_value, diluted_shares_outstanding), 2)

    @server.tool()
    def run_dcf_sensitivity_analysis(
        free_cash_flow: float,
        growth_rate: float,
        discount_rates: list[float],
        terminal_growth_rates: list[float],
        projection_years: int = 5,
    ) -> list[dict[str, float]]:
        """Return a structured DCF sensitivity grid for charting or tabulation."""
        return dcf_sensitivity_analysis(
            free_cash_flow,
            growth_rate,
            discount_rates,
            terminal_growth_rates,
            projection_years,
        )
