"""Offline only. Never open a credential or a writable outbox."""

import json

from .audit import sealed, summarize

if __name__ == "__main__":
    print(json.dumps(summarize(*sealed()), ensure_ascii=False, indent=2))
