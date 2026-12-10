# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/isin-enricher)
# SPDX-License-Identifier: Apache-2.0
"""Entry point for `python -m isin_enricher`."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
