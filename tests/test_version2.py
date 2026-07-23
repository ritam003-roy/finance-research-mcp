"""Unit tests for Version 2 platform services."""

import shutil
import unittest
from pathlib import Path

import httpx

from ai.company_analyst import RuleBasedCompanyAnalyst
from clients.market_data import YahooFinanceClient
from clients.sec_filings_client import SECFilingsClient
from rag.interfaces import FilingDocument
from rag.service import InMemoryFilingRAG
from utils.portfolio import analyze_portfolio_positions
from utils.reports import company_report_markdown, export_markdown, export_pdf


class Version2Tests(unittest.TestCase):
    def tearDown(self) -> None:
        shutil.rmtree("tmp/test-reports", ignore_errors=True)

    def test_indexes_and_searches_filing_chunks(self) -> None:
        rag = InMemoryFilingRAG(chunk_size=80, overlap=10)
        document = FilingDocument("1", "0001", "10-K", "2025-01-01", "Risk Factors", "<p>Revenue concentration and supply chain disruption are material business risks.</p>")
        self.assertEqual(rag.index(document), 1)
        results = rag.search("1", "supply chain risk")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].chunk.metadata["section"], "Risk Factors")

    def test_portfolio_analysis(self) -> None:
        result = analyze_portfolio_positions([
            {"ticker": "AAA", "shares": 10, "cost_basis": 100, "current_price": 120},
            {"ticker": "BBB", "shares": 10, "cost_basis": 100, "current_price": 80},
        ])
        self.assertEqual(result["total_market_value"], 2000)
        self.assertEqual(result["unrealized_gain_loss"], 0)
        self.assertEqual(result["largest_position_weight_percent"], 60.0)

    def test_market_snapshot_from_mock_transport(self) -> None:
        payload = {"chart": {"result": [{"meta": {"regularMarketPrice": 101.5, "previousClose": 100, "currency": "USD", "exchangeName": "NASDAQ", "regularMarketTime": 1}}]}}
        client = httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload)))
        snapshot = YahooFinanceClient(client).get_snapshot("test")
        self.assertEqual(snapshot["price"], 101.5)
        self.assertEqual(snapshot["ticker"], "TEST")

    def test_fetches_sec_filing_from_mock_transport(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertIn("/Archives/edgar/data/1/0000000001/report.htm", request.url.path)
            return httpx.Response(200, text="<html>Filing text</html>")

        client = httpx.Client(transport=httpx.MockTransport(handler))
        text = SECFilingsClient(client).fetch_filing(
            "1", "0000-0000-01", "report.htm", "a@example.com"
        )
        self.assertIn("Filing text", text)

    def test_rule_based_analyst_keeps_filing_evidence(self) -> None:
        analysis = {"cik": 1, "overall_financial_health_score": 70, "strengths": ["Cash flow"], "investment_risks": ["Debt"], "investment_summary": "Mixed."}
        evidence = [{"text": "Risk factor", "metadata": {"cik": "1"}, "score": 2}]
        result = RuleBasedCompanyAnalyst().analyze(analysis, evidence)
        self.assertEqual(result["analyst_type"], "rule_based")
        self.assertEqual(result["filing_evidence"], evidence)

    def test_exports_markdown_and_pdf(self) -> None:
        analysis = {"entity_name": "Example Corp", "overall_financial_health_score": 75, "investment_summary": "Stable.", "strengths": ["Cash generation"], "investment_risks": ["Competition"]}
        markdown = company_report_markdown(analysis)
        markdown_path = Path(export_markdown(markdown, "tmp/test-reports/report.md"))
        pdf_path = Path(export_pdf(markdown, "tmp/test-reports/report.pdf"))
        self.assertIn("Example Corp", markdown_path.read_text(encoding="utf-8"))
        self.assertTrue(pdf_path.read_bytes().startswith(b"%PDF"))
