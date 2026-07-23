"""Client for SEC EDGAR filing documents used by the RAG index."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from utils.errors import SECClientError

logger = logging.getLogger(__name__)


class SECFilingsClient:
    """Fetch filing source documents from the public SEC archives."""

    def __init__(self, client: httpx.Client | None = None, timeout_seconds: float = 30.0) -> None:
        self._client = client or httpx.Client(timeout=timeout_seconds)

    def fetch_filing(
        self, cik: str, accession_number: str, document_name: str, contact_email: str
    ) -> str:
        """Return filing source text for a known SEC filing document name."""
        if not contact_email.strip():
            raise ValueError("contact_email must not be empty.")
        if not document_name or "/" in document_name or "\\" in document_name:
            raise ValueError("document_name must be a filing filename, not a path.")
        padded_cik = str(cik).zfill(10)
        archive_cik = str(int(padded_cik))
        accession = accession_number.replace("-", "")
        url = f"https://www.sec.gov/Archives/edgar/data/{archive_cik}/{accession}/{document_name}"
        try:
            response = self._client.get(
                url,
                headers={"User-Agent": f"FinResearch-MCP/0.2.0 {contact_email}"},
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.warning("SEC filing fetch failed for CIK %s, accession %s.", padded_cik, accession_number)
            raise SECClientError("Unable to retrieve the requested SEC filing document.") from exc
        if not response.text.strip():
            raise SECClientError("SEC filing document was empty.")
        return response.text
