"""Pure financial ratio calculations with safe handling of missing data."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from utils.constants import DAYS_PER_YEAR


def calculate_financial_ratios(values: Mapping[str, float | int | None]) -> dict[str, float | None]:
    """Calculate supported profitability, liquidity, leverage, and efficiency ratios."""
    revenue = _value(values, "revenue")
    gross_profit = _value(values, "gross_profit")
    operating_income = _value(values, "operating_income")
    net_income = _value(values, "net_income")
    assets = _value(values, "total_assets")
    equity = _value(values, "shareholders_equity")
    debt = _value(values, "debt")
    cash = _value(values, "cash")
    current_assets = _value(values, "current_assets")
    current_liabilities = _value(values, "current_liabilities")
    accounts_receivable = _value(values, "accounts_receivable")
    inventory = _value(values, "inventory")
    accounts_payable = _value(values, "accounts_payable")
    interest_expense = _value(values, "interest_expense")
    cost_of_revenue = (
        revenue - gross_profit if revenue is not None and gross_profit is not None else None
    )
    invested_capital = _subtract(_add(debt, equity), cash)

    inventory_turnover = _divide(cost_of_revenue, inventory)
    receivable_turnover = _divide(revenue, accounts_receivable)
    days_inventory = _divide(DAYS_PER_YEAR, inventory_turnover)
    days_sales_outstanding = _divide(DAYS_PER_YEAR, receivable_turnover)
    days_payable = _divide(_multiply(accounts_payable, DAYS_PER_YEAR), cost_of_revenue)

    return {
        "gross_margin": _divide(gross_profit, revenue),
        "operating_margin": _divide(operating_income, revenue),
        "net_margin": _divide(net_income, revenue),
        "roe": _divide(net_income, equity),
        "roa": _divide(net_income, assets),
        "roic": _divide(_multiply(operating_income, 0.79), invested_capital),
        "roi": _divide(net_income, invested_capital),
        "current_ratio": _divide(current_assets, current_liabilities),
        "quick_ratio": _divide(_add(cash, accounts_receivable), current_liabilities),
        "debt_to_equity": _divide(debt, equity),
        "debt_ratio": _divide(debt, assets),
        "interest_coverage": _divide(operating_income, interest_expense),
        "asset_turnover": _divide(revenue, assets),
        "inventory_turnover": inventory_turnover,
        "receivable_turnover": receivable_turnover,
        "cash_conversion_cycle": _subtract(_add(days_inventory, days_sales_outstanding), days_payable),
    }


def percentage_ratios(ratios: Mapping[str, float | None]) -> dict[str, float | None]:
    """Convert rate ratios to percentages while leaving multiples in decimal form."""
    percentage_names = {"gross_margin", "operating_margin", "net_margin", "roe", "roa", "roic", "roi"}
    return {
        name: round(value * 100, 2) if name in percentage_names and value is not None else _round(value)
        for name, value in ratios.items()
    }


def _value(values: Mapping[str, float | int | None], name: str) -> float | None:
    value = values.get(name)
    return float(value) if isinstance(value, (int, float)) else None


def _divide(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return numerator / denominator


def _add(left: float | None, right: float | None) -> float | None:
    return left + right if left is not None and right is not None else None


def _subtract(left: float | None, right: float | None) -> float | None:
    return left - right if left is not None and right is not None else None


def _multiply(left: float | None, right: float) -> float | None:
    return left * right if left is not None else None


def _round(value: float | None) -> float | None:
    return round(value, 4) if value is not None else None
