"""Both LIVE runs are sealed. This entry point never contacts a provider."""

import argparse
import json
import sqlite3

from . import extension
from .report import checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("report", "miss-report"))
    args = parser.parse_args()
    try:
        data = extension.results() if args.action == "miss-report" else checked()
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError):
        parser.error("Verified local LT2 receipts required. No new calls permitted.")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
