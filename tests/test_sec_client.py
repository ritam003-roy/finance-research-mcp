"""Tests for the SEC Company Facts HTTP client."""

import unittest
from unittest.mock import call, patch

import httpx

from clients.sec_client import SECClient
from utils.errors import SECClientError


class SECClientTests(unittest.TestCase):
    def test_fetches_padded_cik_with_sec_headers(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.url.path, "/api/xbrl/companyfacts/CIK0000003201.json")
            self.assertEqual(
                request.headers["User-Agent"],
                "FinResearch-MCP/0.2.0 analyst@example.com",
            )
            return httpx.Response(200, json={"cik": 3201, "facts": {}})

        client = httpx.Client(transport=httpx.MockTransport(handler))
        sec_client = SECClient(client, max_retries=0)

        self.assertEqual(
            sec_client.fetch_company_facts("3201", "analyst@example.com")["cik"], 3201
        )

    def test_wraps_non_successful_response(self) -> None:
        client = httpx.Client(
            transport=httpx.MockTransport(lambda request: httpx.Response(404))
        )

        with self.assertRaisesRegex(SECClientError, "HTTP 404"):
            SECClient(client, max_retries=0).fetch_company_facts("1", "a@example.com")

    def test_retries_transient_response(self) -> None:
        responses = iter((503, 200))

        def handler(request: httpx.Request) -> httpx.Response:
            status_code = next(responses)
            return httpx.Response(status_code, json={"facts": {}})

        client = httpx.Client(transport=httpx.MockTransport(handler))
        with patch("clients.sec_client.time.sleep") as sleep:
            data = SECClient(client, max_retries=1).fetch_company_facts(
                "1", "a@example.com"
            )

        self.assertEqual(data, {"facts": {}})
        self.assertIn(call(0.5), sleep.call_args_list)

    def test_caches_company_facts_by_cik(self) -> None:
        call_count = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal call_count
            call_count += 1
            return httpx.Response(200, json={"facts": {}})

        client = httpx.Client(transport=httpx.MockTransport(handler))
        sec_client = SECClient(client, max_retries=0)

        first = sec_client.fetch_company_facts("1", "a@example.com")
        first["facts"]["mutated"] = True
        second = sec_client.fetch_company_facts("1", "a@example.com")

        self.assertEqual(call_count, 1)
        self.assertNotIn("mutated", second["facts"])

    def test_rejects_empty_contact_email(self) -> None:
        with self.assertRaisesRegex(ValueError, "contact_email"):
            SECClient(max_retries=0).fetch_company_facts("1", " ")
