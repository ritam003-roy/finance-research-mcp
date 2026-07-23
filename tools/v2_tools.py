"""Version 2 MCP tools: AI analyst, filing RAG, portfolio, market, dashboard, reports."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from mcp.server.fastmcp import FastMCP

from ai.company_analyst import RuleBasedCompanyAnalyst
from clients.market_data import YahooFinanceClient
from clients.sec_client import SECClient
from clients.sec_filings_client import SECFilingsClient
from rag.interfaces import FilingDocument
from rag.service import InMemoryFilingRAG
from tools.analysis_tools import build_company_analysis
from tools.company_tools import build_company_financials
from utils.portfolio import analyze_portfolio_positions
from utils.reports import company_report_markdown, export_markdown, export_pdf

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class Version2Services:
    """Long-lived services shared by Version 2 MCP tools."""

    sec_client: SECClient
    filings_client: SECFilingsClient
    market_client: YahooFinanceClient
    filing_rag: InMemoryFilingRAG
    analyst: RuleBasedCompanyAnalyst


def register_version2_tools(server: FastMCP, services: Version2Services) -> None:
    """Register additive Version 2 research-platform tools."""

    @server.tool()
    def index_sec_filing(
        cik: str, accession_number: str, document_name: str, form_type: str,
        filing_date: str, contact_email: str, section: str = "full filing",
    ) -> dict[str, Any]:
        """Fetch, chunk, and index a known SEC filing document for RAG retrieval."""
        text = services.filings_client.fetch_filing(cik, accession_number, document_name, contact_email)
        document = FilingDocument(cik, accession_number, form_type, filing_date, section, text)
        return {"cik": cik, "accession_number": accession_number, "chunks_indexed": services.filing_rag.index(document)}

    @server.tool()
    def search_sec_filing_rag(cik: str, query: str, limit: int = 5) -> dict[str, Any]:
        """Search locally indexed SEC filing chunks with attributable lexical retrieval."""
        return {"cik": cik, "query": query, "results": [result.as_dict() for result in services.filing_rag.search(cik, query, limit)]}

    @server.tool()
    def ai_analyze_company(cik: str, contact_email: str, filing_query: str = "") -> dict[str, Any]:
        """Generate an attributable AI-ready research brief from financials and indexed filings."""
        analysis = build_company_analysis(services.sec_client.fetch_company_facts(cik, contact_email))
        evidence = [result.as_dict() for result in services.filing_rag.search(cik, filing_query)] if filing_query else []
        return {"financial_analysis": analysis, "ai_analyst": services.analyst.analyze(analysis, evidence)}

    @server.tool()
    def analyze_portfolio(positions: list[dict[str, Any]]) -> dict[str, Any]:
        """Analyze position weights, market value, unrealized return, and concentration."""
        return analyze_portfolio_positions(positions)

    @server.tool()
    def get_market_snapshot(ticker: str) -> dict[str, Any]:
        """Return delayed public market-price metadata for a ticker."""
        return services.market_client.get_snapshot(ticker)

    @server.tool()
    def get_market_price_history(ticker: str, range: str = "1y", interval: str = "1d") -> list[dict[str, Any]]:
        """Return delayed plot-ready market OHLCV history for a ticker."""
        return services.market_client.get_history(ticker, range, interval)

    @server.tool()
    def get_dashboard_data(cik: str, contact_email: str, ticker: str = "", years: int = 5) -> dict[str, Any]:
        """Aggregate company analysis, financial trends, and optional market data for a dashboard."""
        data = services.sec_client.fetch_company_facts(cik, contact_email)
        dashboard = {"analysis": build_company_analysis(data, years), "financials": build_company_financials(data, years), "market": None}
        if ticker:
            dashboard["market"] = {"snapshot": services.market_client.get_snapshot(ticker), "history": services.market_client.get_history(ticker)}
        return dashboard

    @server.tool()
    def export_company_report_markdown(cik: str, contact_email: str, output_path: str = "output/reports/company-report.md") -> dict[str, str]:
        """Create a Markdown company research report at a relative project path."""
        analysis = build_company_analysis(services.sec_client.fetch_company_facts(cik, contact_email))
        return {"output_path": export_markdown(company_report_markdown(analysis), output_path)}

    @server.tool()
    def export_company_report_pdf(cik: str, contact_email: str, output_path: str = "output/reports/company-report.pdf") -> dict[str, str]:
        """Create a PDF company research report at a relative project path."""
        analysis = build_company_analysis(services.sec_client.fetch_company_facts(cik, contact_email))
        return {"output_path": export_pdf(company_report_markdown(analysis), output_path)}
