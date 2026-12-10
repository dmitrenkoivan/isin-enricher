# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/isin-enricher)
# SPDX-License-Identifier: Apache-2.0
"""Validate ISINs (ISO 6166) and enrich them live via OpenFIGI and GLEIF."""

from __future__ import annotations

import json
import os
import re
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

OPENFIGI_URL = "https://api.openfigi.com/v3/mapping"
GLEIF_URL_TEMPLATE = "https://api.gleif.org/api/v1/lei-records?filter[isin]={isin}"
_ISIN_RE = re.compile(r"^[A-Z]{2}[A-Z0-9]{9}[0-9]$")


def is_valid_isin(raw: str) -> bool:
    """Return True if raw is a valid ISO 6166 ISIN (ASCII format + Luhn mod-10)."""
    isin = raw.strip().upper()
    if not _ISIN_RE.match(isin):
        return False

    digits = "".join(str(ord(ch) - 55) if ch.isalpha() else ch for ch in isin[:11])
    total = 0
    for idx, ch in enumerate(reversed(digits)):
        val = int(ch) * (2 if idx % 2 == 0 else 1)
        total += val // 10 + val % 10
    expected = (10 - (total % 10)) % 10
    return int(isin[11]) == expected


def _http_json(
    url: str,
    *,
    method: str = "GET",
    payload: Any = None,
    headers: dict[str, str] | None = None,
    timeout: float = 10.0,
) -> Any:
    req_headers = {"Accept": "application/json", "User-Agent": "isin-enricher/0.1"}
    if headers:
        req_headers.update(headers)

    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data is not None:
        req_headers.setdefault("Content-Type", "application/json")

    req = Request(url, data=data, headers=req_headers, method=method)
    with urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_openfigi(isin: str, timeout: float = 10.0) -> dict[str, Any]:
    """Query OpenFIGI v3 mapping API for instrument metadata (no local cache)."""
    headers: dict[str, str] = {}
    api_key = os.environ.get("OPENFIGI_API_KEY")
    if api_key:
        headers["X-OPENFIGI-APIKEY"] = api_key

    raw = _http_json(
        OPENFIGI_URL,
        method="POST",
        payload=[{"idType": "ID_ISIN", "idValue": isin}],
        headers=headers,
        timeout=timeout,
    )
    if not isinstance(raw, list) or not raw:
        return {"listings": [], "warning": "Unexpected OpenFIGI response"}

    entry = raw[0]
    if "error" in entry:
        return {"listings": [], "warning": entry["error"]}

    listings = [
        {
            "name": item.get("name"),
            "ticker": item.get("ticker"),
            "exchCode": item.get("exchCode"),
            "securityType": item.get("securityType"),
            "securityType2": item.get("securityType2"),
            "marketSector": item.get("marketSector"),
            "figi": item.get("figi"),
            "compositeFIGI": item.get("compositeFIGI"),
            "shareClassFIGI": item.get("shareClassFIGI"),
        }
        for item in entry.get("data", [])
    ]
    return {"listings": listings}


def fetch_gleif(isin: str, timeout: float = 10.0) -> dict[str, Any]:
    """Query GLEIF API for issuer LEI and legal entity metadata."""
    raw = _http_json(GLEIF_URL_TEMPLATE.format(isin=isin), timeout=timeout)
    records = raw.get("data", []) if isinstance(raw, dict) else []
    if not records:
        return {"issuer": None}

    rec = records[0]
    attrs = rec.get("attributes", {})
    entity = attrs.get("entity", {})
    hq = entity.get("headquartersAddress", {})
    reg = attrs.get("registration", {})

    return {
        "issuer": {
            "lei": rec.get("id"),
            "legalName": (entity.get("legalName") or {}).get("name"),
            "jurisdiction": entity.get("jurisdiction"),
            "entityStatus": entity.get("status"),
            "registrationStatus": reg.get("status"),
            "headquarters": {
                "city": hq.get("city"),
                "country": hq.get("country"),
                "postalCode": hq.get("postalCode"),
            },
        }
    }


def enrich_isin(raw: str, timeout: float = 10.0) -> dict[str, Any]:
    """Validate an ISIN and enrich it live from OpenFIGI and GLEIF."""
    isin = raw.strip().upper()
    if not is_valid_isin(isin):
        return {
            "isin": isin,
            "is_valid": False,
            "error": "Invalid ISO 6166 ISIN format or check digit",
        }

    result: dict[str, Any] = {
        "isin": isin,
        "is_valid": True,
        "country_code": isin[:2],
        "nsin": isin[2:11],
        "check_digit": int(isin[11]),
        "openfigi": None,
        "gleif": None,
        "errors": [],
    }

    for source_name, fetcher in (("openfigi", fetch_openfigi), ("gleif", fetch_gleif)):
        try:
            result[source_name] = fetcher(isin, timeout=timeout)
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            result["errors"].append(f"{source_name}: {exc}")

    return result
