"""Tests for financial ratio calculations."""

import unittest

from utils.ratios import calculate_financial_ratios, percentage_ratios


class RatioTests(unittest.TestCase):
    def test_calculates_core_profitability_and_liquidity_ratios(self) -> None:
        ratios = calculate_financial_ratios(
            {
                "revenue": 1000,
                "gross_profit": 400,
                "operating_income": 200,
                "net_income": 100,
                "total_assets": 500,
                "shareholders_equity": 250,
                "debt": 100,
                "cash": 50,
                "current_assets": 300,
                "current_liabilities": 150,
                "accounts_receivable": 100,
                "inventory": 200,
                "accounts_payable": 50,
                "interest_expense": 20,
            }
        )

        formatted = percentage_ratios(ratios)
        self.assertEqual(formatted["gross_margin"], 40.0)
        self.assertEqual(formatted["current_ratio"], 2.0)
        self.assertEqual(formatted["interest_coverage"], 10.0)

    def test_returns_none_for_undefined_ratio(self) -> None:
        self.assertIsNone(calculate_financial_ratios({})["current_ratio"])
