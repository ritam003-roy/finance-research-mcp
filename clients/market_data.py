"""Small, cache-aware Yahoo Finance market-data integration."""

from __future__ import annotations

import logging
import time
from copy import deepcopy
from threading import Lock
from typing import Any

import httpx

logger = logging.getLogger(__name__)


class MarketDataError(RuntimeError):
    """Raised when a market-data provider cannot return a valid response."""


class YahooFinanceClient:
    """Fetch delayed public quote history from Yahoo Finance's chart endpoint."""

    def __init__(self, client: httpx.Client | None = None, cache_ttl_seconds: float = 60.0) -> None:
        self._client = client or httpx.Client(timeout=15.0)
        self._cache_ttl_seconds = cache_ttl_seconds
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}
        self._lock = Lock()

    def get_snapshot(self, ticker: str) -> dict[str, Any]:
        """Return the latest available price, currency, exchange, and timestamp."""
        payload = self._fetch_chart(ticker, "5d", "1d")
        chart = self._chart_result(payload)
        metadata = chart.get("meta", {})
        if not isinstance(metadata, dict) or not isinstance(metadata.get("regularMarketPrice"), (int, float)):
            raise MarketDataError("Market-data provider returned no regular market price.")
        return {
            "ticker": ticker.upper(),
            "price": metadata["regularMarketPrice"],
            "previous_close": metadata.get("previousClose"),
            "currency": metadata.get("currency"),
            "exchange": metadata.get("exchangeName"),
            "market_time": metadata.get("regularMarketTime"),
            "data_source": "Yahoo Finance public chart endpoint; delayed or unavailable data is possible.",
        }

    def get_history(self, ticker: str, range_: str = "1y", interval: str = "1d") -> list[dict[str, Any]]:
        """Return plot-ready OHLCV points, omitting incomplete observations."""
        chart = self._chart_result(self._fetch_chart(ticker, range_, interval))
        timestamps = chart.get("timestamp", [])
        indicators = chart.get("indicators", {})
        quotes = indicators.get("quote", []) if isinstance(indicators, dict) else []
        quote = quotes[0] if quotes and isinstance(quotes[0], dict) else {}
        points = []
        for index, timestamp in enumerate(timestamps if isinstance(timestamps, list) else []):
            close = _at(quote.get("close"), index)
            if not isinstance(close, (int, float)):
                continue
            points.append({"timestamp": timestamp, "open": _at(quote.get("open"), index), "high": _at(quote.get("high"), index), "low": _at(quote.get("low"), index), "close": close, "volume": _at(quote.get("volume"), index)})
        return points

    def _fetch_chart(self, ticker: str, range_: str, interval: str) -> dict[str, Any]:
        if not ticker or not ticker.replace("-", "").isalnum():
            raise ValueError("ticker must contain letters, numbers, spaces, or hyphens only.")
        key = f"{ticker.upper()}:{range_}:{interval}"
        with self._lock:
            cached = self._cache.get(key)
            if cached and time.monotonic() - cached[0] <= self._cache_ttl_seconds:
                return deepcopy(cached[1])
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker.upper()}"
        try:
            response = self._client.get(url, params={"range": range_, "interval": interval})
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            logger.warning("Market-data fetch failed for ticker %s.", ticker.upper())
            raise MarketDataError("Unable to retrieve market data for the requested ticker.") from exc
        if not isinstance(payload, dict):
            raise MarketDataError("Market-data provider returned an unexpected response.")
        with self._lock:
            self._cache[key] = (time.monotonic(), deepcopy(payload))
        return payload

    @staticmethod
    def _chart_result(payload: dict[str, Any]) -> dict[str, Any]:
        chart = payload.get("chart", {})
        results = chart.get("result", []) if isinstance(chart, dict) else []
        if not results or not isinstance(results[0], dict):
            raise MarketDataError("Market-data provider returned no chart result.")
        return results[0]


def _at(values: Any, index: int) -> Any:
    return values[index] if isinstance(values, list) and index < len(values) else None
