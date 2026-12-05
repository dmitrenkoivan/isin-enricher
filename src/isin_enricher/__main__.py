"""Entry point for `python -m isin_enricher`."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
