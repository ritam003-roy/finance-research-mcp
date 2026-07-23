# Version 2 platform capabilities

Version 2 adds capability modules without changing the original SEC fact,
financial metric, ratio, comparison, or valuation tools.

## AI company analyst

`ai_analyze_company` combines deterministic financial analysis with optional,
attributable filing evidence. The default `RuleBasedCompanyAnalyst` is an
AI-ready baseline: it makes no hidden model call and clearly labels its output.
Replace it through the `CompanyAnalyst` protocol when an approved LLM provider
is selected.

## SEC filing RAG

Use `index_sec_filing` with a known CIK, accession number, and document file
name to retrieve a filing from SEC Archives and index it in process memory.
`search_sec_filing_rag` returns scored chunks with CIK, accession, form,
filing-date, and section provenance. It is lexical retrieval today; the
existing RAG interfaces remain ready for embeddings and a vector store.

## Market data and portfolios

`get_market_snapshot` and `get_market_price_history` use Yahoo Finance's public
chart endpoint. Data can be delayed, incomplete, or unavailable; it must not
be treated as an execution price. `analyze_portfolio` uses explicit position
prices supplied by the caller and reports allocation and concentration only.

## Dashboard and reports

`get_dashboard_data` provides a JSON backend payload composed of financial
analysis, chart-ready company data, and optional market data. It deliberately
does not ship a frontend.

`export_company_report_markdown` and `export_company_report_pdf` write reports
to relative project paths (defaults under `output/reports/`). The PDF exporter
uses ReportLab when installed and a minimal valid-PDF fallback otherwise. For
polished visual PDF production, install ReportLab and Poppler, then render the
result as specified in the PDF workflow.
