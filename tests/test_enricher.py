# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/isin-enricher)
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for ISIN validation and OpenFIGI/GLEIF enrichment."""

from __future__ import annotations

import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from isin_enricher import enrich_isin, is_valid_isin
from isin_enricher.cli import main


class TestIsinEnricher(unittest.TestCase):
    def test_invalid_isin_skips_network_calls(self) -> None:
        with patch("isin_enricher.enricher._http_json") as mock_http:
            res = enrich_isin("US0378331000")
        self.assertFalse(res["is_valid"])
        mock_http.assert_not_called()

    def test_enriches_from_openfigi_and_gleif(self) -> None:
        figi_resp = [
            {
                "data": [
                    {
                        "name": "APPLE INC",
                        "ticker": "AAPL",
                        "exchCode": "US",
                        "securityType": "Common Stock",
                        "securityType2": "Common Stock",
                        "marketSector": "Equity",
                        "figi": "BBG000B9XRY4",
                        "compositeFIGI": "BBG000B9XRY4",
                        "shareClassFIGI": "BBG001S5N8V8",
                    }
                ]
            }
        ]
        gleif_resp = {
            "data": [
                {
                    "id": "HWUPKR0MPOU8FGXBT394",
                    "attributes": {
                        "entity": {
                            "legalName": {"name": "Apple Inc."},
                            "jurisdiction": "US-CA",
                            "status": "ACTIVE",
                            "headquartersAddress": {
                                "city": "Cupertino",
                                "country": "US",
                                "postalCode": "95014",
                            },
                        },
                        "registration": {"status": "ISSUED"},
                    },
                }
            ]
        }

        with patch(
            "isin_enricher.enricher._http_json", side_effect=[figi_resp, gleif_resp]
        ):
            res = enrich_isin("us0378331005")

        self.assertTrue(res["is_valid"])
        self.assertEqual(res["isin"], "US0378331005")
        self.assertEqual(res["openfigi"]["listings"][0]["ticker"], "AAPL")
        self.assertEqual(res["gleif"]["issuer"]["lei"], "HWUPKR0MPOU8FGXBT394")
        self.assertEqual(res["errors"], [])

    def test_partial_failure_still_returns_available_data(self) -> None:
        gleif_resp = {"data": []}
        with patch(
            "isin_enricher.enricher._http_json",
            side_effect=[URLError("timeout"), gleif_resp],
        ):
            res = enrich_isin("NL0000009165")

        self.assertTrue(res["is_valid"])
        self.assertIsNone(res["openfigi"])
        self.assertEqual(res["gleif"], {"issuer": None})
        self.assertEqual(len(res["errors"]), 1)
        self.assertIn("openfigi:", res["errors"][0])

    def test_cli_json_output(self) -> None:
        stdout = io.StringIO()
        with patch("isin_enricher.enricher._http_json", side_effect=[[{"data": []}], {"data": []}]), patch(
            "sys.stdout", stdout
        ):
            code = main(["NL0000009165", "--json"])
        self.assertEqual(code, 0)
        parsed = json.loads(stdout.getvalue())
        self.assertEqual(parsed[0]["isin"], "NL0000009165")
        self.assertTrue(is_valid_isin("NL0000009165"))


if __name__ == "__main__":
    unittest.main()
