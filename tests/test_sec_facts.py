"""Tests for SEC Company Facts transformation logic."""

import unittest

from tools.sec_facts import get_financial_fact_history, summarize_company_facts


def company_facts_fixture() -> dict:
    return {
        "cik": 1,
        "entityName": "Example Corp",
        "facts": {
            "dei": {"EntityCommonStockSharesOutstanding": {}},
            "us-gaap": {
                "Revenues": {
                    "label": "Revenue",
                    "description": "Revenue recognized during the period.",
                    "units": {
                        "USD": [
                            {
                                "form": "10-K",
                                "start": "2022-01-01",
                                "end": "2022-12-31",
                                "val": 100,
                                "filed": "2023-02-01",
                                "accn": "old",
                            },
                            {
                                "form": "10-K",
                                "start": "2022-01-01",
                                "end": "2022-12-31",
                                "val": 101,
                                "filed": "2023-03-01",
                                "accn": "amended",
                            },
                            {
                                "form": "10-K",
                                "start": "2023-01-01",
                                "end": "2023-12-31",
                                "val": 120,
                                "filed": "2024-02-01",
                                "accn": "current",
                            },
                            {
                                "form": "10-Q",
                                "start": "2023-01-01",
                                "end": "2023-03-31",
                                "val": 30,
                                "filed": "2023-05-01",
                            },
                        ]
                    },
                }
            },
        },
    }


class SECFactToolsTests(unittest.TestCase):
    def test_summarizes_company_facts(self) -> None:
        summary = summarize_company_facts(company_facts_fixture())
        self.assertEqual(summary["cik"], 1)
        self.assertEqual(summary["taxonomy_namespaces"], ["dei", "us-gaap"])
        self.assertEqual(summary["fact_count"], 2)

    def test_returns_latest_filed_annual_history_newest_first(self) -> None:
        result = get_financial_fact_history(company_facts_fixture(), "Revenues", years=2)

        self.assertEqual([entry["value"] for entry in result["history"]], [120, 101])
        self.assertEqual(result["history"][1]["accession_number"], "amended")

    def test_rejects_missing_concept_unit_and_invalid_years(self) -> None:
        data = company_facts_fixture()
        with self.assertRaisesRegex(ValueError, "not found"):
            get_financial_fact_history(data, "Assets")
        with self.assertRaisesRegex(ValueError, "not available"):
            get_financial_fact_history(data, "Revenues", unit="shares")
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            get_financial_fact_history(data, "Revenues", years=0)
