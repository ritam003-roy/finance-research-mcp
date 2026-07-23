"""MCP tools for SEC Company Facts research."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from clients.sec_client import SECClient
from utils.financial_data import extract_us_gaap_concept_history


def summarize_company_facts(data: dict[str, Any]) -> dict[str, Any]:
    """Return the metadata summary exposed by ``get_sec_company_facts``."""
    facts = data.get("facts", {})
    if not isinstance(facts, dict):
        facts = {}

    return {
        "cik": data.get("cik"),
        "entity_name": data.get("entityName"),
        "taxonomy_namespaces": list(facts.keys()),
        "fact_count": sum(
            len(taxonomy) for taxonomy in facts.values() if isinstance(taxonomy, dict)
        ),
    }


def get_financial_fact_history(
    data: dict[str, Any],
    concept: str,
    unit: str = "USD",
    years: int = 5,
) -> dict[str, Any]:
    """Extract latest-filed annual 10-K facts for one US-GAAP concept."""
    fact, observations = extract_us_gaap_concept_history(data, concept, unit, years)

    return {
        "entity_name": data.get("entityName"),
        "concept": concept,
        "label": fact.get("label"),
        "description": fact.get("description"),
        "history": [observation.as_dict() for observation in observations],
    }


def register_sec_fact_tools(server: FastMCP, sec_client: SECClient) -> None:
    """Register SEC research tools on a FastMCP server."""

    @server.tool()
    def get_sec_company_facts(cik: str, contact_email: str) -> dict[str, Any]:
        """Retrieve XBRL company facts metadata from SEC EDGAR."""
        return summarize_company_facts(sec_client.fetch_company_facts(cik, contact_email))

    @server.tool()
    def get_financial_fact(
        cik: str,
        concept: str,
        contact_email: str,
        unit: str = "USD",
        years: int = 5,
    ) -> dict[str, Any]:
        """Retrieve annual US-GAAP financial history from SEC EDGAR."""
        data = sec_client.fetch_company_facts(cik, contact_email)
        return get_financial_fact_history(data, concept, unit, years)
