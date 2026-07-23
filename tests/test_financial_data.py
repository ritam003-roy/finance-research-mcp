"""Tests for reusable SEC financial data extraction."""

import unittest

from models.financial_models import MetricDefinition
from utils.financial_data import extract_metric_history, latest_values


class FinancialDataTests(unittest.TestCase):
    def test_uses_latest_filed_annual_duration_fact(self) -> None:
        data = {
            "facts": {
                "us-gaap": {
                    "Revenues": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "start": "2023-01-01", "end": "2023-12-31", "val": 100, "filed": "2024-02-01"},
                                {"form": "10-K", "start": "2023-01-01", "end": "2023-12-31", "val": 101, "filed": "2024-03-01"},
                                {"form": "10-Q", "start": "2023-01-01", "end": "2023-03-31", "val": 20, "filed": "2023-05-01"},
                            ]
                        }
                    }
                }
            }
        }
        metric = MetricDefinition("revenue", ("Revenues",), "duration")

        history = extract_metric_history(data, metric)

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].value, 101)

    def test_calculates_derived_values(self) -> None:
        values = latest_values(
            {
                "operating_cash_flow": [],
                "capex": [],
                "debt_current": [],
                "debt_noncurrent": [],
                "operating_income": [],
                "depreciation_amortization": [],
            }
        )

        self.assertIsNone(values["free_cash_flow"])
        self.assertIsNone(values["ebitda"])
