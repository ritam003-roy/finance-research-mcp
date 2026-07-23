# Architecture

`main.py` is the composition root. It creates one reusable `SECClient` and
registers tool modules on a FastMCP server.

```text
MCP client / Inspector
        |
      main.py
        |
  ┌─────┼──────────────────────────────┐
  |     |              |               |
tools  clients        utils          models
  |     |              |               |
analysis SEC EDGAR   extraction      typed facts
valuation cache      ratios
comparison retries   valuation
```

All company-facing tools use the same Company Facts extraction layer. This
keeps SEC concept selection, annual-period filtering, and latest-filing
selection consistent across financial metrics, ratios, analysis, comparison,
and chart data.

Market data is deliberately separate: SEC Company Facts does not provide live
market capitalization or prices, so these fields are returned as `null` rather
than guessed. Standalone valuation tools accept explicit assumptions.
