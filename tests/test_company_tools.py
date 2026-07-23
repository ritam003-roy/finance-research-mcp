"""Tests for company financial tool transformations."""

import unittest

from tools.company_tools import build_company_financials


class CompanyToolTests(unittest.TestCase):
    def test_returns_supported_metrics_when_company_facts_are_sparse(self) -> None:
        result = build_company_financials({"cik": 1, "entityName": "Example", "facts": {}}, 5)

        self.assertEqual(result["entity_name"], "Example")
        self.assertIn("revenue", result["latest_metrics"])
        self.assertIsNone(result["latest_metrics"]["market_cap"])
