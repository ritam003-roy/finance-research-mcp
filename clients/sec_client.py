"""HTTP client for the SEC EDGAR Company Facts endpoint."""

from __future__ import annotations

import logging
import time
from copy import deepcopy
from collections.abc import Mapping
from threading import Lock
from typing import Any

import httpx

from utils.errors import SECClientError


BASE_URL = "https://data.sec.gov/api/xbrl/companyfacts"
DEFAULT_TIMEOUT_SECONDS = 30.0
RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})
DEFAULT_CACHE_TTL_SECONDS = 300.0
DEFAULT_REQUESTS_PER_SECOND = 8.0

logger = logging.getLogger(__name__)


class SECClient:
    """Fetch Company Facts data with SEC-compliant request headers."""

    def __init__(
        self,
        client: httpx.Client | None = None,
        *,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_retries: int = 2,
        cache_ttl_seconds: float = DEFAULT_CACHE_TTL_SECONDS,
        requests_per_second: float = DEFAULT_REQUESTS_PER_SECOND,
    ) -> None:
        if max_retries < 0:
            raise ValueError("max_retries must be greater than or equal to zero.")
        if cache_ttl_seconds < 0:
            raise ValueError("cache_ttl_seconds must be greater than or equal to zero.")
        if requests_per_second <= 0:
            raise ValueError("requests_per_second must be greater than zero.")
        self._client = client or httpx.Client(timeout=timeout_seconds)
        self._max_retries = max_retries
        self._cache_ttl_seconds = cache_ttl_seconds
        self._request_interval_seconds = 1 / requests_per_second
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}
        self._cache_lock = Lock()
        self._rate_limit_lock = Lock()
        self._last_request_at = 0.0

    def fetch_company_facts(
        self,
        cik: str,
        contact_email: str,
    ) -> dict[str, Any]:
        """Download and validate SEC Company Facts JSON for a CIK."""
        if not contact_email.strip():
            raise ValueError("contact_email must not be empty.")
        padded_cik = str(cik).zfill(10)
        cached_response = self._get_cached(padded_cik)
        if cached_response is not None:
            logger.debug("SEC Company Facts cache hit for CIK %s.", padded_cik)
            return cached_response
        url = f"{BASE_URL}/CIK{padded_cik}.json"
        headers = {
            "User-Agent": f"FinResearch-MCP/0.2.0 {contact_email}",
            "Accept-Encoding": "gzip, deflate",
        }

        for attempt in range(self._max_retries + 1):
            try:
                self._respect_rate_limit()
                response = self._client.get(url, headers=headers)
            except httpx.TimeoutException as exc:
                if attempt < self._max_retries:
                    self._retry(attempt, "timeout")
                    continue
                raise SECClientError("SEC request timed out.") from exc
            except httpx.RequestError as exc:
                if attempt < self._max_retries:
                    self._retry(attempt, "network error")
                    continue
                raise SECClientError("Unable to reach the SEC Company Facts API.") from exc

            if (
                response.status_code in RETRYABLE_STATUS_CODES
                and attempt < self._max_retries
            ):
                self._retry(attempt, f"HTTP {response.status_code}")
                continue

            try:
                response.raise_for_status()
                payload = response.json()
            except httpx.HTTPStatusError as exc:
                raise SECClientError(
                    f"SEC Company Facts API returned HTTP {exc.response.status_code}."
                ) from exc
            except ValueError as exc:
                raise SECClientError(
                    "SEC Company Facts API returned invalid JSON."
                ) from exc

            if not isinstance(payload, Mapping):
                raise SECClientError(
                    "SEC Company Facts API returned an unexpected response format."
                )

            response_data = dict(payload)
            self._set_cached(padded_cik, response_data)
            return deepcopy(response_data)

        raise AssertionError("SEC retry loop exited unexpectedly.")

    @staticmethod
    def _retry(attempt: int, reason: str) -> None:
        delay_seconds = 0.5 * (2**attempt)
        logger.warning(
            "Retrying SEC Company Facts request after %s (attempt %s).",
            reason,
            attempt + 1,
        )
        time.sleep(delay_seconds)

    def _get_cached(self, cik: str) -> dict[str, Any] | None:
        if self._cache_ttl_seconds == 0:
            return None
        now = time.monotonic()
        with self._cache_lock:
            cached = self._cache.get(cik)
            if cached is None:
                return None
            created_at, payload = cached
            if now - created_at > self._cache_ttl_seconds:
                del self._cache[cik]
                return None
            return deepcopy(payload)

    def _set_cached(self, cik: str, payload: dict[str, Any]) -> None:
        if self._cache_ttl_seconds == 0:
            return
        with self._cache_lock:
            self._cache[cik] = (time.monotonic(), deepcopy(payload))

    def _respect_rate_limit(self) -> None:
        with self._rate_limit_lock:
            elapsed = time.monotonic() - self._last_request_at
            wait_seconds = self._request_interval_seconds - elapsed
            if wait_seconds > 0:
                time.sleep(wait_seconds)
            self._last_request_at = time.monotonic()

    def close(self) -> None:
        """Close the underlying reusable HTTP client."""
        self._client.close()


def fetch_company_facts(cik: str, contact_email: str) -> dict[str, Any]:
    """Compatibility wrapper for callers using the original client API."""
    return SECClient().fetch_company_facts(cik, contact_email)
