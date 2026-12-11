# ISIN Enricher (Global Securities & Custody Lookup)

A lightweight, zero-dependency Python tool that validates an **ISIN (ISO 6166)** and enriches it **live** from global public registries—with **no local database copies**—to return instrument and legal-entity metadata for securities and custody operations.

## Where This Can Be Used

- **Custody & Post-Trade Operations:** Enriching incoming settlement instructions, corporate action notices, or unmatched trade breaks with issuer LEI, security type, and primary exchange codes.
- **Security Master & Reference Data Onboarding:** Quick pre-checks when adding new global or European equities, ETFs, or bonds into a portfolio accounting or back-office system.
- **Regulatory Reporting (MiFID II / EMIR / SFTR):** Cross-checking that an instrument's **ISIN** maps cleanly to the issuer's active **LEI** (Legal Entity Identifier) without maintaining local bulk files.
- **Compliance & Risk Screening:** Verifying issuer legal name, jurisdiction, and entity status (`ACTIVE` / `ISSUED`) during counterparty or instrument due diligence.

## How It Works (Step-by-Step)

1. **Offline ISO 6166 Validation:** Normalizes the input and checks strict ASCII format plus the Luhn mod-10 check digit. Invalid ISINs fail immediately without making any network requests.
2. **Live Instrument Lookup (OpenFIGI API):** Sends a `POST` request to `https://api.openfigi.com/v3/mapping` to retrieve the security name, ticker, exchange code, security type, market sector, and FIGI identifiers (`figi`, `compositeFIGI`, `shareClassFIGI`).
3. **Live Issuer Lookup (GLEIF API):** Queries `https://api.gleif.org/api/v1/lei-records?filter[isin]=...` (backed by the ANNA–GLEIF ISIN-to-LEI mapping) to retrieve the issuer's LEI, legal name, jurisdiction, entity/registration status, and headquarters address.
4. **Resilient Output:** If one external API is unavailable or has no mapping, the tool still returns all data retrieved from the other source alongside a clear warning.

## Quickstart

```bash
# Human-readable report (Apple, Heineken, BASF)
PYTHONPATH=src python3 -m isin_enricher US0378331005 NL0000009165 DE000BASF111

# JSON output for scripts and data pipelines
PYTHONPATH=src python3 -m isin_enricher NL0000009165 --json
```

### Use as a Python library

```python
from isin_enricher import enrich_isin, is_valid_isin

assert is_valid_isin("NL0000009165") is True

info = enrich_isin("NL0000009165")
print(info["gleif"]["issuer"]["legalName"])
print(info["openfigi"]["listings"][0]["ticker"])
```

*(Optional)* Set `OPENFIGI_API_KEY` in your environment for higher OpenFIGI rate limits; both APIs work without a key for standard lookups.

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```

## Related Projects

- [isin-validator](https://github.com/dmitrenkoivan/isin-validator) — Full Python library & CLI for offline ISO 6166 ISIN validation
- [iban-validator](https://github.com/dmitrenkoivan/iban-validator) — Full Python library & CLI for ISO 13616 IBAN validation (91 countries)
- [iban-bank-lookup](https://github.com/dmitrenkoivan/iban-bank-lookup) — Live IBAN bank/BIC/EDRPOU lookup via OpenIBAN & NBU (`bank.gov.ua`)
- [ua-bank-lookup](https://github.com/dmitrenkoivan/ua-bank-lookup) — Live Ukrainian bank lookup via NBU (`bank.gov.ua`)
- [nbu-fx-rates](https://github.com/dmitrenkoivan/nbu-fx-rates) — Live NBU (`bank.gov.ua`) official exchange rates importer (EN/UA)
- [isin-validation-scripts](https://github.com/dmitrenkoivan/isin-validation-scripts) — Single-file ISIN validators in 9 languages (Python, JS, HTML, PHP, C#, C++, Java, Go, VBA)
- [iban-validation-scripts](https://github.com/dmitrenkoivan/iban-validation-scripts) — Minimal IBAN validators in 9 languages (all 91 countries + per-country)

## License & Legal Notice

- **Code License:** Released under the [Apache-2.0 License](./LICENSE) (see [NOTICE](./NOTICE) for required attribution to Ivan Dmytrenko and this repository).
- **OpenFIGI API:** Instrument metadata is queried live from the [OpenFIGI API](https://www.openfigi.com/) (Bloomberg L.P.) subject to OpenFIGI's Terms of Use. No OpenFIGI data is stored, cached, or redistributed by this repository.
- **GLEIF API:** LEI and ISIN-to-LEI mapping data is queried live from [`api.gleif.org`](https://api.gleif.org/api/v1/lei-records). GLEIF data is dedicated to the public domain under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/), and API access is subject to the [GLEIF LEI Data Terms of Use](https://www.gleif.org/en/meta/lei-data-terms-of-use/) (including fair-use/rate-limit rules).
- **Disclaimer:** Provided for engineering, educational, and operational reference only; does not constitute financial, investment, legal, or regulatory advice.
