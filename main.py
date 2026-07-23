"""Application entry point for the FinResearch MCP server."""

from mcp.server.fastmcp import FastMCP

from clients.sec_client import SECClient
from clients.sec_filings_client import SECFilingsClient
from clients.market_data import YahooFinanceClient
from ai.company_analyst import RuleBasedCompanyAnalyst
from rag.service import InMemoryFilingRAG
from tools.analysis_tools import register_analysis_tools
from tools.company_tools import register_company_tools
from tools.comparison_tools import register_comparison_tools
from tools.financial_metrics import register_financial_metric_tools
from tools.sec_facts import register_sec_fact_tools
from tools.valuation_tools import register_valuation_tools
from tools.v2_tools import Version2Services, register_version2_tools
from utils.logging import configure_logging


def create_server() -> FastMCP:
    """Create the MCP server and register its public tools."""
    server = FastMCP("FinResearch MCP")
    sec_client = SECClient()

    register_financial_metric_tools(server)
    register_sec_fact_tools(server, sec_client)
    register_company_tools(server, sec_client)
    register_valuation_tools(server)
    register_analysis_tools(server, sec_client)
    register_comparison_tools(server, sec_client)
    register_version2_tools(
        server,
        Version2Services(
            sec_client=sec_client,
            filings_client=SECFilingsClient(),
            market_client=YahooFinanceClient(),
            filing_rag=InMemoryFilingRAG(),
            analyst=RuleBasedCompanyAnalyst(),
        ),
    )

    return server


mcp = create_server()


if __name__ == "__main__":
    configure_logging()
    mcp.run()
