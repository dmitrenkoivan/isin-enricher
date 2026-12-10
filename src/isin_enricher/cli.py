# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/isin-enricher)
# SPDX-License-Identifier: Apache-2.0
"""CLI for live ISIN enrichment via OpenFIGI and GLEIF."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from .enricher import enrich_isin


def _print_human(item: dict) -> None:
    print(f"=== {item['isin']} ({'VALID' if item['is_valid'] else 'INVALID'}) ===")
    if not item["is_valid"]:
        print(f"  Error: {item.get('error')}")
        return

    gleif = (item.get("gleif") or {}).get("issuer")
    if gleif:
        hq = gleif.get("headquarters") or {}
        print(
            f"  Issuer (GLEIF): {gleif.get('legalName')} | LEI: {gleif.get('lei')} "
            f"| Status: {gleif.get('entityStatus')} | HQ: {hq.get('city')}, {hq.get('country')}"
        )
    else:
        print("  Issuer (GLEIF): No LEI mapping found")

    listings = (item.get("openfigi") or {}).get("listings") or []
    if listings:
        print(f"  OpenFIGI Listings ({len(listings)} found; showing up to 5):")
        for row in listings[:5]:
            print(
                f"    - {row.get('name')} | Ticker: {row.get('ticker')} "
                f"| Exch: {row.get('exchCode')} | Type: {row.get('securityType')} "
                f"| Sector: {row.get('marketSector')} | FIGI: {row.get('figi')}"
            )
    else:
        warning = (item.get("openfigi") or {}).get("warning")
        print(f"  OpenFIGI: No listings found{f' ({warning})' if warning else ''}")

    for err in item.get("errors") or []:
        print(f"  Warning: {err}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="isin-enrich",
        description="Validate an ISIN and fetch live OpenFIGI + GLEIF metadata.",
    )
    parser.add_argument("isins", nargs="+", help="One or more ISIN codes")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON")
    parser.add_argument("--timeout", type=float, default=10.0, help="HTTP timeout in seconds")
    args = parser.parse_args(argv)

    results = [enrich_isin(code, timeout=args.timeout) for code in args.isins]
    if args.as_json:
        print(json.dumps(results, indent=2))
    else:
        for item in results:
            _print_human(item)

    return 0 if all(r["is_valid"] for r in results) else 1
