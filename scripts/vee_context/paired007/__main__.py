"""Offline only. Never open a credential or a writable outbox."""

import argparse
import json

from .public import recount

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--receipts",
        action="store_true",
        help="Verify private local ledgers in addition to the public CSV",
    )
    args = parser.parse_args()
    result = recount()
    if args.receipts:
        from ..pairs import require
        from .final import summary, table
        from .public import PUBLIC

        require(PUBLIC.read_text(encoding="utf8") == table(), "EXPORT_CHANGED")
        result = summary()
    print(json.dumps(result, ensure_ascii=False, indent=2))
