"""MCP tools for common financial calculations."""

from mcp.server.fastmcp import FastMCP


def calculate_cagr(
    beginning_value: float,
    ending_value: float,
    years: int,
) -> float:
    """Calculate compound annual growth rate (CAGR) as a percentage."""
    if beginning_value <= 0:
        raise ValueError("Beginning value must be greater than zero.")
    if ending_value <= 0:
        raise ValueError("Ending value must be greater than zero.")
    if years <= 0:
        raise ValueError("Years must be greater than zero.")

    cagr = (ending_value / beginning_value) ** (1 / years) - 1
    return round(cagr * 100, 2)


def register_financial_metric_tools(server: FastMCP) -> None:
    """Register financial calculation tools on a FastMCP server."""
    server.tool()(calculate_cagr)
