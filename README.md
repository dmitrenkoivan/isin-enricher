# ISIN Enricher (Global Securities & Custody Lookup)

A lightweight, zero-dependency Python tool that validates an **ISIN (ISO 6166)** and queries **live global public APIs**—with **no local database copies**—to return instrument and issuer metadata for securities and custody operations:

1. **Offline ISO 6166 Check:** Normalizes the ISIN and verifies format + Luhn mod-10 check digit before making any network call.
2. **OpenFIGI API (`api.openfigi.com`):** Returns security name, ticker, market sector, security type, exchange code, and FIGI / Composite FIGI / Share Class FIGI.
3. **GLEIF API (`api.gleif.org`):** Returns the issuer's **LEI (Legal Entity Identifier)**, legal name, jurisdiction, entity status, registration status, and headquarters address (via the ANNA–GLEIF ISIN-to-LEI mapping).

## Quickstart

```bash
# Pretty report for global/EU securities (Apple, Heineken, BASF, iShares MSCI World)
PYTHONPATH=src python3 -m isin_enricher US0378331005 NL0000009165 DE000BASF111

# JSON output for downstream pipelines
PYTHONPATH=src python3 -m isin_enricher NL0000009165 --json
```

*(Optional)* Set `OPENFIGI_API_KEY` in your environment for higher OpenFIGI rate limits; both APIs work without a key for standard single lookups.

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```
