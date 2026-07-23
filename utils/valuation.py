"""Pure, transparent valuation calculations for MCP tools."""

from __future__ import annotations

from typing import Any


def calculate_capm(risk_free_rate: float, beta: float, expected_market_return: float) -> float:
    """Return CAPM cost of equity as a decimal rate."""
    return risk_free_rate + beta * (expected_market_return - risk_free_rate)


def calculate_wacc(
    cost_of_equity: float,
    cost_of_debt: float,
    market_value_equity: float,
    market_value_debt: float,
    tax_rate: float,
) -> float:
    """Return weighted average cost of capital as a decimal rate."""
    total_capital = market_value_equity + market_value_debt
    if total_capital <= 0:
        raise ValueError("Total market capital must be greater than zero.")
    return (
        (market_value_equity / total_capital) * cost_of_equity
        + (market_value_debt / total_capital) * cost_of_debt * (1 - tax_rate)
    )


def calculate_dcf(
    free_cash_flow: float,
    growth_rate: float,
    discount_rate: float,
    terminal_growth_rate: float,
    projection_years: int = 5,
) -> dict[str, Any]:
    """Calculate an enterprise-value DCF using a constant growth assumption."""
    if projection_years <= 0:
        raise ValueError("Projection years must be greater than zero.")
    if discount_rate <= terminal_growth_rate:
        raise ValueError("Discount rate must be greater than terminal growth rate.")

    projections: list[dict[str, float | int]] = []
    projected_cash_flow = free_cash_flow
    present_value_cash_flows = 0.0
    for year in range(1, projection_years + 1):
        projected_cash_flow *= 1 + growth_rate
        present_value = projected_cash_flow / ((1 + discount_rate) ** year)
        present_value_cash_flows += present_value
        projections.append(
            {
                "year": year,
                "free_cash_flow": round(projected_cash_flow, 2),
                "present_value": round(present_value, 2),
            }
        )

    terminal_value = projected_cash_flow * (1 + terminal_growth_rate) / (discount_rate - terminal_growth_rate)
    present_value_terminal = terminal_value / ((1 + discount_rate) ** projection_years)
    enterprise_value = present_value_cash_flows + present_value_terminal
    return {
        "projections": projections,
        "terminal_value": round(terminal_value, 2),
        "present_value_terminal": round(present_value_terminal, 2),
        "enterprise_value": round(enterprise_value, 2),
    }


def calculate_equity_value(enterprise_value: float, cash: float, debt: float) -> float:
    """Bridge enterprise value to equity value."""
    return enterprise_value + cash - debt


def calculate_intrinsic_value(equity_value: float, diluted_shares_outstanding: float) -> float:
    """Return equity value per diluted share."""
    if diluted_shares_outstanding <= 0:
        raise ValueError("Diluted shares outstanding must be greater than zero.")
    return equity_value / diluted_shares_outstanding


def dcf_sensitivity_analysis(
    free_cash_flow: float,
    growth_rate: float,
    discount_rates: list[float],
    terminal_growth_rates: list[float],
    projection_years: int = 5,
) -> list[dict[str, float]]:
    """Return a plot-ready DCF sensitivity grid."""
    results: list[dict[str, float]] = []
    for discount_rate in discount_rates:
        for terminal_growth_rate in terminal_growth_rates:
            if discount_rate <= terminal_growth_rate:
                continue
            enterprise_value = calculate_dcf(
                free_cash_flow,
                growth_rate,
                discount_rate,
                terminal_growth_rate,
                projection_years,
            )["enterprise_value"]
            results.append(
                {
                    "discount_rate": discount_rate,
                    "terminal_growth_rate": terminal_growth_rate,
                    "enterprise_value": enterprise_value,
                }
            )
    return results
