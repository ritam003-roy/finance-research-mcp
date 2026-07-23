"""Portfolio aggregation and risk-concentration calculations."""

from __future__ import annotations

from typing import Any


def analyze_portfolio_positions(positions: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate allocation, value, unrealized return, and concentration from positions."""
    if not positions:
        raise ValueError("positions must contain at least one position.")
    normalized = []
    for position in positions:
        ticker = position.get("ticker")
        shares, cost_basis, current_price = position.get("shares"), position.get("cost_basis"), position.get("current_price")
        if not isinstance(ticker, str) or not ticker.strip() or not all(isinstance(value, (int, float)) for value in (shares, cost_basis, current_price)):
            raise ValueError("Each position requires ticker, shares, cost_basis, and current_price.")
        if shares <= 0 or cost_basis < 0 or current_price < 0:
            raise ValueError("shares must be positive; prices and cost_basis cannot be negative.")
        cost_value, market_value = shares * cost_basis, shares * current_price
        normalized.append({"ticker": ticker.upper(), "shares": shares, "cost_basis": cost_basis, "current_price": current_price, "cost_value": cost_value, "market_value": market_value, "unrealized_gain_loss": market_value - cost_value})
    total_market_value = sum(position["market_value"] for position in normalized)
    total_cost_value = sum(position["cost_value"] for position in normalized)
    for position in normalized:
        position["weight_percent"] = round(position["market_value"] / total_market_value * 100, 2) if total_market_value else 0.0
        position["unrealized_return_percent"] = round(position["unrealized_gain_loss"] / position["cost_value"] * 100, 2) if position["cost_value"] else None
    sorted_positions = sorted(normalized, key=lambda item: item["market_value"], reverse=True)
    return {
        "positions": sorted_positions,
        "total_market_value": round(total_market_value, 2),
        "total_cost_value": round(total_cost_value, 2),
        "unrealized_gain_loss": round(total_market_value - total_cost_value, 2),
        "unrealized_return_percent": round((total_market_value - total_cost_value) / total_cost_value * 100, 2) if total_cost_value else None,
        "largest_position_weight_percent": sorted_positions[0]["weight_percent"],
        "top_three_weight_percent": round(sum(position["weight_percent"] for position in sorted_positions[:3]), 2),
        "concentration_note": "Allocation concentration is descriptive only and does not measure volatility, correlation, or suitability.",
    }
